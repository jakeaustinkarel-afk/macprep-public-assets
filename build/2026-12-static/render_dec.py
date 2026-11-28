"""December 2026 static posts.

Renders 1080x1350 slides from specs_dec.json. Self-contained: header, byline and footer are drawn
here (the November pass copied them from older slides).

December changes from November:
- founder posts open on a full-photo cover ("photocover")
- the byline photo is larger and uses the new family photos
- case posts ask for a save or a send, not a comment
"""
import sys, json, html, re, base64, io
from PIL import Image
from playwright.sync_api import sync_playwright

HERE = '/home/claude/macprep-public-assets/build/2026-12-static'
OUT = '/home/claude/macprep-public-assets/assets/2026-12-static'
INK, MUTED, GREEN, RED, BG, TINT = 'rgb(23,32,28)', 'rgb(74,85,80)', 'rgb(30,122,76)', 'rgb(178,58,46)', 'rgb(250,247,240)', 'rgb(227,239,231)'

# Byline crops: (file, left, top, right, bottom) on the upright photo.
BYLINES = {
    'home-1': ('home-1', 110, 470, 1010, 1190),
    'home-2': ('home-2', 90, 460, 990, 1180),
    'home-3': ('home-3', 150, 400, 1000, 1080),
    'tree': ('tree', 560, 1090, 1130, 1546),
}
# Full-photo covers: (file, top offset of the 1080x1350 window).
COVERS = {'home-1': ('home-1', 300), 'home-2': ('home-2', 300), 'home-3': ('home-3', 400)}


def data_uri(im, fmt='JPEG'):
    buf = io.BytesIO()
    im.save(buf, fmt, quality=92)
    return f'data:image/{fmt.lower()};base64,' + base64.b64encode(buf.getvalue()).decode()


def byline_uri(key):
    f, l, t, r, b = BYLINES[key]
    im = Image.open(f'{HERE}/photos/{f}.jpg').convert('RGB').crop((l, t, r, b))
    return data_uri(im.resize((680, round(680 * (b - t) / (r - l)))))


def cover_uri(key):
    f, top = COVERS[key]
    im = Image.open(f'{HERE}/photos/{f}.jpg').convert('RGB')
    return data_uri(im.crop((0, top, 1080, top + 1350)))


LOGO = data_uri(Image.open(f'{HERE}/logo.png').convert('RGB'), 'PNG')

