# taken.py list.json (a list of new lines): a recording is named after the first three words of its line; which of them are taken already
import re, glob, os
K = {}
for f in glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'script_*.txt')):
    for l in open(f):
        m = re.match(r'([a-z0-9_]+): ', l)
        if m: K.setdefault(m.group(1), []).append(f.split('_')[-1])
key = lambda t: '_'.join([w for w in (re.sub('[^a-z]', '', w) for w in t.lower().split(' ')) if w][:3])
if __name__ == '__main__':
    import sys, json
    seen = {}
    for t in json.load(open(sys.argv[1])):
        k = key(t); print(('TAKEN ' if k in K else 'TWICE ' if k in seen else '      ') + k, '|', t); seen[k] = 1
