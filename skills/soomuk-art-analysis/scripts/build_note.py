#!/usr/bin/env python3
"""build_note.py — 판독 노트 본문(HTML 조각)을 PC·태블릿·폰에서 똑같이 보이는 단독 HTML로 만든다.

Copyright (c) 2026 한민수(동명대), 진영아(신라대) · CC BY-NC-SA 4.0 (스크립트)
만든 노트: 제작자 표시 + CC BY-NC-ND 4.0 + 상업 거래 금지 경고가 자동으로 들어간다(지우지 말 것).

사용:
  python3 build_note.py BODY.html OUT.html --title "노트 제목" [--subtitle "부제"]
                        [--font-regular 경로] [--font-bold 경로] [--no-embed] [--check]

- BODY.html 안의 <!-- include: cards.html --> 줄은 그 파일 내용으로 바뀐다(BODY.html 기준 상대 경로).
- 전문 용어 표시 {{한글|漢字|풀이}} 또는 {{한글|漢字|풀이|원어}}를 처리한다.
  처음 나올 때 '한글(漢字)'로 병기하고 위첨자 번호를 달며, 풀이는 그 용어가 나온
  세부 판독 카드 아래(카드 밖이면 그 장의 끝)에 각주로 붙는다. 같은 용어가 다른 카드·장에서
  처음 나오면 한자를 다시 병기하고 같은 각주 번호로 잇는다. 그 뒤로는 한글만 쓴다.
- 본문에 쓰인 한글·한자만 뽑아 Noto Serif CJK/KR 글꼴을 부분집합으로 만들어 문서에 넣는다.
  (fontTools 필요: pip install fonttools brotli. brotli가 없으면 woff로 넣는다.)
  글꼴 파일을 못 찾으면 시스템 글꼴 목록으로 대신하고 경고를 낸다.
- 결과는 UTF-8(BOM)으로 저장한다.
- --check: Python Playwright가 있으면 PC·태블릿·폰 폭에서 가로 넘침과 최소 글자 크기를 검사한다.
"""
import argparse, base64, glob, html, io, os, re, sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

FONT_CANDIDATES = {
    "regular": [
        "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
        "/usr/share/fonts/noto-cjk/NotoSerifCJK-Regular.ttc",
        "/usr/share/fonts/google-noto-cjk/NotoSerifCJK-Regular.ttc",
        "~/Library/Fonts/NotoSerifKR-Regular.otf", "/Library/Fonts/NotoSerifKR-Regular.otf",
        "~/Library/Fonts/NotoSerifCJKkr-Regular.otf", "/Library/Fonts/NotoSerifCJKkr-Regular.otf",
        "C:/Windows/Fonts/NotoSerifKR-Regular.otf", "C:/Windows/Fonts/NotoSerifKR-Regular.ttf",
        "C:/Windows/Fonts/NotoSerifCJKkr-Regular.otf", "C:/Windows/Fonts/NotoSerifCJK-Regular.ttc",
        "%LOCALAPPDATA%/Microsoft/Windows/Fonts/NotoSerifKR-Regular.otf",
        "%LOCALAPPDATA%/Microsoft/Windows/Fonts/NotoSerifKR-Regular.ttf",
        "%LOCALAPPDATA%/Microsoft/Windows/Fonts/NotoSerifCJKkr-Regular.otf",
    ],
    "bold": [
        "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc",
        "/usr/share/fonts/noto-cjk/NotoSerifCJK-Bold.ttc",
        "/usr/share/fonts/google-noto-cjk/NotoSerifCJK-Bold.ttc",
        "~/Library/Fonts/NotoSerifKR-Bold.otf", "/Library/Fonts/NotoSerifKR-Bold.otf",
        "~/Library/Fonts/NotoSerifCJKkr-Bold.otf", "/Library/Fonts/NotoSerifCJKkr-Bold.otf",
        "C:/Windows/Fonts/NotoSerifKR-Bold.otf", "C:/Windows/Fonts/NotoSerifKR-Bold.ttf",
        "C:/Windows/Fonts/NotoSerifCJKkr-Bold.otf", "C:/Windows/Fonts/NotoSerifCJK-Bold.ttc",
        "%LOCALAPPDATA%/Microsoft/Windows/Fonts/NotoSerifKR-Bold.otf",
        "%LOCALAPPDATA%/Microsoft/Windows/Fonts/NotoSerifKR-Bold.ttf",
        "%LOCALAPPDATA%/Microsoft/Windows/Fonts/NotoSerifCJKkr-Bold.otf",
    ],
}
LATIN_CANDIDATES = {
    "regular": ["/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
                "/usr/share/fonts/liberation/LiberationSerif-Regular.ttf",
                "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
                "/Library/Fonts/Times New Roman.ttf", "C:/Windows/Fonts/times.ttf"],
    "bold": ["/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
             "/usr/share/fonts/liberation/LiberationSerif-Bold.ttf",
             "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf",
             "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
             "/Library/Fonts/Times New Roman Bold.ttf", "C:/Windows/Fonts/timesbd.ttf"],
}
AUTHORS = "한민수(동명대), 진영아(신라대)"
LICENSE_NAME = "CC BY-NC-ND 4.0"
LICENSE_URL = "https://creativecommons.org/licenses/by-nc-nd/4.0/deed.ko"
REPO_URL = "https://github.com/soomuk/art-analysis"
CREDIT_HEAD = (f'<p class="note-credit">soomuk-art-analysis 판독 노트 · 제작 {AUTHORS} · '
               f'<a rel="license" href="{LICENSE_URL}">{LICENSE_NAME}</a></p>'
               '<p class="note-warn">연구·교육용 AI 보조 판독입니다. 감정서가 아니며, '
               '진위·가격 판단이나 매매·경매 등 상업 거래의 근거로 쓸 수 없습니다.</p>')
