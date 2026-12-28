"""Shot plan -> ep.json. Run from anywhere: python3 tools/build_shots.py

Fill PLAN only after the storyboard passes the director review (director_review.md).

PLAN maps a line id to the shots that start on that line, in order. A line without an entry keeps the picture of the
line before it: a group's shots are spread over all its lines by their weight 'w' (default 1). The first line needs
an entry.

  B(clip, ss=None, speed=, w=, xf=, tr=, **look)   real clip. 'mx43600' -> media/mixkit/mx43600_720.mp4, a CM alias
                                                   -> media/clips/<file>.mp4, anything else is a path from the episode.
                                                   ss=None centres the window in the clip.
  C(scene, mb=, shutter=, look={}, w=, **opt)      three.js phim3d/scenes/<scene>.js; opt goes to the scene
  D(base, cards=None, w=, **card)                  card(s) over a moving base: a B()/C() dict or a clip name
  A(blend, start=, samples=, ram=, look={})        Blender .blend, path from the episode
  title(base, text, kicker=None, **k), count(base, to, unit='', label='', **k)

look: focus [fx, fy], zoom (scalar or [z0, z1]), pan, flip, saturation, contrast, brightness, gamma, warm, vignette,
grain. Give every B shot its own look. Zoom at most 1.08, and only when the move has a reason (follow, reveal).

Cards: type count | title | compare | bars | line | steps
  count    to, from 0, run 1.6, pre, unit, plain, dec, size 132, label
  title    text, kicker
  compare  items [[label, value, unit?]], title, unit, plain, dec, run 1.4
  bars     items [[label, value]], title, hl (index or label, drawn red), unit, plain, dec, run 1.0
  line     points [[x, y]], ymin, ymax, title, unit, plain, dec, run
  steps    items [str], title, span
  any card color gold|white|red|cyan, delay 0.3, out True, t0/t1 (its window in the shot)
  count and title also take pos c|l|r|tl|bl|t|b (b and bl reach the captions: use c|l|r|t|tl); the other cards have
  fixed places; bars holds at most 7 items

This file owns lines, shots, music, sfx, quiet, labels and shorts: ep.json's copies are replaced on every run.
'at' takes a line id, a shot id or seconds.
  MUSIC   [{'file': 'bed.mp3', 'at': 'h001', 'gain': 0, 'off': 0, 'loop_from': 10, 'until': None, 'lead': 0, 'af': ''}]
          file from the audio library or audio/music; off/loop_from/until are seconds in the file; gain is dB
          against the normalised bed; the next entry cross-fades in
  SFX     [{'file': 'rain.mp3', 'at': 'h040', 'off': 0.5, 'ss': 0, 'len': 6, 'gain': -18, 'fi': 0, 'fo': 1.5}]
  QUIET   [['h050', 0.0, 2.5]]   music down to -60 dB from line h050 + 0 s, for 2.5 s
  LABELS  [{'line': 'h020', 'at': 0.1, 'kind': 'tl', 'a': 'Manaus, Brazil', 'b': '17/10/2023', 'hold': 4}]
          at is a fraction of the line; kind tl | bl | clock
  SHORTS  [{'title': '…', 'hook': '…', 'lines': [['h067', 'h074']], 'hint': 'Video đầy đủ ở Video liên quan'}]
  TWEAK   {'h040': {'hold': 1.2, 'tail': 0.4}}   per-line timing on top of lines.json
  DUCK    dB the music drops under speech (ep.json 'duck', default -11); None keeps ep.json's value
  XF      default cross-fade between shots in seconds (ep.json 'xf', default 0.5); None keeps ep.json's value
  SHORT_HEAD  series title: every Short gets the 'PHẦN n/N' layout, without its title/hook/hint; '' keeps ep.json's
PUBLISH merges: an empty value never erases what ep.json already has. Every other ep.json key is kept.
"""
import glob, json, os, re
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EP = os.path.join(ROOT, 'ep.json')
LINES = os.path.join(HERE, 'lines.json')
KEEP = ('text', 'say', 'disp', 'chapter', 'gap', 'hold', 'tail', 'tempo')
TOP = ('w', 'xf', 'tr', 'grade', 'on', 'pre', 'id')
TIMING = {'xf': 0, 'lead': 0.25, 'tail': 0.4,  # straight cuts, about .65 s between two lines
          # the final (python3 _kit/night.py <episode> --final): measured against 12-16 samples, no visible difference
          'w': 3840, 'h': 2160, 'final_ram': 12, 'final_samples': 8, 'final_overscan': False, 'final_shadow': 0.5, 'chunk': 90,
          'sets': {'phong': 'trong', 'thang': 'trong', 'cua': 'trong', 'loa': 'tram', 'bom': 'tram', 'bat': 'dat', 'bep09': 'bun', 'bep10': 'bun', 'san': 'pri'}}
DETAIL = {'clar': .26, 'sharp': .7, 'halo': .5, 'grain': .55}
# shots that came out soft: [times the f-number, times haze(), times the air], applied at render time by _kit/clear.py (no new build)
CLEAR = {'si01': [2.5, .6, .45], 'si02': [2, 1, 1], 'si03': [2, 1, 1], 'si05': [2, .7, .7], 'dat01': [2.5, 1, 1], 'bat01': [2, 1, 1], 'bat04': [2, 1, 1],
         'nga01': [2.8, .55, 1], 'loa01': [2.5, .6, .6], 'cau03': [2.5, .6, .6], 'ngo12': [2, .7, .7], 'bom02': [1.6, .7, .7]}
CM = {}


def _lift(s, kw, keys):
    for k in keys:
        if k in kw:
            s[k] = kw.pop(k)
    return s


def src(clip):
    if re.fullmatch(r'mx\d+', clip):
        return f'media/mixkit/{clip}.mp4'
    return f'media/clips/{CM[clip]}.mp4' if clip in CM else clip


def B(clip, ss=None, **look):
    s = {'kind': 'B', 'src': src(clip)}
    if ss is not None:
        s['ss'] = ss
    _lift(s, look, ('speed',) + TOP)
    if look:
        s['look'] = look
    return s


