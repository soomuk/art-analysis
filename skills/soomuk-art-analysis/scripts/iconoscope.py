#!/usr/bin/env python3
"""iconoscope.py — 미술품 이미지 판독 보조 도구 (soomuk-art-analysis)

Copyright (c) 2026 한민수(동명대), 진영아(신라대) · CC BY-NC-SA 4.0
필요: Python 3.8+, Pillow (pip install pillow). OpenCV·numpy는 있으면 더 좋은 보정을 쓴다.

명령:
  prep     IMG OUT [--grid 3x3] [--overlap 0.15] [--max 1500]
           전체 축소본(10% 눈금 + 격자 이름) · 겹치는 확대 조각 · meta.json
  enhance  IMG OUT --mode relief|rubbing|ink|gold|faded|edge|all
           매체별 보정본 (원본은 건드리지 않음)
  compare  IMG PAIRS.json OUT [--title 작품명]
           기준작 비교 장(compare.html): 이 작품과 기준작의 같은 부위를 나란히 놓은 비교 카드
  crop     IMG BOXES.json OUT
           세부 크롭(crops/ID.jpg) + 번호 상자를 그린 전체도(overview_marked.jpg)
  cards    IMG BOXES.json OUT [--title 제목]
           전체도(클릭 가능한 번호 상자) + '세부 크롭 | 판독' 카드 HTML 조각(cards.html)

BOXES.json 예:
[{"id":"1","box":[0.37,0.27,0.65,0.72],"title":"본존 수인·착의","axis":"도상",
  "certainty":"보임","text":"오른손 항마촉지인 …","enhance":["faded"]}]
  box = [x0,y0,x1,y1] 원본 대비 비율(0~1). 1보다 큰 값이 있으면 픽셀로 본다.
  certainty = 보임 | 추정 | 판단 불가
  axis = 주제·도상 | 양식·편년 | 재료·기법 | 기능·맥락 | 명문·후원 (자유 기입 가능)
"""
import argparse, base64, html, io, json, os, sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance

try:
    import cv2, numpy as np
except Exception:  # OpenCV가 없으면 Pillow만으로 처리
    cv2 = None
    try:
        import numpy as np
    except Exception:
        np = None

Image.MAX_IMAGE_PIXELS = None
CERT_COLOR = {"보임": "#1f7a4d", "추정": "#b26a00", "판단 불가": "#8a2b2b"}


def load(path):
    im = Image.open(path)
    im = ImageOps.exif_transpose(im)
    if im.mode not in ("RGB", "L"):
        im = im.convert("RGB")
    return im


def font(size):
    for p in ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "C:/Windows/Fonts/malgunbd.ttf", "/System/Library/Fonts/AppleSDGothicNeo.ttc"):
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def shrink(im, maxside):
    w, h = im.size
    s = min(1.0, maxside / max(w, h))
    return im.resize((max(1, int(w * s)), max(1, int(h * s))), Image.LANCZOS) if s < 1 else im.copy()


def to_px(box, size):
    W, H = size
    if max(box) <= 1.0:
        x0, y0, x1, y1 = box[0] * W, box[1] * H, box[2] * W, box[3] * H
    else:
        x0, y0, x1, y1 = box
    x0, x1 = sorted((max(0, x0), min(W, x1)))
    y0, y1 = sorted((max(0, y0), min(H, y1)))
    return int(x0), int(y0), int(x1), int(y1)


def to_frac(box, size):
    x0, y0, x1, y1 = to_px(box, size)
    W, H = size
    return x0 / W, y0 / H, x1 / W, y1 / H


