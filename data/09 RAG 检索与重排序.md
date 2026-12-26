# 第三章　从原文到可核对的回答

## 3.1 模型幻觉与对照实验

先问一个依赖具体项目的问题：“数据库在宿主机上使用哪个端口？”只看 PostgreSQL 的常用端口，模型可能答 5432，但课程项目映射到宿主机的端口是 55432。一个看上去合理的常见值也可能与实际配置冲突。

分三轮实验。第一轮不给上下文，观察模型是否承认缺少配置。第二轮提供 compose.yaml 里的端口映射，要求分别解释两侧。第三轮故意只提供无关的虚拟环境笔记，检查模型是否仍然给出一个肯定值。分别记录“回答是否正确”和“证据能否支持”，两项不能合并。

### 构造带证据的提示

把来源、编号和原文放在一起。不要把不同来源的配置值拼成一句没有出处的结论。

```python
from langchain_core.prompts import ChatPromptTemplate
prompt = ChatPromptTemplate.from_messages([
    ("system", "依据给出的材料回答，缺少条件时列出缺少的条件。"),
    ("human", "资料：{context}\n提问：{question}"),
])
inputs = {"context": "[compose] 127.0.0.1:55432:5432",
          "question": "宿主机和容器各用哪个端口？"}
print(prompt.invoke(inputs).to_messages())
```

当同一问题在两份笔记中出现不同答案时，先核实版本、操作系统和部署位置，无法判断则同时说明两种条件。

## 3.2 链式调用

LangChain 的管道符把一个步骤的输出交给下一步。输入是一个问题字符串。第一支调用 RunnableLambda 执行检索并格式化证据，第二支由 RunnablePassthrough 原样传递问题。两支汇合成字典，键名要与模板变量一致。

```python
from labs.chain import references, make_chain
from labs.common import chat
q = "删除容器后如何保留数据？"
print(references(q))
chain = make_chain(chat())
for token in chain.stream(q):
    print(token, end="", flush=True)
```

如果 references 已经拿错片段，先查检索；如果引用正确但回答遗漏关键条件，再调整提示模板。StrOutputParser 只提取文字，需要分析工具调用时应检查原始消息。远程调用会发送命中片段，实验使用可共享资料。

## 3.3 文档切分策略

一份讲义可能同时出现“创建环境”和“进入环境”。全部向量化成一个向量会把多个主题混在一起，逐行拆分则可能把命令和必要的前置步骤分开。先以标题确定主题，再给过长的段落设置长度上限。

### 3.3.1 递归切割器

```python
from langchain_text_splitters import RecursiveCharacterTextSplitter
text = "先进入目录。确认存在配置文件。启动容器。查看日志。等待数据库就绪。"
for overlap in [0, 6]:
    split = RecursiveCharacterTextSplitter(
        chunk_size=16, chunk_overlap=overlap, separators=["。", ""])
    print(overlap, split.split_text(text))
```

比较两组片段的前后边界。重叠值是目标上限，实际重叠受分隔位置影响。切割器默认按字符计数，模型有自己的 token 限制。长代码或带编号的连续命令应抽样检查是否截断。

### 3.3.2 文档加载器

```python
from pathlib import Path
from langchain_community.document_loaders import TextLoader
from notes import chunks
for path in sorted(Path("data").glob("*.md")):
    doc = TextLoader(str(path), encoding="utf-8-sig").load()[0]
    sections = list(chunks(doc.page_content))
    print(path.name, len(sections), sections[0][0] if sections else "空文档")
```

TextLoader 返回 Document 列表。CourseRAG 在 notes.py 中直接读取 UTF-8 文本，再用 MarkdownHeaderTextSplitter 保留标题层级，建立文件内连续编号。用文件名和编号可以定位本次入库的片段。编辑文档后编号可能变化，跨版本引用还要记录 Git 提交。

## 3.4 向量化

嵌入模型负责把文本映射成固定长度的数值向量。检索侧通常先离线批量编码文档，在线只编码一次问题。比较两种实现时使用同一组问题、完全相同的原文和相同的候选数。

### 3.4.1 通过 API 获取嵌入

使用单独提供 embeddings 接口的服务，聊天模型地址未必支持嵌入。以下代码只发送两句练习文本。预先在环境中设置接口地址、模型与密钥。

```python
import os
from openai import OpenAI
client = OpenAI(base_url=os.environ["EMBED_BASE_URL"],
                api_key=os.environ["EMBED_API_KEY"])
batch = ["如何保留数据？", "使用命名卷持久化数据库文件。"]
out = client.embeddings.create(input=batch, model=os.environ["EMBED_MODEL"])
for row in sorted(out.data, key=lambda item: item.index):
    print(row.index, len(row.embedding), row.embedding[:3])
```

不要假设所有接口都输出 512 维。先记录实际长度，检查输入顺序与返回索引，再决定是否需要独立建表。

### 3.4.2 本地运行 BGE

```python
from sentence_transformers import SentenceTransformer
model = SentenceTransformer("BAAI/bge-small-zh-v1.5")
docs = ["命名卷保留数据", "网页标题使用 h1"]
v = model.encode(docs, normalize_embeddings=True)
print(v.shape)
```

