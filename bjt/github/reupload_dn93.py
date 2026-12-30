"""Rebuild DN 1–13 from the original BJT snapshot. Offline unless --apply or --verify."""
import argparse
import csv
import hashlib
import json
import re
import sys
import time
import zipfile
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]/'scripts'))
from wikipali_markdown import escape_paragraph_numbers, restore_paragraph_numbers

CHANNEL = '804f5e01-f63c-4464-a70a-f26de0ddd755'
MODEL = 'gpt-6.3-astra'
EDITOR = 'cbe8deb8-8a46-48c5-acae-9ed14ff00bc1'
SOURCE_SHA = 'd07521bc3ef972c1abcc3aea5a6eb0119f25f8617e9f8b6d58292490d4940670'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def save(path, obj):
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding='utf8')
    tmp.replace(path)


def original(archive):
    pieces, notes = [], {}
    cursor = 0
    with zipfile.ZipFile(archive) as z:
        for name in ['dn-1', 'dn-1-3', 'dn-1-6', 'dn-1-11']:
            pages = json.loads(z.read('tipitaka.lk-master/public/static/text/'+name+'.json'))['pages']
            for page in pages:
                lang = page['sinh']
                pending = {}
                for f in lang['footnotes']:
                    label, body = f['text'].split('. ', 1)
                    require(label not in pending and body and '|' not in body and '}}' not in body, f)
                    pending[label] = body
                for entry in lang['entries']:
                    s = entry['text']
                    for m in re.finditer(r'\{([^{}]+)\}', s):
                        body = pending.pop(m[1])
                        notes[cursor+m.start()] = (page['pageNum'], m[0], '{{note|'+body+'}}')
                    pieces.append(s)
                    cursor += len(s)
                require(not pending, page['pageNum'])
    full = ''.join(pieces)
    require(sha(full) == SOURCE_SHA and len(notes) == 3, 'Source changed')
    return full, notes


def key(r):
    return tuple(int(r[k]) for k in ('paragraph', 'word_start', 'word_end'))


def build(folder, archive, whitespace):
    full, notes = original(archive)
    old, new, meta = {}, {}, {}
    with (folder/'alignment.csv').open(encoding='utf-8-sig') as f:
        rows = [r for r in csv.DictReader(f) if r['from']]
    # A split within a bold name pair in paragraph 995 moves to the end
    # of the first statement. The two record IDs and word ranges stay fixed.
    boundary = full.index('. ', 636486, 636731) + 2
    require(full[636415:boundary].count('**') == 2, 'Unexpected emphasis')
    start = 0
    for row in rows:
        k = key(row)
        a, b = int(row['from']), int(row['to'])
        raw = full[a:b]
        require(sha(raw) == row['sha256'] and k not in old, k)
        old[k] = '<span>'+raw+'</span>'
        if k == (995, 2, 16):
            b = boundary
        if k == (995, 17, 22):
            a = boundary
        require(a == start and a < b, k)
        start = b
        s = full[a:b]
        info = dict(key=k, start=a, end=b)
        for offset, (page, ref, note) in notes.items():
            if a <= offset < b:
                require(s.count(ref) == 1 and s.index(ref) == offset-a, k)
                s = s.replace(ref, note)
                info.update(page=page, ref=ref, note=note)
        tail = s[len(s.rstrip()):]
        require(not s[0].isspace() and not tail.strip(' \n'), k)
        info['tail'] = tail
        s = s.rstrip()
        if whitespace == 'entities':
            s += ''.join(f'&#{ord(c)};' for c in tail)
        require(s and '<span' not in s and s.count('**') % 2 == 0, k)
        s, info['number_escapes'] = escape_paragraph_numbers(s)
        info['sha256'] = sha(s)
        meta[k] = info
        new[k] = s
    require(len(new) == 2830 and list(new) == sorted(new) and start == len(full), 'Coordinates')
    require(sum(s.count('{{note|') for s in new.values()) == 3, 'Notes')
    return old, new, meta


def restore(text, info, mode):
    text = restore_paragraph_numbers(text, info['number_escapes'])
    if 'note' in info:
        require(text.count(info['note']) == 1, info['key'])
        text = text.replace(info['note'], info['ref'])
    if mode == 'entities':
        return text.replace('&#32;', ' ').replace('&#10;', '\n')
    return text + info['tail']


def connect(lib, write):
    sys.path.insert(0, str(lib.resolve()))
    import cmd_write as cw
    client = cw.make_client(SimpleNamespace(api='next'))
    if not write:
        return client, None
    # Do not replace the user's cached model or store grants in the workspace.
    client.save = lambda: None
    client.bucket['access_tokens'] = {}
    issued = client.call('GET', 'v2/ai-model-token/'+EDITOR, token=client.user_token)
    require((issued['uid'], issued['name']) == (EDITOR, MODEL), 'Wrong signing model')
    client.bucket['model'] = issued
    grant = cw.grant_access_token(client, CHANNEL, 'Buddha Jayanti Tripitaka', 93, force=True)
    return client, grant['token']


def fetch(client, first, limit=None):
    from errors import WpError
    if limit is None:
        limit = min(first+35, 1075)
    rows = []
    while True:
        paras = ','.join(map(str, range(first, limit)))
        for attempt in range(3):
            try:
                page = client.call('GET', 'v2/sentence', query=dict(view='paragraph', book=93,
                                   para=paras, channels=CHANNEL, limit=200, offset=len(rows)))
                break
            except WpError as exc:
                if getattr(exc, 'status', None) not in (None, 500, 502, 503, 504):
                    raise
                if attempt == 2:
                    if limit-first <= 1:
                        raise
                    mid = (first+limit)//2
                    return fetch(client, first, mid) + fetch(client, mid, limit)
                time.sleep(2 ** attempt)
        rows.extend(page['rows'])
        if len(rows) >= page['count']:
            break
        require(page['rows'], 'Empty page')
    return rows


