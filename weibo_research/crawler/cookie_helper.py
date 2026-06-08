"""
Cookie 获取帮助工具
使用方法：
1. 在 Chrome/Firefox 中登录 weibo.cn（不是 weibo.com）
2. 安装 EditThisCookie 扩展（Chrome）或直接导出 cookies
3. 将 cookies 保存为 Netscape 格式文件 cookies.txt
4. 或者手动输入 cookie 字符串
"""

import http.cookiejar
import logging

logger = logging.getLogger(__name__)


def save_cookies_from_browser(cookie_str: str, filepath: str = "data/cookies.txt"):
    """从浏览器复制的 Cookie 字符串保存为 Netscape 格式文件"""
    jar = http.cookiejar.MozillaCookieJar(filepath)
    # 简单解析: name=value; name2=value2
    for item in cookie_str.split(";"):
        item = item.strip()
        if "=" in item:
            name, value = item.split("=", 1)
            jar.set_cookie(
                http.cookiejar.Cookie(
                    version=0,
                    name=name.strip(),
                    value=value.strip(),
                    port=None,
                    port_specified=False,
                    domain=".weibo.cn",
                    domain_specified=True,
                    domain_initial_dot=True,
                    path="/",
                    path_specified=True,
                    secure=False,
                    expires=None,
                    discard=True,
                    comment=None,
                    comment_url=None,
                    rest={"HttpOnly": None},
                    rfc2109=False,
                )
            )
    jar.save(ignore_discard=True, ignore_expires=True)
    logger.info(f"Cookies saved to {filepath}")


def extract_cookies_from_weibo_login():
    """
    交互式引导用户手动获取 cookies
    """
    print("=" * 60)
    print("微博 Cookie 获取步骤：")
    print("=" * 60)
    print("1. 打开 Chrome 浏览器，访问 https://weibo.cn")
    print("2. 使用你的账号 18069641852 登录微博")
    print("3. 登录成功后，按 F12 打开开发者工具 → Network 标签")
    print("4. 刷新页面，找到任意请求，在 Request Headers 中找到 Cookie")
    print("5. 复制完整的 Cookie 字符串")
    print("6. 在此终端中粘贴 Cookie 字符串，然后按 Enter")
    print("7. 或按 Ctrl+C 跳过，手动创建 cookies.txt 文件")
    print("=" * 60)

    cookie_str = input("\n请粘贴 Cookie 字符串: ").strip()
    if cookie_str:
        save_cookies_from_browser(cookie_str)
        print("Cookie 已保存！")
        return True
    else:
        print("未获取到 Cookie")
        return False
