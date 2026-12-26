# CourseRAG · 23级计科3班课程智能客服

在 Streamlit 中提问，从 PostgreSQL 的 embedding_metadata 表检索笔记。展开引用可核对标题、原文、片段编号和余弦相似度。每次提问独立检索，对话记录保存在当前页面会话中。

## 启动

使用 Python 3.11 和 Docker Compose，以下命令在项目根目录的 PowerShell 执行。

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

首次使用时编辑 .env，设置随机数据库密码。需要生成回答时填写 DeepSeek 密钥及账号可用的模型名。启用生成会将问题和命中片段发给 DeepSeek，请只使用允许发送的资料。密钥留空时仅显示检索原文。不要提交 .env。

```powershell
docker compose up -d --wait
python index_notes.py
python -m streamlit run app.py
```

首次入库需联网下载 BAAI/bge-small-zh-v1.5。浏览器打开 http://localhost:8501 。另开终端在项目根目录查看向量表：

```powershell
Get-Content -Raw -Encoding UTF8 inspect.sql | docker compose exec -T db psql -U course -d course_rag -P pager=off
```

## 更新笔记

data/sample.md 是自编示例。将自己的 UTF-8 Markdown 文件放到 data 目录，文件名避开 sample.md，重新运行 python index_notes.py 并刷新页面。检测到其他 Markdown 后自动排除示例。脚本按标题分段，长段优先在句末切分，最多 360 字符，保留 48 字符重叠。重建会在事务中替换本项目的整张向量表，请专库使用。

## 留存结果

打开新对话截首页。启用生成后提问，展开引用截取回答和来源。最后截取上方 SQL 的实际输出，核对来源与片段数。不要截入密钥或私人路径。
