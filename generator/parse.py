#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""解析 nhups 源站归档 HTML -> data/content.json，并把命中的实拍图复制到 site/images。

源站为 GB2312 已在抓取时转存为 UTF-8。
产品详情选择器：标题 `.nyRi1_1`；产品图 `.pvDtu img`；正文 `.pv3`；规格 `.pv1Ri1`。
新闻选择器：标题 `.nyRi1_1`；日期 `发布日期：YYYY-MM-DD`；正文 `td.p1`（或 `.pv3`）。
清洗：旧品牌 NONVA、QQ 外链、neng-hua 出站链接、装饰图、来源/作者行；不残留电话微信 QQ。
"""
import os, re, json, shutil, html
from bs4 import BeautifulSoup

ROOT = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(ROOT, "..", "source", "raw")
MANIFEST = os.path.join(ROOT, "..", "source", "pages.json")
DATA_DIR = os.path.join(ROOT, "data")
DATA = os.path.join(DATA_DIR, "content.json")
IMGOUT = os.path.join(ROOT, "site", "images")
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(IMGOUT, exist_ok=True)

SKIP_SLUGS = {"about", "fuwu", "lxwm", "renliziyuan", "xinwen"}  # 新闻单独识别
DECOR = {"pro2.jpg", "left.jpg", "left1.jpg", "left2.jpg", "right.jpg",
         "yuding.png", "button_71.gif", "logo.png", "nybanner.jpg",
         "nybanner1.jpg", "nybanner2.jpg", "51468dfd68c23.jpg"}

# 分类映射：按路径关键词判定（build.py CATS 键）
def classify(path):
    p = path.lower()
    if any(k in p for k in ("kg1", "kg2", "kg3", "kg4", "开关模块")):
        return "rect"
    if "dlnb5" in p or "ups" in p:
        return "ups"
    if any(k in p for k in ("dd", "acpower", "直流变换", "dc-dc", "dc/dc", "变换器", "转换器")):
        return "conv"
    if any(k in p for k in ("tx1", "tx2", "tx3", "tx4", "sjzx", "txxtdy", "通信")):
        return "comm"
    return "inv"  # 逆变电源（含电力/机车/通用正弦波）

def norm_path(url):
    u = url.replace("http://", "").replace("https://", "")
    u = u.split("/", 1)[1] if "/" in u else ""
    return "/" + u if not u.startswith("/") else u

def clean_text(s):
    if not s:
        return ""
    s = html.unescape(s)
    s = re.sub(r"\s+", " ", s)
    # 旧品牌替换为本公司名
    s = s.replace("NONVA", "能华").replace("nonva", "能华")
    # 去除旧联系方式 / QQ 号残留
    s = re.sub(r"1460317828", "", s)
    s = re.sub(r"\b1[3-9]\d{9}\b", "", s)
    return s.strip(" ·_|")

def first_paragraph(soup):
    for p in soup.find_all("p"):
        t = clean_text(p.get_text(" "))
        if len(t) > 20:
            return t
    return ""

# ---------- 正文清洗 ----------
BAD_HREF = ("wpa.qq.com", "neng-hua.com", "qq.com/msgrd", "qiyeku", "11467")
STRIP_TAGS = ["style", "class", "width", "height", "border", "align", "bgcolor",
              "cellpadding", "cellspacing", "colspan", "rowspan"]

def clean_body(soup, body_tag):
    if body_tag is None:
        return ""
    for tag in body_tag.find_all(["script", "style", "iframe"]):
        tag.decompose()
    for im in body_tag.find_all("img"):
        src = im.get("src") or ""
        base = os.path.basename(src)
        if base in DECOR or src.startswith("data:"):
            im.decompose()
    for a in body_tag.find_all("a"):
        href = (a.get("href") or "").lower()
        if any(b in href for b in BAD_HREF):
            a.replace_with(a.get_text())
    for tag in body_tag.find_all(True):
        for attr in STRIP_TAGS:
            if attr in tag.attrs:
                del tag.attrs[attr]
    for txt in body_tag.find_all(string=lambda s: s and "NONVA" in s):
        txt.replace_with(txt.replace("NONVA", "能华"))
    for im in body_tag.find_all("img"):
        src = im.get("src") or ""
        base = os.path.basename(src)
        if base and base not in DECOR:
            im["src"] = "/images/" + base
            im["alt"] = ""
    return str(body_tag)

def copy_image(src):
    if not src or src.startswith("data:"):
        return None
    base = os.path.basename(src)
    if base in DECOR:
        return None
    rel = src.lstrip("/")
    src_file = os.path.join(RAW, rel)
    if os.path.isfile(src_file):
        dst = os.path.join(IMGOUT, base)
        if not os.path.exists(dst):
            shutil.copy2(src_file, dst)
        return base
    return None

def parse_product(rec, soup, path):
    title_el = soup.select_one(".nyRi1_1")
    title = clean_text(title_el.get_text(" ")) if title_el else clean_text(rec["title"])
    title = re.sub(r"_电力UPS.*$|_电力.*$", "", title).strip()
    if not title or title in ("产品中心", "生产厂家【济南能华】"):
        return None

    img = None
    dt = soup.select_one(".pvDtu img")
    if dt:
        img = copy_image(dt.get("src") or "")
    if not img:
        for im in soup.select(".pv3 img, .pv1 img"):
            b = copy_image(im.get("src") or "")
            if b:
                img = b
                break

    body_tag = soup.select_one(".pv3")
    body = clean_body(soup, body_tag)

    desc = clean_text(rec.get("description") or "")
    if not desc:
        desc = first_paragraph(soup.select_one(".pv3") or soup)
    summary = desc[:180]

    return {
        "title": title,
        "summary": summary,
        "cat": classify(path),
        "images": [img] if img else [],
        "body": body,
        "keywords": clean_text(rec.get("keywords") or ""),
        "description": desc[:200],
    }

def parse_news(rec, soup, path):
    title_el = soup.select_one(".nyRi1_1")
    title = clean_text(title_el.get_text(" ")) if title_el else clean_text(rec["title"])
    if not title:
        return None
    m = re.search(r"发布日期：\s*(\d{4}-\d{1,2}-\d{1,2})", soup.get_text(" "))
    date = m.group(1) if m else "2026-01-01"

    body_tag = soup.select_one("td.p1") or soup.select_one(".pv3")
    if body_tag:
        for p in body_tag.find_all("p"):
            t = p.get_text(" ")
            if any(k in t for k in ("信息来源", "作者：", "发布日期")):
                p.decompose()
        for n in body_tag.find_all(string=lambda s: s and "<nextpage_panda>" in s):
            n.replace_with("")
    body = clean_body(soup, body_tag)

    desc = clean_text(rec.get("description") or "")
    if not desc:
        desc = first_paragraph(body_tag) if body_tag else ""
    summary = desc[:180]

    return {
        "title": title,
        "summary": summary,
        "date": date,
        "body": body,
        "keywords": clean_text(rec.get("keywords") or ""),
        "description": desc[:200],
    }

def main():
    manifest = json.load(open(MANIFEST, encoding="utf-8"))
    products, news, seen_titles = [], [], set()
    n_product_skip = n_news = n_list = 0

    for rec in manifest:
        path = norm_path(rec["url"])
        slug = path.split("/")[1] if len(path.split("/")) > 1 else ""
        if path in ("/", "", "/index.html") or slug in ("about", "fuwu", "lxwm", "renliziyuan"):
            n_list += 1
            continue

        rel = path.lstrip("/")
        if rel == "" or rel.endswith("/"):
            rel = rel + "index.html"
        fp = os.path.join(RAW, rel)
        if not os.path.isfile(fp):
            fp2 = os.path.join(RAW, rel, "index.html")
            if os.path.isfile(fp2):
                fp = fp2
            else:
                n_list += 1
                continue

        htmltext = open(fp, encoding="utf-8", errors="replace").read()
        soup = BeautifulSoup(htmltext, "html.parser")

        is_news = slug == "xinwen" or ("发布日期" in soup.get_text(" ") and soup.select_one("td.p1"))
        if is_news:
            item = parse_news(rec, soup, path)
            if item and item["title"] not in seen_titles:
                news.append(item)
                seen_titles.add(item["title"])
                n_news += 1
            continue

        if not (soup.select_one(".pvDtu") or soup.select_one(".pv3")):
            n_list += 1
            continue
        item = parse_product(rec, soup, path)
        if item and item["title"] not in seen_titles:
            products.append(item)
            seen_titles.add(item["title"])
        else:
            n_product_skip += 1

    for i, p in enumerate(products, 1):
        p["id"] = i
    for i, n in enumerate(news, 1):
        n["id"] = i

    data = {"products": products, "news": news}
    json.dump(data, open(DATA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    from collections import Counter
    cat_cnt = Counter(p["cat"] for p in products)
    print(f"产品 {len(products)}  新闻 {len(news)}  列表/其他 {n_list}  产品去重跳过 {n_product_skip}")
    print("分类:", dict(cat_cnt))
    print("图片:", len(os.listdir(IMGOUT)), "张 ->", IMGOUT)

if __name__ == "__main__":
    main()