def run(args):
    folder = args.folder
    mode = args.whitespace
    old, new, meta = build(folder, args.archive, mode)
    out = folder/('markdown-'+mode+'-numbered')
    previous = {k: restore_paragraph_numbers(s, meta[k]['number_escapes']) for k,s in new.items()}
    print('Numbered records:', sum(new[k] != previous[k] for k in new))
    out.mkdir(exist_ok=True)
    save(out/'positions.json', list(meta.values()))
    require(sha(''.join(restore(s, meta[k], mode) for k,s in new.items())) == SOURCE_SHA, 'Round trip')
    print(len(new), 'records, 3 notes,', sum(bool(m['tail']) for m in meta.values()), 'tails', mode)
    if not args.apply and not args.verify:
        return
    client, token = connect(args.lib, args.apply)
    restored = []
    updates = 0
    lists = []
    for first in range(1, 1075, 35):
        expected = {k for k in new if first <= k[0] < first+35}
        receipts = json.loads((folder/'verify'/f'{first}.json').read_text())
        ids = {tuple(r[:3]): r[3] for r in receipts}
        require(ids.keys() == expected, first)

        if args.fix_numbers:
            prior = json.loads((folder/('markdown-'+mode)/f'checked-{first}.json').read_text())
            require({tuple(r[:3]): r[3:] for r in prior} ==
                    {k: [ids[k], EDITOR, 'markdown', sha(previous[k])] for k in expected},
                    f'Unverified baseline at {first}')

        def checked(rows, keys, strict):
            require(len(rows) == len(keys) and set(map(key, rows)) == keys, f'Coordinates {first}')
            changed = []
            for r in rows:
                k = key(r)
                require(r['book'] == 93 and r['channel']['id'] == CHANNEL and r['id'] == ids[k]
                        and r['editor']['id'] == EDITOR and r['editor']['nickName'] == MODEL, k)
                if r['content_type'] == 'markdown' and r['content'] == new[k]:
                    continue
                if r['content_type'] == 'markdown' and r['content'] == previous[k] and not strict:
                    changed.append(k)
                    continue
                require(not args.fix_numbers, f'Unexpected Markdown at {k}')
                # Accept only the verified original or the single whitespace pilot.
                baseline = r['content_type'] == 'html' and r['content'] == old[k]
                pilot = k == (6, 2, 30) and r['content_type'] == 'markdown' and r['content'] == old[k][6:-7].rstrip()
                require(not strict and (baseline or pilot), f'Unexpected content at {k}')
                changed.append(k)
            return sorted(changed)

        rows = fetch(client, first)
        todo = checked(rows, expected, not args.apply)
        for i in range(0, len(todo), 50):
            batch = todo[i:i+50]
            items = [dict(book_id=93, paragraph=k[0], word_start=k[1], word_end=k[2],
                          channel_uid=CHANNEL, content=new[k], content_type='markdown',
                          access_token=token) for k in batch]
            posted = client.call('POST', 'v2/sentence', token=client.model['token'],
                                 body={'sentences': items}, timeout=120)
            checked(posted['rows'], set(batch), True)
        if todo:
            rows = fetch(client, first)
        checked(rows, expected, True)
        updates += len(todo)
        receipt = []
        for r in sorted(rows, key=key):
            k = key(r)
            rendered = r.get('html') or ''
            if re.search(r'<ol(?:\s|>)', rendered):
                lists.append(k)
            if meta[k]['number_escapes']:
                require(rendered and k not in lists and r'\.' not in rendered,
                        f'Unexpected rendering at {k}')
                number = re.match(r'^ *([0-9]{1,9})', new[k])
                if number:
                    plain = re.sub(r'<[^>]*>', '', rendered).lstrip()
                    require(plain.startswith(number[1]+'.'), f'Missing number at {k}')
            receipt.append([*k, r['id'], r['editor']['id'], r['content_type'], sha(r['content'])])
            restored.append(restore(r['content'], meta[k], mode))
        save(out/f'checked-{first}.json', receipt)
        print(first, 'updated', len(todo), 'verified', len(rows), 'total', len(restored), flush=True)
    require(sha(''.join(restored)) == SOURCE_SHA, 'Readback mismatch')
    print('Updated', updates, 'ordered lists remaining', lists)
    print('Verified', len(restored), SOURCE_SHA)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--folder', type=Path, default=HERE.parents[1]/'.tmp/bjt/DN93')
    p.add_argument('--archive', type=Path, default=HERE/'samples/tipitaka.lk-dbc3a84.zip')
    p.add_argument('--lib', type=Path, default=HERE.parents[2]/'wikipali-plugins/plugins/wikipali/lib')
    p.add_argument('--whitespace', choices=['entities','sidecar'], default='entities')
    action = p.add_mutually_exclusive_group()
    action.add_argument('--apply', action='store_true', help='Update only known original records')
    action.add_argument('--verify', action='store_true', help='Read back without writing')
    action.add_argument('--fix-numbers', action='store_true', help='Only escape paragraph numbers in verified Markdown')
    args = p.parse_args()
    args.apply = args.apply or args.fix_numbers
    run(args)