同一批两段文本应得到两行，每行 512 个数值。另一种实现是 FlagEmbedding 的 FlagModel，调用 encode_corpus 处理资料，encode_queries 处理提问。不要在两个接口都自动加指令时手工重复添加。显存有限时先减小批量，CPU 上可使用本仓库的 ONNX 方式。

### 3.4.3 检验相似度

```python
import numpy as np
a = np.array([3., 4.])
b = np.array([4., 3.])
score = (a @ b) / (np.linalg.norm(a) * np.linalg.norm(b))
print(score, 1 - score)
```

两向量点积是 24，各自的模长为 5，因此相似度为 0.96，距离为 0.04。零向量不能按此式直接相除。归一化文档矩阵与查询向量相乘可以一次得到多个相似度。测试时加入语义相同但写法不同的问句，检查排序是否有用。

### 3.4.4 向量存储和表结构

本项目的 embedding_metadata 表使用 source 和 chunk_index 作为复合主键。heading 参与编码，content 保存原文，embedding 存储 512 维向量。先核实扩展和列定义，再写数据。

```sql
SELECT current_database();
SELECT extversion FROM pg_extension WHERE extname = 'vector';
SELECT source, COUNT(*) AS chunks, MIN(vector_dims(embedding)) AS dims
FROM embedding_metadata GROUP BY source ORDER BY source;
```

手写 SQL 便于验证每一步。LangChain 的 PGEngine 和 PGVectorStore 则把文档转换、建表及检索封装为统一接口。两种表的默认主键和元数据列可能不同，下面练习使用单独的 lab_vectors 表。

#### 用 PGEngine 初始化实验表

在专用练习库启用 vector 扩展。LAB_ASYNC_URL 使用 postgresql+asyncpg 驱动格式。先确认当前连接不是生产数据库，然后首次运行建表语句。

```python
import os
from dotenv import load_dotenv
from langchain_postgres import PGEngine, PGVectorStore
load_dotenv(".env")
engine = PGEngine.from_connection_string(url=os.environ["LAB_ASYNC_URL"])
engine.init_vectorstore_table(table_name="lab_vectors", vector_size=512)
```

重复实验已有表时跳过建表步骤。若使用 768 维模型，应重新建立相应维度的实验表，并且用同一个模型编码查询。

#### 写入实验文档

沿用上一步的 engine。为排除文档切分的影响，先写入两条主题不同的短文。仅执行一次，重复追加会产生额外记录。

```python
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.documents import Document
enc = HuggingFaceEmbeddings(model_name="BAAI/bge-small-zh-v1.5",
                             encode_kwargs={"normalize_embeddings": True})
store = PGVectorStore.create_sync(engine=engine,
    table_name="lab_vectors", embedding_service=enc)
store.add_documents([
    Document(page_content="数据库文件存入命名卷", metadata={"source":"部署"}),
    Document(page_content="页面通过 NuxtPage 切换", metadata={"source":"前端"}),
])
```

#### 检索并验证出处

```python
retriever = store.as_retriever(search_kwargs={"k": 2})
for doc in retriever.invoke("如何保存数据库里的数据？"):
    print(doc.metadata, doc.page_content)
```

接着交换问题，改问“怎么切换页面”。对比首条是否随问题改变。若两次结果总是相同，应检查查询向量、向量表、排序方向和文档入库顺序。主程序使用 storage.lookup 取回原文、编号及分数，保留真实来源。

## 3.4.5 交叉编码器重排序

第一阶段用向量索引或距离排序挑选候选，候选内可能混入关键词相似但条件不同的段落。第二阶段把问题和每段候选文字作为一对输入 CrossEncoder，重新估计相关性。只对候选评分能省去全库两两推理的开销。

```shell
python -m labs.rank "重建容器前怎么保留数据库文件？" --recall 12 --keep 3
```

脚本先打印原始召回顺序，再打印重排结果。首次运行会下载重排模型，需安装 sentence-transformers。用文件名与编号对照排序变化。模型分数未必在 0 到 1 之间，不能拿它与余弦相似度直接比较。

### 与压缩检索器集成

在 LangChain 的经典检索组件中，可用 HuggingFaceCrossEncoder 包装模型，CrossEncoderReranker 负责选取 top_n，ContextualCompressionRetriever 连接基础检索器和重排器。使用这些类需另装 langchain-classic。

```python
from langchain_community.cross_encoders import HuggingFaceCrossEncoder
from langchain_classic.retrievers import ContextualCompressionRetriever
from langchain_classic.retrievers.document_compressors import CrossEncoderReranker
model = HuggingFaceCrossEncoder(model_name="BAAI/bge-reranker-base")
compress = CrossEncoderReranker(model=model, top_n=1)
search = ContextualCompressionRetriever(base_retriever=retriever, base_compressor=compress)
print(search.invoke("如何保存数据？"))
```

### 重排实验记录

先给每个测试问题标出支持答案的文件和标题，再记录它在初次召回与重排中的名次。分别测文档编码、第一次加载和重复查询耗时。若正确证据根本没进入候选集，重排无法把它找回来，应检查切分或扩大召回数量。若证据已经排第一，但答案仍然错，下一步检查上下文拼接和模型输出。