CSS = f"""
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1080px;height:1350px;background:{BG};font-family:'Inter';color:{INK};position:relative;overflow:hidden;-webkit-font-smoothing:antialiased}}
.logo{{position:absolute;left:88px;top:84px;height:52px}}
.date{{position:absolute;right:92px;top:95px;font-weight:600;font-size:26px;letter-spacing:.3px}}
.kick{{position:absolute;left:92px;top:198px;font-size:25px;font-weight:700;letter-spacing:4.5px;color:{GREEN}}}
h1{{font-family:'Inter Display';font-weight:800}}
.cover h1{{position:absolute;left:92px;top:252px;width:900px;font-size:SZpx;letter-spacing:-2.6px;line-height:LHpx}}
.sub{{font-family:'Inter';font-weight:400;font-size:41px;line-height:58px;color:{MUTED};margin-top:30px;letter-spacing:-.2px}}
.hand{{font-family:'Caveat Brush';font-size:62px;color:{GREEN};margin-top:30px;line-height:68px}}
.by{{position:absolute;left:92px;bottom:140px;display:flex;align-items:center;gap:32px}}
.by img{{width:340px;height:272px;object-fit:cover;border-radius:26px;border:5px solid #fff;box-shadow:0 6px 22px rgba(0,0,0,.14)}}
.by .nm{{font-family:'Inter Display';font-weight:800;font-size:42px;letter-spacing:-.6px}}
.by .rl{{font-size:30px;color:{MUTED};margin-top:8px;line-height:40px}}
.foot{{position:absolute;left:92px;right:92px;bottom:56px;border-top:2px solid rgb(226,222,212);padding-top:22px;display:flex;justify-content:space-between;font-size:26px;color:{MUTED}}}
.foot b{{color:{GREEN};font-weight:700}}
.inner h1{{position:absolute;left:92px;top:152px;width:896px;font-size:H1px;letter-spacing:-1.2px;line-height:HLpx}}
.wrap{{position:absolute;left:92px;width:896px}}
.p{{font-size:FSpx;line-height:FLpx;color:{MUTED};margin-bottom:26px}}
.p b{{color:{INK};font-weight:700}}
.it{{display:flex;gap:25px;margin-bottom:GAPpx}}
.n{{flex:none;width:54px;height:54px;border-radius:13px;background:{GREEN};color:#fff;font-weight:700;font-size:28px;display:flex;align-items:center;justify-content:center}}
.n.w{{background:{RED}}}
.n.l{{background:#fff;color:{INK};border:2px solid rgb(210,206,196)}}
.n.ok{{background:{GREEN};color:#fff;border:0}}
.t{{font-size:FSpx;line-height:FLpx;padding-top:1px}}
.t b{{font-weight:700}}
.dx{{background:{TINT};border-radius:20px;padding:26px 30px 28px;margin-bottom:32px}}
.lab{{font-size:22px;font-weight:700;letter-spacing:3px;color:{GREEN}}}
.dx .lab{{margin-bottom:10px}}
.dx .name{{font-family:'Inter Display';font-weight:800;font-size:42px;letter-spacing:-.8px;line-height:50px;margin-bottom:8px}}
.dx .txt{{font-size:FSpx;line-height:FLpx}}
.inner .note{{font-size:NTpx;line-height:NLpx}}
.chips{{display:flex;flex-wrap:wrap;gap:12px 12px;margin-bottom:26px}}
.chip{{background:#fff;border:2px solid rgb(226,222,212);border-radius:999px;padding:CPpx;font-size:CHpx;font-weight:600}}
.chip.g{{background:{TINT};border-color:{TINT}}}
.sec{{margin:8px 0 12px}}
.src{{font-size:SFpx;line-height:SLpx;color:{MUTED};padding-left:26px;position:relative;margin-bottom:9px}}
.src:before{{content:'';position:absolute;left:4px;top:SDpx;width:8px;height:8px;border-radius:50%;background:{MUTED}}}
.fr{{background:{TINT};border-radius:20px;padding:22px 28px 24px;margin-top:22px}}
.fr .lab{{margin-bottom:8px}}
.fr .txt{{font-size:28px;line-height:40px}}
.note{{font-size:26px;line-height:38px;font-weight:600;margin-top:20px}}
.share{{position:absolute;left:92px;bottom:150px;font-family:'Caveat Brush';font-size:54px;color:{GREEN}}}
.quote{{font-family:'Inter Display';font-weight:800;font-size:QZpx;line-height:QLpx;letter-spacing:-1.6px}}
.quote em{{font-style:normal;color:{GREEN}}}
/* full-photo cover */
.photo{{position:absolute;inset:0;background-size:cover;background-position:center}}
.shade{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.34) 0%,rgba(0,0,0,0) 17%,rgba(0,0,0,0) 46%,rgba(12,22,17,.80) 70%,rgba(12,22,17,.95) 100%)}}
.pc .chipw{{position:absolute;left:72px;top:68px;background:{BG};border-radius:18px;padding:12px 22px 12px 14px;display:flex;align-items:center}}
.pc .chipw img{{height:50px;display:block}}
.pc .date{{color:#fff;top:92px;text-shadow:0 1px 8px rgba(0,0,0,.5)}}
.pcbox{{position:absolute;left:92px;right:80px;bottom:124px}}
.pc .kick{{position:static;color:rgb(160,226,190);margin-bottom:18px}}
.pc h1{{color:#fff;font-size:SZpx;letter-spacing:-2.4px;line-height:LHpx;margin-bottom:26px}}
.pc .who{{color:rgba(255,255,255,.88);font-size:30px}}
.pc .who b{{color:#fff;font-weight:700}}
.pc .foot{{border-top-color:rgba(255,255,255,.28);color:rgba(255,255,255,.8)}}
.pc .foot b{{color:rgb(160,226,190)}}
"""