CREDIT_FOOT = (
    '<footer class="note-foot">'
    f'<p><b>제작</b> {AUTHORS} — <a href="{REPO_URL}">soomuk-art-analysis</a> 스킬로 작성한 판독 노트</p>'
    f'<p><b>라이선스</b> <a rel="license" href="{LICENSE_URL}">{LICENSE_NAME}</a>(저작자 표시·비영리·변경 금지). '
    '공유할 때 이 제작 표시를 유지하고, 영리 목적으로 쓰거나 고쳐서 배포하지 마십시오. '
    '노트 속 작품 도판의 권리는 각 소장처·촬영자에게 있습니다.</p>'
    '<p class="warn"><b>경고</b> 연구·교육용 AI 보조 판독이며 감정서가 아닙니다. '
    '진위·가치·가격 판단이나 매매·경매·위탁·담보·보험 등 상업 거래의 근거로 쓸 수 없고, '
    '그렇게 써서 생긴 결과에 제작자는 책임지지 않습니다.</p>'
    '</footer>')
HEAD_COMMENT = (f"<!-- soomuk-art-analysis 판독 노트 | 제작: {AUTHORS} | {REPO_URL}\n"
                f"     License: {LICENSE_NAME} ({LICENSE_URL}). 작품 도판의 권리는 각 소장처·촬영자에게 있음.\n"
                "     연구·교육용 AI 보조 판독. 감정서 아님. 상업 거래(매매·경매·감정)의 근거로 사용 금지. -->\n")
FALLBACK_STACK = '"Noto Serif KR","Noto Serif CJK KR","Nanum Myeongjo","AppleMyungjo","Batang",serif'

