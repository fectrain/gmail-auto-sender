from datetime import datetime
import os
import ssl
import urllib3

# 在导入 gspread 之前配置 SSL
from config import VERIFY_SSL

# 禁用 SSL 警告和验证（如果 VERIFY_SSL=False）
if not VERIFY_SSL:
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    # Monkeypatch SSL context 创建
    _original_create_default_context = ssl.create_default_context

    def _create_unverified_context(*args, **kwargs):
        context = _original_create_default_context(*args, **kwargs)
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE
        return context

    ssl.create_default_context = _create_unverified_context
    ssl._create_default_https_context = _create_unverified_context

import gspread
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

from config import (
    GOOGLE_SHEET_ID,
    WORKSHEET_INDEX,
    SHEETS_SCOPES,
    COLUMN_CUSTOMER_NAME,
    COLUMN_COMPANY_NAME,
    COLUMN_EMAIL,
    COLUMN_STATUS,
    COLUMN_SENT_DATE,
    COLUMN_VARIATION_SEED,
    STATUS_TO_SEND,
)
from network import setup_proxy_environment


def _load_sheets_credentials():
    """从 token.json 或 credentials.json 加载 Google Sheets 凭证（OAuth方式）。"""
    creds = None
    token_file = "sheets_token.json"

    if os.path.exists(token_file):
        creds = Credentials.from_authorized_user_file(token_file, SHEETS_SCOPES)

    if not creds or not creds.valid:
        flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SHEETS_SCOPES)
        creds = flow.run_local_server(port=0)
        print(">>> SHEETS AUTH FLOW FINISHED")

        with open(token_file, "w") as token:
            token.write(creds.to_json())

    return creds


def get_gspread_client():
    """获取 gspread 客户端（使用 OAuth 认证）。"""
    setup_proxy_environment()
    creds = _load_sheets_credentials()

    # 创建标准 gspread 客户端
    client = gspread.authorize(creds)

    # 禁用 SSL 验证（如果配置）
    if not VERIFY_SSL:
        print("⚠️  SSL 验证已禁用（VERIFY_SSL=False）")
        # 获取底层 session 并禁用 SSL 验证
        if hasattr(client, 'http_client') and hasattr(client.http_client, 'session'):
            client.http_client.session.verify = False

    return client


def get_worksheet():
    """打开指定的 worksheet (默认第一个 sheet)。"""
    if GOOGLE_SHEET_ID == "PUT_YOUR_SHEET_ID_HERE":
        raise RuntimeError(
            "无法获取 Google Sheet ID！\n"
            "请检查 config.py 中的 GOOGLE_SHEET_ADDR 是否正确"
        )

    client = get_gspread_client()

    try:
        sh = client.open_by_key(GOOGLE_SHEET_ID)
        # 获取第一个工作表 (index=0)
        ws = sh.get_worksheet(WORKSHEET_INDEX)
        print(f"✓ 成功连接到 Google Sheet: {sh.title}")
        print(f"✓ 使用工作表: {ws.title} (index={WORKSHEET_INDEX})")
        return ws
    except gspread.exceptions.SpreadsheetNotFound:
        raise RuntimeError(
            f"找不到 Google Sheet！\n"
            f"Spreadsheet ID: {GOOGLE_SHEET_ID}\n"
            f"请检查:\n"
            f"1. GOOGLE_SHEET_ADDR 是否正确\n"
            f"2. 服务账号是否有访问权限\n"
            f"   (需要在 Google Sheets 中点击 Share，分享给服务账号邮箱)"
        )
    except gspread.exceptions.WorksheetNotFound:
        raise RuntimeError(
            f"找不到第 {WORKSHEET_INDEX} 个工作表！\n"
            f"Spreadsheet ID: {GOOGLE_SHEET_ID}\n"
            f"请检查该 Sheet 是否存在"
        )
    except Exception as e:
        raise RuntimeError(
            f"访问 Google Sheet 失败: {e}\n"
            f"Spreadsheet ID: {GOOGLE_SHEET_ID}"
        )


def get_column_map(header_row):
    """将表头映射为列索引（1-based）。"""
    mapping = {}
    for idx, name in enumerate(header_row, start=1):
        key = name.strip().lower()
        mapping[key] = idx

    required = [
        COLUMN_CUSTOMER_NAME,
        COLUMN_COMPANY_NAME,
        COLUMN_EMAIL,
        COLUMN_STATUS,
        COLUMN_SENT_DATE,
        COLUMN_VARIATION_SEED,
    ]
    missing = [r for r in required if r not in mapping]
    if missing:
        raise RuntimeError(f"表头缺少字段: {missing}")
    return mapping


def load_tasks(ws):
    """读取待发送的任务（Status == To Send）。"""
    all_values = ws.get_all_values()
    if not all_values:
        return [], {}

    header = all_values[0]
    col_map = get_column_map(header)
    tasks = []

    for idx, row in enumerate(all_values[1:], start=2):  # 数据行从 2 开始
        # 防御：行长度可能不足
        def val(col_name):
            col_idx = col_map.get(col_name)
            if not col_idx or col_idx > len(row):
                return ""
            return row[col_idx - 1].strip()

        status = val(COLUMN_STATUS)
        if status.lower() != STATUS_TO_SEND:
            continue

        # 优先使用 Customer Name，如果为空则使用 Company Name
        customer_name = val(COLUMN_CUSTOMER_NAME)
        company_name = val(COLUMN_COMPANY_NAME)
        name = customer_name if customer_name else company_name

        # 检查邮箱是否存在
        email = val(COLUMN_EMAIL)
        if not email:
            print(f"⚠️  跳过第 {idx} 行: 没有邮箱地址 (Name: {name or '(空)'})")
            continue

        tasks.append(
            {
                "row": idx,
                "name": name,
                "email": email,
                "status": status,
                "variation_seed": val(COLUMN_VARIATION_SEED),
            }
        )

    return tasks, col_map


def update_row(ws, row_idx, col_map, new_status, variation_seed):
    """回写状态、时间、模板版本。"""
    now_iso = datetime.utcnow().isoformat()
    updates = [
        (col_map[COLUMN_STATUS], new_status),
        (col_map[COLUMN_SENT_DATE], now_iso),
        (col_map[COLUMN_VARIATION_SEED], str(variation_seed)),
    ]
    for col_idx, value in updates:
        ws.update_cell(row_idx, col_idx, value)