def C(scene, mb=None, shutter=None, look=None, **opt):
    s = _lift({'kind': 'C', 'scene': scene}, opt, TOP)
    s['opt'] = opt
    if mb:
        s['mb'] = mb
    if shutter:
        s['shutter'] = shutter
    if look:
        s['look'] = look
    return s


def D(base, cards=None, **card):
    s = _lift({'kind': 'D', 'base': base if isinstance(base, dict) else B(base)}, card, TOP)
    s['cards' if cards else 'card'] = cards or card
    return s


def A(blend, **k):
    return {'kind': 'A', 'blend': blend, **k}


def S(name, grade=None, fast=True, **k):
    """fast: the draft uses 6 samples (noisy in soft indoor shadows); the final ignores it"""
    return A(f'blender/out/{name}.blend', ram=k.pop('ram', 9), **({'fast': True} if fast else {}), **({'grade': grade} if grade else {}), **k)


def note(base, *notes, **k):
    """small labels with a thin line to the thing they name: (text, x, y, px, py, delay); fractions of the frame"""
    return D(base, cards=[dict(type='note', text=n[0], x=n[1], y=n[2], px=n[3], py=n[4], delay=n[5] if len(n) > 5 else .3, **k) for n in notes])


def title(base, text, kicker=None, **k):
    return D(base, type='title', text=text, **({'kicker': kicker} if kicker else {}), **k)


def count(base, to, unit='', label='', head='', **k):
    """head: words before the number ('pre' is taken by _lift, so it cannot be used for this)"""
    s = D(base, type='count', to=to, unit=unit, label=label, **k)
    if head:
        s['card']['pre'] = head
    return s


def name(s, taken):
    x = s.get('base', s)
    n = s.get('id') or os.path.splitext(os.path.basename(x.get('blend') or x.get('src') or x['scene']))[0]
    return next(n + k for k in [''] + list('bcdefgh') if n + k not in taken)