BASE_CSS = """
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;text-size-adjust:100%}
body{margin:0;background:#f6f1e7;color:#222;font-family:%%FAMILY%%;font-size:16px;line-height:1.75;word-break:keep-all;overflow-wrap:anywhere}
main{max-width:1080px;margin:0 auto;padding:20px 16px 48px}
header.note-head{border-bottom:2px solid #8a2b2b;margin:0 0 20px;padding:0 0 12px}
header.note-head h1{font-size:1.7rem;line-height:1.35;margin:.2em 0}
header.note-head p{margin:0;color:#555;font-size:.95rem}
h2{font-size:1.3rem;margin:2em 0 .6em;padding:.2em 0 .2em .6em;border-left:5px solid #8a2b2b}
h3{font-size:1.1rem;margin:1.4em 0 .4em}
p,li{font-size:1rem}
small,.small,figcaption{font-size:.8rem}
mark{background:#ffe7a3;padding:0 .1em}
img{max-width:100%;height:auto}
ol.summary li{margin:.3em 0}
.meta{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,220px),1fr));gap:8px;align-content:start;margin:0 0 1em}
.meta div{background:#fffdf8;border:1px solid #d8d2c4;border-radius:8px;padding:8px 10px}
.meta b{display:block;font-size:.8rem;color:#666}
blockquote.src{margin:1em 0;padding:12px 14px;background:#fffdf8;border:1px solid #d8d2c4;border-left:5px solid #b26a00;border-radius:8px}
blockquote.src .orig{font-size:1.05rem}
blockquote.src .tr{color:#333;margin-top:.4em}
blockquote.src .cite{font-size:.8rem;color:#666;margin-top:.4em}
table{width:100%;border-collapse:collapse;margin:1em 0;background:#fffdf8}
th,td{border:1px solid #d8d2c4;padding:8px;vertical-align:top;text-align:left}
th{background:#efe6d4}
.tag{display:inline-block;font-size:.8rem;padding:1px 8px;border-radius:99px;color:#fff;white-space:nowrap}
.tag.seen{background:#1f7a4d}.tag.inferred{background:#b26a00}.tag.unknown{background:#8a2b2b}
.fn-ref{line-height:0}
.fn-ref a{font-size:.8rem;text-decoration:none;padding:0 1px}
ol.fn-list{margin:.8em 0 .4em;padding:.6em 0 0 1.6em;border-top:1px dashed #cbbfa6;font-size:.85rem;color:#444;line-height:1.6}
ol.fn-list li{margin:.25em 0;font-size:.85rem}
ol.fn-list .fn-back{text-decoration:none;font-size:.85rem}
footer.note-foot{margin-top:3em;border-top:1px solid #d8d2c4;padding-top:10px;font-size:.85rem;color:#555}
footer.note-foot p{margin:.3em 0;font-size:.85rem}
footer.note-foot .warn{color:#8a2b2b}
header.note-head p.note-credit{margin:.5em 0 0;font-size:.85rem;color:#555}
header.note-head p.note-warn{margin:.4em 0 0;padding:6px 10px;border:1px solid #e3c2c2;border-left:4px solid #8a2b2b;border-radius:6px;background:#fbeeee;color:#6d1f1f;font-size:.85rem}
@media (max-width:700px){
  main{padding:14px 12px 40px}
  header.note-head h1{font-size:1.45rem}
  table.cards,table.cards tbody,table.cards tr,table.cards td{display:block;width:100%}
  table.cards{background:none}
  table.cards thead{display:none}
  table.cards tr{border:1px solid #d8d2c4;border-radius:8px;margin:0 0 10px;background:#fffdf8}
  table.cards td{border:0;border-bottom:1px solid #eee}
  table.cards td::before{content:attr(data-label);display:block;font-size:.8rem;color:#666}
}
"""


def find_font(kind, given):
    if given:
        return given if os.path.exists(given) else None
    for c in FONT_CANDIDATES[kind]:
        p = os.path.expanduser(os.path.expandvars(c))
        if os.path.exists(p):
            return p
    for pat in ("~/.fonts/**/NotoSerif*%s*" % kind.capitalize(), "~/.local/share/fonts/**/NotoSerif*%s*" % kind.capitalize()):
        hits = glob.glob(os.path.expanduser(pat), recursive=True)
        if hits:
            return hits[0]
    return None


def latin_face(kind, text, weight):
    """로마자 전사(IAST 등: ā ṃ ś ṣ ḍ ṛ)는 CJK 글꼴에 없는 글자가 있어, U+2100 아래 글자만 라틴 세리프로 부분집합해 넣는다."""
    lat = "".join(sorted({c for c in text if 0x20 < ord(c) < 0x2100}))
    if not any(ord(c) > 0x7F for c in lat):
        return ""
    path = next((os.path.expanduser(p) for p in LATIN_CANDIDATES[kind] if os.path.exists(os.path.expanduser(p))), None)
    if not path:
        print("주의: 로마자 전사용 라틴 글꼴(Liberation Serif 등)을 찾지 못했다. ṃ·ś 같은 글자는 기기 글꼴로 보인다.")
        return ""
    src, flavor, missing = subset_font(path, lat)
    if missing:
        print("주의: 라틴 글꼴에도 없는 글자 " + "".join(missing[:20]))
    return f"@font-face{{font-family:'Note Latin';font-weight:{weight};font-style:normal;src:url({src}) format('{flavor}')}}\n"


def visible_text(doc):
    t = re.sub(r"<(style|script)\b.*?</\1>", "", doc, flags=re.S | re.I)
    t = re.sub(r'src="data:[^"]+"', "", t)
    t = re.sub(r"<[^>]+>", "", t)
    return html.unescape(t)


def subset_font(path, text):
    from fontTools import subset
    from fontTools.ttLib import TTFont
    idx = 1 if path.lower().endswith(".ttc") else 0  # Noto Serif CJK TTC: 1 = KR
    f = TTFont(path, fontNumber=idx)
    cmap = f.getBestCmap() or {}
    missing = sorted({ch for ch in text if ord(ch) > 0x2000 and ord(ch) not in cmap and not ch.isspace()})
    o = subset.Options()
    try:
        import brotli  # noqa: F401
        flavor, mime = "woff2", "font/woff2"
    except Exception:
        flavor, mime = "woff", "font/woff"
    o.flavor = flavor
    o.layout_features = ["*"]
    s = subset.Subsetter(o)
    s.populate(text=text + "0123456789.,:;()[]「」『』《》〈〉·…—–“”‘’↑→")
    s.subset(f)
    b = io.BytesIO()
    f.flavor = flavor
    f.save(b)
    return f"data:{mime};base64," + base64.b64encode(b.getvalue()).decode(), flavor, missing


