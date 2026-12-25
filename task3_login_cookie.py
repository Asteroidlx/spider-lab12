# -*- coding: utf-8 -*-
"""任务3：登录操作、Cookie 保存与复用。

教学站 http://47.94.134.73/login 账号 abc01/123456。
① 填账号密码登录；② context.storage_state 保存状态；
③ 新上下文无 Cookie 访问（应重定向 /login）；
④ 带 storage_state 访问（应保持登录）。
"""
import json
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://47.94.134.73"
HERE = Path(__file__).resolve().parent
STATE = HERE / "login_state.json"


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        # 1) 登录
        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        page = ctx.new_page()
        page.goto(BASE + "/login", wait_until="domcontentloaded", timeout=60000)
        print("登录页标题：", page.title(), " URL：", page.url)
        page.fill('input[name="username"]', "abc01")
        page.fill('input[name="password"]', "123456")
        with page.expect_navigation(timeout=30000):
            page.locator('button[type="submit"]').click()
        body = page.locator("body").inner_text()
        print("登录后 URL：", page.url)
        print("登录后标题：", page.title())
        print("出现“欢迎用户：abc01”：", "欢迎用户：abc01" in body)
        print("出现“退出登录”：", "退出登录" in body)
        names = [c["name"] for c in ctx.cookies()]
        print("登录后 Cookie 名称：", names, "数量=", len(names))
        ctx.storage_state(path=str(STATE))
        print("已保存登录状态：login_state.json，大小 %d 字节" % STATE.stat().st_size)
        page.screenshot(path=str(HERE / "screenshots" / "login_success.png"),
                        full_page=True)
        print("已保存 screenshots/login_success.png")
        ctx.close()

        # 2) 无 Cookie 对照
        ctx2 = browser.new_context()
        p2 = ctx2.new_page()
        p2.goto(BASE + "/", wait_until="domcontentloaded", timeout=60000)
        print("无 Cookie 访问 / 得到 URL：", p2.url, " 标题：", p2.title())
        print("无 Cookie 被重定向到登录页：", "/login" in p2.url)
        ctx2.close()

        # 3) 复用 storage_state
        ctx3 = browser.new_context(storage_state=str(STATE))
        p3 = ctx3.new_page()
        p3.goto(BASE + "/", wait_until="domcontentloaded", timeout=60000)
        body3 = p3.locator("body").inner_text()
        print("带 Cookie 访问 URL：", p3.url, " 标题：", p3.title())
        print("带 Cookie 仍显示“欢迎用户：abc01”：", "欢迎用户：abc01" in body3)
        print("带 Cookie 页面行数：", p3.locator("table tbody tr").count())
        ctx3.close()
        browser.close()


if __name__ == "__main__":
    main()
