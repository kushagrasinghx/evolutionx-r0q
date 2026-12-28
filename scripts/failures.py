#!/usr/bin/env python3
"""Print failures in a build log with their error text, leaving out hidden-module ones unless -a. Usage: failures.py [-a] [LOG]"""
import re,sys
a=[x for x in sys.argv[1:] if x!='-a']; t=open(a[0] if a else 'logs/build.log',errors='replace').read().split('\n'); i=0;n=m=0
while i<len(t):
    if not t[i].startswith('FAILED'): i+=1; continue
    j=i+1
    while j<len(t) and not re.match(r'^\[ *\d+%|^FAILED',t[j]): j+=1
    b=[x for x in t[i+1:j]]
    if '-a' not in sys.argv and any('missing dependencies:' in x for x in b): m+=1
    else:
        n+=1; print('##',t[i][:230]); txt=[x[:420] for k,x in enumerate(b) if k or len(x)<600]
        print('\n'.join('   '+x for x in (txt if len(txt)<26 else txt[:18]+['...']+txt[-7:])))
    i=j
print(f'{n} real failures, {m} from hidden modules')
