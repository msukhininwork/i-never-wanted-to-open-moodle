#!/usr/bin/env python3
"""Convert submissions (docx/pdf) to plain text and keep hyperlink targets.

Usage: python3 convert.py <group_dir>
Expects <group_dir>/original/<student>_<id>_assignsubmission_file/<file>
Writes  <group_dir>/text/<student>_<id>.txt and <group_dir>/links/<student>_<id>.txt (anchor<TAB>url).
Hyperlinks are rendered inline as [anchor](url) so hidden anchors stay visible to reviewers.
"""
import html, os, re, subprocess, sys, zipfile


def docx_text_links(path):
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml").decode("utf-8", "ignore")
        names = z.namelist()
        rels = z.read("word/_rels/document.xml.rels").decode("utf-8", "ignore") if "word/_rels/document.xml.rels" in names else ""
    targets = {}
    for rel in re.findall(r"<Relationship\b[^>]*>", rels):
        i, t = re.search(r'Id="([^"]+)"', rel), re.search(r'Target="([^"]+)"', rel)
        if i and t:
            targets[i.group(1)] = html.unescape(t.group(1))
    links = []

    def hyperlink(m):
        inner = m.group(0)
        rid = re.search(r'r:id="([^"]+)"', inner)
        text = html.unescape("".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", inner)))
        if rid and rid.group(1) in targets:
            links.append((text, targets[rid.group(1)]))
            return f"[{text}]({targets[rid.group(1)]})"
        return text

    paragraphs = []
    for p in re.findall(r"<w:p[ >].*?</w:p>", xml, flags=re.S):
        p = re.sub(r"<w:hyperlink\b.*?</w:hyperlink>", lambda m: "\x00" + hyperlink(m) + "\x01", p, flags=re.S)
        out = []
        for seg in re.split(r"(\x00.*?\x01)", p, flags=re.S):
            out.append(seg[1:-1] if seg.startswith("\x00") else html.unescape("".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", seg))))
        paragraphs.append("".join(out))
    return "\n".join(paragraphs), links


def pdf_text_links(path):
    text = subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True).stdout
    raw = open(path, "rb").read().decode("latin1")
    return text, [("", u) for u in sorted(set(re.findall(r"/URI\s*\((https?://[^)]+)\)", raw)))]


def main(group_dir):
    base = os.path.join(group_dir, "original")
    for sub in ("text", "links"):
        os.makedirs(os.path.join(group_dir, sub), exist_ok=True)
    for folder in sorted(os.listdir(base)):
        full = os.path.join(base, folder)
        if not os.path.isdir(full):
            continue
        key = folder.rsplit("_", 2)[0]
        for fname in os.listdir(full):
            path = os.path.join(full, fname)
            head = open(path, "rb").read(8)
            try:
                if head.startswith(b"PK"):
                    text, links, kind = (*docx_text_links(path), "docx")
                elif head.startswith(b"%PDF"):
                    text, links, kind = (*pdf_text_links(path), "pdf")
                else:
                    text, links, kind = "", [], "NOT-docx-pdf"
            except Exception as exc:  # report and continue
                text, links, kind = "", [], f"ERR {exc}"[:60]
            open(os.path.join(group_dir, "text", key + ".txt"), "w").write(text)
            open(os.path.join(group_dir, "links", key + ".txt"), "w").write("\n".join(f"{a}\t{u}" for a, u in links))
            print("\t".join(map(str, (key, kind, len(text), len(links)))))


if __name__ == "__main__":
    main(sys.argv[1])
