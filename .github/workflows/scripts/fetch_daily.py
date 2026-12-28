#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import json
import random
import requests
from datetime import datetime, timezone, timedelta
from bs4 import BeautifulSoup

BEIJING = timezone(timedelta(hours=8))
TODAY = datetime.now(BEIJING).strftime("%Y-%m-%d")

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
}

FALLBACK_QUOTES = [
    {"content": "Do one thing at a time, and do well.", "author": "English Proverb"},
    {"content": "Never forget to say thanks.", "author": "English Proverb"},
    {"content": "Keep on going. Never give up.", "author": "English Proverb"},
    {"content": "Whatever is worth doing is worth doing well.", "author": "English Proverb"},
    {"content": "Believe in yourself.", "author": "English Proverb"},
    {"content": "I can because I think I can.", "author": "English Proverb"},
    {"content": "Action speaks louder than words.", "author": "English Proverb"},
    {"content": "Never say die.", "author": "English Proverb"},
    {"content": "Never put off what you can do today until tomorrow.", "author": "English Proverb"},
    {"content": "The best preparation for tomorrow is doing your best today.", "author": "English Proverb"},
]

def fetch_quotes():
    try:
        r = requests.get("https://type.fit/api/quotes", headers=HEADERS, timeout=15)
        if r.status_code == 200:
            data = r.json()
            if isinstance(data, list) and len(data) >= 10:
                selected = random.sample(data, 10)
                return [{"content": q.get("text", ""), "author": q.get("author", "Unknown")} for q in selected]
    except Exception as e:
        print(f"[Quotes] API failed: {e}")
    return FALLBACK_QUOTES

FINANCE_RSS_SOURCES = [
    {"name": "新浪财经", "url": "https://finance.sina.com.cn/money/fx/fxdh.rss"},
    {"name": "东方财富", "url": "https://finance.eastmoney.com/a/cjrd.html"},
]

def fetch_financial_news():
    news = []
    try:
        import feedparser
        for source in FINANCE_RSS_SOURCES:
            try:
                d = feedparser.parse(source["url"])
                for entry in d.entries[:5]:
                    news.append({
                        "source": source["name"],
                        "title": entry.get("title", ""),
                        "link": entry.get("link", ""),
                        "date": entry.get("published", entry.get("updated", "")),
                    })
                    if len(news) >= 6:
                        break
            except Exception as e:
                print(f"[Finance] {source['name']} parse error: {e}")
    except ImportError:
        print("[Finance] feedparser not installed")
    if not news:
        news = [
            {"source": "备用", "title": "人民银行：继续实施适度宽松货币政策", "link": "#", "date": TODAY},
            {"source": "备用", "title": "韩国央行删除“可能进一步加息”表述", "link": "#", "date": TODAY},
            {"source": "备用", "title": "德国2026年工业产出连续第五年萎缩", "link": "#", "date": TODAY},
        ]
    return news[:6]

IMPORTANT_RSS_SOURCES = [
    {"name": "央视新闻", "url": "https://rss.cctv.com/China.rss"},
]

def fetch_important_news():
    news = []
    try:
        import feedparser
        for source in IMPORTANT_RSS_SOURCES:
            try:
                d = feedparser.parse(source["url"])
                for entry in d.entries[:6]:
                    news.append({
                        "source": source["name"],
                        "title": entry.get("title", ""),
                        "link": entry.get("link", ""),
                        "date": entry.get("published", entry.get("updated", "")),
                    })
            except Exception as e:
                print(f"[Important] {source['name']} parse error: {e}")
    except ImportError:
        pass
    if not news:
        news = [
            {"source": "备用", "title": "十四届全国人大常委会第二十六次会议在京举行", "link": "#", "date": TODAY},
            {"source": "备用", "title": "全国铁路今起实行新的列车运行图", "link": "#", "date": TODAY},
        ]
    return news[:6]

def fetch_github_trending():
    projects = []
    try:
        r = requests.get("https://github.com/trending", headers=HEADERS, timeout=20)
        if r.status_code == 200:
            soup = BeautifulSoup(r.text, "html.parser")
            for art in soup.select("article.Box-row")[:10]:
                h2 = art.select_one("h2")
                if not h2:
                    continue
                a = h2.find("a")
                if not a:
                    continue
                full_name = a.get("href", "").strip("/")
                title = a.get_text(strip=True)
                desc_el = art.select_one("p")
                description = desc_el.get_text(strip=True) if desc_el else ""
                star_el = art.select_one("a[href*='stargazers']")
                stars = star_el.get_text(strip=True) if star_el else "0"
                lang_el = art.select_one('span[itemprop="programmingLanguage"]')
                language = lang_el.get_text(strip=True) if lang_el else "Unknown"
                projects.append({
                    "name": full_name,
                    "title": title,
                    "url": f"https://github.com/{full_name}",
                    "description": description,
                    "language": language,
                    "stars": stars,
                })
    except Exception as e:
        print(f"[GitHub] Trending fetch error: {e}")
    if not projects:
        projects = [{
            "name": "NVIDIA/NOCA",
            "title": "NVIDIA Open Computer Agent",
            "url": "https://github.com/NVIDIA/NOCA",
            "description": "Computer-use agent and CLI for desktop, browser, terminal workflows",
            "language": "Python",
            "stars": "10.9k",
        }]
    return projects[:10]

def format_message(data):
    lines = [f"# 🌅 每日学习 — {data['date']}\n"]
    lines.append("## 📚 十句英文名句")
    for i, q in enumerate(data["quotes"], 1):
        lines.append(f"{i}. **{q['content']}** — *{q['author']}*")
    lines.append("")
    lines.append("## 💰 当日金融新闻")
    for n in data["financial_news"]:
        lines.append(f"- [{n['title']}]({n['link']})  ({n['source']})")
    lines.append("")
    lines.append("## 🗞️ 最近重要新闻")
    for n in data["important_news"]:
        lines.append(f"- [{n['title']}]({n['link']})  ({n['source']})")
    lines.append("")
    lines.append("## 🐙 GitHub 新技术热榜")
    for p in data["github_trending"]:
        lines.append(f"- [{p['name']}]({p['url']}) — {p['description']} | {p['language']} ⭐ {p['stars']}")
    lines.append("")
    lines.append("> 自动生成，每日 00:00 (北京时间) 更新")
    return "\n".join(lines)

def main():
    data = {
        "date": TODAY,
        "quotes": fetch_quotes(),
        "financial_news": fetch_financial_news(),
        "important_news": fetch_important_news(),
        "github_trending": fetch_github_trending(),
    }
    os.makedirs("output", exist_ok=True)
    with open("output/output.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    message = format_message(data)
    with open("output/message.txt", "w", encoding="utf-8") as f:
        f.write(message)
    print(message[:800] + "\n...")

    webhook_url = os.getenv("WEBHOOK_URL")
    if webhook_url:
        try:
            payload = {"msgtype": "markdown", "markdown": {"content": message}}
            resp = requests.post(webhook_url, json=payload, timeout=15)
            print(f"[Push] Webhook response: {resp.status_code} {resp.text[:200]}")
        except Exception as e:
            print(f"[Push] Failed: {e}")
    else:
        print("[Push] WEBHOOK_URL not set, skipping push.")

if __name__ == "__main__":
    main()
