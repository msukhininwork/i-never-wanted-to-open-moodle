#!/usr/bin/env python3
"""Scan converted essays: main-body word count and AI markers in links.

Usage: python3 scan_links.py <group_dir>  > scan.json
Reads <group_dir>/text/*.txt and <group_dir>/links/*.txt (see convert.py).
"""
import json, os, re, sys

AI_MARKERS = re.compile(r"utm_source=(chatgpt\.com|openai|perplexity|copilot|gemini|claude)|chatgpt\.com|chat\.openai|perplexity\.ai|gemini\.google|claude\.ai", re.I)
REDIRECTS = re.compile(r"googleadservices|/aclk\?|gclid=|bing\.com/ck/|google_vignette", re.I)
# Case-insensitive; tolerates a heading glued to the previous sentence.
SOURCES_HEADING = re.compile(r"(?:^|\n|[.!?»”\)])\s*[#*\s]*(?:список\s+(?:використаних\s+)?(?:джерел|літератури)|використані\s+джерела|джерела|references|sources|bibliography)\b", re.I)


def scan(text, links):
    m = SOURCES_HEADING.search(text)
    body = text[: m.start()] if m else text
    body = re.sub(r"\|[^\n]*", "", body)  # drop table rows
    urls = [u for _, u in links]
    return {
        "words": len(re.findall(r"[^\W\d_][\w'’ʼ\-]*", body)),
        "has_sources_heading": bool(m),
        "urls": len(urls),
        "ai_markers": sorted({x.group(0) for u in urls for x in [AI_MARKERS.search(u)] if x}),
        "redirects": [u for u in urls if REDIRECTS.search(u)],
        "masked_anchors": sum(1 for a, _ in links if re.fullmatch(r"\s*(посилання|link|source)[^\n]{0,30}", a or "", re.I)),
    }


def main(group_dir):
    out = {}
    for fname in sorted(os.listdir(os.path.join(group_dir, "text"))):
        key = fname[:-4]
        text = open(os.path.join(group_dir, "text", fname)).read()
        lp = os.path.join(group_dir, "links", fname)
        links = [tuple((l.split("\t") + [""])[:2]) for l in open(lp).read().splitlines() if l] if os.path.exists(lp) else []
        out[key] = scan(text, links)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
