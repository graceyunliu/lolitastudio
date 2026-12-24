"""Read the live production banks. No playback, scanning, measurement or writes."""
import argparse
import ast
import csv
import json
import math
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KB = ROOT / 'kb/shenmei'
# Search hints only. The bank notes decide whether a passage fits.
HINTS = {
    '仙侠': 'xianxia', '武侠': 'wuxia', '思念': 'longing', '遗憾': 'regret',
    '守护': 'protect shelter', '离别': 'parting goodbye farewell', '打斗': 'fight',
    '脚步': 'footstep boots', '雪': 'snow', '风声': 'wind', '拔剑': 'sword_draw',
    '剑': 'sword blade', '碰剑': 'sword_clash', '衣料': 'cloth', '心跳': 'heartbeat',
    '雨': 'rain', '法术': 'magic', '环境': 'place', '循环': 'loop',
    '呼吸': 'breath', '铁链': 'chain', '门': 'door', '湖': 'lake', '奔跑': 'run',
    '转折': 'turning', '失去': 'loss', '回忆': 'memory', '悬疑': 'unease secret', '高潮': 'climax', '牺牲': 'sacrifice', '旅程': 'journey', '危机': 'crisis'
}


def fold(s):
    return unicodedata.normalize('NFC', s).casefold()


def matches(text, terms):
    text = fold(text)
    return all(any(fold(w) in text for w in [t] + HINTS.get(t, '').split()) for t in terms)


def decode(value):
    # Some imports serialized arrays as Python literals with NumPy scalar wrappers.
    if isinstance(value, str):
        return ast.literal_eval(re.sub(r'np\.float64\(([-+0-9.eE]+)\)', r'\1', value))
    return value


def songs(kind, terms, span=None):
    notes = (KB / 'songs.md').read_text().split('\n## ')[1:]
    for v in json.loads((KB / 'songs-data.json').read_text()).values():
        bgm = v.get('role') == 'bgm'
        if (kind == 'bgm') != bgm or (not bgm and v['kind'] != kind):
            continue
        key = v['sha1']
        note = next((n for n in notes if key in n), '')
        title = note.split('\n')[0] or v['file']
        fit = next((l.split('**Fits:**')[-1].strip() for l in note.splitlines() if '**Fits:**' in l), '')
        words = v.get('words_map') or {}
        if not matches(' '.join([key, title, '' if bgm else fit, v['file'], json.dumps(words, ensure_ascii=False),
                                 ' '.join(v.get('job') or []), v.get('feel') or '', v.get('use_for') or '']), terms):
            continue
        path = Path('music source') / v['file']
        row = dict(id=key, title=title, path=str(path), available=(ROOT / path).is_file(),
                   seconds=float(v['duration']), fit=v.get('use_for') or fit)
        if bgm:
            row.update(job=v['job'], feel=v['feel'], avoid_for=v['avoid_for'], rights=v['rights'], source=v['source'])
        if kind == 'mix':
            row['track_starts'] = decode(v.get('track_starts', []))
        else:
            folder = ROOT / 'music source' / 'timing' / key
            row.update(feeling=words.get('feeling'), suggested_passage=words.get('best'),
                       approximate_meaning=words.get('parts', []), bpm=decode(v.get('tempo')),
                       windows=decode(v.get('best_windows', {})), used=v.get('used'),
                       timing_files=[str(f.relative_to(ROOT)) for f in sorted(folder.glob('*'))
                                     if f.is_file() and f.suffix.lower() in ('.lrc','.srt','.ass','.json')])
            if span:
                a, b = span
                row['beats_source_seconds'] = [t for t in decode(v.get('beats', [])) if a <= t < b]
                row['loud_per_s_from_floor_start'] = decode(v.get('loud_per_s', []))[int(a):math.ceil(b)]
                row['quiet_breaks'] = decode(v.get('quiet_breaks', []))
                row['sections'] = decode(v.get('sections', []))
        yield row


def effects(terms, loop):
    with (ROOT / 'sfx/sources.csv').open(newline='') as stream:
        for x in csv.DictReader(stream):
            if re.search(r'\b(bad|reject(?:ed)?|avoid|do not use)\b|禁用|别用', x['grace_verdict'], re.I):
                continue
            if loop and x['loops'] != 'yes':
                continue
            if not matches(' '.join([x['file'], x['what'], x['source'], x.get('use_for') or '', 'loop' if x['loops'] else '']), terms):
                continue
            path = Path('sfx') / x['file']
            yield dict(path=str(path), available=(ROOT / path).is_file(), **x)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('kind', choices=['song','mix','bgm','sfx'])
    parser.add_argument('terms', nargs='*', help='Space-separated keywords, all must match')
    parser.add_argument('--loop', action='store_true')
    parser.add_argument('--span', nargs=2, type=float, metavar=('START','END'))
    parser.add_argument('--json', action='store_true', help='Include paths, notes and exact IDs')
    args = parser.parse_args()
    if args.loop and args.kind != 'sfx':
        parser.error('--loop applies to sfx')
    if args.span and (args.kind not in ('song', 'bgm') or not 0 <= args.span[0] < args.span[1] < float('inf')):
        parser.error('--span requires a song and increasing nonnegative seconds')
    rows = list(effects(args.terms,args.loop) if args.kind == 'sfx' else songs(args.kind,args.terms,args.span))
    if args.span and (len(rows) != 1 or args.span[1] > rows[0]['seconds']):
        parser.error('Select one song and a span within its duration')
    if args.json or args.span:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
        return
    for x in rows:
        if args.kind == 'sfx':
            fields = [x['path'], x['what'], 'loop' if x['loops'] else '',
                      'USE: ' + x['use_for'] if x.get('use_for') else '', 'NOT: ' + x['avoid_for'] if x.get('avoid_for') else '',
                      f"lands at {x['lands_at']}s" if x.get('lands_at') else '',
                      'CREDIT NEEDED (sfx/_meta/ATTRIBUTION.md)' if x.get('credit') else '', x['grace_verdict']]
        elif args.kind == 'bgm':
            fields = [x['id'], x['title'], 'JOB: ' + ', '.join(x['job']), x['feel'], 'USE: ' + x['fit'], 'NOT: ' + x['avoid_for'],
                      'CHECK RIGHTS BEFORE POSTING' if 'was not read' in x['rights'] else 'rights ok: ' + x['rights'][:60]]
        else:
            fields = [x['id'], x['title'], x.get('feeling'), x['fit'], x.get('suggested_passage')]
        print(' | '.join(filter(None, ['MISSING' if not x['available'] else '', *fields, str(x['seconds'])+'s'])))
    if not rows:
        print('No matches. Try one keyword or list the category.')


if __name__ == '__main__':
    main()
