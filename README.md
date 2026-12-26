# CourseRAG · 23级计科3班课程智能客服

在 Streamlit 中提问，从 PostgreSQL 的 embedding_metadata 表检索笔记。展开引用可核对标题、原文、片段编号和余弦相似度。每次提问独立检索，对话记录保存在当前页面会话中。

## 启动

使用 Python 3.12 和 Docker Compose，以下命令在项目根目录的 PowerShell 执行。

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

首次使用时编辑 .env，设置随机数据库密码。需要生成回答时填写 DeepSeek 密钥及账号可用的模型名。启用生成会将问题和命中片段发给 DeepSeek，请只使用允许发送的资料。没有配置本地模型且密钥留空时仅显示检索原文。不要提交 .env。

```powershell
docker compose up -d --wait
python index_notes.py
python -m streamlit run app.py
```

首次入库需联网下载 BAAI/bge-small-zh-v1.5。浏览器打开 http://localhost:8501 。另开终端在项目根目录查看向量表：

```powershell
Get-Content -Raw -Encoding UTF8 inspect.sql | docker compose exec -T db psql -U course -d course_rag -P pager=off
```

## 课程资料和入库方式

知识库包含 10 份 Markdown。01–06 是按实验问题组织的速查笔记，07–10 按课堂章节编排，包含原理、操作、代码与验证步骤。

章节范围参考 [Gitee 课程客服项目](https://gitee.com/zhou--wenxuan/kefu-customer-service) 的 data 目录。本库重新编写了讲解和练习，未收录其他班级的原始讲义、个人信息或配置凭据。班级标识只说明应用面向的班级。

| 笔记 | 实验内容 |
| --- | --- |
| Python 与依赖 | 解释器、虚拟环境、安装、配置、编码和模块导入 |
| Docker 实验 | 端口、命名卷、健康检查与容器命令 |
| PostgreSQL | 复合主键、统计、扩展、事务与参数化查询 |
| 文档处理 | 加载、标题解析、递归切分和更新 |
| 向量检索 | 维度、归一化、余弦距离和召回测试 |
| 课程问答 | RAG、来源标注、流式响应和会话状态 |

### 课堂章节和对应实验

| 章节 | 主要内容 | 可执行入口 |
| --- | --- | --- |
| [一、环境与模型](<data/07 环境安装与模型接入.md>) | Miniforge、conda、LangChain、参数与联网模式 | [客户端](labs/common.py) |
| [二、工具与记忆](<data/08 智能体与记忆.md>) | 时间、邮件草稿、MCP、提示模板、线程、检查点、长期存储 | [智能体](labs/agent.py) · [MCP](labs/mcp_client.py) · [记忆](labs/memory.py) |
| [三、检索与生成](<data/09 RAG 检索与重排序.md>) | 幻觉对照、管道、切分、API 与本地嵌入、向量表、重排 | [检索链](labs/chain.py) · [重排](labs/rank.py) |
| [四、前端](<data/10 前端项目与路由.md>) | Vue、HTML、CSS、Nuxt 文件路由、端口及全局样式 | [Nuxt 练习](labs/web) |

以上是可选教学实验。主页面仍由 Streamlit 提供，不会自动发送邮件、调用智能体、开启联网搜索或执行重排。

把个人 UTF-8 Markdown 放入 data 后，运行 python index_notes.py 再刷新页面。新增笔记默认不提交。脚本通过 LangChain 解析标题，按 500 字符上限和 100 字符目标重叠切分长段。标题与正文一起编码。psycopg 在事务中替换专用表，全量重建前请确认目标库。可用 DATABASE_URL 覆盖默认连接，格式为 postgresql://用户:密码@地址:端口/库名。

## 本地推理方式

若不使用远程接口，可以在单独的 Python 3.12 环境安装 requirements-local.txt 代替 requirements.txt。llama-cpp-python 从源码构建时需要 CMake 和 C++ 编译工具链。配置 .env 后按上面的顺序建库并启动。

- BGE_ONNX_DIR 指向含 tokenizer.json 和 model_quantized.onnx 的目录。使用 [BGE 中文分词器](https://huggingface.co/BAAI/bge-small-zh-v1.5/tree/main) 和 [Xenova 量化模型](https://huggingface.co/Xenova/bge-small-zh-v1.5/tree/main/onnx)，提取首个 token 后做 L2 归一化。
- LOCAL_GGUF 指向 [Qwen2.5-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF) 的 qwen2.5-0.5b-instruct-q4_k_m.gguf。本地 ChatML 生成优先于远程服务。更换编码模型后要重新入库。

## 如何核对结果

侧栏显示来源数与记录数。输入“pgvector 的余弦距离怎么换算成相似度？”，展开引用核对公式和出处。进入“向量数据”，按来源和编号翻页查看数据库返回的向量前缀。不同模型、笔记与切分方式会影响排序及相似度。小模型可能回答不准确，应以引用为准。

## 实验命令

在项目根目录运行。建议用独立 Python 3.12 环境，先安装 requirements.txt，再安装 labs/requirements.txt。仅运行时钟和草稿可直接使用标准库。

```shell
python -m labs.actions
python -m labs.mcp_client
python -m labs.agent
python -m labs.memory
python -m labs.chain
python -m labs.rank "容器删除后，怎样保留数据库文件？"
```

- MCP 客户端会自动拉起 stdio 服务端，无需单独开端口。
- agent、memory 和 chain 需要兼容服务的真实密钥。memory 还要提供独立的 LAB_DATABASE_URL。chain 和 rank 需要完成主库入库。rank 首次运行会下载交叉编码器。
- 前端实验在 labs/web 下依次运行 npm ci、npm run dev，浏览 http://127.0.0.1:3100/ 。使用 npm run build 做构建检查。
- 运行 python -m unittest discover -s tests 检查笔记加载、工具参数和重排对应关系。数据库的实际统计由 inspect.sql 查询，修改资料后须重新入库。
