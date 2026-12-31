"""draw.py FOLDER: reads FOLDER/SPEC.json and its tables, draws FOLDER/2_PICTURE_1.png. Every bar is a number out of a table, none is typed here."""
import csv, functools, hashlib, html, json, re, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont
csv.field_size_limit(10 ** 8)
FONTS = Path(__file__).resolve().parent.parent / 'fonts'
PAPER, INK, INK2, MUTED, LINE, ACC, ACCT, YELLOW = ('#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#c96442', '#9a3e20', (255, 226, 122))
W, M, CW, TALL = (2000, 90, 1820, 1.25)
SMALL = 47
READ = 66

class Bad(Exception):
    pass

@functools.lru_cache(256)
def font(name, size, *axes):
    f = ImageFont.truetype(str(FONTS / name), size)
    f.set_variation_by_axes(list(axes))
    return f

def inter(size, weight=400):
    return font('inter.woff2', size, min(32, max(14, size)), weight)

def serif(size, weight=650):
    return font('newsreader.woff2', size, weight, 72)

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def norm(s):
    for a, b in (('’', "'"), ('‘', "'"), ('“', '"'), ('”', '"'), ('\xa0', ' '), ('ﬁ', 'fi'), ('ﬂ', 'fl'), ('‑', '-'), ('\xad', '')):
        s = s.replace(a, b)
    return re.sub('[\u202a-\u202e\u200b]', '', s)

def table(p):
    return list(csv.DictReader(open(p, encoding='utf-8-sig', newline=''), delimiter='\t' if str(p).endswith('.tsv') else ','))

def number(s):
    s = str(s).strip()
    neg = s.startswith(('-', '(', '−'))
    s = re.sub('[^\\d.]', '', s)
    if not re.fullmatch('\\d+(\\.\\d*)?|\\.\\d+', s):
        raise Bad(f'no number: {s!r}')
    return -float(s) if neg else float(s)

def pick(d, k, default):
    if isinstance(k, (int, float)):
        return float(k)
    rows = [r for r in table(Path(d) / (k.get('file') or default)) if all((str(r.get(c, '')).strip() == str(v) for c, v in (k.get('where') or {}).items()))]
    do = k.get('do', 'one')
    if do == 'count':
        return float(len(rows))
    if not rows or (do == 'one' and len(rows) != 1):
        raise Bad(f'{len(rows)} rows of the table fit {json.dumps(k, ensure_ascii=False)}')
    return sum((number(r[k['column']]) for r in rows))

def lines(text, f, width):
    L = wrap(text, f, width)
    lo, hi = (width * 0.5, width)
    if len(L) > 1 and '\n' not in text:
        for _ in range(10):
            mid = (lo + hi) / 2
            try:
                q = wrap(text, f, mid)
            except Bad:
                lo = mid
                continue
            if len(q) <= len(L):
                hi = mid
                L = q
            else:
                lo = mid
    return L

def wrap(text, f, width):
    out = []
    for para in text.split('\n'):
        cur = ''
        for w in para.split():
            t = (cur + ' ' + w).strip()
            if f.getlength(t) <= width:
                cur = t
            else:
                out.append(cur)
                cur = w
        out.append(cur)
    wide = max((f.getlength(l) for l in out))
    if wide > width:
        raise Bad(f'a word is wider than the picture: {max(out, key=len)[:60]}')
    return out

@functools.lru_cache(8)
def pdf_page(f, n, dpi, print_):
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(['pdftoppm', '-r', str(dpi), '-f', n, '-l', n, '-singlefile', f, t + '/p'], check=True, stderr=subprocess.DEVNULL)
        im = Image.open(t + '/p.ppm').convert('RGB')
        im.load()
    raw = subprocess.run(['pdftotext', '-bbox', '-f', n, '-l', n, f, '-'], check=True, capture_output=True, text=True).stdout
    k = dpi / 72
    return (im, [(norm(html.unescape(m[5])), *(float(v) * k for v in m.groups()[:4])) for m in re.finditer('<word xMin="([\\d.-]+)" yMin="([\\d.-]+)" xMax="([\\d.-]+)" yMax="([\\d.-]+)">(.*?)</word>', raw)])

