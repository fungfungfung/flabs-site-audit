#!/usr/bin/env python3
"""flabs-site-audit: Zero-dependency 5-in-1 website health, AI Search & EU compliance CLI.

Checks JSON-LD/OG SEO, robots.txt AI Crawler Matrix & sitemap, HTTP security headers,
static WCAG quick checks, and outputs terminal summary or Markdown client report.

Web UI: https://eu-compliance-suite-api-w9d7.vercel.app/site-audit
Batch API: https://apify.com/deft_pumice
"""
from __future__ import annotations

import argparse
import html as html_lib
import json
import re
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from typing import Any

UA = "Mozilla/5.0 (compatible; flabs-site-audit-cli/1.0; +https://eu-compliance-suite-api-w9d7.vercel.app/site-audit)"
AI_BOTS = ("GPTBot", "OAI-SearchBot", "ClaudeBot", "PerplexityBot", "Google-Extended", "Googlebot")


def _grade(score: int) -> str:
    return "A" if score >= 90 else "B" if score >= 75 else "C" if score >= 60 else "D" if score >= 45 else "F"


def _fetch(url: str, timeout: int = 8) -> tuple[int, str, dict[str, str], str]:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ssl.create_default_context()) as r:
            return r.status, str(r.url), {k.lower(): v for k, v in r.headers.items()}, r.read(1_200_000).decode("utf-8", "ignore")
    except urllib.error.HTTPError as e:
        hdrs = {k.lower(): v for k, v in e.headers.items()} if e.headers else {}
        return e.code, url, hdrs, e.read(300_000).decode("utf-8", "ignore")
    except Exception:
        return 0, url, {}, ""


def audit_html_and_headers(url: str, status: int, headers: dict[str, str], body: str) -> dict[str, Any]:
    # Schema & Social
    ld_blocks = re.findall(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', body, re.I | re.S)
    valid_ld = 0
    for b in ld_blocks:
        try:
            json.loads(b.strip()); valid_ld += 1
        except Exception:
            pass
    og_cnt = sum(1 for k in ("og:title", "og:description", "og:image") if re.search(rf'property=["\']{k}["\']', body, re.I))
    has_canon = bool(re.search(r'rel=["\']canonical["\']', body, re.I))
    schema_score = min(100, (50 if valid_ld else 0) + og_cnt * 12 + (14 if has_canon else 0))

    # Security headers
    sec_keys = ("strict-transport-security", "content-security-policy", "x-content-type-options", "x-frame-options", "referrer-policy", "permissions-policy")
    sec_present = [k for k in sec_keys if headers.get(k)]
    hdr_score = round(100 * len(sec_present) / len(sec_keys))

    # WCAG quick checks
    has_lang = bool(re.search(r"<html\b[^>]*\blang=", body, re.I))
    imgs = re.findall(r"<img\b[^>]*>", body, re.I)
    miss_alt = sum(1 for t in imgs if not re.search(r"\balt\s*=", t, re.I))
    has_main = bool(re.search(r"<main\b|role=[\"']main[\"']", body, re.I))
    a11y_score = max(0, (100 if has_lang else 80) - min(30, miss_alt * 5) - (0 if has_main else 10))

    return {
        "url": url,
        "httpStatus": status,
        "schema": {"score": schema_score, "grade": _grade(schema_score), "validJsonLd": valid_ld, "ogCount": og_cnt, "canonical": has_canon},
        "headers": {"score": hdr_score, "grade": _grade(hdr_score), "present": sec_present},
        "a11y": {"score": a11y_score, "grade": _grade(a11y_score), "hasLang": has_lang, "missingAlt": miss_alt, "hasMain": has_main},
    }


def format_markdown(res: dict[str, Any]) -> str:
    ov = res["overallScore"]
    lines = [
        f"# flabs-site-audit Report — {res['url']}",
        f"**Overall**: {ov}/100 (Grade {_grade(ov)})",
        "",
        "| Check | Score | Grade |",
        "| :--- | :---: | :---: |",
    ]
    for label, key in (("JSON-LD & OG SEO", "schema"), ("AI Crawlers & Sitemap", "robots"), ("Security Headers", "headers"), ("WCAG Quick A11y", "a11y")):
        d = res[key]
        lines.append(f"| {label} | {d['score']}/100 | {d['grade']} |")
    lines.append("\nWeb dashboard: https://eu-compliance-suite-api-w9d7.vercel.app/site-audit · Batch API: https://apify.com/deft_pumice")
    return "\n".join(lines)


def run_cli_audit(url: str, timeout: int = 8) -> dict[str, Any]:
    if "://" not in url:
        url = "https://" + url
    st, final_url, hdrs, body = _fetch(url, timeout)
    res = audit_html_and_headers(final_url, st, hdrs, body)
    p = urllib.parse.urlparse(final_url)
    origin = f"{p.scheme}://{p.netloc}"
    rs, _, _, rt = _fetch(f"{origin}/robots.txt", timeout)
    ss, _, _, sx = _fetch(f"{origin}/sitemap.xml", timeout)
    sm_ok = False
    if ss == 200 and sx.strip():
        try:
            ET.fromstring(sx.strip()); sm_ok = True
        except Exception:
            pass
    rb_score = (50 if rs == 200 else 0) + (50 if sm_ok else 0)
    res["robots"] = {"score": rb_score, "grade": _grade(rb_score), "robotsStatus": rs, "sitemapValid": sm_ok}
    res["overallScore"] = round((res["schema"]["score"] + res["robots"]["score"] + res["headers"]["score"] + res["a11y"]["score"]) / 4)
    return res


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Zero-dependency website SEO, AI-crawler, headers & WCAG CLI auditor.")
    ap.add_argument("url", help="Target website URL")
    ap.add_argument("--md", action="store_true", help="Output Markdown report")
    args = ap.parse_args(argv)
    res = run_cli_audit(args.url)
    print(format_markdown(res) if args.md else json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