TERM_RE = re.compile(r"\{\{([^{}|]+)\|([^{}|]*)\|([^{}|]*)(?:\|([^{}|]*))?\}\}")
CARD_RE = re.compile(r'(<section class="ico-card".*?)(<a class="ico-back"[^>]*>.*?</a></div></section>)', re.S)


class Terms:
    """전문 용어 병기와 각주 번호를 관리한다."""

    def __init__(self):
        self.num = {}        # (한글, 한자) → 각주 번호
        self.notes = {}      # 번호 → 각주 HTML
        self.missing = []    # 풀이가 빈 용어

    def render_block(self, text):
        """한 덩어리(카드 하나 또는 장 하나)의 용어를 바꾸고, 그 덩어리 아래에 붙일 각주 목록을 돌려준다."""
        seen_here, local = set(), []

        def rep(m):
            ko, hj, gloss, orig = (x.strip() if x else "" for x in m.groups())
            key = (ko, hj)
            if key in seen_here:
                return ko
            seen_here.add(key)
            inner = ", ".join(x for x in (hj, orig) if x)
            label = ko + (f"({inner})" if inner else "")
            if key not in self.num:
                n = len(self.num) + 1
                self.num[key] = n
                if not gloss:
                    self.missing.append(ko)
                self.notes[n] = (f'<li id="fn-{n}" value="{n}"><b>{label}</b> {gloss} '
                                 f'<a class="fn-back" href="#fnr-{n}" aria-label="본문으로">↑</a></li>')
                local.append(n)
                ref = f'<sup class="fn-ref"><a id="fnr-{n}" href="#fn-{n}">{n}</a></sup>'
            else:
                n = self.num[key]
                ref = f'<sup class="fn-ref"><a href="#fn-{n}">{n}</a></sup>'
            return label + ref

        out = TERM_RE.sub(rep, text)
        notes = ('<ol class="fn-list">' + "".join(self.notes[n] for n in local) + "</ol>") if local else ""
        return out, notes

    def apply(self, body):
        """장(<h2>) 단위로 나누고, 장 안의 세부 판독 카드는 카드마다 각주를 붙인다."""
        chunks = re.split(r"(?=<h2[\s>])", body)
        out = []
        for ch in chunks:
            pieces, pos, chapter_text, chapter_notes = [], 0, [], []
            for m in CARD_RE.finditer(ch):
                pieces.append(("text", ch[pos:m.start()]))
                pieces.append(("card", m))
                pos = m.end()
            pieces.append(("text", ch[pos:]))
            buf = []
            for kind, item in pieces:
                if kind == "card":
                    head, notes = self.render_block(item.group(1))
                    buf.append(head + notes + item.group(2))
                else:
                    t, notes = self.render_block(item)
                    buf.append(t)
                    if notes:
                        chapter_notes.append(notes)
            out.append("".join(buf) + "".join(chapter_notes))
        return "".join(out)


def include_parts(body, base_dir):
    def rep(m):
        p = os.path.join(base_dir, m.group(1).strip())
        return open(p, encoding="utf-8-sig").read() if os.path.exists(p) else f"<!-- 포함할 파일 없음: {html.escape(p)} -->"
    return re.sub(r"<!--\s*include:\s*(.+?)\s*-->", rep, body)


