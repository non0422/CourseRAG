import os
import streamlit as st
from storage import connect, lookup
from generate import answer

st.set_page_config(page_title="计科3班 · 课程问答", layout="wide")
st.markdown("""<style>
.block-container {padding-top:3.7rem;max-width:1080px}
h1 {font-size:2rem!important}
[data-testid="stSidebar"] {min-width:280px;max-width:280px}
</style>""", unsafe_allow_html=True)
try:
    with connect() as db:
        sources = db.execute("SELECT source,count(*) FROM embedding_metadata GROUP BY source ORDER BY source").fetchall()
except Exception:
    st.warning("请检查数据库配置并执行 python index_notes.py。")
    st.stop()

history = st.session_state.setdefault("turns", [])
with st.sidebar:
    st.subheader("23级计科3班")
    view = st.radio("页面", ["课程问答", "向量数据"], label_visibility="collapsed")
    st.divider()
    st.markdown("**知识库**")
    st.write(f"{len(sources)} 份笔记　{sum(n for _, n in sources)} 个片段")
    with st.expander("资料目录"):
        for name, count in sources:
            st.caption(f"{name} · {count}")
    if view == "课程问答":
        k = st.selectbox("检索片段数", [1, 2, 3, 4, 5], index=2)
        if st.button("清空对话", width="stretch"):
            history.clear()
    st.caption("PostgreSQL  /  pgvector · 512 维")

if view == "向量数据":
    st.title("embedding_metadata")
    sql = """SELECT source, chunk_index, heading, vector_dims(embedding) AS dims,
       left(embedding::text, 36) AS vector_preview
FROM embedding_metadata ORDER BY source, chunk_index LIMIT 12 OFFSET %s;"""
    with connect() as db:
        info = db.execute("""SELECT current_database(), current_setting('server_version'),
                          extversion FROM pg_extension WHERE extname='vector'""").fetchone()
        st.caption(f"{info[0]}　/　PostgreSQL {info[1].split()[0]}　/　pgvector {info[2]}")
        page = st.number_input("页码", 1, max(1, (sum(n for _, n in sources)+11)//12), 1)
        offset = (page-1)*12
        st.code(sql.replace("%s", str(offset)), language="sql")
        rows = db.execute(sql, (offset,)).fetchall()
        st.dataframe([dict(zip(["source","chunk_index","heading","dims","vector_preview"], row))
                      for row in rows], hide_index=True, height=460, width="stretch")
    st.stop()

st.title("课程智能客服")
mode = "本地生成" if os.getenv("LOCAL_GGUF") else "DeepSeek" if os.getenv("DEEPSEEK_API_KEY") else "仅检索原文"
st.caption(f"课堂笔记问答　/　BGE-small-zh-v1.5　/　{mode}")
picked = None
if not history:
    st.divider()
    st.write("可以直接提问，也可以从下面的问题开始。")
    for question in ["容器删除后，数据库里的笔记还在吗？", "pgvector 的余弦距离怎么换算成相似度？",
                     "为什么修改笔记后还会查到旧内容？"]:
        if st.button(question):
            picked = question
for question, reply, hits in history:
    st.chat_message("user").write(question)
    with st.chat_message("assistant"):
        st.write(reply)
        with st.expander(f"查看引用原文（{len(hits)}）"):
            for i, (src, idx, title, body, score) in enumerate(hits, 1):
                st.markdown(f"**{i}. {title}**")
                st.caption(f"{src}　/　片段 {idx}　/　相似度 {score:.3f}")
                st.write(body)

q = st.chat_input("输入课程问题", max_chars=500) or picked
if q and q.strip():
    st.chat_message("user").write(q)
    try:
        with st.spinner("正在检索笔记…"):
            hits = lookup(q.strip(), k)
    except Exception:
        st.error("检索失败，请检查向量模型和数据库。")
        st.stop()
    with st.chat_message("assistant"):
        try:
            reply = st.write_stream(answer(q, hits)) if hits else "未找到笔记。"
        except Exception:
            reply = "生成失败，请检查模型配置。可展开查看检索原文。"
    history.append((q, reply, hits))
    st.rerun()
