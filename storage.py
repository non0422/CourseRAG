import os
from functools import lru_cache
import psycopg
from dotenv import load_dotenv

load_dotenv()


def connect():
    return psycopg.connect(host="127.0.0.1", port=55432, dbname="course_rag",
                           user="course", password=os.environ["POSTGRES_PASSWORD"],
                           connect_timeout=4)


@lru_cache(maxsize=1)
def encoder():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer("BAAI/bge-small-zh-v1.5")


def vectors(texts):
    return encoder().encode(texts, normalize_embeddings=True).tolist()


def lookup(question, limit):
    vec = vectors(["为这个句子生成表示以用于检索相关文章：" + question])[0]
    with connect() as db:
        return db.execute("""
            SELECT source, chunk_index, heading, content,
                   1 - (embedding <=> %s::vector) AS score
            FROM embedding_metadata ORDER BY score DESC, source, chunk_index LIMIT %s
        """, (str(vec), limit)).fetchall()