SAN = 'media/clips/wolf_elk_30.mp4'
G = lambda look, amount: {'look': look, 'amount': amount}
PLAN = {
    # NỒI CƠM NHẢY NÚT
    'h001': [S('bep02', 'dawn', fast=False), S('bep01', 'dawn', on='cái nồi cơm', fast=False)],
    'h002': [S('bep03', 'dawn')],
    'h003': [S('phong01', 'dawn', fast=False, fine=True)],
    'h004': [S('thang01', 'neutral', fast=False, look=dict(warm=.05, contrast=1.06)), S('thang02', 'neutral', on='tai', fast=False, look=dict(warm=.05, contrast=1.06))],
    'h005': [S('ngo01', 'dawn')],
    'h006': [count(S('pho01', 'dawn'), 0, '', 'người trên Trái Đất', **{'from': 8300000000}, delay='@Hơn tám tỷ', go='@biến mất',
                   run=1.3, color='white', t1='@Họ đi đâu+0.9')],
    'h007': [S('ngo02', 'day')],
    # ĐÊM ĐẦU TIÊN
    'h008': [S('nga01', 'day'), S('nga02', 'day', on='cho một con đường trống', look=dict(gamma=1.13))],
    'h009': [B('mx4362', 6, speed=1.2, grade='dawn'), S('dien01', 'neutral', on='Hết than')],
    'h010': [C('c_dien', k1='@Nhà máy này ngắt', k2='@nhà máy kia', k3='@gánh không nổi', k4='@ngắt theo')],
    'h011': [S('pho02', 'night', look=dict(gamma=1.22)), S('bep04', 'night', on='Nồi cơm', look=dict(gamma=1.12))],
    'h012': [S('pho03', 'night'), S('ngo03', 'night', on='Mấy chục năm')],
    'h013': [S('ngo04', 'night', look=dict(gamma=1.12)), S('pho04', 'night', on='Khắp thành phố')],
    # HAI TUẦN
    'h014': [S('bep05', 'neutral', fast=False, ram=12, look=dict(warm=.02, contrast=1.05, saturation=.92)), S('bep06', 'neutral', on='Rồi nó tìm ra', fast=False, look=dict(warm=-.02, contrast=1.04, saturation=.86, gamma=1.12))],
    'h015': [S('cua01', 'day')],
    'h016': [S('trai01', 'neutral', look=dict(contrast=1.1, saturation=1.06, brightness=-.02)), S('trai02', 'neutral', on='Hàng tỷ con gà'), S('trai03', 'neutral', on='con lợn'),
             S('trai04', 'neutral', on='máng ăn')],
    'h017': [S('be01', 'neutral')],
    'h018': [D(C('c_lo'), [      # 'Hơn' only once the counter stands at 400; ten spaces keep its place
                 {'type': 'count', 'to': 400, 'pre': ' ' * 10, 'unit': 'lò phản ứng', 'label': 'đang chạy trên thế giới', 'delay': '@hơn bốn trăm', 'run': 1.0, 'out': False, 't1': '@hơn bốn trăm+0.95', 'color': 'white'},
                 {'type': 'count', 'from': 400, 'to': 400, 'pre': 'Hơn ', 'pre_in': .2, 'unit': 'lò phản ứng', 'label': 'đang chạy trên thế giới', 'delay': -1, 't0': '@hơn bốn trăm+0.95', 'color': 'white'}]),
             S('be02', 'neutral', on='Nhưng nhiên liệu')],
    'h019': [S('bom02', 'neutral'), S('be03', 'neutral', on='nước trong bể', pre=.35), S('be04', 'neutral', on='rồi cạn dần')],
    'h020': [C('c_gio'), S('loa01', 'storm', on='Chẳng có loa nào')],
    # MÙA MƯA ĐẦU TIÊN
    'h021': [S('cong01', 'dawn'),
             D(S('bom01', 'storm'), [
                 {'type': 'count', 'to': 20, 'unit': 'máy bơm', 'label': 'trạm bơm Yên Sở', 'delay': '@hai mươi máy', 'run': 0.8,
                  't1': '@chín mươi khối-0.25', 'color': 'white'},
                 {'type': 'count', 'to': 90, 'unit': 'm³', 'label': 'nước mỗi giây', 'delay': '@chín mươi khối', 'run': 0.9, 'color': 'cyan'}],
               on='Riêng trạm Yên Sở')],
    'h022': [S('ngo05', 'storm')],
    'h023': [S('bep07', 'storm'), S('bep08', 'storm', on='Cái nồi cơm'), S('bep09', 'storm', on='Bốn cái bát')],
    'h024': [S('bep10', 'neutral', look=dict(contrast=1.18, gamma=.86, saturation=1.10))],
    'h025': [S('chim01', 'neutral'), S('si01', 'day', on='ở đâu đó')],
    'h026': [note(S('si02', 'day'), ('hạt vừng 3 mm', .80, .76, .695, .585, '@hạt vừng-0.1'), ('hạt si 1 mm', .27, .74, .405, .53, 2.66))],
    'h027': [S('si03', 'day')],
    # HAI MƯƠI NĂM
    'h028': [S('ngo06', 'jungle'), S('si04', 'jungle', on='chui vào khe gạch')],
    'h029': [S('si05', 'jungle'), S('si06', 'jungle', on='thép gỉ')],
    'h030': [S('phong02', 'dawn', fast=False, fine=True, look=dict(saturation=.9))],
    'h031': [S('thang03', 'neutral', look=dict(warm=.05, contrast=1.06)), S('sanh01', 'neutral', on='đi thành bầy', look=dict(warm=.03, contrast=1.04, gamma=1.06, saturation=.9)),
             S('sieu01', 'neutral', on='rình gà hoang')],
    'h032': [S('prip01', 'neutral', look=dict(contrast=1.15, brightness=-.03, saturation=1.05)), S('prip02', 'neutral', on='đã trải qua', look=dict(contrast=1.12, saturation=1.05)),
             S('prip03', 'neutral', on='nằm cạnh', look=dict(contrast=1.2, brightness=-.05, saturation=1.1)), S('prip04', 'neutral', on='không người ở', look=dict(gamma=.93))],
    'h033': [S('san01', 'day'), B(SAN, .2, id='wolf_elk', grade=G('neutral', .3), saturation=.85, zoom=1.5, focus=[.5, .55], on='sói đi lại'),
             S('pri01', 'neutral', on='Quanh nhà máy'), S('pri02', 'neutral', on='bị bỏ lại')],
    # MỘT TRĂM NĂM
    'h034': [S('cau01', 'dawn')],
    'h035': [count(S('cau02', 'day'), 14, 'lần', 'cầu Long Biên bị ném bom', delay='@mười bốn lần', run=0.7, color='white')],
    'h036': [S('cau03', 'day')],
    'h037': [S('cau04', 'day')],
    'h038': [S('cau05', 'night'), S('cau06', 'night', on='ngủ dưới')],
    'h039': [S('de01', 'storm'), S('de05', 'day', on='vua Lý Nhân Tông')],
    'h041': [S('de02', 'neutral'), S('de03', 'storm', on='Nước tìm ra')],
    'h042': [S('de04', 'dawn')],
    'h043': [C('c_song', k1='@Hồ Tây', k2='@Hồ Gươm')],
    'h044': [S('ngo07', 'jungle'), S('ngo08', 'jungle', on='Bức tường sau')],
    'h045': [S('ngo12', 'jungle', look=dict(brightness=-.05, gamma=.92, saturation=1.06))],
    'h046': [S('den01', 'jungle'), S('den02', 'jungle', on='rễ cây trùm')],
    'h047': [S('ngo09', 'storm')],
    # MỘT NGHÌN NĂM
    'h048': [S('ngo10', 'jungle'), S('ngo11', 'jungle', on='mấy gò đất')],
    'h049': [S('dat01', 'neutral')],
    'h050': [S('bat01', 'neutral', look=dict(saturation=.82, warm=-.35)), count(S('bat02', 'neutral', look=dict(saturation=.85, warm=-.8)), 500, 'năm', 'dưới nền Hoàng thành Thăng Long', pos='l', delay='@năm trăm năm',
                                          run=0.9, color='white', on='Bát của cung vua')],
    # MỘT TRIỆU NĂM
    'h051': [S('bat03', 'neutral', look=dict(saturation=.72, warm=-.4))],
    'h052': [S('lop01', 'day', look=dict(saturation=.74, warm=-.4)), count(S('bat04', 'neutral', on='lẫn bụi bê tông'), 75, 'tỷ con gà', 'bị giết thịt mỗi năm', head='khoảng ', delay='@mấy chục tỷ con-0.35', run=.7, size=104)],
    'h053': [C('c_chan')],
    'h054': [B('media/clips/voy2.webm', 5.5, grade='neutral'),
             count(C('c_voy1'), 55, 'thứ tiếng', '', delay='@năm mươi lăm', run=0.45, color='gold', pos='tl', size=104, on='mỗi con mang theo')],
    'h055': [title(C('c_dia'), 'Trần Trọng Hải', 'Người đọc lời chào tiếng Việt', pos='tl', delay='@Trần Trọng Hải-0.1', size=84), C('c_dia', close=1, k='@chỉ đọc đúng', on='và chỉ đọc')],
    'h056': [title(C('c_ranh'), '“Chân thành gửi tới các bạn|lời chào thân hữu.”', pos='b', delay='@Chân thành-0.05', size=66)],
    'h057': [C('c_voy2'), note(C('c_sao', on='Con ngõ', look=dict(gamma=1.22, contrast=1.10)), ('Mặt Trời', .70, .33, .60, .43, .35)), C('c_ranh2', on='mà câu chào')],
    # XUỐNG ĂN CƠM
    'h058': [S('bep11', 'dawn', fast=False)],
    'h059': [S('bep12', 'neutral', fast=False, look=dict(warm=.05, contrast=1.06, saturation=.95))],
}
TWEAK = {'h001': {'gap': 0.6}, 'h008': {'tail': 0.9}, 'h019': {'tail': 0.6}, 'h059': {'hold': 6}}
MUSIC_BASE = -9.0        # level of the music between sentences (dB RMS); under the voice it drops by DUCK
SFX_GAIN = -3.0          # added to every lv below
SFXD = os.path.join(HERE, '..', '..', 'assets', 'audio', 'sfx')
ECHO = 'aecho=.8:.55:180|330|520:.35|.22|.12'
FAR = 'lowpass=f=1500,aecho=.8:.6:240|430:.35|.2'


