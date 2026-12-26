"""Small, locally testable actions. No network or email delivery."""
from datetime import datetime, timezone, timedelta
from email.message import EmailMessage


def clock() -> str:
    """查询当前北京时间，返回带 UTC 偏移的日期和时间。"""
    return datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds")


def draft(subject: str, body: str) -> str:
    """为实验收件箱拟一封纯文本邮件，返回预览，不发送。"""
    msg = EmailMessage()
    msg["To"] = "lab@example.invalid"
    msg["Subject"] = subject
    msg.set_content(body)
    return f"收件人 {msg['To']}\n主题 {msg['Subject']}\n\n{msg.get_content()}"


if __name__ == "__main__":
    print(clock())
    print(draft("实验复核", "请核对检索片段与引用编号。"))
