from notes import documents
from storage import connect, vectors


def rebuild():
    rows = list(documents())
    if not rows:
        raise SystemExit("没有可入库的正文，保留原索引。")
    embeddings = vectors([f"{title}\n{body}" for _, _, title, body in rows])
    with connect() as db, db.cursor() as cur:
        cur.execute("CREATE EXTENSION IF NOT EXISTS vector")
        cur.execute("""CREATE TABLE IF NOT EXISTS embedding_metadata (
            source text NOT NULL, chunk_index integer NOT NULL,
            heading text NOT NULL, content text NOT NULL, embedding vector(512) NOT NULL,
            PRIMARY KEY(source, chunk_index))""")
        cur.execute("TRUNCATE embedding_metadata")
        cur.executemany("INSERT INTO embedding_metadata VALUES (%s,%s,%s,%s,%s::vector)",
                        [(*r, str(v)) for r, v in zip(rows, embeddings, strict=True)])
    print(f"已写入 {len(rows)} 个片段")


if __name__ == "__main__":
    rebuild()
