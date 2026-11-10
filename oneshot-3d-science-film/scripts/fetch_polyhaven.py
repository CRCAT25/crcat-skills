#!/usr/bin/env python3
"""Fetch Poly Haven (CC0) textures and skies into the layout lib/pbr.js reads.

  python3 -I fetch_polyhaven.py <assets_dir> tex asphalt_02 painted_worn_brick …
  python3 -I fetch_polyhaven.py <assets_dir> sky kloofendal_48d_partly_cloudy_puresky
  add --list to print the URLs without downloading

  tex/<id>/diff.jpg  nor.jpg (OpenGL normal)  arm.jpg (AO/rough/metal)   2k
  sky/<id>/bg.jpg    (the 8k tonemapped photo, background)  env_2k.hdr (lighting)

Files come from the official API (api.polyhaven.com, dl.polyhaven.org) over https and are only written, never run.
Images are opened by the browser alone; check a new sky's bg.jpg by eye before using it.
"""
import json
import os
import sys
import urllib.request

API = 'https://api.polyhaven.com/files/'
UA = {'User-Agent': 'oneshot-3d-science-film/1.0'}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.read()


def plan(kind, aid):
    f = json.loads(get(API + aid))
    if kind == 'tex':
        pick = lambda key: f[key]['2k']['jpg']['url']
        return [('diff.jpg', pick('Diffuse')), ('nor.jpg', pick('nor_gl')), ('arm.jpg', pick('arm'))]
    return [('bg.jpg', f['tonemapped']['url']), ('env_2k.hdr', f['hdri']['2k']['hdr']['url'])]


def main(a):
    listing = '--list' in a
    a = [x for x in a if x != '--list']
    if len(a) < 3 or a[1] not in ('tex', 'sky'):
        sys.exit(__doc__)
    root, kind, ids = a[0], a[1], a[2:]
    for aid in ids:
        for name, url in plan(kind, aid):
            out = os.path.join(root, kind, aid, name)
            if listing:
                print(out, url)
                continue
            if not url.startswith(('https://dl.polyhaven.org/', 'https://cdn.polyhaven.com/')):
                sys.exit(f'unexpected host: {url}')
            if os.path.exists(out):
                print('have', out)
                continue
            os.makedirs(os.path.dirname(out), exist_ok=True)
            data = get(url)
            with open(out + '.part', 'wb') as fh:
                fh.write(data)
            os.replace(out + '.part', out)
            print(f'{out}  {len(data) / 1e6:.1f} MB')


if __name__ == '__main__':
    main(sys.argv[1:])
