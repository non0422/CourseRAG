"""Use a dedicated lab database, never the application index."""
import os
from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.store.postgres import PostgresStore
from labs.agent import run

if __name__ == "__main__":
    uri = os.environ["LAB_DATABASE_URL"]
    with PostgresSaver.from_conn_string(uri) as saver:
        saver.setup()
        run(saver)
    with PostgresStore.from_conn_string(uri) as store:
        store.setup()
        namespace = ("course-lab", "demo-a")
        store.put(namespace, "format", {"answer": "先列命令，再说明原因"})
        print(store.get(namespace, "format").value)
        assert store.get(("course-lab", "demo-b"), "format") is None
        store.delete(namespace, "format")
