# a // comment with what looks like code after it, on a line that starts with code: the mistake that has bitten twice
import re,glob,sys,os
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..')
bad=0
for f in glob.glob(R+'/src/**/*.js',recursive=True):
    for n,l in enumerate(open(f),1):
        m=re.match(r'^(.*?\S.*?)(?<![:\'"`/\\])//(?!/)\s?(.*)$',l.rstrip('\n'))
        if not m or l.lstrip().startswith('//'): continue
        c=m.group(2)
        if c.startswith('what was too much is not tried') or c.startswith('haze: density'): continue
        if re.search(r'[;{}]\s*(if|const|let|for|return|this\.|\}|[a-z]\w*\()',c) or c.count(';')>=2 or re.search(r'\)\s*\{',c): bad+=1; print(f.split('/src/')[1],n,'...',m.group(1)[-40:],'//',c[:90])
print('suspicious comments:',bad); sys.exit(1 if bad else 0)
