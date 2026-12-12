#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TVBox 订阅自动构建

读 sources.json（唯一需要手工维护的文件）→ 探测每个源是否可达 →
生成 tvbox_all.json（订阅用的配置）和 STATUS.md（探测结果表）。

探测失败不会删源，只会在 STATUS.md 里标红，避免 CI 机器在境外误判国内站点。
"""

import json
import os
import urllib.error
import urllib.request
from datetime import datetime, timezone, timedelta

ROOT = os.path.dirname(os.path.abspath(__file__))
UA = "okhttp/3.12.13"
TIMEOUT = int(os.environ.get("PROBE_TIMEOUT", "15"))
CST = timezone(timedelta(hours=8))


def probe(url):
    """返回 (是否可达, 说明)。4xx 视为主机可达，仅 5xx 或连接失败算挂。"""
    req = urllib.request.Request(
        url, headers={"User-Agent": UA, "Range": "bytes=0-2047"}
    )
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            return True, "HTTP %s" % resp.status
    except urllib.error.HTTPError as exc:
        return exc.code < 500, "HTTP %s" % exc.code
    except Exception as exc:  # noqa: BLE001 - 探测失败原因不限类型
        return False, type(exc).__name__


def load_sources():
    with open(os.path.join(ROOT, "sources.json"), encoding="utf-8") as fh:
        return json.load(fh)


def build_config(pool):
    """生成订阅配置。全部源都不可达时仍然输出原清单，保证配置不空。"""
    sites = [{"url": s["url"], "name": s["name"]} for s in pool.get("sites", [])]
    lives = [
        {"name": l["name"], "type": l.get("type", 0), "url": l["url"]}
        for l in pool.get("lives", [])
    ]
    return {"urls": sites, "lives": lives}


def write_status(pool, results):
    now = datetime.now(CST).strftime("%Y-%m-%d %H:%M (UTC+8)")
    lines = [
        "# 源状态",
        "",
        "最后检测：%s　·　共 %d 个源" % (now, len(results)),
        "",
        "| 状态 | 类型 | 名称 | 结果 |",
        "| --- | --- | --- | --- |",
    ]
    for kind, name, ok, info in results:
        mark = "✅" if ok else "❌"
        lines.append("| %s | %s | %s | %s |" % (mark, kind, name, info))
    lines += [
        "",
        "> ❌ 只代表 CI 机器（境外）探不通，不一定是你那边不能用。",
        "> 探测失败不会自动删源，要剔除请编辑 `sources.json`。",
        "",
    ]
    with open(os.path.join(ROOT, "STATUS.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))


def main():
    pool = load_sources()
    results = []

    for item in pool.get("sites", []):
        ok, info = probe(item["url"])
        results.append(("点播", item["name"], ok, info))
        print("[%s] 点播 %-16s %s" % ("OK " if ok else "BAD", item["name"], info))

    for item in pool.get("lives", []):
        ok, info = probe(item["url"])
        results.append(("直播", item["name"], ok, info))
        print("[%s] 直播 %-16s %s" % ("OK " if ok else "BAD", item["name"], info))

    cfg = build_config(pool)
    with open(os.path.join(ROOT, "tvbox_all.json"), "w", encoding="utf-8") as fh:
        json.dump(cfg, fh, ensure_ascii=False, indent=4)
        fh.write("\n")

    write_status(pool, results)

    bad = sum(1 for _, _, ok, _ in results if not ok)
    print("\n生成完成：%d 个仓 / %d 条直播，探不通 %d 个" % (
        len(cfg["urls"]), len(cfg["lives"]), bad))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
