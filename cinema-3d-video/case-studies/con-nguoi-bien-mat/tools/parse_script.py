"""Script markdown -> tools/lines.json for build_shots.py.

python3 tools/parse_script.py script.md tools/lines.json

One line per spoken row. A '> Hình' row is a storyboard note: it opens a new 'grp' and its text goes to 'hints'
(build_shots.py ignores both; its PLAN sets the real shot groups). Headings '## MỞ ĐẦU – …', '## CHƯƠNG n – …',
'## KẾT – …' (upper case, then '–' or '-') start chapters; rows before the first one are dropped. 'text' keeps digits
and names (captions); 'say' is what the voice reads: names respelled, digits as words. Decimals are never read as
'phẩy': any decimal, time or symbol left in 'say' is listed under FIX and the script exits 1; rewrite those lines in
SAY or round them.
"""
import json, os, re, sys

CHAP = []
NAMES = [('Chernobyl', 'Chéc-nô-bưn'), ('Pripyat', 'Pri-pi-át'), ('New York', 'Niu Oóc'), ('Angkor', 'Ăng-co'), ('Voyager', 'Voi-a-giơ'), ('Ta Prohm', 'Ta Prôm'), ('kilomet vuông', 'ki-lô-mét vuông'), ('kilomet', 'ki-lô-mét'), ('km²', 'ki-lô-mét vuông'),
         ('km', 'ki-lô-mét'), ('°C', 'độ C'), ('CO₂', 'xê ô hai'), ('CO2', 'xê ô hai')]
SAY = {}
DISP = {}
THOUSAND = 'nghìn'
HEAD = r'## (MỞ ĐẦU|CHƯƠNG \d+|KẾT)\s*[–-]\s*(.+)'
FIX = re.compile(r'\d|\w:\w|[/×±≈~°²³&+=−₂]|(?:^|\s)-(?=\w)')
U = 'không một hai ba bốn năm sáu bảy tám chín'.split()


def two(n):
    if n < 10:
        return U[n]
    t, u = divmod(n, 10)
    tail = '' if u == 0 else ' ' + ('lăm' if u == 5 else 'mốt' if u == 1 and t > 1 else 'tư' if u == 4 and t > 1 else U[u])
    return ('mười' if t == 1 else U[t] + ' mươi') + tail


def three(n, full=False):
    h, r = divmod(n, 100)
    if h == 0 and not full:
        return two(r)
    head = U[h] + ' trăm'
    return head if r == 0 else f"{head} {'lẻ ' + U[r] if r < 10 else two(r)}"


def below(n, full):
    out = []
    for size, name in ((10 ** 6, 'triệu'), (1000, THOUSAND), (1, '')):
        g, n = divmod(n, size)
        if g:
            out.append(f'{three(g, full or bool(out))} {name}'.strip())
    return ' '.join(out)


def words(n):
    if n == 0:
        return U[0]
    q, r = divmod(n, 10 ** 9)
    if q:
        return words(q) + ' tỷ' + ('' if r == 0 else ' ' + below(r, True))
    return below(n, False)


def respell(a, b, t):
    cap = a[:1].islower()
    pat = '(?:' + re.escape(a) + '|' + re.escape(a[0].upper() + a[1:]) + ')' if cap else re.escape(a)

    def rep(m):
        out = b[0].upper() + b[1:] if cap and m[0][0].isupper() else b
        return (' ' if m.start() and m.string[m.start() - 1].isdigit() else '') + out
    return re.sub(r'(?<![^\W\d_])' + pat + r'(?![^\W\d_])', rep, t)


def spell(t):
    for a, b in NAMES:
        t = respell(a, b, t)
    keep = []

    def hold(m):
        keep.append(m[0])
        return f'\x00{chr(0xE000 + len(keep) - 1)}\x00'

    def num(m):
        s, a, b = m.string, m.start(), m.end()
        return (' ' if a and s[a - 1].isalpha() else '') + words(int(m[0])) + (' ' if b < len(s) and s[b].isalpha() else '')

    t = re.sub(r'(\d)\s*[–-]\s*(?=\d)', r'\1 đến ', t)
    t = re.sub(r'\d+(?:\.\d{3})*,\d+', hold, t)
    t = re.sub(r'(?<![\d.])\d{1,3}(?:\.\d{3})+(?![\d.])', lambda m: words(int(m[0].replace('.', ''))), t)
    t = re.sub(r'\d+\.\d+', hold, t)
    t = re.sub(r'\d+', num, t)
    t = re.sub(r'\s*%', ' phần trăm', t)
    return re.sub('\x00(.)\x00', lambda m: keep[ord(m[1]) - 0xE000], t)


def main(src, dst):
    lines, hints, heads, fix = [], {}, [], []
    grp, ci, gap, chap = -1, -1, 0, None
    for row in open(src, encoding='utf-8').read().splitlines():
        s = row.strip()
        if m := re.match(HEAD, s):
            ci += 1
            tail = m[2].strip().strip('*').strip()
            chap = CHAP[ci] if ci < len(CHAP) else (tail.capitalize() if tail.isupper() else tail)
            continue
        if re.match(r'>\s*Hình\b', s):
            grp += 1
            hints[grp] = s.split(':', 1)[1].strip() if ':' in s else ''
            continue
        if ci < 0 or not s or s.startswith(('#', '>', '|', '<!--')):
            continue
        if m := re.fullmatch(r'\[nghỉ\s*([\d.,]+)\s*s?\]', s):
            gap = round(float(m[1].replace(',', '.')) + 0.2, 2)
            continue
        if re.fullmatch(r'\[[^\]]*\]', s):
            continue
        emph = s.startswith(('**', '[nhấn mạnh]'))
        t = s.replace('[nhấn mạnh]', '')
        t = re.sub(r'\*\*(.+?)\*\*', r'\1', t).replace('**', '')
        t = re.sub(r'\s+', ' ', re.sub(r'\[[^\]]*\]', '', t)).strip()
        if not t:
            continue
        if grp < 0:
            grp = 0
            hints.setdefault(0, '')
        lid = f'h{len(lines) + 1:03d}'
        ln = {'id': lid, 'text': t, 'grp': grp}
        say = SAY.get(lid) or spell(t)
        if say != t:
            ln['say'] = say
        if lid in DISP:
            ln['disp'] = DISP[lid]
        if chap:
            ln['chapter'] = chap
            heads.append((lid, chap))
            chap = None
        if gap:
            ln['gap'] = gap
            gap = 0
        if emph:
            ln['emph'] = True
        if bad := FIX.findall(say):
            fix.append((lid, say, sorted(set(b.strip() for b in bad))))
        lines.append(ln)
    ids = {l['id'] for l in lines}
    for k in sorted(set(SAY) | set(DISP)):
        if k not in ids:
            print('! SAY/DISP id not in script:', k)
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    with open(dst, 'w', encoding='utf-8') as f:
        json.dump({'lines': lines, 'hints': hints}, f, ensure_ascii=False, indent=1)
    print(len(lines), 'lines,', grp + 1, 'groups,', sum(len(l.get('say', l['text'])) for l in lines), 'chars to voice')
    for lid, c in heads:
        print(f'  {lid}  {c}')
    if fix:
        print(f'FIX: {len(fix)} lines still have digits or symbols in say; add them to SAY or round them:')
        for lid, say, bad in fix:
            print(f'  {lid} {bad}: {say}')
        sys.exit(1)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
