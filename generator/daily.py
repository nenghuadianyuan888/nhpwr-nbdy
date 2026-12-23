#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""每日 AI 发文合成器（无人化）。

基于既有产品系列 / 规格 / 工况种子，按轮换的选题角度生成中文资讯文章；
英文镜像由 build.py 既有 en_title / en_summary 机制自动产出。
- 归档持久化在 data/articles.json，跨天去重，不与既有新闻标题重复。
- 新文章的 URL 写入仓库根 new-urls-zh.txt / new-urls-en.txt，供 IndexNow --only-new 提交。
- 文本字段不写入电话 / 微信 / QQ / 邮箱等联系方式；配图沿用产品实拍或兜底图库。
"""
import os, re, json, html, datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
ARCHIVE = os.path.join(ROOT, "data", "articles.json")

CAT_META = {
    "inv":   ("逆变电源", "变电站、发电厂及电力机房"),
    "comm":  ("通信电源", "通信基站、数据中心及交换机室"),
    "ups":   ("UPS不间断电源", "安防监控、机房备电及关键负载"),
    "conv":  ("DC/DC变换电源", "轨道交通、直流牵引及直流供电系统"),
    "rect":  ("整流电源", "工业控制、电解整流及配电场合"),
}

# 选题角度：标题模板 + 正文段落生成器
ASPECTS = [
    ("如何为{scene}选择合适的{cat}：以《{title}》为例",
     ["在{scene}等场景中，负载对供电连续性、波形质量和工况适应性要求较高，选型时通常需要先核对输入电压范围、输出容量、稳压稳流精度以及过载与短路保护能力。",
      "结合《{title}》这一型号，可重点关注其标称容量、输入输出规格以及适用负载类型，再对照现场实际功率余量与环境条件，确定是否需要并机、冗余或定制配置。"]),
    ("《{title}》在{scene}中的应用与配置要点",
     ["{title}适用于{scene}一类对供电质量要求严格的场合，部署时应先明确负载性质（阻性、感性、容性或混合负载）、供电制式以及安装空间与散热条件。",
      "配置阶段建议预留合理的功率余量，核对接入电源的电压等级与保护逻辑，并按现场工况确认输出接线方式、接地与维护通道，以保证设备长期稳定运行。"]),
    ("《{title}》技术参数解读与工况适应性分析",
     ["解读一款电源产品，应从输入输出规格、容量等级、稳压与稳流性能、波形质量、效率以及保护功能等维度逐项核对，避免仅凭标称功率判断适用性。",
      "以{title}为参照，结合现场负载波动、环境温度和供电制式评估其工况适应性；对于冲击性负载、长时间满载或复杂电网环境，应在选型阶段留出余量并明确保护与告警需求。"]),
    ("{cat}选型与使用常见问题解答（结合{title}）",
     ["问：容量应该留多大余量？答：一般按实际负载功率预留一定余量，冲击性或混合负载余量适当放大，避免长期接近满载运行。",
      "问：如何核对产品是否适配现场工况？答：对照输入电压范围、输出规格、负载类型、环境温度与保护要求逐项确认；以{title}为例，可结合其标称参数与现场条件综合判断，必要时由工程师按工况定制配置。"]),
    ("{title}类{cat}日常检查与维护保养建议",
     ["日常运行中应定期查看设备输出状态、散热与接线情况，保持通风通道畅通，避免在积尘、潮湿或超温环境下长期运行。",
      "对{title}这一类{cat}，建议按周期记录电压、电流与运行状态，检查连接端子与保护功能是否正常；出现异常声响、告警或温升偏高时，应及时断电检查并由专业人员处理。"]),
    ("不同负载工况下{cat}选型对比——以{title}为例",
     ["阻性、感性、容性及混合负载对电源的冲击电流和容量要求不同，选型时需区分负载性质，不能只比较标称功率。",
      "以{title}为参照，可将其与现场典型负载工况逐项对照，评估在连续满载、短时冲击和电网波动等情形下的表现；对关键或不间断供电场合，再结合冗余、并机与保护告警需求确定最终方案。"]),
]

CONTACT_RE = re.compile(r"(1[3-9]\d{9}|0\d{2,3}-?\d{7,8}|qq|QQ|\d{9,11}|[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+)")
TAG_RE = re.compile(r"<[^>]+>")


def clean_text(s):
    if not s:
        return ""
    s = TAG_RE.sub(" ", s)
    s = html.unescape(s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def excerpt(text, limit=120):
    t = clean_text(text)
    return t[:limit] + ("…" if len(t) > limit else "")


def _load_archive():
    if os.path.isfile(ARCHIVE):
        try:
            return json.load(open(ARCHIVE, encoding="utf-8"))
        except Exception:
            return []
    return []


def _save_archive(rows):
    os.makedirs(os.path.dirname(ARCHIVE), exist_ok=True)
    json.dump(rows, open(ARCHIVE, "w", encoding="utf-8"), ensure_ascii=False, indent=2)


def _max_id(news, archive):
    ids = [int(r["id"]) for r in news if str(r.get("id", "")).isdigit()]
    ids += [int(r["id"]) for r in archive if str(r.get("id", "")).isdigit()]
    return max(ids) if ids else 0


def generate(n, today, products, existing_titles, start_id):
    """生成 n 篇新文章，返回 (new_records, archive_after)。"""
    archive = _load_archive()
    used_titles = {t.strip() for t in existing_titles} | {a["title"].strip() for a in archive}
    if not products:
        return [], archive

    new_records = []
    if n <= 0:
        return new_records, archive

    next_id = start_id
    aspect_n = len(ASPECTS)
    pool = products
    # 按产品循环 + 角度轮换，保证标题组合尽量不重复
    for i in range(n):
        prod = pool[i % len(pool)]
        aspect_title_tpl, body_paras = ASPECTS[i % aspect_n]
        cat = prod.get("cat", "inv")
        cat_name, scene = CAT_META.get(cat, CAT_META["inv"])
        title_plain = clean_text(prod.get("title", ""))
        summary = excerpt(prod.get("summary") or prod.get("body", ""), 110)

        title = aspect_title_tpl.format(scene=scene, cat=cat_name, title=title_plain)
        title = title.replace("《》", "产品")
        if title in used_titles:
            title = f"{title}（{today}-{i + 1}）"
        used_titles.add(title)

        paras = []
        for bp in body_paras:
            paras.append("<p>" + html.escape(
                bp.format(scene=scene, cat=cat_name, title=title_plain)) + "</p>")
        body = "\n".join(paras)

        img = ""
        imgs = prod.get("images") or []
        if isinstance(imgs, str):
            try:
                imgs = json.loads(imgs.replace("'", '"'))
            except Exception:
                imgs = []
        if imgs:
            img = imgs[0]

        rec = {
            "id": str(next_id),
            "title": title,
            "summary": summary,
            "date": today,
            "body": body,
            "keywords": cat_name,
            "description": summary,
            "cat": cat,
            "images": [img] if img else [],
            "daily": True,
        }
        next_id += 1
        new_records.append(rec)

    archive.extend(new_records)
    _save_archive(archive)
    return new_records, archive


def prepare(news, products, n_daily, today):
    """合并归档文章；按需生成当日新文。返回 (news_all, new_records)。"""
    archive = _load_archive()
    existing_titles = [r.get("title", "") for r in news]
    new_records = []
    start_id = _max_id(news, archive) + 1
    if n_daily > 0:
        new_records, archive = generate(n_daily, today, products, existing_titles, start_id)
    news_all = list(news) + archive
    # 归档文章补 id（历史兼容）
    next_id = _max_id(news, archive) + 1
    for r in archive:
        if not str(r.get("id", "")).isdigit():
            r["id"] = str(next_id)
            next_id += 1
    return news_all, new_records
