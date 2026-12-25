# 实践12 Playwright 综合实践四：分页、滚动加载与 Cookie 持久化实战

本目录是《大数据采集与处理》实验报告 12 的完整源码、日志、数据与截图（spider_lab12）。

## 文件说明

| 文件 | 内容 |
| --- | --- |
| `task1_pagination.py` | 任务1：quotes.toscrape.com 点击 Next 翻页 + URL 规律翻页交叉验证，100 条 |
| `task2_infinite_scroll.py` | 任务2：scrapingcourse.com 无限滚动，去重 147 条，连续两轮新增 0 停止 |
| `task3_login_cookie.py` | 任务3：教学站登录、`storage_state` 保存 Cookie、无 Cookie 对照与带 Cookie 复用 |
| `task4_new_books.py` | 任务4：复用登录态，Stealth 隐身 + 随机延时，分页爬取豆瓣新书速递 55 页 547 条 |
| `data/` | `quotes.csv`（100）、`scroll_products.csv`（147）、`new_books.csv`（547，12 个字段） |
| `logs/` | 四个任务的运行日志 |
| `screenshots/` | quotes 第1页、登录成功页、new_books 列表页 |

## 运行

```powershell
python -m pip install -r requirements.txt
python -m playwright install chromium
python task1_pagination.py
python task2_infinite_scroll.py
python task3_login_cookie.py     # 会生成 login_state.json（不提交）
python task4_new_books.py        # 复用 login_state.json
```

环境：Windows 11、Python 3.14.4、Playwright 1.61.0、playwright-stealth 2.0.3、Chromium 149.0.7827.55。

## 关键结果

- 任务1：点击翻页 10 页、每页 10 条，共 100 条；`li.next a` 第 10 页用完；URL 规律访问结果与点击完全一致（True）。
- 任务2：19 轮滚动、去重 147 条，第 18、19 轮新增 0，连续 2 轮新增为 0 停止。
- 任务3：登录后 Cookie 名称 `['session']` 共 1 个，`login_state.json` 320 字节；无 Cookie 被重定向 `/login`，带 `storage_state` 可正常访问并显示“欢迎用户：abc01”。
- 任务4：55 页、547 条（第 55 页 7 条），12 个字段；265 条有评分（最高 9.8、最低 6.5、平均约 8.54），5 条作者为空。

> 注：`login_state.json` 含登录 Cookie，已加入 `.gitignore`，不要提交到公共仓库。
