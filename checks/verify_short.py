"""Check the time-ordered three-move and boundary four-move schedules."""
from math import isqrt
from itertools import product
from random import Random
from collections import defaultdict
if not __debug__:raise RuntimeError('enable assertions')

def size(n):
    return isqrt(2*n)+n.bit_length()+2 if n else 0

def schedule(pairs,stacks,ops):
    n=len(pairs)
    if not n:return
    ends=sorted(y for x in pairs for y in x)
    cut=ends[n-1]+ends[n]
    left=[z for z in pairs if 2*z[1]<cut]
    right=[z for z in pairs if 2*z[0]>cut]
    cross=sorted((z for z in pairs if 2*z[0]<cut<2*z[1]),key=lambda z:-z[1])
    assert len(left)==len(right) and len(cross)+2*len(left)==n
    h=len(stacks);p=size(len(left));r=h-p
    assert h>=size(n) and r>0
    ins=stacks[:r];outs=stacks[-r:]
    common=[j for j in ins if j in outs]
    assert len(cross)<=r*r-len(common)*(len(common)+1)//2
    vacant=[j for j in outs if j not in ins]
    z=0
    for idx,i in enumerate(common+[j for j in ins if j not in outs]):
        for j in vacant:
            if z==len(cross):break
            a,b=cross[z];z+=1;assert i!=j
            ops.append((2*a,0,None,i,a))
            ops.append((cut,idx+1,i,j,a))
            ops.append((2*b,0,j,None,a))
        if i in common:vacant.append(i)
    assert z==len(cross)
    schedule(left,stacks[r:],ops)
    schedule(right,stacks[:p],ops)
def run(pairs):
    h=size(len(pairs))
    ops=[];schedule(pairs,list(range(h)),ops)
    mem=[[]for i in range(h)]
    # pop using genuine top order within each transfer group
    wait=defaultdict(list);peak=0
    for t,x,i,j,k in ops:wait[(t,x,i)].append((j,k))
    for (t,x,i),group in sorted(wait.items()):
        if i is None:
            assert len(group)==1
            for j,k in group:mem[j].append(k)
        else:
            target={k:j for j,k in group}
            for _ in group:
                k=mem[i].pop();j=target.pop(k)
                if j is not None:mem[j].append(k)
        peak=max(peak,max(map(len,mem),default=0))
    assert not any(mem) and peak<=h and len(ops)==3*len(pairs)
    return peak
def match(a):
    if not a:yield [];return
    for i in range(1,len(a)):
        for z in match(a[1:i]+a[i+1:]):
            yield [(a[0],a[i])]+z
def boundary(h,n,rng):
    # A common cut. Each incoming label occupies one released slot on the old side.
    enter=list(range(n));rng.shuffle(enter)
    base=[[]for _ in range(h)];raw=[[]for _ in range(h)];out=[[]for _ in range(h)]
    for item in enter:base[item//h].append(item)
    trail=[]
    for stack in base:
        while stack:
            addr=rng.randrange(h);trail.append(addr);raw[addr].append(stack.pop())
    for addr in reversed(trail):
        val=raw[addr].pop();out[val%h].append(val)
    for i in range(n):assert out[i%h].pop()==i
    assert not any(base+out+raw)
rng=Random(3716);tested=0
for n in range(1,7):
    for pairs in match(list(range(2*n))):
        run(pairs);tested+=1
print('all endpoint matchings through six intervals:',tested)
for n in [10,31,100,250,800,1500]:
    for _ in range(5):
        x=list(range(2*n));rng.shuffle(x)
        run([tuple(sorted(x[i:i+2]))for i in range(0,2*n,2)])
for h in range(1,51):
    for n in [1,h,h*h//2,h*h]:
        boundary(h,n,rng)
print('random interval schedules and 200 common-cut checks passed')