# ---------- prep ----------
def cmd_prep(a):
    im = load(a.img)
    os.makedirs(os.path.join(a.out, "tiles"), exist_ok=True)
    W, H = im.size
    cols, rows = (int(v) for v in a.grid.lower().split("x"))
    ov = shrink(im, a.max).convert("RGB")
    d = ImageDraw.Draw(ov)
    ow, oh = ov.size
    f = font(max(14, ow // 45))
    fs = font(max(10, ow // 90))
    # 10% 눈금(좌표 지정용)
    for i in range(1, 10):
        x, y = ow * i / 10, oh * i / 10
        d.line([(x, 0), (x, oh)], fill=(255, 255, 255), width=1)
        d.line([(0, y), (ow, y)], fill=(255, 255, 255), width=1)
        d.text((x + 2, 2), f".{i}", fill=(255, 255, 0), font=fs, stroke_width=2, stroke_fill=(0, 0, 0))
        d.text((2, y + 2), f".{i}", fill=(255, 255, 0), font=fs, stroke_width=2, stroke_fill=(0, 0, 0))
    tiles = []
    tw, th = W / cols, H / rows
    ox, oy = tw * a.overlap, th * a.overlap
    for r in range(rows):
        for c in range(cols):
            name = f"{chr(65 + c)}{r + 1}"
            box = (max(0, c * tw - ox), max(0, r * th - oy), min(W, (c + 1) * tw + ox), min(H, (r + 1) * th + oy))
            t = shrink(im.crop(tuple(int(v) for v in box)), a.max).convert("RGB")
            p = os.path.join(a.out, "tiles", name + ".jpg")
            t.save(p, quality=92)
            tiles.append({"name": name, "box_frac": [box[0] / W, box[1] / H, box[2] / W, box[3] / H], "file": p})
            cx, cy = (c + 0.5) * ow / cols, (r + 0.5) * oh / rows
            d.text((cx, cy), name, fill=(255, 80, 80), font=f, anchor="mm", stroke_width=3, stroke_fill=(0, 0, 0))
    for c in range(1, cols):
        d.line([(ow * c / cols, 0), (ow * c / cols, oh)], fill=(255, 80, 80), width=3)
    for r in range(1, rows):
        d.line([(0, oh * r / rows), (ow, oh * r / rows)], fill=(255, 80, 80), width=3)
    ov.save(os.path.join(a.out, "overview.jpg"), quality=90)
    meta = {"source": os.path.abspath(a.img), "size": [W, H], "grid": a.grid, "tiles": tiles}
    json.dump(meta, open(os.path.join(a.out, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"원본 {W}x{H}px · 전체도 {ow}x{oh}px · 조각 {len(tiles)}개 → {a.out}")
    if max(W, H) < 1500:
        print("주의: 원본 해상도가 낮다(긴 변 1500px 미만). 세부 판독은 '판단 불가'가 늘어난다. 고해상도 원본을 요청할 것.")


# ---------- enhance ----------
def _clahe_gray(g):
    if cv2 is not None:
        arr = np.array(g)
        return Image.fromarray(cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8)).apply(arr))
    return ImageOps.equalize(g)


def enhance(im, mode):
    rgb = im.convert("RGB")
    g = ImageOps.grayscale(rgb)
    if mode == "relief":    # 석조 부조 사진: 국소 대비 + 선명화
        return _clahe_gray(g).filter(ImageFilter.UnsharpMask(radius=3, percent=160, threshold=2))
    if mode == "rubbing":   # 탁본: 흑백 반전 + 대비
        return ImageOps.autocontrast(ImageOps.invert(g), cutoff=1)
    if mode == "ink":       # 사경·묵서: 먹선 강조
        return ImageOps.autocontrast(g, cutoff=2).filter(ImageFilter.SHARPEN)
    if mode == "gold":      # 감지금니·은니: (R+G)/2 - B 로 금니 분리
        if np is None:
            return ImageOps.autocontrast(rgb.split()[0])
        a_ = np.asarray(rgb).astype("float32")
        v = (a_[..., 0] + a_[..., 1]) / 2 - a_[..., 2]
        v = (v - v.min()) / max(1e-6, v.max() - v.min()) * 255
        return ImageOps.autocontrast(Image.fromarray(v.astype("uint8")), cutoff=1)
    if mode == "faded":     # 퇴색 채색: 밝기 국소 대비 + 채도
        if cv2 is not None:
            lab = cv2.cvtColor(np.array(rgb), cv2.COLOR_RGB2LAB)
            lab[..., 0] = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8)).apply(lab[..., 0])
            rgb = Image.fromarray(cv2.cvtColor(lab, cv2.COLOR_LAB2RGB))
        else:
            rgb = ImageOps.autocontrast(rgb, cutoff=1)
        return ImageEnhance.Color(rgb).enhance(1.6)
    if mode == "edge":      # 선묘·윤곽 확인
        return ImageOps.invert(g.filter(ImageFilter.FIND_EDGES).point(lambda p: min(255, p * 3)))
    raise SystemExit("mode: relief|rubbing|ink|gold|faded|edge|all")


MODES = ["relief", "rubbing", "ink", "gold", "faded", "edge"]


def cmd_enhance(a):
    im = load(a.img)
    os.makedirs(a.out, exist_ok=True)
    stem = os.path.splitext(os.path.basename(a.img))[0]
    for m in (MODES if a.mode == "all" else [a.mode]):
        p = os.path.join(a.out, f"{stem}_{m}.jpg")
        shrink(enhance(im, m), a.max).convert("RGB").save(p, quality=92)
        print(p)


# ---------- crop / cards ----------
def read_boxes(path):
    data = json.load(open(path, encoding="utf-8"))
    for i, b in enumerate(data, 1):
        b.setdefault("id", str(i))
        b.setdefault("certainty", "추정")
    return data


def crop_one(im, box, pad):
    W, H = im.size
    x0, y0, x1, y1 = to_px(box, im.size)
    px, py = int((x1 - x0) * pad), int((y1 - y0) * pad)
    return im.crop((max(0, x0 - px), max(0, y0 - py), min(W, x1 + px), min(H, y1 + py)))


def cmd_crop(a):
    im = load(a.img)
    boxes = read_boxes(a.boxes)
    os.makedirs(os.path.join(a.out, "crops"), exist_ok=True)
    ov = shrink(im, a.max).convert("RGB")
    d = ImageDraw.Draw(ov)
    f = font(max(16, ov.size[0] // 40))
    for b in boxes:
        c = crop_one(im, b["box"], a.pad)
        shrink(c, a.crop_max).convert("RGB").save(os.path.join(a.out, "crops", f"{b['id']}.jpg"), quality=92)
        for m in b.get("enhance", []):
            shrink(enhance(c, m), a.crop_max).convert("RGB").save(
                os.path.join(a.out, "crops", f"{b['id']}_{m}.jpg"), quality=92)
        fx0, fy0, fx1, fy1 = to_frac(b["box"], im.size)
        ow, oh = ov.size
        col = CERT_COLOR.get(b["certainty"], "#335")
        d.rectangle([fx0 * ow, fy0 * oh, fx1 * ow, fy1 * oh], outline=col, width=max(3, ow // 250))
        d.text((fx0 * ow + 4, fy0 * oh + 2), b["id"], fill=(255, 255, 255), font=f, stroke_width=3, stroke_fill=col)
    ov.save(os.path.join(a.out, "overview_marked.jpg"), quality=90)
    print(f"크롭 {len(boxes)}개 → {a.out}/crops, 전체도 → overview_marked.jpg")


def data_uri(im, maxside, q=84):
    b = io.BytesIO()
    shrink(im, maxside).convert("RGB").save(b, "JPEG", quality=q, optimize=True, progressive=True)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


CARDS_CSS = """
.ico-ov{position:relative;margin:0 0 1.2em;line-height:0;border:1px solid #d8d2c4;border-radius:8px;overflow:hidden}
.ico-ov img{width:100%;height:auto;display:block}
.ico-mk{position:absolute;border:3px solid var(--c,#b26a00);border-radius:3px;box-sizing:border-box;text-decoration:none}
.ico-mk span{position:absolute;left:-3px;top:-3px;background:var(--c,#b26a00);color:#fff;font:700 13px/1.4 sans-serif;padding:0 6px;border-radius:0 0 4px 0}
.ico-card{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,6fr);gap:14px;align-items:start;
  border:1px solid #d8d2c4;border-left:6px solid var(--c,#b26a00);border-radius:8px;padding:12px;margin:0 0 14px;background:#fffdf8;scroll-margin-top:12px}
.ico-figs{display:grid;gap:6px;align-content:start}
.ico-figs img{width:100%;height:auto;display:block;border-radius:4px;background:#eee}
.ico-figs figcaption{font-size:.8rem;color:#666;line-height:1.4}
.ico-head{display:flex;flex-wrap:wrap;gap:6px 10px;align-items:baseline;margin:0 0 6px}
.ico-head b{font-size:1.05rem}
.ico-tag{font-size:.8rem;padding:1px 8px;border-radius:99px;background:var(--c,#b26a00);color:#fff;white-space:nowrap}
.ico-axis{font-size:.8rem;padding:1px 8px;border-radius:99px;border:1px solid #bbb;color:#444;white-space:nowrap}
.ico-txt{overflow-wrap:anywhere;line-height:1.7}
.ico-txt p{margin:.2em 0 .5em}
.ico-back{font-size:.8rem}
@media (max-width:700px){.ico-card{grid-template-columns:minmax(0,1fr)}}
"""


def cmd_cards(a):
    im = load(a.img)
    boxes = read_boxes(a.boxes)
    out = []
    out.append(f"<style>{CARDS_CSS}</style>")
    out.append('<div class="ico-ov" id="ico-overview">')
    out.append(f'<img src="{data_uri(im, a.max)}" alt="{html.escape(a.title)} 전체도">')
    for b in boxes:
        fx0, fy0, fx1, fy1 = to_frac(b["box"], im.size)
        col = CERT_COLOR.get(b["certainty"], "#335")
        out.append(f'<a class="ico-mk" href="#ico-{b["id"]}" style="--c:{col};left:{fx0*100:.2f}%;top:{fy0*100:.2f}%;'
                   f'width:{(fx1-fx0)*100:.2f}%;height:{(fy1-fy0)*100:.2f}%" aria-label="세부 {b["id"]}">'
                   f'<span>{html.escape(b["id"])}</span></a>')
    out.append("</div>")
    for b in boxes:
        col = CERT_COLOR.get(b["certainty"], "#335")
        c = crop_one(im, b["box"], a.pad)
        figs = [f'<figure style="margin:0"><img src="{data_uri(c, a.crop_max)}" alt="세부 {b["id"]}">'
                f'<figcaption>세부 {html.escape(b["id"])} · 원본 {c.size[0]}×{c.size[1]}px</figcaption></figure>']
        for m in b.get("enhance", []):
            figs.append(f'<figure style="margin:0"><img src="{data_uri(enhance(c, m), a.crop_max)}" alt="보정 {m}">'
                        f'<figcaption>보정본({m})</figcaption></figure>')
        text = b.get("text", "")
        if text and not text.lstrip().startswith("<"):
            text = "".join(f"<p>{html.escape(t)}</p>" for t in text.split("\n") if t.strip())
        out.append(
            f'<section class="ico-card" id="ico-{b["id"]}" style="--c:{col}">'
            f'<div class="ico-figs">{"".join(figs)}</div>'
            f'<div class="ico-txt"><div class="ico-head"><b>{html.escape(b["id"])}. {html.escape(b.get("title",""))}</b>'
            f'<span class="ico-tag">{html.escape(b["certainty"])}</span>'
            + (f'<span class="ico-axis">{html.escape(b["axis"])}</span>' if b.get("axis") else "")
            + f'</div>{text}<a class="ico-back" href="#ico-overview">↑ 전체도에서 위치 보기</a></div></section>')
    os.makedirs(a.out, exist_ok=True)
    p = os.path.join(a.out, "cards.html")
    open(p, "w", encoding="utf-8").write("\n".join(out))
    print(f"카드 {len(boxes)}개 → {p} ({os.path.getsize(p)//1024} KB)")


COMPARE_CSS = """
.cmp-lead{border:1px solid #e3c2c2;border-left:5px solid #8a2b2b;border-radius:8px;background:#fbeeee;padding:10px 12px;margin:0 0 14px;color:#4a1a1a}
.cmp-ref{border:1px solid #d8d2c4;border-radius:8px;background:#fffdf8;padding:12px;margin:0 0 14px}
.cmp-ref img{width:100%;height:auto;display:block;border-radius:4px;background:#eee}
.cmp-ref .src,.cmp-pair .src{font-size:.8rem;color:#555;line-height:1.5;margin:.4em 0 0}
.cmp-pair{border:1px solid #d8d2c4;border-left:6px solid var(--c,#b26a00);border-radius:8px;background:#fffdf8;padding:12px;margin:0 0 14px;scroll-margin-top:12px}
.cmp-figs{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:10px;margin:0 0 8px}
.cmp-figs figure{margin:0}
.cmp-figs img{width:100%;height:auto;display:block;border-radius:4px;background:#eee}
.cmp-figs figcaption{font-size:.8rem;color:#555;line-height:1.45;margin-top:3px}
.cmp-noimg{display:flex;align-items:center;justify-content:center;min-height:120px;border:1px dashed #bbb;border-radius:4px;padding:10px;font-size:.85rem;color:#555;text-align:center}
.cmp-txt p{margin:.2em 0 .5em}
.cmp-pair .ico-head{display:flex;flex-wrap:wrap;gap:6px 10px;align-items:baseline;margin:0 0 8px}
.cmp-pair .ico-head b{font-size:1.05rem}
.cmp-pair .ico-tag{font-size:.8rem;padding:1px 8px;border-radius:99px;color:#fff;white-space:nowrap}
@media (max-width:560px){.cmp-figs{grid-template-columns:minmax(0,1fr)}}
"""


def cmd_compare(a):
    """이 작품과 기준작(진품이 확실한 비교 작품)의 같은 부위를 나란히 놓은 비교 장 조각을 만든다.

    PAIRS.json 형식:
    {"lead": "<p>이 장을 붙인 까닭</p>",
     "refs": [{"id":"R1","img":"ref/r1.jpg" 또는 null,"title":"기준작 이름·소장처·연대",
               "source":"출처(기관·도록)","license":"이용 조건","url":"원본 주소"}],
     "pairs": [{"id":"C1","box":[x0,y0,x1,y1],"ref":"R1","ref_box":[x0,y0,x1,y1] 또는 null,
                "title":"비교 부위","certainty":"보임|추정|판단 불가","text":"<p>차이와 근거</p>"}]}
    - img가 null이면(이용 조건상 실을 수 없을 때) 그림 대신 원본 링크를 둔다.
    - ref_box가 없으면 기준작 전체를 쓴다.
    """
    data = json.load(open(a.pairs, encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(a.pairs))
    im = load(a.img)
    refs = {}
    out = [f"<style>{COMPARE_CSS}</style>"]
    if data.get("lead"):
        out.append(f'<div class="cmp-lead">{data["lead"]}</div>')

    def src_line(r):
        bits = [html.escape(r.get("source", "출처 미상"))]
        if r.get("license"):
            bits.append("이용 조건: " + html.escape(r["license"]))
        if r.get("url"):
            bits.append(f'<a href="{html.escape(r["url"], quote=True)}">원본 보기</a>')
        return " · ".join(bits)

    for r in data.get("refs", []):
        rim = None
        if r.get("img"):
            p = r["img"] if os.path.isabs(r["img"]) else os.path.join(base, r["img"])
            if os.path.exists(p):
                rim = load(p)
            else:
                print(f"주의: 기준작 그림 없음 {p} — 링크만 둔다.")
        refs[r["id"]] = (r, rim)
        fig = (f'<img src="{data_uri(rim, a.max)}" alt="{html.escape(r.get("title", r["id"]))}">' if rim
               else '<div class="cmp-noimg">이용 조건 때문에 기준작 사진을 싣지 않았습니다. 아래 원본 링크에서 보십시오.</div>')
        out.append(f'<div class="cmp-ref" id="cmp-{html.escape(r["id"])}"><b>기준작 {html.escape(r["id"])}. '
                   f'{html.escape(r.get("title", ""))}</b>{fig}<p class="src">{src_line(r)}</p></div>')

    for c in data.get("pairs", []):
        cert = c.get("certainty", "추정")
        col = CERT_COLOR.get(cert, "#335")
        mine = crop_one(im, c["box"], a.pad)
        r, rim = refs.get(c.get("ref"), ({"id": c.get("ref", "?")}, None))
        if rim is not None:
            rc = crop_one(rim, c["ref_box"], a.pad) if c.get("ref_box") else rim
            ref_fig = (f'<figure><img src="{data_uri(rc, a.crop_max)}" alt="기준작 부분">'
                       f'<figcaption>기준작 {html.escape(r["id"])} · {html.escape(r.get("source", ""))}</figcaption></figure>')
        else:
            link = f' <a href="{html.escape(r["url"], quote=True)}">원본 보기</a>' if r.get("url") else ""
            ref_fig = f'<figure><div class="cmp-noimg"><span>기준작 {html.escape(r["id"])} 사진 생략.{link}</span></div></figure>'
        text = c.get("text", "")
        if text and not text.lstrip().startswith("<"):
            text = "".join(f"<p>{html.escape(t)}</p>" for t in text.split("\n") if t.strip())
        out.append(
            f'<section class="cmp-pair" id="cmp-{html.escape(c["id"])}" style="--c:{col}">'
            f'<div class="ico-head"><b>{html.escape(c["id"])}. {html.escape(c.get("title", ""))}</b>'
            f'<span class="ico-tag" style="background:{col}">{html.escape(cert)}</span></div>'
            f'<div class="cmp-figs"><figure><img src="{data_uri(mine, a.crop_max)}" alt="이 작품 부분">'
            f'<figcaption>이 작품 · {html.escape(a.title)}</figcaption></figure>{ref_fig}</div>'
            f'<div class="cmp-txt">{text}</div></section>')
    os.makedirs(a.out, exist_ok=True)
    p = os.path.join(a.out, "compare.html")
    open(p, "w", encoding="utf-8").write("\n".join(out))
    print(f"비교 카드 {len(data.get('pairs', []))}개, 기준작 {len(refs)}점 → {p} ({os.path.getsize(p)//1024} KB)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("prep"); p.add_argument("img"); p.add_argument("out")
    p.add_argument("--grid", default="3x3"); p.add_argument("--overlap", type=float, default=0.15)
    p.add_argument("--max", type=int, default=1500); p.set_defaults(fn=cmd_prep)
    p = sp.add_parser("enhance"); p.add_argument("img"); p.add_argument("out")
    p.add_argument("--mode", default="all"); p.add_argument("--max", type=int, default=1500); p.set_defaults(fn=cmd_enhance)
    for name, fn in (("crop", cmd_crop), ("cards", cmd_cards)):
        p = sp.add_parser(name); p.add_argument("img"); p.add_argument("boxes"); p.add_argument("out")
        p.add_argument("--pad", type=float, default=0.06); p.add_argument("--max", type=int, default=1400)
        p.add_argument("--crop-max", dest="crop_max", type=int, default=900)
        p.add_argument("--title", default="작품"); p.set_defaults(fn=fn)
    p = sp.add_parser("compare"); p.add_argument("img"); p.add_argument("pairs"); p.add_argument("out")
    p.add_argument("--pad", type=float, default=0.04); p.add_argument("--max", type=int, default=1200)
    p.add_argument("--crop-max", dest="crop_max", type=int, default=700)
    p.add_argument("--title", default="작품"); p.set_defaults(fn=cmd_compare)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
