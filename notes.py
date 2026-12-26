from pathlib import Path
import re


def chunks(text):
    heading = "正文"
    for part in re.split(r"(?m)^(#{1,6}[ \t]+.+)$", text):
        if re.match(r"^#{1,6}\s", part):
            heading = part.lstrip("# ").strip()
            continue
        body = part.strip()
        while body:
            end = min(360, len(body))
            if end < len(body):
                cut = max(body.rfind(c, 200, end) for c in "。！？\n")
                if cut >= 0:
                    end = cut + 1
            yield heading, body[:end]
            if end == len(body):
                break
            body = body[end-48:]


def documents(folder=Path("data")):
    files = sorted(folder.glob("*.md"))
    real = [p for p in files if p.name != "sample.md"]
    for path in real or files:
        for i, (title, body) in enumerate(chunks(path.read_text(encoding="utf-8-sig"))):
            yield path.name, i, title, body
