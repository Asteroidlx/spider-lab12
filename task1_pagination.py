# -*- coding: utf-8 -*-
"""任务1：分页翻页爬取 quotes.toscrape.com。

方式一：定位 li.next a 点击“Next”翻完 10 页；
方式二：按 URL 规律 /page/N/ 直接访问 10 页并核对结果。
"""
import csv
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "https://quotes.toscrape.com"
HERE = Path(__file__).resolve().parent
OUT = HERE / "data"


def parse_quotes(page):
    rows = []
    for q in page.locator("div.quote").all():
        text = q.locator("span.text").inner_text().strip()
        author = q.locator("small.author").inner_text().strip()
        tags = "/".join(t.strip() for t in q.locator("a.tag").all_inner_texts())
        rows.append([text, author, tags])
    return rows


def click_next(page):
    nxt = page.locator("li.next a")
    if nxt.count() == 0:
        return False
    nxt.first.click()
    page.wait_for_load_state("domcontentloaded")
    page.wait_for_selector("div.quote")
    return True


def main():
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 900})

        # 方式一：点击 Next 翻页
        page.goto(BASE + "/", wait_until="domcontentloaded", timeout=60000)
        page.wait_for_selector("div.quote")
        all_rows = []
        page_no = 1
        while True:
            rows = parse_quotes(page)
            all_rows.extend([[page_no] + r for r in rows])
            print("第 %2d 页：%2d 条，累计 %d 条，URL=%s" % (
                page_no, len(rows), len(all_rows), page.url))
            if not click_next(page):
                print("li.next a 不存在，翻页结束")
                break
            page_no += 1
            if page_no > 30:
                break
        print("点击翻页共 %d 页、%d 条；next 按钮在第 %d 页用完" % (
            page_no, len(all_rows), page_no))

        # 方式二：按 URL 规律直接访问
        by_url = []
        for n in range(1, 11):
            url = BASE + "/" if n == 1 else BASE + "/page/%d/" % n
            page.goto(url, wait_until="domcontentloaded", timeout=60000)
            page.wait_for_selector("div.quote")
            by_url.extend(parse_quotes(page))
        same = by_url == [r[1:] for r in all_rows]
        print("URL 规律访问 10 页：%d 条；与点击翻页结果一致：%s" % (len(by_url), same))
        print("第 1 条：", all_rows[0][1][:60], "|", all_rows[0][2])

        with open(OUT / "quotes.csv", "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(["页码", "名言", "作者", "标签"])
            w.writerows(all_rows)
        print("已保存 data/quotes.csv：", len(all_rows), "条")

        page.goto(BASE + "/", wait_until="domcontentloaded", timeout=60000)
        page.wait_for_selector("div.quote")
        page.screenshot(path=str(HERE / "screenshots" / "quotes_page1.png"),
                        full_page=False)
        print("已保存 screenshots/quotes_page1.png")
        browser.close()


if __name__ == "__main__":
    main()
