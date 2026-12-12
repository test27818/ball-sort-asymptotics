"""Finite identities for notes 04--06. These are not an end-to-end game solver."""
from collections import Counter, defaultdict
from itertools import product
from fractions import Fraction
if not __debug__: raise RuntimeError('enable assertions')
def taper(h,L,rounds):
    # IDs on the left and right stay attached to their own source blocks.
    a={(side,r,j,s): (s,r,j,side) for side,r,j,s in product(range(2),range(L),range(h//L),range(h))}
    seen=Counter()
    for t in range(rounds):
        groups=defaultdict(list); new={}; slots=Counter(); ages=Counter()
        for (side,r,j,s),name in a.items():
            assert (r,j,side)==name[1:]
            age=(r+t)%L; b=(age+1)%L
            ages[s,side,age]+=1
            seen[name]+=1
            if b==0: # old ends; a fresh stack can enter next time
                new[side,r,j,s]=name
                continue
            e=b if not side else L-b
            dst=(s+e+L*j)%h
            groups[s,dst].append(b)
            assert (side,r,j,dst) not in new
            new[side,r,j,dst]=name
        assert len(new)==2*h*h and set(ages.values())=={h//L}
        for s,v in product(range(h),repeat=2):
            pair=groups[s,v]
            if (v-s)%L:
                assert len(pair)==2 and sum(pair)==L
            else:
                assert pair==[]
            slots[s]+=1; slots[h+v]+=1
        assert set(slots.values())=={h}
        a=new
    print('taper transposes:',h,L,rounds,'OK')

def terminal(h,K,panels):
    # Explicitly remember the writer and reader of each micro-segment.
    # Here h calls form one table. Every position gets its actual current owner.
    assert h%K==0 and K%2==0
    X={(p,i,j):[] for p,i,j in product(range(panels),range(h),range(h))}
    tokens=Counter()
    # One register state is the list of segment lengths below a W arrival.
    for j in range(K):
        contacts=defaultdict(list)
        for p,r in product(range(panels),range(h)):
            for c in range(h):
                k=(p,r,c) if j%2==0 else (p,c,r)
                assert len(X[k])==j
                order=(c,r) if j%2 else (r,c)
                if j:
                    oldrow=order[1] if (j-1)%2 else order[0]
                    assert oldrow==c
                tokens[k]+=1
                X[k].append((p,r,c,j))
                assert K-j-1+len(X[k])==K
                contacts[p,r].append(c)
        assert all(set(A)==set(range(h)) for A in contacts.values())
    assert all(n==K for n in tokens.values())
    print('X aperture and micro-slot accounting:',h,K,panels,'OK')

def palette(h,L,steps):
    # Follow individual Y row blocks through a series of D transposes.
    assert steps%L==0
    for side,r,j in product(range(2),range(L),range(h//L)):
        idx=list(range(h)); cohort=[[] for _ in range(h)]
        for t in range(steps):
            assert sorted(idx)==list(range(h))
            b=(r+t+1)%L
            for row,s in enumerate(idx):
                cohort[row].append(h*t+s)
            offset=(b if not side else (-b)%L)+L*j
            if b:idx=[(s+offset)%h for s in idx]
        assert sorted(x for w in cohort for x in w)==list(range(h*steps))
        for row in range(h):
            a=cohort[row]; shift=(-r)%L
            a=a[shift:]+a[:shift]
            assert len(a)%L==0
    print('row-wise slice partitions:',h,L,steps,'OK')

def test_powers():
    # Powers are exact, logarithm base t. Inputs chosen independently of note notation.
    n=3716; X=7009; v=3293; c=2375; d0=2187; r=3221; x=423
    assert v+x==n and v-r==72 and c-d0==188
    assert x+1341==1764 and 1341==918+x
    assert v+d0==n+1764 and x+c==2798 and r+v==n+2798
    assert v-x-918>=918 and (v-x)+2798+n-r < X
    assert r-x>=702+423 and 1858-x>=702+423
    for p,C,W,D in ((235,1858,2798,0),(351,1827,3293,62),(289,1858,3014,0)):
        V=n-p; Z=n-2*p; h=n-W; m=C-3*p
        assert m==h+p and C+p+m+D==Z
        assert V+C+p==n+C and V*2==n+Z and W-p+h==V
        assert W-p-C-p==2*p+D and (V-m)>=h
        assert C-p==2*p+m
        assert 2*V<X
        if D:
            assert h==423 and V-m==2591
            assert 2*p+D==764 and n-Z==702
    assert 188+235==423 and 72+351==423 and 72+62+289==423
    assert 3293*2+62+351==6999 <X
    assert 702+1187+72+3014+351 <X
    assert n*3//4+n+72<X
    print('exponent and seam costs verified; maximal exceptional exponent',6999)
def calendar_arithmetic():
    C0=2**26; lam=2**30; H=64; b=1024*lam*lam
    assert 8*C0<lam
    # Test calendar denominators and clocks at literal large powers, not floats.
    for power in (4,8,16):
        def P(e): return 1 << (power*e)
        U=P(3716); B=P(1858); k=H*B; w=k*B; tau=2*lam*k
        x=P(423); R=P(3221); V=P(3293); J=V//tau; K=P(72)
        assert B%b==0 and (B//(4*b))%(4*J)==0 and k%x==0
        assert R%tau==P(2187)%tau==0 and (R//x)%P(1125)==0
        assert tau%x==0 and (tau//x)%P(1125)==0
        assert (R+P(2187))%tau==0 and V%lam==0 and V%(lam*k)==0
        assert (V//K)%k==0 and w%V==0
        assert ((B//(4*b))//(4*J))*V==U*lam*H//(8*b)
        for p,rate,parts in [(351,2*tau,2),(235,tau//2,1),(289,tau,2)]:
            z=P(3716-p); dur=z//rate
            assert z%rate==0 and dur%(J*parts)==0
            assert ((B//(4*b))//4*parts)%dur==0
            assert z%k==0 and z%P(p)==0 and k*k%z==0
            assert (k*k//z)%P(p)==0
            assert dur>=64*J and 100*dur<B//(4*b)
        assert K*R==V and k*k%V==0 and k*k//V==H*H*x
        assert V//tau>0
    print('calendar integrality: three power-of-two scales OK')
def tags():
    # A small virtual calendar. Check unmarked chronology against breakpoints,
    # including the pair that must be transferred to correction colors.
    freq=4
    cells=[]; q=0
    for i in range(1,41):
        u=i*4*freq
        cells += [(u,1,'X',i,u+freq*4,u+freq), (u,2,'G',i,u+2*freq,u+2*freq+1)]
    for t,s in [(50,'Y'),(80,'P'),(120,'D')]:
        for j in range(2):
            cells+=[(2*t*j,0,s,j,2*t*j,2*t*j+4*t),(2*t*j+4*t,0,'aux'+s,j,2*t*j+4*t,2*t*j+7*t)]
    cells=sorted(cells)
    exceptions=[]
    for i,src in enumerate(cells):
        for j,dst in enumerate(cells):
            if i<j and src[-2]>=dst[-1]:
                exceptions.append((src[2],dst[2],src[3],dst[3]))
    assert all(A=='X' and B=='G' and i==j for A,B,i,j in exceptions)
    assert len(exceptions)==40
    print('test calendar exceptional pairs: only the planned X to G transfer')
if __name__=='__main__':
    for h,L in ((8,2),(16,4),(16,8),(32,4),(64,8)):
        taper(h,L,3*L);terminal(h,L,2);palette(h,L,5*L)
    test_powers();calendar_arithmetic();tags()
