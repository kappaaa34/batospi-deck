#!/usr/bin/env python3
"""公式カードリストから「カード番号 → カード名」の対応表 card_names.js を作り直す。

新しい弾が出たら `python3 update_card_names.py` を実行する（10分ほど）。
公式サイトに負担をかけないよう、収録弾ごとに1回ずつ、間をあけて読む。
"""
import html
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

URL = 'https://www.battlespirits.com/cardlist/index.php?search=true'
OUT = Path(__file__).with_name('card_names.js')
CARD = re.compile(r'<span class="num">([^<]+)</span>.*?<h3 class="name">(.*?)</h3>', re.S)


def get(data=None):
    body = urllib.parse.urlencode(data).encode() if data else None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(URL, body, timeout=60) as r:
                return r.read().decode('utf-8', 'replace')
        except OSError:
            if attempt == 2:
                raise
            time.sleep(5)


def clean(s):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s))).strip()


def main():
    prods = re.findall(r'data-tags="prodid" data-id="(\d+)"', get())
    if not prods:
        raise SystemExit('収録弾の一覧が読めませんでした（公式サイトの作りが変わった可能性があります）')
    names = {}
    for i, prod in enumerate(prods, 1):
        cards = CARD.findall(get({'prodid': prod}))
        for num, name in cards:
            names.setdefault(clean(num), clean(name))
        print(f'{i}/{len(prods)} {prod}: {len(cards)}枚（合計{len(names)}）', flush=True)
        time.sleep(1)
    OUT.write_text('// update_card_names.py で作成\nconst CARD_NAMES = '
                   + json.dumps(dict(sorted(names.items())), ensure_ascii=False, indent=0) + ';\n',
                   encoding='utf-8')


if __name__ == '__main__':
    main()
