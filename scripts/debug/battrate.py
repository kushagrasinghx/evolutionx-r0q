#!/usr/bin/env python3
"""battrate.py HISTORY: average current per state (screen on / AOD / off) from batterystats --history charge counters, unplugged only."""
import re,sys,collections as C
def sec(s): return sum(int(n)*{'d':86400,'h':3600,'m':60,'s':1,'ms':.001}[u] for n,u in re.findall(r'(\d+)(ms|d|h|m|s)',s))
st=dict(screen=False,doze=False,plugged=True,running=False,wifi=True); last=None; Q=C.Counter(); D=C.Counter(); R=C.Counter(); n=C.Counter(); pt=None; mixed=False; runs=[]
def cur(): return 'on' if st['screen'] and not st['doze'] else 'aod' if st['doze'] else 'off'
awake=0.0
for l in open(sys.argv[1],errors='replace'):
    m=re.match(r'\s+(\d\d)-(\d\d) (\d\d):(\d\d):([\d.]+) (?:(\d{3})\b)? ?(.*)$',l)
    if not m: continue
    t=(int(m[1])*31+int(m[2]))*86400+int(m[3])*3600+int(m[4])*60+float(m[5]); a=m[7]
    if pt is not None and st['running'] and t>pt: awake+=t-pt
    pt=t
    key=cur(); pl=st['plugged']
    if '+running' in a: st['running']=True
    if '-running' in a: st['running']=False
    if re.search(r'\+screen\b(?!_)',a): st['screen']=True
    if re.search(r'-screen\b(?!_)',a): st['screen']=False
    if '+screen_doze' in a: st['doze']=True
    if '-screen_doze' in a: st['doze']=False
    p=re.search(r'plug=(\w+)',a)
    if p: st['plugged']=p[1]!='none'
    if re.search(r'RESET|START|SHUTDOWN|TIME:',a): last=None
    if cur()!=key or st['plugged']!=pl: mixed=True
    c=re.search(r'\bcharge=(\d+)',a)
    if c:
        c=int(c[1])
        if last and not mixed and not st['plugged'] and c<=last[1] and t>last[0]:
            k=key; Q[k]+=last[1]-c; D[k]+=t-last[0]; R[k]+=awake; n[k]+=1
        last=(t,c); mixed=False; awake=0.0
for k in('on','aod','off'):
    if D[k]>0: print('%-4s %6.1f min  %6.0f mAh  avg %5.0f mA  CPU awake %3.0f%%  (%d samples)'%(k,D[k]/60,Q[k],Q[k]/(D[k]/3600),100*R[k]/D[k],n[k]))
print(dict(st))
