@echo off
chcp 65001 >nul
echo ============================================
echo   微博数据爬虫 - 2025年贵州榕江特大洪水
echo ============================================
echo.
echo 第一步：获取微博 Cookie
echo ============================================
echo 请按以下步骤操作：
echo.
echo 1. 打开 Chrome 浏览器，访问 https://weibo.cn
echo 2. 使用手机号 18069641852 登录微博
echo 3. 登录成功后，按 F12 打开开发者工具
echo 4. 点击顶部 "Network"（网络）选项卡
echo 5. 刷新页面（F5）
echo 6. 点击任意一个请求（如 search?q=...）
echo 7. 在右侧找到 "Request Headers" 中的 "Cookie:"
echo 8. 右键 - Copy value - 复制完整的 Cookie 字符串
echo.
echo ============================================
echo.
set /p COOKIE="粘贴 Cookie 字符串后按回车: "

echo %COOKIE% > data\cookies.txt
echo.
echo Cookie 已保存！开始爬取数据...
echo.

/c/Users/ROG1/PyCharmMiscProject/.venv/Scripts/python.exe crawler\main.py

echo.
pause
