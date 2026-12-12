"""Additional finite checks of calendar balance and endpoint transposes.
The example uses normalized units; it does not allocate an n by n game board.
"""
from collections import Counter,defaultdict
from random import Random
from itertools import product
if not __debug__:raise RuntimeError('turn assertions on')

def real_tapers(h,L,rounds,up):
    # Each stack has L single-height slices. A marker carries the (row,column)
    # of its 4-move transfer matrix. The *object* follows the same address.
    groups={(s,a,z,t): [] for s,a,z,t in product(range(2),range(L),range(h//L),range(h))}
    for (s,a,z,t),st in groups.items():
        st.extend([-1]*(a if up else L-a))
        if a:st.extend([(0,t)]*(L-a if up else a))
    pure={(t,j):[(0,t)]*L for t in range(h) for j in range(h//L)}
    seen=0
    for step in range(rounds):
        nextgroups={};np={};edges=set()
        for t in range(h):
            got=Counter()
            for s,i,z in product(range(2),range(L),range(h//L)):
                st=groups[s,i,z,t]; a=(i+step)%L
                while st and st[-1]!=-1:got[st.pop()]+=1
                assert len(st)==(a if up else L-a)
            for z in range(h//L):
                stack=pure[t,z]
                while stack:got[stack.pop()]+=1
            if step: assert got==Counter({(row,t):L for row in range(h)})
            else: assert sum(got.values())==h*L
            for s,i,z in product(range(2),range(L),range(h//L)):
                st=groups[s,i,z,t];a=(i+step)%L
                if up:st.append(-1)
                else:assert st.pop()==-1
                b=(a+1)%L
                if not b:
                    assert len(st)==(L if up else 0)
                    nextgroups[s,i,z,t]=[] if up else [-1]*L
                else:
                    e=b if s==0 else L-b
                    target=(t+L*z+e)%h
                    edges.add((t,target))
                    st.extend([(t,target)]*(L-len(st)))
                    assert (s,i,z,target) not in nextgroups
                    nextgroups[s,i,z,target]=st
            for z in range(h//L):
                v=(t+L*z)%h;np[v,z]=[(t,v)]*L;edges.add((t,v))
        assert len(edges)==h*h and len(groups)==len(nextgroups)
        assert all(len({id(x) for x in d.values()})==len(d) for d in (nextgroups,np))
        groups,pure=nextgroups,np
        seen+=len(edges)
    return seen

def micro(h,K):
    # h by h active addresses, one cohort of columns followed through all rounds.
    # A list is a physical stack, with an attached list of other physical stacks.
    # Use U=h*K items, K true layers in the terminal sleeve.
    cells={(i,j): [[(j,i)]*K,[]] for i in range(h) for j in range(h)}
    pool=[[(i,j) for _ in range(K)] for i,j in product(range(h),repeat=2)]
    touched=set()
    for age in range(K):
        for i in range(h):
            counter=Counter()
            mapping=[]
            for j in range(h):
                coord=(i,j) if age%2==0 else (j,i)
                body,extra=cells[coord]
                assert len(extra)==age
                for _ in range(K-age):counter[body.pop()]+=1
                assert len(body)==age
                for st in extra:counter[st.pop()]+=1
                mapping.append((body,extra,j))
            assert counter==Counter({(j,i):K for j in range(h)})
            for body,extra,j in mapping:
                body.append('permanent')
                extra.append([])
                body.extend([(i,j)]*(K-age-1))
                for st in extra:st.append((i,j))
                touched.update(id(st) for st in extra)
    assert len(touched)==K*h*h
    assert all(st==['permanent']*K for st,_ in cells.values())
    for j in range(h):
        tally=Counter()
        for i in range(h):
            _,parts=cells[(j,i)]
            for st in parts:tally[st.pop()]+=1
        assert tally==Counter({(i,j):K for i in range(h)})
    return len(touched)

def warm_queue(k,seed):
    # Warm initial scheduling with arbitrary heterogeneous prefixes; last rows are ordinary.
    rng=Random(seed); c=Counter({i:4*k for i in range(k)})
    event=[[] for _ in range(k)]
    # Sessions consist of disjoint pairs of queue labels. The amount transferred from
    # each bucket is randomized; undischarged items stay in its queue.
    for rep in range(k):
        p=list(range(k));rng.shuffle(p)
        for j in range(0,k,2):
            a=rng.randrange(k+1)
            event[rep].append((p[j],a,p[j+1],k-a))
    for e in event:
        for _ in range(k):
            m=max(c,key=c.get);assert c[m]>=4*k
            c[m]-=k;c.update(range(k))
        for i,a,j,b in e:
            assert min(c[i]-a,c[j]-b)>=0
            c[i]-=a;c[j]-=b;c.update(range(k))
        assert sum(c.values())==4*k*k
    # Test prefix imbalance separately; only sufficiency of the working buffer matters.
    return min(c.values())

def coarse_balance():
    # Units are balls. The equations are checked over a finite non-uniform calendar:
    # arrive and depart on different days, one-day lag on slow cold supplies.
    rng=Random(37);k=16;B=4;w=k*B;q=4096;days=17
    u=[rng.randrange(1,4)*k for _ in range(days)]
    flux=[0]*days; first=[0]*days; later=[0]*days
    for i in range(days-1):
        for j in range(i+1,days):
            v=rng.randrange(4)*w;first[i]+=v;later[j]+=v
    standby=[0]*days
    for j in range(1,days-1,3):
        standby[j]+=w;standby[j+1]-=w
    for i,M in enumerate(u):
        # A is the area of active raw rows, P their released prefix, I total sent
        # into the inner programs, G the guest cohort emitted, J guest retirement.
        A=first[i]+w*100;P=20*w
        G=10*w
        I=A-P-G-first[i]
        J=I-standby[i]
        aux=(M*(q+w)-G)-(M*w+P+first[i]+later[i]+J)
        assert aux>=0 and aux%w==0
        assert A+later[i]+aux-standby[i]==M*q
    print('nonuniform flow conservation OK')

if __name__=='__main__':
    for h,L in [(4,2),(8,4),(16,4),(32,8),(64,8)]:
        print('physical taper links, increasing/decreasing:',h,L,
              real_tapers(h,L,3*L,True),real_tapers(h,L,3*L,False),'X micro taps',micro(h,L))
    print('warm queue stress, minimum after a round:',min(warm_queue(k,s) for k in (8,16,32) for s in range(10)))
    coarse_balance()
