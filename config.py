import os
import re

"""
统一配置文件：
- 环境变量优先，其次使用默认值
- 邮件与表格的字段名保持集中管理，方便后续修改
"""

# ----------------- OAuth / API Scope ----------------- #
GMAIL_SCOPES = ["https://www.googleapis.com/auth/gmail.send"]
SHEETS_SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]

# ----------------- Google Sheet 配置 ----------------- #
GOOGLE_SHEET_ADDR = "https://docs.google.com/spreadsheets/d/1AKWmsGVoA7DSFwjbI6bpxXzCIJA3Bsox6-wk0YhMAfA/edit?gid=0#gid=0"


def extract_spreadsheet_id(sheet_url):
    """从 Google Sheets URL 中提取 Spreadsheet ID (在 /d/ 和 /edit 之间)。

    Example URL:
    https://docs.google.com/spreadsheets/d/SPREADSHEET_ID/edit?gid=123#gid=123

    Returns: SPREADSHEET_ID
    """
    match = re.search(r'/spreadsheets/d/([a-zA-Z0-9-_]+)', sheet_url)
    if match:
        return match.group(1)
    return None


# 优先使用环境变量，其次从 GOOGLE_SHEET_ADDR 解析
_spreadsheet_id_from_env = os.environ.get("GOOGLE_SHEET_ID")
_spreadsheet_id_from_url = extract_spreadsheet_id(GOOGLE_SHEET_ADDR) if GOOGLE_SHEET_ADDR else None

if _spreadsheet_id_from_env:
    GOOGLE_SHEET_ID = _spreadsheet_id_from_env
elif _spreadsheet_id_from_url:
    GOOGLE_SHEET_ID = _spreadsheet_id_from_url
else:
    GOOGLE_SHEET_ID = "PUT_YOUR_SHEET_ID_HERE"

# 工作表索引 (0 = 第一个 sheet)
WORKSHEET_INDEX = int(os.environ.get("WORKSHEET_INDEX", "0"))

# 服务账号凭证（用于访问 Sheets）
SERVICE_ACCOUNT_FILE = os.environ.get(
    "GOOGLE_SHEETS_CREDENTIALS", "credentials.json"
)

# 表头字段（小写，用于列名映射）
COLUMN_CUSTOMER_NAME = "customer name"  # 优先使用
COLUMN_COMPANY_NAME = "company name"    # 备用名称
COLUMN_EMAIL = "email"
COLUMN_STATUS = "status"
COLUMN_SENT_DATE = "sent date"         # 注意：使用空格，匹配 Google Sheet 中的列名
COLUMN_VARIATION_SEED = "variation seed"  # 注意：使用空格，匹配 Google Sheet 中的列名

STATUS_TO_SEND = "to send"
STATUS_SENT = "sent"


# ----------------- 代理配置（Clash Verge） ----------------- #
# 设置为 False 可禁用代理（如果 Google APIs 可直连）
USE_PROXY = os.environ.get("USE_PROXY", "true").lower() in ("true", "1", "yes")

# SSL 验证（设置为 False 可跳过 SSL 证书验证，解决代理 SSL 问题）
VERIFY_SSL = os.environ.get("VERIFY_SSL", "false").lower() in ("true", "1", "yes")

PROXY_TYPE_HTTP = 3
CLASH_PROXY_HOST = os.environ.get("CLASH_PROXY_HOST", "127.0.0.1")
CLASH_PROXY_PORT = int(os.environ.get("CLASH_PROXY_PORT", "7897"))
PROXY_URL = f"http://{CLASH_PROXY_HOST}:{CLASH_PROXY_PORT}"


