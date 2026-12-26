import os
from functools import lru_cache
import psycopg
from dotenv import load_dotenv

load_dotenv()


def connect():
    if os.getenv("DATABASE_URL"):
        return psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=4)
    return psycopg.connect(host="127.0.0.1", port=55432, dbname="course_rag",
                           user="course", password=os.environ["POSTGRES_PASSWORD"],
                           connect_timeout=4)


@lru_cache(maxsize=1)
def encoder():
    folder = os.getenv("BGE_ONNX_DIR")
    if folder:
        import onnxruntime as ort
        from tokenizers import Tokenizer
        tok = Tokenizer.from_file(os.path.join(folder, "tokenizer.json"))
        tok.enable_truncation(max_length=512)
        tok.enable_padding()
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = 4
        return tok, ort.InferenceSession(os.path.join(folder, "model_quantized.onnx"), opts)
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer("BAAI/bge-small-zh-v1.5")


def vectors(texts):
    model = encoder()
    if not isinstance(model, tuple):
        return model.encode(texts, normalize_embeddings=True).tolist()
    import numpy as np
    tok, session = model
    result = []
    for i in range(0, len(texts), 16):
        batch = tok.encode_batch(texts[i:i+16])
        ids = np.array([x.ids for x in batch], dtype=np.int64)
        mask = np.array([x.attention_mask for x in batch], dtype=np.int64)
        hidden = session.run(None, {"input_ids": ids, "attention_mask": mask,
                                    "token_type_ids": np.zeros_like(ids)})[0]
        cls = hidden[:, 0, :]
        result.extend((cls / np.linalg.norm(cls, axis=1, keepdims=True)).tolist())
    return result


def lookup(question, limit):
    vec = vectors(["为这个句子生成表示以用于检索相关文章：" + question])[0]
    with connect() as db:
        return db.execute("""
            SELECT source, chunk_index, heading, content,
                   1 - (embedding <=> %s::vector) AS score
            FROM embedding_metadata ORDER BY score DESC, source, chunk_index LIMIT %s
        """, (str(vec), limit)).fetchall()
