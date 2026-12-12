"""Exact rational tests of the bottleneck constants, and physical replay of cap cycles."""
from fractions import Fraction as F
from itertools import product
import math, random
if not __debug__:raise RuntimeError("enable assertions")
def Q(w):return max(0,min((1-w)/2,(w-F(1,2))/4))
r=F(423,3716);w=F(2798,3716);f=F(351,3716)
assert F(1,2)+F(9,2)*F(95,1000)+F(2,1000)-F(77,2000) < F(895,1000)
assert Q(w)==F(235,3716)
assert Q(1-2*f)==F(289,3716)
assert 47*r==F(9,2)+9*f
# Certified log(2) lower bound from 2 atanh(1/3).
lo=2*sum((F(1,3)**(2*j+1))/(2*j+1) for j in range(12))
assert F(303,893)/lo<F(49,100)
# Three base intervals and all corners of the piecewise global price minimum.
D=F(1);b0=D/2
assert D/4+max(D,b0+D/4)/8==F(3,8)
e=(1+(F(1,4)+F(3,8))/2)/F(19,4)
assert e==F(21,76) and (9*e+4*F(3,8))/47==F(303,3572)
for err in [F(1,10**j)for j in range(4,10)]:
    paid=f-F(21,76)*err
    z=1-2*paid-err
    assert F(1,2)+F(9,2)*paid+err-(Q(z)-F(3,8)*err)/2==1-r
    x=r-err*F(303,3572)
    m=paid
    A=1-3*x+m
    assert 7*x+4*x-2*m-min(m,Q(A)-F(3,8)*err)==1
print('natural-log coefficient upper bound',float(F(303,893)/lo),'< 0.49')
for h,D,lag in product(range(24),range(25),range(49)):
    # floor at zero on both endpoints
    i=max(0,min(F(h-D,2),h-lag))
    j=max(0,min(F(h+lag-D,2),h))
    assert i+j>=max(0,h-D)
print('two endpoint estimates, including clipped ranges: OK')

def cycle(b,v,a):
    # Even labels are G, odd labels Q. Park the caps on the genuinely empty auxiliary.
    size=2*b
    # The top block of G_j is Q_(j+1), the top of Q_j is G_j.
    nxt={2*j:2*((j+1)%b)+1 for j in range(b)}
    nxt.update({2*j+1:2*j for j in range(b)})
    cap=max(v+2*a+1,2*b+1)
    H=size
    stack=[[j]*(cap-v-a)+[nxt[j]]*v+[-1]*a for j in range(size)]+[[]]
    steps=0
    def move(i,j,n):
        nonlocal steps
        for _ in range(n):
            assert i!=j and stack[i] and len(stack[j])<cap
            stack[j].append(stack[i].pop());steps+=1
    pred={j:i for i,j in nxt.items()}
    move(0,H,v+a);i=0
    seen=set()
    while pred[i]!=0:
        assert i not in seen;seen.add(i)
        j=pred[i]
        move(j,H,a);move(j,i,v);move(H,i,a);i=j
    move(H,i,v+a)
    assert len(seen)==size-1 and steps==(2*b+1)*v+4*b*a
    assert not stack[H] and all(s==[j]*(cap-a)+[-1]*a for j,s in enumerate(stack[:-1]))
    return steps
print('physical cycle checks',sum(cycle(b,v,a) for b,v,a in product((1,2,3,7,16),(1,2,9,30),(0,1,4))),'legal moves')

def params(t):
    H=64; lam=4;b=2**16;B=t**1858;k=H*B;U=B*B;V=t**3293;w=H*U;tau=2*lam*k
    assert B%b==0 and V%tau==0 and V%(k*lam)==0
    for p in [235,289,351]:
        c=1827 if p==351 else 1858
        assert t**(3716-p)%k==0 and k*k%t**(3716-p)==0
        assert (t**(c+p))%tau==0
    assert (t**3221+t**2187)%tau==0
    assert k*k//V==H**2*t**423
    assert (V//tau)*tau==V
    assert t**72%4==0 and (2*t**188)%(t**72//4)==0 and (2*t**188)%(t**134//2)==0
    assert (8*t**929)**2==k
    assert t**2870%(t**702*t**423)==0
    assert (t**72*t**702*t**1187*t**3014)==t**4975
    assert t**(2*3293+351)<t**6962 and t**(188+2*3293)<t**6962
    assert F((lam-2)*H,8*b)==F(1,2**12)
    assert t**(3716+72+2787)<t**6962
for m in [1,3,5,37,109,1001]:params((2**32)*m)
print('six grid choices including five non-powers of two: OK')
assert F(7,8)<F(3293,3716)<F(8,9)
print('coefficient criterion: eighth powers qualify, ninth powers exceed this mesh bound')