def md(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    return re.sub(r'__(.+?)__', r'<em>\1</em>', s)


def items_html(items):
    out, k = '', 0
    for it in items:
        if it.startswith('!'):
            out += f'<div class="it"><div class="n w">!</div><div class="t">{md(it[1:].strip())}</div></div>'
        elif re.match(r'^[A-E][\)\*] ', it):
            ok = it[1] == '*'
            out += f'<div class="it"><div class="n l{" ok" if ok else ""}">{it[0]}</div><div class="t">{md(it[3:])}</div></div>'
        else:
            k += 1
            out += f'<div class="it"><div class="n">{k}</div><div class="t">{md(it)}</div></div>'
    return out


def build(s, idx, total, date):
    t = s['type']
    fs = s.get('fs', 33)
    css = (CSS.replace('FSpx', f'{fs}px').replace('FLpx', f'{round(fs*1.42)}px').replace('GAPpx', f'{s.get("gap", 20)}px')
           .replace('SFpx', f'{s.get("sf", 26)}px').replace('SLpx', f'{round(s.get("sf", 26)*1.45)}px').replace('SDpx', f'{round(s.get("sf", 26)*.62)}px')
           .replace('SZpx', f'{s.get("size", 92)}px').replace('LHpx', f'{round(s.get("size", 92)*.98)}px')
           .replace('H1px', f'{s.get("h1", 62)}px').replace('HLpx', f'{round(s.get("h1", 62)*1.16)}px')
           .replace('QZpx', f'{s.get("qsize", 66)}px').replace('QLpx', f'{round(s.get("qsize", 66)*1.14)}px')
           .replace('NTpx', f'{s.get("notefs", 26)}px').replace('NLpx', f'{round(s.get("notefs", 26)*1.45)}px').replace('CHpx', f'{s.get("chip", 30)}px').replace('CPpx', f'{round(s.get("chip", 30)*.36)}px {round(s.get("chip", 30)*.74)}px'))
    foot = f'<div class="foot"><span>{idx:02d} / {total:02d}</span><b>{"Swipe →" if idx < total else "macprep.org"}</b></div>'
    head = f'<img class="logo" src="{LOGO}"><div class="date">{date}</div>'
    if t == 'photocover':
        body = (f'<div class="photo" style="background-image:url({cover_uri(s["photo"])})"></div><div class="shade"></div>'
                f'<div class="chipw"><img src="{LOGO}"></div><div class="date">{date}</div>'
                f'<div class="pcbox"><div class="kick">{md(s.get("kicker", "FROM JAKE"))}</div><h1>{md(s["title"])}</h1>'
                f'<div class="who"><b>Jake Karel, CAA</b> · Practicing CAA · founder of MACPrep</div></div>{foot}')
        return f'<html><head><style>{css}</style></head><body class="pc">{body}</body></html>'
    if t == 'cover':
        extra = ''
        if s.get('sub'):
            extra += f'<div class="sub">{md(s["sub"])}</div>'
        if s.get('hand'):
            extra += f'<div class="hand">{md(s["hand"])}</div>'
        body = (f'{head}<div class="kick">{md(s["kicker"])}</div><h1>{md(s["title"])}{extra}</h1>'
                f'<div class="by"><img src="{byline_uri(s["photo"])}"><div><div class="nm">Jake Karel, CAA</div>'
                f'<div class="rl">Practicing CAA<br>founder of MACPrep</div></div></div>{foot}')
        return f'<html><head><style>{css}</style></head><body class="cover">{body}</body></html>'
    title = f'<h1>{md(s["title"])}</h1>' if s.get('title') else ''
    top = s.get('top', 262 if s.get('title') else 190)
    if t == 'text':
        inner = ''.join(f'<div class="p">{md(p)}</div>' for p in s['paras'])
    elif t == 'quote':
        inner = f'<div class="quote">{md(s["quote"])}</div>' + ''.join(f'<div class="p" style="margin-top:34px">{md(p)}</div>' for p in s.get('paras', []))
    elif t == 'list':
        inner = (f'<div class="p">{md(s["lead"])}</div>' if s.get('lead') else '') + items_html(s['items'])
        if s.get('note'):
            inner += f'<div class="note">{md(s["note"])}</div>'
    elif t == 'chips':
        inner = ''
        for g in s['groups']:
            inner += f'<div class="lab sec">{md(g["label"])}</div>'
            if g.get('chips'):
                inner += '<div class="chips">' + ''.join(f'<span class="chip{" g" if g.get("tint") else ""}">{md(c)}</span>' for c in g['chips']) + '</div>'
            if g.get('text'):
                inner += f'<div class="p" style="margin-top:-6px">{md(g["text"])}</div>'
    elif t == 'case5':
        d = s['dx']
        inner = (f'<div class="dx"><div class="lab">{md(d["label"])}</div><div class="name">{md(d["name"])}</div>'
                 f'<div class="txt">{md(d["text"])}</div></div>' + items_html(s['items']))
    elif t == 'sources':
        inner = f'<div class="p">{md(s["lead"])}</div>' if s.get('lead') else ''
        for g in s['groups']:
            inner += f'<div class="lab sec">{md(g["label"])}</div>' + ''.join(f'<div class="src">{md(x)}</div>' for x in g['items'])
        if s.get('further'):
            inner += f'<div class="fr"><div class="lab">FURTHER READING</div><div class="txt">{md(s["further"])}</div></div>'
        if s.get('note'):
            inner += f'<div class="note">{md(s["note"])}</div>'
    else:
        raise ValueError(t)
    share = f'<div class="share">{md(s["share"])}</div>' if s.get('share') else ''
    limit = 1120 if s.get('share') else 1215
    style = f'top:{top}px'
    if s.get('center'):
        style += f';height:{limit - top}px;display:flex;flex-direction:column;justify-content:center'
    body = f'{head}{title}<div class="wrap" style="{style}"><div>{inner}</div><div id="end"></div></div>{share}{foot}'
    return f'<html><head><style>{css}</style></head><body class="inner">{body}</body></html>'


def main(only=None):
    posts = json.load(open(f'{HERE}/specs_dec.json'))
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={'width': 1080, 'height': 1350})
        for post in posts:
            if only and post['slug'] not in only:
                continue
            n = len(post['slides'])
            for i, s in enumerate(post['slides'], 1):
                pg.set_content(build(s, i, n, post['date']))
                pg.wait_for_timeout(200)
                name = f'{post["slug"]}-{i:02d}.png'
                pg.screenshot(path=f'{OUT}/{name}')
                end = pg.evaluate("(document.getElementById('end')||{getBoundingClientRect:()=>({top:0})}).getBoundingClientRect().top")
                limit = 1130 if s.get('share') else 1225
                over = pg.evaluate("document.documentElement.scrollWidth > 1080")
                print(f'{name}: content bottom {round(end)} / limit {limit} -> {"OK" if end < limit and not over else "OVERFLOW"}')
        b.close()


if __name__ == '__main__':
    main(sys.argv[1:] or None)
