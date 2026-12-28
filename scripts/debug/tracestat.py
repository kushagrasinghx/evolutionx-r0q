#!/usr/bin/env python3
"""tracestat.py TRACE PID...: per thread of those processes, time in each atrace slice (wall, self), CPU state, core and clock."""
import re,sys,collections as C
pids=set(sys.argv[2:]); L=re.compile(r'^\s*(.+)-(\d+)\s+\(\s*([\d-]+)\)\s+\[(\d+)\]\s+\S+\s+([\d.]+): (\w+): (.*)$')
st=C.defaultdict(list); agg=C.defaultdict(lambda:C.defaultdict(list)); selfs=C.defaultdict(C.Counter); name={}; tg={}
on={}; run=C.Counter(); core=C.defaultdict(C.Counter); fq={}; fw=C.defaultdict(lambda:[0,0]); wake={}; lat=C.defaultdict(list); t0=t1=None; callers=C.Counter()
for l in open(sys.argv[1],errors='replace'):
    m=L.match(l)
    if not m: continue
    n,tid,tgid,cpu,t,ev,a=m.groups(); t=float(t); t0=t0 or t; t1=t
    if tgid.strip('-'): tg[tid]=tgid; name[tid]=n
    if ev=='tracing_mark_write':
        if a.startswith('B|'):
            st[tid].append([re.sub(r'\d+','N',a.split('|',2)[2])[:58],t,0])
        elif a[0]=='E' and st[tid]:
            s,b,ch=st[tid].pop(); d=(t-b)*1e3
            if tg.get(tid) in pids:
                agg[tid][s].append(d); selfs[tid][s]+=d-ch
                if s=='computePalette': callers[(name[tid],' < '.join(x[0] for x in st[tid][::-1][:4]))]+=1
            if st[tid]: st[tid][-1][2]+=d
    elif ev=='sched_switch':
        p=re.search(r'prev_pid=(\d+)',a); q=re.search(r'next_pid=(\d+)',a)
        if p and p[1] in on:
            b,c=on.pop(p[1]); run[p[1]]+=(t-b)*1e3; core[p[1]]['little' if int(c)<4 else 'big' if int(c)<7 else 'prime']+=(t-b)*1e3
            if c in fq: f=fw[p[1]]; f[0]+=fq[c]*(t-b); f[1]+=t-b
        if q:
            on[q[1]]=(t,cpu)
            if q[1] in wake: lat[q[1]].append((t-wake.pop(q[1]))*1e3)
    elif ev=='sched_waking' or ev=='sched_wakeup':
        p=re.search(r' pid=(\d+)',a); 
        if p: wake.setdefault(p[1],t)
    elif ev=='cpu_frequency':
        s=re.search(r'state=(\d+) cpu_id=(\d+)',a)
        if s: fq['%03d'%int(s[2])]=int(s[1])/1000
print('trace %.1f s'%(t1-t0))
for tid in sorted(agg,key=lambda x:-sum(selfs[x].values()))[:7]:
    la=sorted(lat[tid]) or [0]; f=fw[tid]
    print('\n## %s-%s (proc %s) ran %.0f ms, cores %s, mean clock %.0f MHz, wait for CPU p50 %.2f p95 %.2f ms'%(name.get(tid),tid,tg.get(tid),run[tid],{k:round(v) for k,v in core[tid].items()},f[0]/f[1] if f[1] else 0,la[len(la)//2],la[int(len(la)*.95)]))
    for s,v in selfs[tid].most_common(9):
        d=sorted(agg[tid][s]); print('  self %6.0f ms  n %4d  p50 %6.2f  p95 %6.2f  max %6.2f  %s'%(v,len(d),d[len(d)//2],d[int(len(d)*.95)],d[-1],s))
print('\ncomputePalette callers:'); [print(' ',v,k) for k,v in callers.most_common(4)]
