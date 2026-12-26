from pathlib import Path
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter


def chunks(text):
    parser = MarkdownHeaderTextSplitter(
        headers_to_split_on=[("#" * n, str(n)) for n in range(1, 7)])
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500, chunk_overlap=100, separators=["\n\n", "\n", "。", "！", "？", " ", ""])
    for section in parser.split_text(text):
        title = " / ".join(section.metadata.values()) or "正文"
        for body in splitter.split_text(section.page_content):
            yield title, body


def documents(folder=Path("data")):
    for path in sorted(folder.glob("*.md")):
        for i, (title, body) in enumerate(chunks(path.read_text(encoding="utf-8-sig"))):
            yield path.name, i, title, body
