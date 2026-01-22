import base64
from email.message import EmailMessage

import google_auth_httplib2
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from config import GMAIL_SCOPES
from network import setup_proxy_environment, build_http_with_proxy


def _load_credentials() -> Credentials:
    """从 token.json 或 credentials.json 加载/刷新 Gmail 凭证。"""
    import os

    creds = None

    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", GMAIL_SCOPES)

    if not creds or not creds.valid:
        flow = InstalledAppFlow.from_client_secrets_file("credentials.json", GMAIL_SCOPES)
        creds = flow.run_local_server(port=0)
        print(">>> AUTH FLOW FINISHED")

        with open("token.json", "w") as token:
            token.write(creds.to_json())

    return creds


def get_gmail_service():
    """获取已授权的 Gmail API service，自动配置代理。"""
    setup_proxy_environment()
    creds = _load_credentials()

    http = build_http_with_proxy(timeout=60)
    authorized_http = google_auth_httplib2.AuthorizedHttp(creds, http=http)

    return build("gmail", "v1", http=authorized_http)


def send_email(to_email: str, subject: str, body: str, service=None) -> bool:
    """发送一封邮件，返回是否成功。"""
    if service is None:
        service = get_gmail_service()

    message = EmailMessage()
    message["To"] = to_email
    message["From"] = "me"
    message["Subject"] = subject
    message.set_content(body)

    encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
    send_body = {"raw": encoded_message}

    try:
        result = (
            service.users()
            .messages()
            .send(userId="me", body=send_body)
            .execute()
        )
        print("MESSAGE ID:", result.get("id"))
        return True
    except Exception as e:  # noqa: BLE001
        print("SEND FAILED:", repr(e))
        return False


