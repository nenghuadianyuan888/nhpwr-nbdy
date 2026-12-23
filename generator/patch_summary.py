# -*- coding: utf-8 -*-
"""清洗产品/资讯摘要里的样板套话，写入 content.json。"""
import json, re, os

ROOT = os.path.dirname(os.path.abspath(__file__))
data = json.load(open(os.path.join(ROOT, "data", "content.json"), encoding="utf-8"))


def body_prose(body_html, title, limit=120):
    if not body_html:
        return title
    txt = re.sub(r"<[^>]+>", " ", body_html)
    txt = re.sub(r"\s+", " ", txt).strip()
    txt = re.sub(r"以下为.+?详细参数信息，?", "", txt)
    txt = re.sub(r"最小起订量[:：].*?供货总量[:：]\s*\d+\s*", " ", txt)
    txt = re.sub(r"计量单位[:：]\s*\S+\s*", " ", txt)
    txt = re.sub(r"产品单价[:：]\s*\S+\s*", " ", txt)
    txt = re.sub(r"\s+", " ", txt).strip()
    if len(txt) < 20:
        return title
    # 取第一个完整句
    m = re.split(r"(?<=[。！？])", txt)
    for seg in m:
        if len(seg.strip()) >= 20:
            return seg.strip()[:limit]
    return txt[:limit]


def clean_product(p):
    title = p["title"].strip()
    s = re.sub(r"以下为.+?详细参数信息，?", "", p.get("summary") or "").strip()
    # 去掉标题连续重复
    while title and s.endswith(title) and s[: -len(title)] == title:
        s = s[: -len(title)]
    if len(s) <= len(title) + 2:
        s = body_prose(p.get("body", ""), title)
    p["summary"] = s


def clean_news(n):
    s = re.sub(r"^内容提要\s*[:：]\s*", "", (n.get("summary") or "").strip())
    n["summary"] = s


for p in data["products"]:
    clean_product(p)
for n in data["news"]:
    clean_news(n)

json.dump(data, open(os.path.join(ROOT, "data", "content.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("products", len(data["products"]), "news", len(data["news"]))
for p in data["products"][:5]:
    print(" -", p["summary"][:90])
