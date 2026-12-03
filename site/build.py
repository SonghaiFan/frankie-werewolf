#!/usr/bin/env python3
"""Build the Werewolf Local introduction into _site/ (standard library only).

The page itself lives in landing.py. This script copies the brand files the
page needs and adds the placeholder nav that the shared series-footer action
replaces during the Pages deploy.
"""
import argparse
import shutil
from pathlib import Path

from landing import redesign

# The shared footer action swaps this element for the canonical series footer.
SERIES_NAV = '<nav aria-label="Frankie projects"></nav>'


def build(repo, out):
    out.mkdir(parents=True, exist_ok=True)
    (out / 'media').mkdir(exist_ok=True)
    (out / '.nojekyll').touch()
    for src, dest in [
        ('client/public/favicon.svg', 'favicon.svg'),
        ('client/public/apple-touch-icon.png', 'apple-touch-icon.png'),
        ('docs/readme/banner.png', 'media/banner.png'),
        ('docs/readme/assets/frankie.svg', 'media/signature.svg'),
    ]:
        shutil.copyfile(repo / src, out / dest)
    redesign(repo, out)
    for page in out.rglob('*.html'):
        page.write_text(page.read_text().replace('</body>', SERIES_NAV + '</body>'))
    print(out)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='_site')
    args = ap.parse_args()
    build(Path(__file__).resolve().parents[1], Path(args.out).resolve())
