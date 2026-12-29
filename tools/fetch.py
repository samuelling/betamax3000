# fetch.py out_dir answer.json … : fetches every finished take of a run at ElevenLabs. The links are in the saved answer of the run (and are nobody else's business: do not print them)
import json, sys, os, subprocess
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
def walk(o):
    if isinstance(o, dict):
        yield o
        for v in o.values(): yield from walk(v)
    elif isinstance(o, list):
        for v in o: yield from walk(v)
for f in sys.argv[2:]:
    d = json.load(open(f)); links = {}
    for o in walk(d):
        gid = o.get('generation_id') or o.get('id')
        for k in ('master_url', 'download_url', 'content_url', 'url'):
            u = o.get(k)
            if gid and isinstance(u, str) and u.startswith('http') and 'elevenlabs.io/app/' not in u: links.setdefault(gid, u)
    for g in d.get('generations', []): print(g['id'], g['status'], (g.get('prompt') or '')[:50].replace('\n', ' '), 'link' if g['id'] in links else 'no link')
    for gid, u in links.items():
        p = f'{out}/{gid}.mp3'
        if os.path.exists(p) and os.path.getsize(p) > 500: continue
        r = subprocess.run(['curl', '-sSL', '--fail', '--max-time', '60', '-o', p, u], capture_output=True, text=True); print('  ', gid, 'ok' if r.returncode == 0 else 'FAILED ' + r.stderr[:200], os.path.getsize(p) if os.path.exists(p) else 0)
