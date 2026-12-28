#!/usr/bin/env python3
"""offperiods.py HISTORY: average current of each unplugged screen-off stretch over 20 min, with radio, Wi-Fi and signal state."""
import re,sys,collections as C
off=False;plug=True;s=None;out=[];flags={};sig='?';net='?';reasons=C.Counter()
for l in open(sys.argv[1],errors='replace'):
    m=re.match(r'\s+(\d\d)-(\d\d) (\d\d):(\d\d):([\d.]+) (?:(\d{3})\b)? ?(.*)$',l)
    if not m: continue
    t=(int(m[1])*31+int(m[2]))*86400+int(m[3])*3600+int(m[4])*60+float(m[5]);a=m[7];lab=l.strip()[:14]
    if re.search(r'RESET|START|SHUTDOWN|TIME:',a): s=None; off=False; continue
    for f in re.findall(r'([+-])(wifi_radio|wifi|mobile_radio|wifi_running|nr_state|gps|audio|bluetooth\w*|ble_scan|sensor|wake_lock|running)\b',a):
        k=f[1]; o=flags.get(k)
        if f[0]=='+' : flags[k]=t
        elif o is not None and s: s['on'][k]+=t-max(o,s['t']); flags.pop(k)
        elif o is not None: flags.pop(k)
    x=re.search(r'phone_signal_strength=(\w+)',a); sig=x[1] if x else sig
    x=re.search(r'data_conn=(\w+)',a); net=x[1] if x else net
    if s:
        s['sig'][sig]+=1; s['net'][net]+=1
        w=re.search(r'wake_reason=\S+?:"([^"]+)"',a)
        if w: s['why'][re.sub(r'\d+','N',w[1])[:46]]+=1
    p=re.search(r'plug=(\w+)',a)
    if p: plug=p[1]!='none'
    if re.search(r'-screen\b',a): off=True
    if re.search(r'\+screen\b',a): off=False
    c=re.search(r'\bcharge=(\d+)',a)
    if off and not plug:
        if c:
            c=int(c[1])
            if s is None: s=dict(t=t,c=c,lab=lab,on=C.Counter(),sig=C.Counter(),net=C.Counter(),why=C.Counter(),series=[(t,c)])
            else: s['series'].append((t,c))
    elif s:
        if len(s['series'])>1: out.append(s)
        s=None
for s in out:
    a,b=s['series'][0],s['series'][-1]; h=(b[0]-a[0])/3600
    if h<.33: continue
    print('%s %5.1f h  %4d mAh  %4.0f mA | on%%: %s | signal %s | net %s'%(s['lab'],h,a[1]-b[1],(a[1]-b[1])/h,' '.join('%s %.0f'%(k,100*v/3600/h) for k,v in s['on'].most_common(7)),s['sig'].most_common(2),s['net'].most_common(2)))
    r=sorted((y[1]-x[1]*0-x[1])*-3600/(y[0]-x[0]) for x,y in zip(s['series'],s['series'][1:]) if y[0]-x[0]>240)
    if r: print('      steps mA: min %.0f p25 %.0f p50 %.0f p75 %.0f max %.0f | wakes: %s'%(r[0],r[len(r)//4],r[len(r)//2],r[len(r)*3//4],r[-1],s['why'].most_common(4)))
