import random
import time

from config import STATUS_SENT
from gmail_client import get_gmail_service, send_email
from sheets_client import get_worksheet, load_tasks, update_row
from templates_config import choose_template, render_template


def process_queue():
    """读取 Sheet 中待发送任务，批量发送邮件并回写状态。"""
    ws = get_worksheet()
    tasks, col_map = load_tasks(ws)
    if not tasks:
        print("没有待发送的行（Status != 'To Send'）")
        return

    gmail_service = get_gmail_service()

    for idx, task in enumerate(tasks):
        name = task.get("name", "")
        email = task.get("email", "")

        # 选择模板并渲染
        seed, subject_tpl, body_tpl = choose_template(1)
        subject = render_template(subject_tpl, name)
        body_raw = render_template(body_tpl, name)

        print(f"发送给: {email}, 模板: {seed}")
        ok = send_email(email, subject, body_raw, service=gmail_service)
        if ok:
            update_row(ws, task["row"], col_map, STATUS_SENT, seed)

        # 最后一封不再等待
        if idx < len(tasks) - 1:
            delay = random.randint(120, 300)
            print(f"Waiting for {delay} seconds before next email...")
            time.sleep(delay)


if __name__ == "__main__":
    process_queue()


