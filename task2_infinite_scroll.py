# -*- coding: utf-8 -*-
"""任务2：无限滚动加载页面爬取。

访问 www.scrapingcourse.com/infinite-scrolling/，反复滚到底部，
累计去重商品；连续两轮没有新增商品时停止。
"""
import csv
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

URL = "https://www.scrapingcourse.com/infinite-scrolling/"
HERE = Path(__file__).resolve().parent
OUT = HERE / "data"


def read_items(page):
    return page.locator(".product-item").evaluate_all(
        """els => els.map(e => {
            const n = e.querySelector('.product-name');
            const p = e.querySelector('.product-price');
            const a = e.querySelector('a');
            return [n ? n.innerText.trim() : '', p ? p.innerText.trim() : '',
                    a ? a.href : ''];
        })""")


def main():
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 900})
        page.goto(URL, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_selector(".product-item", timeout=30000)

        seen = {}
        rounds = 0
        stable = 0
        while rounds < 50:
            rounds += 1
            items = read_items(page)
            added = 0
            for it in items:
                key = it[2] or it[0]
                if key not in seen:
                    seen[key] = it
                    added += 1
            height = page.evaluate("document.body.scrollHeight")
            print("第 %2d 轮：当前 %3d 个商品，去重累计 %3d 条，新增 %2d，scrollHeight=%d" % (
                rounds, len(items), len(seen), added, height))
            if added == 0:
                stable += 1
            else:
                stable = 0
            if stable >= 2:
                print("连续 2 轮新增为 0，停止滚动")
                break
            page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            page.wait_for_timeout(1200)

        with open(OUT / "scroll_products.csv", "w", newline="",
                  encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(["序号", "商品名称", "价格", "链接"])
            for i, (name, price, link) in enumerate(seen.values(), 1):
                w.writerow([i, name, price, link])
        print("共滚动 %d 轮，采集去重商品 %d 条，已保存 data/scroll_products.csv" % (
            rounds, len(seen)))
        first = list(seen.values())[:3]
        for i, it in enumerate(first, 1):
            print("  ", i, it[0], it[1], it[2])
        browser.close()


if __name__ == "__main__":
    main()