def page(d, s):
    f = Path(d) / s['file']
    ext = f.suffix.lower()
    if ext == '.pdf':
        im, ws = pdf_page(str(f.resolve()) if not f.is_symlink() else str(f), str(int(s['page'])), int(s.get('dpi', 400)), sha(f))
        return (im.copy(), ws)
    if ext in ('.html', '.htm'):
        j = Path(str(f) + '.shot.json')
        if not j.is_file():
            raise Bad(f"{s['file']}: a web page needs its shot first (shoot.py)")
        q = json.loads(j.read_text(encoding='utf-8'))
        if q['html_sha256'] != sha(f):
            raise Bad(f"{s['file']}: the shot was taken of another version of the page")
        return (Image.open(str(f) + '.shot.png').convert('RGB'), [(norm(w[0]), *w[1:]) for w in q['words']])
    if ext in ('.png', '.jpg', '.jpeg'):
        return (Image.open(f).convert('RGB'), None)
    raise Bad(f"{s['file']}: .pdf, .html, .png or .jpg")

def find(ws, phrase, nth=None):
    want = norm(phrase).split()
    n = len(want)
    hit = []
    for i in range(len(ws) - n + 1):
        got = [w[0] for w in ws[i:i + n]]
        if got == want or (got[1:-1] == want[1:-1] and (n > 1 and got[0].endswith(want[0]) and got[-1].startswith(want[-1]) and (len(got[0]) - len(want[0]) <= 2) and (len(got[-1]) - len(want[-1]) <= 4) or (n == 1 and re.sub('^\\W+|\\W+$', '', got[0]) == want[0]))):
            hit.append(ws[i:i + n])
    if nth is None and len(hit) != 1 or (nth is not None and nth >= len(hit)):
        raise Bad(f'{len(hit)} times on the page: {phrase[:90]!r}')
    return hit[nth or 0]

def rows(ws):
    out = [[ws[0]]]
    for w in ws[1:]:
        if abs(w[2] - out[-1][-1][2]) < (w[4] - w[2]) * 0.5 and w[1] >= out[-1][-1][1]:
            out[-1].append(w)
        else:
            out.append([w])
    return out

def mark(im, boxes):
    lay = Image.new('RGB', im.size, 'white')
    d = ImageDraw.Draw(lay)
    for b in boxes:
        d.rectangle([round(v) for v in b], fill=YELLOW)
    return ImageChops.multiply(im, lay)

def band(r):
    h = r[0][4] - r[0][2]
    return [r[0][1] - h * 0.15, min((w[2] for w in r)), r[-1][3] + h * 0.15, max((w[4] for w in r))]
END = re.compile('[.!?:;]["\')\\]]*(?:\\[?\\d{1,3}\\]?)?$')

def whole(ws, A, Z, h):
    i, j = (ws.index(A[0]), ws.index(Z[-1]))
    p = ws[i - 1] if i else None
    q = ws[j + 1] if j + 1 < len(ws) else None
    gap = lambda a, b: b[2] - a[4] > h * 0.75 or b[2] < a[2] - h or (abs(b[4] - b[2] - (a[4] - a[2])) > h * 0.25 and b[2] > a[4] - h * 0.3)
    return (bool(re.match('["\'(\\[]*[A-Z0-9]', A[0][0])) and (p is None or bool(END.search(p[0])) or gap(p, A[0]) or (not re.search('[A-Za-z]{2}', p[0]))), bool(END.search(Z[-1][0])) or q is None or gap(Z[-1], q))

def shaved(c, h):
    g = c.convert('L')
    w, t = g.size
    dark = max(60, g.resize((1, 1), Image.BOX).getpixel((0, 0)) * 0.55)
    out = []
    for name, box in (('above', (0, 0, w, 1)), ('below', (0, t - 1, w, t)), ('left', (0, 0, 1, t)), ('right', (w - 1, 0, w, t))):
        run = 0
        runs = []
        for v in list(g.crop(box).get_flattened_data() if hasattr(g, 'get_flattened_data') else g.crop(box).getdata()) + [255]:
            if v < dark:
                run += 1
            elif run:
                runs.append(run)
                run = 0
        if any((x < h * 2 for x in runs)):
            out.append(name)
    return out

