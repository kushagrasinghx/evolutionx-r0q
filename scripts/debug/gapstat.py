#!/usr/bin/env python3
"""gapstat.py TRACE: SurfaceFlinger frame spacing (in 120 Hz steps), compositing time and share on the little cores."""
import re,sys,collections as C
L=re.compile(r'^\s*(.+)-(\d+)\s+\(\s*([\d-]+)\)\s+\[(\d+)\]\s+\S+\s+([\d.]+): (\w+): (.*)$')
T=[];S=[];d=[];core=C.Counter();sf=None;tc=0
for l in open(sys.argv[1],errors='replace'):
    m=L.match(l)
    if not m or m[6]!='tracing_mark_write': continue
    t=float(m[5]);a=m[7]
    if sf is None and re.search(r'\|composite \d',a): sf=m[2]
    if a.startswith('B|') and 'onTouchEvent' in a: tc+=1
    if m[2]!=sf: continue
    if a.startswith('B|'):
        S.append((a,t)); 
        if re.search(r'\|composite \d',a): T.append(t); core['little' if int(m[4])<4 else 'big']+=1
    elif a[0]=='E' and S:
        b,t0=S.pop()
        if re.search(r'\|composite \d',b): d.append((t-t0)*1e3)
g=[(b-a)*1e3 for a,b in zip(T,T[1:]) if b-a<.05]; h=C.Counter(round(x/8.33) for x in g); d.sort(); n=len(g) or 1
print('frames %d | on time %.0f%% | 2 steps %.0f%% | 3+ %.0f%% | composite p50 %.1f p95 %.1f ms | little cores %.0f%% | touches %d'%(len(T),100*h[1]/n,100*h[2]/n,100*sum(v for k,v in h.items() if k>2)/n,d[len(d)//2] if d else 0,d[int(len(d)*.95)] if d else 0,100*core['little']/max(1,len(T)),tc))