def check(out):
    try:
        from playwright.sync_api import sync_playwright
    except Exception:
        print("검사 건너뜀: Python Playwright가 없다(pip install playwright && playwright install chromium).")
        return
    url = "file://" + os.path.abspath(out).replace("\\", "/")
    sizes = [("PC 1440", 1440, 1000), ("태블릿 820", 820, 1180), ("폰 390", 390, 844), ("좁은 폰 320", 320, 658)]
    with sync_playwright() as p:
        b = p.chromium.launch()
        for name, w, h in sizes:
            pg = b.new_page(viewport={"width": w, "height": h})
            pg.goto(url)
            r = pg.evaluate("""() => {
              const sw = document.documentElement.scrollWidth, iw = innerWidth;
              let min = 99, el = '';
              for (const e of document.querySelectorAll('body *')) {
                if (!e.childNodes.length || ![...e.childNodes].some(n => n.nodeType===3 && n.textContent.trim())) continue;
                const fs = parseFloat(getComputedStyle(e).fontSize); if (fs < min) { min = fs; el = e.tagName; }
              }
              return {sw, iw, min, el};
            }""")
            ok = r["sw"] <= r["iw"] and r["min"] >= 12.8
            print(f"{name}: 가로넘침 {'없음' if r['sw'] <= r['iw'] else '있음'}({r['sw']}/{r['iw']}), 최소 글자 {r['min']:.1f}px({r['el']}) {'OK' if ok else '확인 필요'}")
        b.close()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("body"); ap.add_argument("out")
    ap.add_argument("--title", required=True); ap.add_argument("--subtitle", default="")
    ap.add_argument("--font-regular"); ap.add_argument("--font-bold")
    ap.add_argument("--no-embed", action="store_true"); ap.add_argument("--check", action="store_true")
    a = ap.parse_args()

    body = include_parts(open(a.body, encoding="utf-8-sig").read(), os.path.dirname(os.path.abspath(a.body)))
    terms = Terms()
    body = terms.apply(body)
    if terms.num:
        print(f"전문 용어 {len(terms.num)}개 병기·각주 처리")
    if terms.missing:
        print("주의: 풀이가 빈 용어 " + ", ".join(terms.missing) + " — 각주 풀이를 채울 것.")
    if "{{" in body:
        print("주의: 처리되지 않은 {{…}} 표시가 남았다. 형식은 {{한글|漢字|풀이}} 또는 {{한글|漢字|풀이|원어}}.")
    head_html = (f'<header class="note-head"><h1>{html.escape(a.title)}</h1>'
                 + (f"<p>{html.escape(a.subtitle)}</p>" if a.subtitle else "") + CREDIT_HEAD + "</header>")
    page_text = visible_text(head_html + body + CREDIT_FOOT) + a.title

    family, faces = FALLBACK_STACK, ""
    if not a.no_embed:
        try:
            reg, bold = find_font("regular", a.font_regular), find_font("bold", a.font_bold)
            if reg:
                src, flavor, missing = subset_font(reg, page_text)
                faces += f"@font-face{{font-family:'Note Serif';font-weight:400;font-style:normal;src:url({src}) format('{flavor}')}}\n"
                if bold:
                    srcb, flavor, _ = subset_font(bold, page_text)
                    faces += f"@font-face{{font-family:'Note Serif';font-weight:700;font-style:normal;src:url({srcb}) format('{flavor}')}}\n"
                family = "'Note Serif'," + FALLBACK_STACK
                lat = latin_face("regular", page_text, 400)
                if lat:
                    faces = lat + latin_face("bold", page_text, 700) + faces
                    family = "'Note Latin'," + family
                    print("로마자 전사용 라틴 글꼴 내장")
                print(f"글꼴 내장: {os.path.basename(reg)}" + (f" + {os.path.basename(bold)}" if bold else " (굵은 글꼴 없음)") + f" · {flavor}")
                if missing:
                    print("주의: 글꼴에 없는 글자 " + "".join(missing[:40]) + " — 통용자로 바꾸거나 주석으로 밝힐 것.")
            else:
                print("주의: Noto Serif CJK/KR 글꼴 파일을 찾지 못해 시스템 글꼴로 표시한다. --font-regular로 경로를 주면 내장한다.")
        except ImportError:
            print("주의: fontTools가 없어 글꼴을 내장하지 못했다(pip install fonttools brotli). 시스템 글꼴로 표시한다.")

    css = faces + BASE_CSS.replace("%%FAMILY%%", family)
    doc = ("<!DOCTYPE html>\n" + HEAD_COMMENT + "<html lang=\"ko\"><head><meta charset=\"utf-8\">"
           "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1, viewport-fit=cover\">"
           f"<meta name=\"author\" content=\"{AUTHORS}\">"
           f"<meta name=\"copyright\" content=\"제작 {AUTHORS} · {LICENSE_NAME}\">"
           f"<link rel=\"license\" href=\"{LICENSE_URL}\">"
           f"<title>{html.escape(a.title)}</title><style>{css}</style></head>\n<body><main>{head_html}\n{body}\n"
           f"{CREDIT_FOOT}</main></body></html>\n")
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    open(a.out, "w", encoding="utf-8-sig").write(doc)
    print(f"노트 → {a.out} ({os.path.getsize(a.out) // 1024} KB)")
    if a.check:
        check(a.out)


if __name__ == "__main__":
    main()
