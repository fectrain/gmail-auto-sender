import os
import ssl

import httplib2
from httplib2 import ProxyInfo, proxy_info_from_environment

from config import (
    USE_PROXY,
    PROXY_TYPE_HTTP,
    CLASH_PROXY_HOST,
    CLASH_PROXY_PORT,
    PROXY_URL,
)


def setup_proxy_environment() -> None:
    """
    设置 HTTP/HTTPS 代理环境变量，供 requests / gspread 等库自动使用。
    如果用户已经在终端里手动设置，则不会覆盖。
    可通过 USE_PROXY 配置禁用代理。
    """
    if not USE_PROXY:
        print("代理已禁用 (USE_PROXY=False)")
        # 清除可能存在的代理环境变量
        for key in ["HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy"]:
            os.environ.pop(key, None)
        return

    if not os.environ.get("HTTP_PROXY") and not os.environ.get("http_proxy"):
        os.environ["HTTP_PROXY"] = PROXY_URL
    if not os.environ.get("HTTPS_PROXY") and not os.environ.get("https_proxy"):
        os.environ["HTTPS_PROXY"] = PROXY_URL
    print(f"已设置代理环境变量: {PROXY_URL}")


def get_proxy_info() -> ProxyInfo:
    """
    获取 httplib2 使用的 ProxyInfo。
    优先从 HTTP(S)_PROXY 环境变量解析；否则退回 Clash 默认端口。
    """
    http_proxy = os.environ.get("HTTP_PROXY") or os.environ.get("http_proxy")
    https_proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")

    if http_proxy or https_proxy:
        proxy_info = proxy_info_from_environment("https")
        if proxy_info:
            print(f"从环境变量读取代理: {proxy_info.proxy_host}:{proxy_info.proxy_port}")
            return proxy_info

    print(f"使用代理: {CLASH_PROXY_HOST}:{CLASH_PROXY_PORT}")
    return ProxyInfo(
        proxy_type=PROXY_TYPE_HTTP,
        proxy_host=CLASH_PROXY_HOST,
        proxy_port=CLASH_PROXY_PORT,
    )


def build_http_with_proxy(timeout: int = 60) -> httplib2.Http:
    """构造带代理与超时设置的 httplib2.Http"""
    proxy_info = get_proxy_info()
    return httplib2.Http(proxy_info=proxy_info, timeout=timeout)