def X(at, i, lv, ln=6.0, **k):
    """a Mixkit sound: lv = level of its loudest .4 s in dB, ln = seconds"""
    f = glob.glob(f'{SFXD}/mixkit-{i}-*.mp3')
    assert f, f'no sound {i}'
    return dict(file=os.path.basename(f[0]), at=at, lv=lv, len=ln, **k)


MUSIC = [
    dict(file='mx573.mp3', at='pho01', off=8, xf=2.5),                       # the empty street
    dict(file='mx609.mp3', at='mx4362', off=66, xf=2.0),                    # the grid trips
    dict(file='mx566.mp3', at='pho03', off=0, xf=1.5),                       # stars over the town
    dict(file='mx714.mp3', at='bep05', off=0),                               # the house: Vang
    dict(file='mx612.mp3', at='be01', off=0),                                # pumps and cooling water
    dict(file='mx714.mp3', at='ngo05', off=45),                              # the house: rain gets in
    dict(file='mx594.mp3', at='ngo06', off=66, xf=1.2),                      # the fig tree
    dict(file='mx546.mp3', at='thang03', off=11),                            # the animals, Pripyat
    dict(file='mx598.mp3', at='cau01', off=5),                               # Long Bien bridge
    dict(file='mx846.mp3', at='de01', off=0, xf=.6),                         # the dyke
    dict(file='mx322.mp3', at='c_song', off=9),                              # the river comes home
    dict(file='mx188.mp3', at='ngo10', off=10),                              # forest, what stays in the ground
    dict(file='mx577.mp3', at='c_chan', off=150),                            # Voyager
    dict(file='mx531.mp3', at='bep11', off=0, xf=1.5, fo=5, gain=2),         # the kitchen again
]

QUIET = [
    ['h011@tắt phụt', 0.0, 4.9, .05],                                        # the blackout: nothing
    ['si03', 0.0, 1.9, .5],                                                  # the house lost that day
    ['cau05', 2.55, 6.4, .35],                                               # breath, the span falls, its echo
    ['lop01', 1.45, .85, .25],                                               # just before the layer is crushed
    ['h056', -.1, 4.0, .6],                                                  # the greeting
]