def enlarge(im, ws, letter, width):
    h0 = sorted((w[4] - w[2] for w in ws))[len(ws) // 2]
    k = letter / h0
    gap = letter * 0.24
    L, cur, x = ([], [], 0)
    for w in ws:
        ww = (w[3] - w[1]) * k
        if ww > width:
            raise Bad(f'one word is too wide to enlarge: {w[0]}')
        if cur and x + gap + ww > width:
            L.append(cur)
            cur, x = ([], 0)
        cur.append(w)
        x += ww + (gap if x else 0)
    L.append(cur)
    lh = letter * 1.22
    out = Image.new('RGB', (width, round(lh * len(L))), 'white')
    boxes = []
    for i, l in enumerate(L):
        x = 8.0
        y = lh * i + (lh - letter) / 2
        e = h0 * 0.1
        for w in l:
            c = im.crop([round(w[1] - e / 2), round(w[2]), round(w[3] + e / 2), round(w[4])])
            more = 0
            while more < h0 * 0.12 and set(shaved(c, h0)) & {'above', 'below'}:
                more += max(1, round(h0 * 0.03))
                c = im.crop([round(w[1] - e / 2), round(w[2] - more), round(w[3] + e / 2), round(w[4] + more)])
            c = c.resize((max(1, round(c.width * k)), max(1, round(c.height * k))), Image.LANCZOS)
            px, py = (round(x - e / 2 * k), round(y - more * k))
            out.paste(ImageChops.darker(out.crop((px, py, px + c.width, py + c.height)), c), (px, py))
            end = x + (w[3] - w[1]) * k
            x = end + gap
        boxes.append([0, lh * i + 3, end + 8, lh * (i + 1) - 3])
    return mark(out, boxes)

def cut(d, p, c, im, ws):
    if ws is None:
        if not c.get('words') or not c.get('marks') or (not str(c.get('seen', '')).strip()):
            raise Bad('a cut of a scan needs box, marks, words and seen (every word in the box)')
        m = mark(im, c['marks']).crop([round(v) for v in c['box']])
        return dict(im=m, ws=None, h=min((b[3] - b[1] for b in c['marks'])), seen=c['seen'], marks=c['words'], scan=(im, c['marks']), whole=(bool(re.match('\\W*[A-Z0-9]', c['seen'])), bool(END.search(norm(c['seen']).strip()))), shaved=shaved(im.crop([round(v) for v in c['box']]), 20), part=c.get('part', ''))
    if c.get('within'):
        a, b = c['within']
        ws = [w for w in ws if a * im.width <= w[1] and w[3] <= b * im.width]
    A, Z = (find(ws, c['from'], c.get('nth')), find(ws, c['to'], c.get('nth_to', c.get('nth'))))
    y0, y1 = (min((w[2] for w in rows(A)[0])), max((w[4] for w in rows(Z)[-1])))
    if y1 <= y0:
        raise Bad(f"the passage ends above its beginning: {c['to'][:60]!r}")
    body = [w for w in ws if (w[2] + w[4]) / 2 > y0 and (w[2] + w[4]) / 2 < y1]
    edge = [w for w in body if w in rows(body)[0] and w[3] <= A[0][1] or (w in rows(body)[-1] and w[1] >= Z[-1][3])]
    h0 = sorted((w[4] - w[2] for w in body))[len(body) // 2]
    two = whole(ws, A, Z, h0)
    im = im.copy()
    q = ImageDraw.Draw(im)
    paper = im.crop([round(v) for v in (min((w[1] for w in body)), y0, max((w[3] for w in body)), y1)]).quantize(4).convert('RGB').getcolors(1 << 20)
    paper = max(paper)[1]
    e = h0 * 0.12
    for w in edge:
        q.rectangle([round(v) for v in (w[1] - e, w[2] - e, w[3] + e, w[4] + e)], fill=paper)
    body = [w for w in body if w not in edge]
    x0, x1 = (min((w[1] for w in body)), max((w[3] for w in body)))
    for w in ws:
        if w[3] < x0 - 2 * h0 or w[1] > x1 + 2 * h0:
            continue
        if w[4] <= y0 + h0 * 0.4 and w[4] > y0 - h0:
            q.rectangle([round(v) for v in (w[1] - e, w[2] - e, w[3] + e, min(w[4] + e, y0 + h0 * 0.06))], fill=paper)
        if w[2] >= y1 - h0 * 0.4 and w[2] < y1 + h0:
            q.rectangle([round(v) for v in (w[1] - e, max(w[2] - e, y1 - h0 * 0.06), w[3] + e, w[4] + e)], fill=paper)
    h = sorted((w[4] - w[2] for w in body))[len(body) // 2]
    got = []
    for m in c['mark']:
        g = find(body, m, c.get('nth_mark'))
        got.append(g)
    if c.get('cover'):
        im = im.copy()
        q = ImageDraw.Draw(im)
        for m in c['cover']:
            for r in rows((g := find(body, m))):
                q.rectangle(band(r), fill='#c9c5ba')
            body = [w for w in body if w not in g]
    m = mark(im, [band(r) for g in got for r in rows(g)])
    x0, x1 = (min((w[1] for w in body)), max((w[3] for w in body)))
    top = max([w[4] for w in ws if w[4] <= y0 + h * 0.3 and w[3] > x0 and (w[1] < x1)] or [0])
    low = min([w[2] for w in ws if w[2] >= y1 - h * 0.3 and w[3] > x0 and (w[1] < x1)] or [im.height])
    box = [max(0, x0 - h), max(0, min(y0, max(y0 - h * 0.35, top))), min(im.width, x1 + h), min(im.height, max(y1, min(y1 + h * 0.35, low)))]
    return dict(im=m.crop([round(v) for v in box]), ws=got, h=min((w[4] - w[2] for g in got for w in g)), seen=' '.join((w[0] for w in body)), marks=c['mark'], page=im, whole=two, shaved=shaved(im.crop([round(v) for v in box]), h), part=c.get('part', ''))

class Card:

    def __init__(s):
        s.im = Image.new('RGB', (W, 9000), PAPER)
        s.d = ImageDraw.Draw(s.im)
        s.y = 78
        s.said = []

    def text(s, role, t, f, fill=INK, lh=1.25):
        if f.size < SMALL:
            raise Bad(f'{role}: letters of {f.size} px, at least {SMALL}')
        s.said.append([role, t, f.size])
        for l in lines(t, f, CW):
            s.d.text((M, s.y), l, font=f, fill=fill)
            s.y += round(f.size * lh)

    def rule(s, fill=LINE, h=4):
        s.d.rectangle([M, s.y, W - M, s.y + h - 1], fill=fill)
        s.y += h

    def panel(s, im, bar=False, pad=30):
        w = CW - 2 * pad - (24 if bar else 0)
        im = im if im.width == w else im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        h = im.height + 2 * pad
        s.d.rectangle([M, s.y, W - M, s.y + h], fill=im.getpixel((2, 2)) if not bar else 'white', outline=LINE, width=4)
        if bar:
            s.d.rectangle([M, s.y, M + 13, s.y + h], fill=ACC)
        s.im.paste(im, (M + pad + (24 if bar else 0), s.y + pad))
        s.y += h

    def done(s, low=66):
        h = s.y + low
        if h > TALL * W:
            raise Bad(f'{h / W:.2f} times as tall as wide, at most {TALL}: a shorter passage or fewer rows')
        return s.im.crop((0, 0, W, h))

def draw_page(d, p):
    im, ws = page(d, p['source'])
    C = [cut(d, p, c, im, ws) for c in p['cuts']]
    if not C:
        raise Bad('no cut')
    for letter in (112, 100, 88, 76):
        c = Card()
        c.text('top', p['top'], inter(60, 600), INK2, 1.2)
        c.y += 14
        c.rule()
        c.y += 40
        small = []
        for q in C:
            c.panel(q['im'])
            k = (CW - 60) / q['im'].width
            h = q['h'] * k
            c.y += 26
            if h < READ:
                if q['ws'] is None:
                    big = [q['scan'][0].crop([round(v) for v in b]) for b in q['scan'][1]]
                    big = [mark(b, [[0, 0, b.width, b.height]]) for b in big]
                    w = CW - 84
                    f = min(letter / min((b.height for b in big)), w / max((b.width for b in big)))
                    h = min((b.height for b in big)) * f
                    o = Image.new('RGB', (w, sum((round(b.height * f) + 14 for b in big))), 'white')
                    y = 0
                if q['ws'] is None:
                    for b in big:
                        b = b.resize((round(b.width * f), round(b.height * f)), Image.LANCZOS)
                        o.paste(b, (0, y))
                        y += b.height + 14
                    c.panel(o, bar=True)
                else:
                    c.panel(enlarge(q['page'], [w for g in q['ws'] for w in g], letter, CW - 84), bar=True)
                    h = letter
                c.y += 26
            small.append(h)
        c.y += 22
        c.text('below', p['below'], serif(84), INK, 1.1)
        if p.get('foot'):
            c.y += 14
            c.text('foot', p['foot'], inter(48), MUTED, 1.35)
        try:
            out = c.done()
            break
        except Bad as e:
            last = e
    else:
        raise last
    return (out, c.said, dict(line=round(min(small), 1), seen=[q['seen'] for q in C], marks=[m for q in C for m in q['marks']], cuts=[dict(whole=q['whole'], shaved=q['shaved'], part=q['part'], seen=q['seen'], marks=q['marks']) for q in C]))

def draw_bars(d, p):
    s = p['source']
    V = [None if isinstance(r['value'], dict) and r['value'].get('rest') else pick(d, r['value'], s['file']) for r in p['rows']]
    if None in V:
        if V.count(None) > 1 or p.get('whole') is None:
            raise Bad('rest: one row, and only with whole')
        V[V.index(None)] = pick(d, p['whole'], s['file']) - sum((v for v in V if v is not None))
    if not 2 <= len(V) <= 14:
        raise Bad(f'{len(V)} rows, 2 to 14')
    if min(V) < 0:
        raise Bad('a bar below zero')
    if p.get('whole') is not None and abs(sum(V) - pick(d, p['whole'], s['file'])) > 0.5:
        raise Bad(f"the rows add up to {sum(V):,.0f}, the whole is {pick(d, p['whole'], s['file']):,.0f}")
    for bh, step, lab in ((74, 34, 54), (56, 24, 50), (44, 16, 48)):
        c = Card()
        c.text('top', p['top'], serif(104), INK, 1.08)
        c.y += 16
        c.text('below', p['below'], inter(50), INK2, 1.3)
        c.y += 24
        c.rule()
        c.y += 28
        fv = inter(lab + 4, 700)
        room = max((fv.getlength(r['shown']) for r in p['rows'])) + 30
        for r, v in zip(p['rows'], V):
            on = bool(r.get('point'))
            c.text('label', r['label'], inter(lab, 600 if on else 500), ACCT if on else INK, 1.25)
            w = max(4, (CW - room) * v / max(max(V), 1e-09))
            c.y += 4
            c.d.rectangle([M, c.y, M + w, c.y + bh], fill=ACC if on else INK2)
            c.d.text((M + w + 22, c.y + bh / 2), r['shown'], font=fv, fill=INK, anchor='lm')
            c.said.append(['value', r['shown'], fv.size])
            c.y += bh + step
        c.rule()
        c.y += 22
        c.text('foot', p['foot'], inter(48), MUTED, 1.32)
        try:
            return (c.done(), c.said, dict(line=None, seen=[], marks=[], values=V))
        except Bad as e:
            last = e
    raise last

def draw(d, p):
    if p.get('kind') not in ('page', 'bars'):
        raise Bad(f"kind {p.get('kind')!r}: page or bars")
    for k in ('top', 'below'):
        if not str(p.get(k, '')).strip():
            raise Bad(f'{k} is missing')
    return (draw_page if p['kind'] == 'page' else draw_bars)(d, p)

def spec(d):
    return json.loads((Path(d) / 'SPEC.json').read_text(encoding='utf-8'))

def main(d):
    d = Path(d)
    S = spec(d)
    files = {}
    E = []
    bad = 0
    for p in S['pictures']:
        n = int(p['n'])
        try:
            im, said, info = draw(d, p)
        except (Bad, KeyError, subprocess.CalledProcessError, OSError) as e:
            print(f'PICTURE {n}: NOT DRAWN, {type(e).__name__}: {e}')
            bad = 1
            continue
        f = f'2_PICTURE_{n}.png'
        im.save(d / f)
        im.resize((390, round(im.height * 390 / W)), Image.LANCZOS).save(d / f'look_390_{n}.png')
        files[f] = sha(d / f)
        s = p['source']
        E += [[n, r, t, z, s.get('address', ''), s['file'], s.get('page', '')] for r, t, z in said] + [[n, 'marked on the page', m, '', s.get('address', ''), s['file'], s.get('page', '')] for m in info['marks']]
        print(f'PICTURE {n}: {f}, {W} by {im.height}, {im.height / W:.2f} times as tall as wide' + (f", marked line {info['line'] * 390 / W:.1f} px on a phone" if info['line'] else ''))
    (d / 'ELEMENTS.tsv').write_text('\n'.join(('\t'.join((re.sub('\\s+', ' ', str(c)) for c in r)) for r in [['picture', 'role', 'words', 'letter_px_of_2000', 'address', 'file', 'page']] + E)) + '\n', encoding='utf-8')
    (d / 'STRIP.json').write_text(json.dumps(dict(post=S['post'], folder=S.get('folder', ''), pictures=files, spec_sha256=sha(d / 'SPEC.json')), indent=1) + '\n')
    return bad
if __name__ == '__main__':
    if len(sys.argv) != 2 or sys.argv[1].startswith('-'):
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
