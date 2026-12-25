# -*- coding: utf-8 -*-
"""任务4：综合项目——登录后爬取“豆瓣新书速递”列表并保存 CSV。

综合 stealth 隐身、登录 Cookie 复用、分页、随机延时、字段提取和 CSV 存储。
表格 13 列：封面 书名 国籍 作者 出版年月 出版社 价格 装帧 评分 评价人数
           豆瓣链接 入库时间 操作
"""
import csv
import random
import re
from pathlib import Path

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright
from playwright_stealth import Stealth

BASE = "http://47.94.134.73"
HERE = Path(__file__).resolve().parent
STATE = HERE / "login_state.json"
OUT = HERE / "data"
HEADER = ["书名", "国籍", "作者", "出版年月", "出版社", "价格", "装帧",
          "评分", "评价人数", "豆瓣链接", "入库时间", "封面"]


def read_table(page):
    rows = []
    trs = page.locator("table tbody tr")
    for i in range(trs.count()):
        tr = trs.nth(i)
        tds = tr.locator("td")
        if tds.count() < 13:
            continue
        c = [td.inner_text().strip() for td in tds.all()]
        cover_el = tds.nth(0).locator("img")
        cover = cover_el.get_attribute("src") if cover_el.count() else ""
        link_el = tds.nth(10).locator("a")
        link = link_el.get_attribute("href") if link_el.count() else ""
        rows.append([c[1], c[2], c[3], c[4], c[5], c[6], c[7],
                     c[8], c[9], link, c[11], cover or ""])
    return rows


def safe_goto(page, url, tries=4):
    """带重试的页面加载：教学站偶尔很慢，超时后重新访问同一页。"""
    for i in range(1, tries + 1):
        try:
            page.goto(url, wait_until="domcontentloaded", timeout=45000)
            if "/login" in page.url:
                return False
            page.wait_for_selector("table tbody tr", timeout=30000)
            return True
        except PlaywrightTimeoutError:
            print("页面加载超时，第 %d 次重试：%s" % (i, url))
            page.wait_for_timeout(1000)
    raise RuntimeError("页面多次加载失败：%s" % url)


def main():
    OUT.mkdir(exist_ok=True)
    stealth = Stealth(navigator_languages_override=("zh-CN", "zh"))
    with stealth.use_sync(sync_playwright()) as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(storage_state=str(STATE),
                                  viewport={"width": 1440, "height": 900})
        page = ctx.new_page()
        if not safe_goto(page, BASE + "/"):
            print("登录状态失效，需要重新运行 task3_login_cookie.py")
            browser.close()
            return
        body = page.locator("body").inner_text()
        mm = re.search(r"当前第\s*(\d+)\s*/\s*(\d+)\s*页", body)
        cur = int(mm.group(1)) if mm else 1
        total_pages = int(mm.group(2)) if mm else 1
        print("登录用户：abc01；列表当前第 %d / %d 页，每页 %d 条" % (
            cur, total_pages, page.locator("table tbody tr").count()))
        print("已启用 Stealth 隐身；每页随机延时 0.4~1.0 s")

        all_rows = []
        total_wait = 0.0
        wait0 = random.uniform(0.4, 1.0)
        page.wait_for_timeout(int(wait0 * 1000))
        total_wait += wait0
        for pno in range(1, total_pages + 1):
            if pno > 1:
                if not safe_goto(page, BASE + "/?page=%d" % pno):
                    print("第 %d 页时登录失效，停止" % pno)
                    break
                wait_s = random.uniform(0.4, 1.0)
                page.wait_for_timeout(int(wait_s * 1000))
                total_wait += wait_s
            rows = read_table(page)
            all_rows.extend(rows)
            if pno <= 3 or pno % 5 == 0 or pno == total_pages:
                print("第 %2d / %d 页：本页 %2d 条，累计 %3d 条" % (
                    pno, total_pages, len(rows), len(all_rows)))

        print("随机延时累计：%.1f s（%d 页，每页 0.4~1.0 s）" % (total_wait, total_pages))
        with open(OUT / "new_books.csv", "w", newline="",
                  encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(HEADER)
            w.writerows(all_rows)
        print("共采集 %d 页、%d 条，已保存 data/new_books.csv" % (
            total_pages, len(all_rows)))
        print("列：", "，".join(HEADER))
        if all_rows:
            print("第一条：书名=%s；作者=%s；出版社=%s；价格=%s；评分=%s" % (
                all_rows[0][0], all_rows[0][2], all_rows[0][4],
                all_rows[0][5], all_rows[0][7]))

        safe_goto(page, BASE + "/")
        page.screenshot(path=str(HERE / "screenshots" / "new_books_list.png"),
                        full_page=False)
        print("已保存 screenshots/new_books_list.png")
        browser.close()


if __name__ == "__main__":
    main()