SFX = [
    # the kitchen, 5:40 in the morning
    X('bep02', 1865, -42, 9.5, loop=True, fi=.4, fo=.5), X('bep02', 2472, -44, 21, ss=60, fi=1, fo=2, af='lowpass=f=2600'),
    X('bep02', 1817, -38, 5.6, ss=20, fi=.5, fo=.4, af='highpass=f=500'), X('h001@nhảy nút', 2585, -20, .6, hit=True),
    X('bep02', 2462, -40, 4, off=7.4, af=FAR), X('bep03', 1060, -34, 4.2, fo=.3),
    X('phong01', 989, -38, 1.1, off=-1.0, fo=.02, af='lowpass=f=1200'), X('phong01', 989, -27, 2.39, ss=1.1, off=.1, fo=.04),
    X('thang01', 57, -33, 3.9, fi=.2, fo=.6), X('thang01', 468, -32, 2.2, off=2.7), X('thang01', 1060, -44, 4.0, fi=.4, fo=.8),
    X('ngo01', 2467, -36, 9, ss=14, fi=1, fo=3), X('ngo01', 2427, -38, 8, fi=1, fo=3),
    # the street and the lights
    X('pho01', 2658, -38, 8, fi=1.5, fo=3), X('ngo02', 2472, -38, 9.5, ss=100, fi=1, fo=1), X('nga01', 2430, -36, 6, loop=True, fi=1, fo=1),
    X('nga01', 2579, -34, .4, off=.55, hit=True), X('nga01', 2579, -34, .4, off=1.55, hit=True), X('nga01', 2579, -36, .4, off=2.55, hit=True),
    # the grid
    X('mx4362', 2504, -32, 4.1, fi=.15, fo=.4), X('c_dien', 2138, -36, 4.3, fi=.1, fo=.2),
    X('h010@Nhà máy này ngắt', 2980, -24, 1.6, hit=True, af=ECHO, pan=-.4), X('h010@nhà máy kia', 2858, -24, 1.2, hit=True, af=ECHO, pan=.4),
    X('h010@gánh không nổi', 2980, -23, 1.6, hit=True, af=ECHO, pan=.2), X('h010@ngắt theo', 2858, -22, 1.2, hit=True, af=ECHO, pan=-.2),
    X('pho02', 2132, -34, 2.07, fi=.1, fo=.02), X('h011@tắt phụt', 2980, -14, 2.5, hit=True, fo=1.2, af='aecho=.8:.6:260|520|810:.4|.25|.14'),
    # the first night
    X('pho03', 2475, -36, 9.2, fi=1.2, fo=1), X('ngo04', 54, -19, .5, off=.21, hit=True, fo=.1, af=ECHO), X('ngo04', 54, -20, .5, off=1.05, hit=True, fo=.1, af=ECHO), X('ngo04', 54, -26, .5, off=1.885, hit=True, fo=.1, af=ECHO), X('pho04', 60, -32, 3.4, fi=.3, fo=1, af=FAR),
    X('bep05', 49, -31, 2.9, fi=.2, fo=.4), X('bep05', 809, -36, .35, off=.28, hit=True, fo=.1), X('bep05', 1798, -37, .5, off=.95, hit=True, fo=.2),
    X('bep05', 809, -38, .35, off=1.62, hit=True, fo=.1), X('bep05', 52, -35, 1.4, off=2.95, fi=.15, fo=.3), X('bep06', 1800, -16, 2.2, off=2.66, hit=True), X('bep06', 3158, -20, 1.2, off=2.66, hit=True),
    X('bep06', 57, -36, 3, fi=.2, fo=.5), X('cua01', 467, -28, 2.5),
    X('trai01', 1756, -33, 2.8, fi=.1, fo=.3), X('trai03', 1753, -31, 1.9, fi=.1, fo=.2), X('trai04', 1772, -32, 1.2, fi=.05, fo=.2),
    # water under the city, reactors
    X('be01', 2135, -34, 4.8, fi=.6, fo=.5), X('c_lo', 2139, -36, 4.2, fi=.2, fo=.3), X('be02', 1209, -36, 4.2, fi=.3, fo=.4),
    X('bom02', 2504, -26, 3.3, fi=.2, fo=.6), X('be03', 1817, -28, 3.2, ss=45, fi=.15, fo=.4), X('be03', 2440, -29, 3.2, fi=.15, fo=.4),
    X('c_gio', 1177, -30, 3.3, fi=.2, fo=.4), X('loa01', 1446, -35, 3.3, fi=.1, fo=.2), X('loa01', 2658, -38, 3.4, fi=.3, fo=.4),
    X('cong01', 1262, -28, 2.7, fi=.15, fo=.3), X('bom01', 2461, -31, 5.2, fi=.3, fo=.6),
    # rain gets into the house
    X('ngo05', 1265, -31, 3.2, fi=.2, fo=.5), X('bep07', 1318, -30, 2.3, fi=.1, fo=.3), X('bep07', 1252, -39, 4.6, fi=.3, fo=.5),
    X('bep08', 3126, -33, 2.3, fi=.1, fo=.3), X('bep09', 1321, -30, 2.7, fi=.1, fo=.3), X('bep09', 1209, -34, 6.0, loop=True, fi=.3, fo=.6),
    X('chim01', 67, -26, 2.0, off=.3), X('chim01', 67, -28, 1.6, off=2.4), X('chim01', 1879, -36, 4.2, fi=.1, fo=.4),
    X('si01', 2703, -26, 1.2), X('si01', 65, -34, 4, fi=.2, fo=1.2), X('si02', 3179, -27, 1.4, off=2.72, hit=True), X('si03', 404, -33, 1.9, fi=.1),
    # the fig tree
    X('ngo06', 39, -40, 11.4, fi=1, fo=1.5), X('ngo06', 176, -30, 2, off=.8), X('ngo06', 178, -31, 2, off=2.9), X('si04', 177, -30, 1.6, off=.3),
    X('si04', 179, -31, 1.4, off=1.3), X('si05', 3179, -33, 4, loop=True, fo=.8), X('si06', 2945, -27, .8, off=.45, hit=True), X('si06', 2945, -25, .8, off=.95, hit=True),
    X('si06', 3208, -15, 2.4, off=1.35, hit=True), X('si06', 404, -20, 2, off=1.65, hit=True), X('si06', 400, -21, 2, off=1.97, hit=True),
    X('phong02', 2460, -38, 3.8, fi=.3, fo=.5), X('phong02', 388, -16, 1.4, ss=.95, off=3.02, hit=True, fo=.7), X('phong02', 3208, -19, 1.0, off=3.30, hit=True), X('phong02', 402, -23, 1.6, ss=.2, off=3.36, hit=True, fo=.9),
    # who moves in
    X('thang03', 52, -33, 2.2, fi=.1, fo=.3), X('sanh01', 58, -31, 1.9, fi=.1, fo=.3, af=ECHO), X('sieu01', 1772, -31, 2.4, fi=.1, fo=.3),
    X('prip01', 1177, -32, 17.2, loop=True, fi=.5, fo=1.5), X('prip01', 62, -29, 3, off=1.1, af=ECHO), X('prip04', 316, -31, 2.4, off=.5, af=ECHO),
    X('san01', 1210, -36, 1.9, fi=.2, fo=.4), X('wolf_elk', 1776, -25, 3.6, fi=.2, fo=1.2, af='lowpass=f=2200,' + ECHO), X('pri01', 1, -34, 1.6, off=1.2, af=FAR),
    # Long Bien
    X('cau01', 2454, -35, 3.6, fi=.5, fo=.4), X('cau02', 1690, -27, 3, off=1.0, af='lowpass=f=500'), X('cau02', 2758, -27, 2.6, off=2.6, af='lowpass=f=500'),
    X('cau03', 798, -30, 4.6, fi=.1, fo=.4), X('cau03', 809, -33, 3, off=1.2), X('cau04', 3076, -28, 4.6, fi=.3, fo=.6), X('cau04', 404, -26, 1.4, off=3.3),
    X('cau05', 1262, -32, 9.3, fi=.3, fo=.7), X('cau05', 1292, -26, 4.5, off=.2, fi=.1), X('cau05', 3076, -26, 2.5, off=1.1, fi=.2, fo=.1),
    X('cau05', 2958, -3, 3.1, off=3.58, hit=True, fo=2.1, pk=.95), X('cau05', 783, -6, 2.7, off=3.58, hit=True, fo=2.1, pk=.8), X('cau05', 2806, -8, 3.2, off=3.93, hit=True, fo=2.2),
    X('cau05', 1297, -29, 3, off=5.2, fi=.4, fo=1.6, af='lowpass=f=900'), X('cau06', 2703, -21, 1, off=.75, pan=-.3), X('cau06', 2432, -23, 1.4, off=.88), X('cau06', 2703, -22, 1, off=1.02, pan=.4),
    # the dyke and the river
    X('de01', 2427, -35, 3.1, fi=.3, fo=.4), X('de01', 39, -38, 3.1, fi=.3, fo=.4),
    *[X('de05', 402, -27, 1.4, off=o, fi=.05, fo=.7) for o in (1.15, 3.35, 3.97, 4.65, 5.43)],
    X('de02', 1318, -33, 3.1, fi=.1, fo=.3), X('de03', 2461, -27, 3.1, fi=.1, fo=.3), X('de04', 2517, -30, 4.4, fi=.1, fo=.5), X('de04', 2461, -31, 4.4, fi=.1, fo=.5),
    X('de04', 2958, -21, 3, off=.35, af='lowpass=f=700'), X('c_song', 2513, -30, 6.4, fi=.3, fo=.5),
    X('ngo07', 2461, -25, 2.7, fi=.1, fo=.4), X('ngo07', 388, -22, 1.6, off=1.0), X('ngo08', 3157, -31, 2, off=.4), X('ngo08', 403, -29, 2, off=2.2),
    # the forest
    X('ngo12', 2472, -34, 4, ss=140, fi=.4, fo=.6), X('ngo12', 1235, -35, 4, fi=.4, fo=.6), X('den01', 2434, -31, 5.6, fi=.3, fo=.5), X('den01', 2392, -37, 5.6, fi=.3, fo=.5),
    X('ngo09', 2404, -30, 6.8, fi=.2, fo=.6), X('ngo09', 1262, -33, 6.8, fi=.2, fo=.6), X('ngo09', 3157, -27, 1.2, ss=.4, off=2.3, fi=.03, fo=.4), X('ngo09', 3076, -26, 2.6, ss=.45, off=2.3, fi=.05, fo=.25),
    X('ngo09', 1279, -26, 2.4, ss=.55, off=2.38, hit=True, fo=1.2), X('ngo09', 1292, -26, 2.6, ss=.9, off=4.3, hit=True, fo=1.2), X('ngo09', 1279, -31, 1.9, ss=.55, off=5.45, hit=True, fo=1.2),
    X('ngo09', 388, -31, 1.2, ss=.9, off=3.2, hit=True, fo=.5), X('ngo09', 404, -31, 1.1, ss=.85, off=4.1, hit=True, fo=.4), X('ngo09', 751, -23, .95, off=4.88),
    X('ngo09', 2806, -15, .75, ss=1.6, off=5.15, hit=True, fo=.6), X('ngo09', 2958, -19, 2.1, ss=1.1, off=5.15, hit=True, fo=1.7), X('ngo09', 3208, -24, .8, off=5.15, hit=True, fo=.4),
    X('ngo09', 388, -27, 1.5, ss=.9, off=5.6, hit=True, fo=.7), X('ngo09', 400, -26, 1.2, ss=3.0, off=5.85, hit=True, fo=.6),
    X('ngo10', 1210, -31, 7.2, fi=.8, fo=1), X('ngo10', 1235, -34, 7.2, fi=.8, fo=1),
    # what stays in the ground
    X('dat01', 402, -26, 3, fi=.1), X('bat01', 1798, -23, 1.8), X('bat02', 2934, -29, 1.2), X('bat02', 404, -32, 1.3, off=2.45, fi=.1, fo=.3),
    X('bat03', 3084, -23, 1.4, off=2.32, hit=True), X('bat03', 400, -27, 1.2, off=2.36), X('lop01', 2297, -17, 3.2, off=1.4, fi=.9, fo=1.2),
    X('lop01', 1703, -18, 2.8, off=2.3, af='lowpass=f=300'), X('bat04', 2937, -33, 2), X('bat04', 400, -36, 2.5, fi=.1),
    # Voyager
    X('c_chan', 653, -38, 4.4, fi=.6, fo=.8), X('voy2', 1720, -22, 4.2, fi=.15, fo=1.2), X('c_voy1', 2136, -40, 4.2, fi=.8, fo=.8),
    X('c_voy2', 653, -38, 10.1, fi=1, fo=1.5), X('c_dia', 701, -24, 2.5), X('c_dia', 1329, -37, 8.4, fi=.3, fo=.6),
    # back in the kitchen
    X('bep11', 1817, -34, 4.8, fi=.6, fo=1.5), X('bep11', 2585, -20, .6, off=2.58, hit=True), X('bep11', 2472, -38, 16, ss=20, fi=1.5, fo=4),
    X('bep12', 52, -34, 1.95, off=.19, fi=.1, fo=.3), X('bep12', 52, -34, 2.95, off=4.16, fi=.15, fo=.35), X('bep12', 52, -32, 2.3, off=9.12, fi=.15, fo=1.0),      # Vàng thở: khớp nhịp hàm 3 Hz
    X('bep12', 1799, -26, 1, off=.8), X('bep12', 2935, -28, 1, off=2.2), X('bep12', 369, -36, 11, fi=2.5, fo=4), X('bep12', 2505, -39, 11, fi=3, fo=4),
]
LABELS = [
    {'line': 'h007', 'at': 0.15, 'kind': 'tl', 'a': 'Căn nhà số 12', 'b': 'Ngày thứ nhất', 'hold': 2.2},
    {'line': 'h022', 'at': 0.1, 'kind': 'tl', 'a': 'Căn nhà số 12', 'b': 'Mùa mưa đầu tiên', 'hold': 2.3},
    {'line': 'h028', 'at': 0.02, 'kind': 'tl', 'a': 'Căn nhà số 12', 'b': 'Sau 20 năm', 'hold': 3},
    {'line': 'h032', 'at': 0.38, 'kind': 'tl', 'a': 'Pripyat, Ukraine', 'b': 'Bỏ hoang từ năm 1986', 'hold': 4},
    {'line': 'h033', 'at': 0.27, 'kind': 'tl', 'a': 'Hình minh họa', 'b': 'Sói ở Yellowstone', 'hold': 1.6},
    {'line': 'h044', 'at': 0.02, 'kind': 'tl', 'a': 'Căn nhà số 12', 'b': 'Sau 100 năm', 'hold': 2.2},
    {'line': 'h046', 'at': 0.15, 'kind': 'tl', 'a': 'Đền Ta Prohm', 'b': 'Campuchia', 'hold': 3},
    {'line': 'h048', 'at': 0.02, 'kind': 'tl', 'a': 'Căn nhà số 12', 'b': 'Sau 1.000 năm', 'hold': 3},
    {'line': 'h054', 'at': 0.02, 'kind': 'tl', 'a': 'Tàu Voyager 2', 'b': '20/8/1977', 'hold': 3},
]
LAB = 'Mô hình chó: "Labrador Dog" của kenchoo, sketchfab.com/3d-models/labrador-dog-1f56cfbab07e4fe49b5d9e521c82073a, giấy phép CC BY 4.0 (creativecommons.org/licenses/by/4.0), đã chỉnh sửa.'      # CC BY 4.0: every description of a video that shows con Vàng carries this line
SHORTS = [
    {'title': 'Đêm đầu tiên', 'hook': 'Hà Nội không còn một ai', 'full': True, 'x': {'ngo04': .57, 'bep04': .41}, 'lines': [['h008', 'h013']],
     'yt': 'Đêm đầu tiên Hà Nội không còn ai', 'credit': LAB, 'tags': '#MeThienNhien #HaNoi #NeuThiSao',
     'desc': 'Không ai trông nhà máy, điện tắt dần rồi cả khu phố tối om. Đêm đó, từ ban công trong ngõ lại nhìn thấy dải Ngân Hà.'},
    {'title': 'Mùa mưa đầu tiên', 'hook': 'Hai mươi máy bơm nằm im', 'full': True, 'x': {'bep08': .44, 'ngo05': .52}, 'lines': [['h021', 'h027']],
     'yt': 'Hà Nội mưa to mà không còn ai bật máy bơm', 'tags': '#MeThienNhien #HaNoi #NgapLut',
     'desc': 'Trạm bơm Yên Sở có 20 máy, chạy hết cỡ đẩy 90 mét khối nước mỗi giây ra sông Hồng. Mùa mưa đầu tiên không có người, cả hai mươi máy nằm im.'},
    {'title': 'Cầu Long Biên', 'hook': 'Không ai cạo gỉ nữa thì sao?', 'full': True, 'x': {'cau01': [.36, .60], 'cau04': .48, 'cau05': .60, 'cau06': .62}, 'lines': [['h034', 'h038']],
     'yt': 'Không ai cạo gỉ nữa, cầu Long Biên sẽ ra sao?', 'tags': '#MeThienNhien #CauLongBien #HaNoi',
     'desc': 'Cầu Long Biên bị ném bom 14 lần vẫn được nối lại. Nó đứng hơn một thế kỷ vì năm nào cũng có người ra cạo gỉ, sơn lại từng đoạn. Không còn ai nữa thì sao?'},
    {'title': 'Một câu tiếng Việt', 'hook': 'đang bay rất xa Trái Đất', 'full': True, 'x': {'c_voy1': [.5, .62], 'c_voy2': [.36, .42], 'c_dia': .6}, 'lines': [['h053', 'h057']],
     'yt': 'Một câu tiếng Việt đang bay giữa các vì sao', 'tags': '#MeThienNhien #Voyager #TiengViet',
     'desc': 'Năm 1977, hai tàu Voyager mang theo đĩa vàng ghi lời chào bằng 55 thứ tiếng, trong đó có tiếng Việt. Người đọc tên là Trần Trọng Hải, và chỉ đọc đúng một câu.'},
]
SHORT_HEAD = ''
DUCK = -10.0
XF = None
PUBLISH = {
    'titles': ['Nếu loài người biến mất thì sao?', 'Nếu loài người biến mất, Hà Nội sẽ ra sao?', 'Sáng mai không còn ai trên Trái Đất thì sao?'],
    'thumbs': ['Mẫu A: `exports/thumbnail-a.jpg`, con Vàng ngồi trước dãy nhà bỏ hoang, chữ "HÀ NỘI / KHÔNG CÒN AI".',
               'Mẫu B: `exports/thumbnail-b.jpg`, nhịp cầu Long Biên rơi trong đêm mưa, chữ "CẦU LONG BIÊN / SAU 100 NĂM".'],
    'description': '''Sáu giờ sáng, nồi cơm hẹn giờ nhảy nút mà chẳng thấy ai xuống bếp. Hơn tám tỷ người đã biến mất trong đêm.

Từ hôm ấy, ta ở lại với một căn nhà ống trong ngõ Hà Nội và con Vàng nằm chờ dưới chân cầu thang, xem căn nhà trụ được bao lâu. Đêm đầu tiên, cả khu phố tắt điện. Mùa mưa đầu tiên, không ai bơm nước. Hai mươi năm sau, rễ si chui qua tường. Một trăm năm sau, cầu Long Biên rơi một nhịp và sông Hồng đi thẳng vào phố. Một nghìn năm sau, dưới lớp phù sa còn đúng bốn cái bát úp từ tối hôm trước.

Và ở rất xa Trái Đất, vẫn có một câu tiếng Việt đang bay.''',
    'facts': ['Thế giới có hơn 400 lò phản ứng hạt nhân (IAEA). Mất điện thì lò tự dừng, nhưng nhiên liệu đã dùng vẫn phải ngâm trong bể nước mát nhiều năm.',
              'Trạm bơm Yên Sở (Hà Nội) có 20 máy, tổng công suất 90 m³ nước mỗi giây.',
              'Pripyat (Ukraine) bỏ trống từ năm 1986. Trong vùng cấm hiện còn hàng trăm con chó, nhiều khả năng là con cháu những con chó người dân phải bỏ lại.',
              'Cầu Long Biên khánh thành năm 1902, bị ném bom 14 lần.',
              'Đê Cơ Xá đắp năm 1108, thời vua Lý Nhân Tông.',
              'Hai tàu Voyager phóng năm 1977 mang đĩa vàng ghi lời chào bằng 55 thứ tiếng. Câu tiếng Việt do ông Trần Trọng Hải đọc.',
              'Mốc nhà đổ, cầu sập, đê vỡ là suy luận từ những nơi từng bị bỏ hoang, thực tế có thể sớm hoặc muộn hơn.'],
    'note': 'Phần lớn cảnh trong video được dựng bằng đồ họa máy tính. Cảnh sói quay ở Yellowstone, dùng để minh họa.',
    'credits': [LAB],
    'ask': '💬 Bạn muốn Mẹ Thiên Nhiên kể chuyện gì tiếp theo: một loài vật, một nơi trên Trái Đất, hay một câu "nếu… thì sao" khác? Để lại bình luận nhé, mình đọc hết và sẽ chọn chủ đề được nhắc nhiều nhất!',
    'tags': ['nếu loài người biến mất', 'nếu con người biến mất', 'loài người biến mất', 'trái đất không có con người', 'thế giới không có con người', 'điều gì xảy ra nếu con người biến mất',
             'nếu thì sao', 'life after people', 'Hà Nội', 'cầu Long Biên', 'sông Hồng', 'vỡ đê sông Hồng', 'Chernobyl', 'Pripyat', 'chó Chernobyl', 'nhà máy điện hạt nhân', 'mất điện', 'cây si',
             'Hoàng thành Thăng Long', 'Ta Prohm', 'Voyager', 'đĩa vàng Voyager', 'thiên nhiên', 'khoa học', 'Mẹ Thiên Nhiên'],
    'hashtags': ['#MeThienNhien', '#NeuThiSao', '#HaNoi'], 'playlist': 'Nếu thảm họa thiên nhiên xảy ra',
    'pinned': 'Bốn cái bát trong video trụ được một nghìn năm. Còn ở nhà bạn, theo bạn thứ gì sẽ nằm lại lâu nhất?', 'synthetic': 'Có'}


def main():
    if not os.path.exists(EP):
        raise SystemExit('ep.json missing: run mtn.py <ep> new first')
    ep = json.load(open(EP, encoding='utf-8'))
    rows = json.load(open(LINES, encoding='utf-8'))['lines']
    ids = [r['id'] for r in rows]
    for k in PLAN:
        if k not in ids:
            print('! PLAN id not in lines:', k)
    if not ids or ids[0] not in PLAN:
        raise SystemExit(f'the first line {ids[0] if ids else "?"} needs shots in PLAN')
    lines, shots = [], {}
    for r in rows:
        ln = {'id': r['id'], **{k: r[k] for k in KEEP if k in r}, **TWEAK.get(r['id'], {})}
        sids = []
        for s in PLAN.get(r['id'], []):
            sid = name(s, {*ids, *shots})
            shots[sid] = json.loads(json.dumps(s))
            sids.append(sid)
        if sids:
            ln['shots'] = sids
        lines.append(ln)

    refs = set(ids) | set(shots)

    def chk(what, ref):
        if not isinstance(ref, (int, float)) and ref.split('@')[0] not in refs:
            print(f'! {what}: unknown line or shot {ref!r}')

    for m in MUSIC:
        chk('MUSIC at', m.get('at'))
    for x in SFX:
        chk('SFX at', x.get('at'))
    for q in QUIET:
        chk('QUIET', q[0])
    for lb in LABELS:
        chk('LABELS line', lb.get('line'))
    for sh in SHORTS:
        for a, b in sh.get('lines', []):
            chk('SHORTS', a)
            chk('SHORTS', b)
    for k in TWEAK:
        chk('TWEAK', k)

    use = defaultdict(list)
    for sid, s in shots.items():
        for x in (s, s.get('base') or {}):
            k = x.get('kind')
            if k == 'B':
                use[x['src']].append((sid, x.get('ss'), json.dumps(x.get('look'), sort_keys=True)))
                if not os.path.exists(os.path.join(ROOT, x['src'])):
                    print('! missing clip', sid, x['src'])
            elif k == 'C' and not os.path.exists(os.path.join(ROOT, 'phim3d', 'scenes', x['scene'] + '.js')):
                print('! missing scene', sid, x['scene'])
            elif k == 'A' and not os.path.exists(os.path.join(ROOT, x['blend'])):
                print('! missing blend', sid, x['blend'])
            if k == 'A' and sid in CLEAR:
                x.setdefault('clear', CLEAR[sid])
            if k == 'A' and x.get('grade'):  # Blender frames come out softer than real footage; a shot's own grade dict wins
                x['grade'] = {**DETAIL, **({'look': x['grade']} if isinstance(x['grade'], str) else x['grade'])}
    for p, us in sorted(use.items()):
        if len(us) > 1:
            same = len({u[1:] for u in us}) < len(us)
            print(f'! clip used {len(us)}x{" with the same ss and look" if same else ""}: {p} ->',
                  ' '.join(u[0] for u in us))

    ep.update(lines=lines, shots=shots, music=MUSIC, sfx=SFX, quiet=QUIET, labels=LABELS, shorts=SHORTS, music_base=MUSIC_BASE, sfx_gain=SFX_GAIN)
    if SHORT_HEAD:
        ep['short_head'] = SHORT_HEAD
    if DUCK is not None:
        ep['duck'] = DUCK
    if XF is not None:
        ep['xf'] = XF
    ep.update(TIMING)
    ep['publish'] = {**ep.get('publish', {}), **{k: v for k, v in PUBLISH.items() if v}}
    tmp = EP + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(ep, f, ensure_ascii=False, indent=1)
    os.replace(tmp, EP)

    n = len(shots) or 1
    mix = {k: sum(s['kind'] == k for s in shots.values()) for k in 'BCDA'}
    print(len(lines), 'lines,', len(shots), 'shots:', '  '.join(f'{k} {v} ({v * 100 // n}%)' for k, v in mix.items()))
    for k, bad, msg in (('B', mix['B'] * 100 < 40 * n, 'under 40%'), ('D', mix['D'] * 100 > 15 * n, 'over 15%'),
                        ('A', mix['A'] * 100 > 8 * n, 'over 8%')):
        if bad:
            print(f'! {k} shots {msg}')


if __name__ == '__main__':
    main()
