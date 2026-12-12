"""Exhaustively check one finite lift at a time, including the cut permutations.
Every physical move is a top transfer.  For speed report also a symbolic cost,
since the generic swap routine is deliberately slower than the linear lemma.
"""
from collections import Counter, defaultdict, deque
from math import gcd
from random import Random
import sys
EXACT="--literal" in sys.argv
if EXACT:sys.argv.remove("--literal")
if not __debug__: raise RuntimeError('run without -O')

def layout(b,h):
    u=h-1; k=h*b; g=gcd(b,u)
    p=[(i%b+(i//b)//(u//g))%b if i<u*b else i%b for i in range(k)]
    r=[i%u if i<u*b else u for i in range(k)]
    assert len(set(zip(p,r)))==k
    seed=[b-1-j+g-1 for j in range(b)]
    low=[u-1-j for j in range(u)]
    assert sum(seed)+sum(low)+b+u<=b*b-1 and max(seed)<=k
    for labels,z,count in [(p,seed,b),(r[:u*b],low,u)]:
        seen=Counter()
        for i,j in enumerate(labels):
            seen[j]+=1
            assert seen[j]*count<=i+1+z[j]
        assert len(seen)==count and all(v*count==len(labels) for v in seen.values())
    return p,r,seed,low

class Board:
    def __init__(self,b,h):
        self.b=b; self.k=k=b*h; self.u=u=h-1; self.q=q=b*b
        self.D=D=q+k; self.blank=q-1; self.idle=self.blank
        self.st=[list(range(i*D,(i+1)*D)) if i!=self.blank else [] for i in range(D)]
        self.moves=0;self.cut=0;self.vol=0;self.vmax=0;self.core=0
    def mv(self,i,j):
        assert i!=j and self.st[i] and len(self.st[j])<self.D
        self.st[j].append(self.st[i].pop())
        self.moves+=1
    def send(self,i,j,count):
        if count==0:return
        assert i!=j and 0<count<=len(self.st[i]) and len(self.st[j])+count<=self.D
        if count<=3 or EXACT:
            for _ in range(count):self.mv(i,j)
        else:
            self.st[j].extend(reversed(self.st[i][-count:]))
            del self.st[i][-count:]
            self.moves+=count
    def exchange(self,pos,t,base=0):
        # Swap any selected ball with a top ball via the empty column.
        i,x=pos; d=len(self.st[i])-x
        assert i!=t and self.idle not in (i,t) and x>=base
        assert len(self.st[self.idle])==base
        self.send(i,self.idle,d)
        self.mv(t,i);self.mv(self.idle,t)
        self.send(self.idle,i,d-1)
    def perm(self,targets,base=0):
        # targets[i] is the desired suffix in increasing stack height.
        H=self.idle;D=self.D
        assert len(self.st[H])==base and all(len(row)==D for i,row in enumerate(self.st) if i!=H and (not base or i<self.q))
        pos={a:(i,t) for i,row in targets.items() for t,a in enumerate(self.st[i][D-len(row):],D-len(row))}
        assert H not in targets and min(D-len(row) for row in targets.values())>=base
        assert set(pos)=={x for v in targets.values() for x in v}
        start=self.moves
        for i,row in targets.items():
            for t,x in enumerate(row,D-len(row)):
                a=(i,t);y=self.st[i][t]
                if x==y:continue
                c=pos[x]
                assert self.st[c[0]][c[1]]==x
                tmp=next(j for j in range(D) if j not in (H,i,c[0]) and (not base or j<self.q))
                self.exchange(a,tmp,base);self.exchange(c,tmp,base);self.exchange(a,tmp,base)
                pos[x]=a;pos[y]=c
        for i,row in targets.items():
            if row: assert self.st[i][-len(row):]==row
        if base:self.core+=self.moves-start
        else:
            self.cut+=self.moves-start;self.vol+=len(pos);self.vmax=max(self.vmax,len(pos))
    def check(self):
        assert sum(map(len,self.st))==self.D*(self.D-1)
        assert len({v for row in self.st for v in row})==self.D*(self.D-1)
        assert all(len(row)<=self.D for row in self.st)

def fill(targets,pool):
    pool=iter(pool)
    for i,row in targets.items():
        for j,x in enumerate(row):
            if x is None:row[j]=next(pool)
    assert next(pool,None) is None
def spare(B,targets):
    return {a for i,row in targets.items() if row for a in B.st[i][-len(row):]}-{a for row in targets.values() for a in row if a is not None}

def test(b,h,seed):
    p,r,z,zz=layout(b,h)
    B=Board(b,h); D,k,u,q,H=B.D,B.k,B.u,B.q,B.blank
    aux=list(range(q,D)); Z=B.st; mv=B.mv;send=B.send
    source={(p[i],r[i]):aux[i] for i in range(k)}
    allcolors=list(range(k,D));rng=Random(seed);rng.shuffle(allcolors)
    keys=[allcolors[j*b:j*b+b] for j in range(b)]
    idcolor={c:j for j,g in enumerate(keys) for c in g}
    def klass(c):
        return idcolor[c] if c>=k else b+c//b
    # Initial queues. Type b+u never enters the inner low flow.
    counts=z+zz
    needed=sum(counts)+b+u
    seats=list(range(needed))
    orig={i:Z[i][-b:].copy() for i in seats}
    queues=[deque()for c in counts]
    changes={i:[None]*b for i in seats}
    nextseat=0;pre=defaultdict(list)
    for j,amt in enumerate(counts):
        lim=k if j<b else u*b
        for i in range(lim-amt,lim):
            s=nextseat;nextseat+=1;queues[j].append(s)
            row=aux[i]
            if row not in changes:changes[row]=Z[row].copy()
            chosen=[a for a in range(D) if klass(a)==j]
            assert len(chosen)==b
            changes[s]=[Z[row][a] for a in reversed(chosen)]
            for a in chosen:changes[row][a]=None
    fill(changes,sorted(spare(B,changes)))
    B.perm(changes)
    holes=seats[nextseat:]
    for s in holes:send(s,H,b)
    for i,row in enumerate(aux):
        def issue(keys0,lo,hi):
            owners={j:holes.pop()for j in keys0}
            for j,s in owners.items():queues[j].append(s)
            for a in reversed(range(lo,hi)):mv(row,owners[klass(a)])
        def collect(j,num):
            ss=[queues[j].popleft() for _ in range(num)]
            for _ in range(b):
                col=[Z[s][-1]%D for s in ss]
                assert len(set(col))==1 and klass(col[0])==j
                for s in ss:mv(s,row)
            holes.extend(ss)
        issue(range(b),k,D);send(row,H,b)
        if i<u*b:
            issue(range(b,b+u),0,k-b);collect(b+r[i],u)
        collect(p[i],b)
        send(H,row,b)
    for s in holes:send(H,s,b)
    B.perm(orig);B.check()
    # Precompute new tops, one permutation per group, matching next batch sources.
    def assignment(batch,groups):
        special={source[batch+1,j] for j in range(h)} if batch+1<b else set()
        reserved={i:a for a,i in enumerate(sorted(special))}
        places=[[]for _ in range(b)]
        chosen={}
        for group in groups:
            room=[a for a in range(b)if a not in [reserved[i]for i in group if i in reserved]]
            rng.shuffle(room)
            for i in group:
                a=reserved[i]if i in reserved else room.pop()
                places[a].append(i);chosen[i]=keys[batch][a]
        assert len(chosen)==k and all(len(gs)==h for gs in places)
        return places,chosen
    def blocks(pool):
        d=defaultdict(list)
        for a in pool:d[a%D].append(a)
        return d
    first=[source[0,j]for j in range(h)]
    targets={i:[None]*(q+b if i in first else b) for i in aux}
    ready,dest=assignment(0,[aux[j*b:j*b+b]for j in range(h)])
    tops=blocks(spare(B,targets))
    for i in aux:targets[i][-b:]=[tops[dest[i]].pop() for _ in range(b)]
    fill(targets,sorted(spare(B,targets)));B.perm(targets)
    # Any order of the initial old rods is permitted by a core witness.
    # Moving the whole virtual old stack to the current gap realizes that order.
    original=list(range(q-1));rng.shuffle(original); events=[H]+original
    still_empty=H; last=None; lowrows=[[]for _ in range(h)]
    for t,I in enumerate(events):
        batch,e=divmod(t,b)
        if t:
            send(I,still_empty,q);B.core+=q
            assert len(Z[I])==k
            group_of={j:source[batch+(e!=0),j]for j in range(h)} if batch+(e!=0)<b else {}
            cold=[i for i in last if i in group_of.values()]
            assert len(cold)<=1
            order=last[:]
            if cold:order.remove(cold[0]);order.append(cold[0])
            for a in reversed(range(h)):
                lowrows[a].append(order[a]);send(I,order[a],b)
        B.idle=I
        if t and e==0:
            S=[source[batch,j]for j in range(h)]
            ds=[lowrows[h-2]]+lowrows[:h-2]+[lowrows[h-1]]
            assert set(S)<=set(ds[-1]) and all(len(row)==b for row in ds)
            ready,dest=assignment(batch,ds)
            def cross(group,target):
                for _ in range(b):
                    assert len({Z[s][-1]%D for s in group})==1
                    for s in group:mv(s,target)
            cross(ds[0],I)
            for s in S:send(s,I,b)
            for j in range(h-1):
                target={dest[s]:s for s in ds[j]}
                for _ in range(q):
                    c=Z[S[j]][-1]%D
                    mv(S[j],target[c])
                if j<h-2:cross(ds[j+1],S[j])
            small=S[-2]
            for s in S:
                if s!=small:send(small,s,b)
            assert not Z[small]
            send(I,small,D)
            targets={i:[None]*b for i in ds[-1]}
            targets[small]=[None]*D;targets[S[-1]]=[None]*D
            # Save and identify bottom cells by their current physical order.
            moved=[Z[s][-b:]for s in S if s!=small]
            bottom=[ball for part in reversed(moved)for ball in reversed(part)]
            targets[small][:u*b]=bottom
            targets[S[-1]][:u*b]=Z[S[-1]][:u*b]
            pool=blocks(spare(B,targets))
            for g in (h-2,h-1):
                targets[S[g]][u*b:-b]=[pool[c].pop() for c in range(g*b,(g+1)*b)for _ in range(b)]
            for s in ds[-1]:targets[s][-b:]=[pool[dest[s]].pop()for _ in range(b)]
            B.perm(targets)
            lowrows=[[]for _ in range(h)]
        assert not Z[I]
        for s in ready[e]:
            assert all(a%D==allcolors[t] for a in Z[s][-b:])
            send(s,I,b)
        last=ready[e];still_empty=I
    # Actual terminal core path via top swaps on the simulated level.
    B.check()
    seq=events[:-1];unused=events[-1]
    color=allcolors[-1];material=blocks(a for i in seq for a in Z[i][-q:])
    targets={i:material[c]+[material[color].pop()]for i,c in zip(seq,allcolors[:-1])}
    B.perm(targets,base=k)
    for i in seq:mv(i,unused);B.core+=1
    assert all(len(Z[i])==D-1 and len({x%D for x in Z[i]})==1 for i in events)
    central=events[0];extra=Z[central][0]%D
    for i in range(D):
        if i!=central:send(central,i,D-len(Z[i]))
    B.idle=central; assert not Z[central]
    spec=aux[u*b:]
    targets={i:[None]*b for i in aux}
    for i in spec:targets[i]=[None]*D
    for i in first[:-1]:targets[i]=[None]*(b+q)
    pool=blocks(spare(B,targets))
    for a,i in enumerate(first[:-1]):
        targets[i][:-b]=[pool[c].pop()for c in range(a*b,(a+1)*b)for _ in range(b)]
    fill(targets,sorted(spare(B,targets)));B.perm(targets)
    regular=[[source[j,l]for j in range(b)]for l in range(u)]
    reserved=[i for i in range(q) if i!=central]+spec+[regular[-1][0]]
    assert len(reserved)==q+b
    pres={i:Z[i][-(b+u):] for i in reserved if i not in spec and i<q}
    if u>1:
        change={s:[None]*(b+u) for s in reserved}
        for i in regular[-1]:change[i]=[None]*D
        ss=reserved[:q];empty=reserved[q:]
        incoming=defaultdict(list)
        for i in regular[-1]:
            chunks=blocks(Z[i][:-b])
            assert len(chunks)==b
            for c,chunk in chunks.items():
                assert len(chunk)==b+u
                s=ss.pop();change[s]=chunk;incoming[c].append(s)
        fill(change,sorted(spare(B,change)));B.perm(change)
        for s in empty:send(s,central,b+u)
        for a in range(u-1):
            for j,i in enumerate(regular[a]):
                send(i,central,b)
                out={c:empty.pop()for c in range(a*b,(a+1)*b)}
                for _ in range(q+u*b):mv(i,out[Z[i][-1]%D])
                assert not Z[i]
                for c,s in out.items():incoming[c].append(s)
                c=(a-1)%u*b+j
                assert len(incoming[c])==b
                for s in incoming[c]:send(s,i,b+u);empty.append(s)
                assert len(set(x%D for x in Z[i]))==1 and Z[i][0]%D==c
                send(central,i,b)
        for s in empty:send(central,s,b+u)
    final={i:[None]*b for i in aux}
    for i in spec+regular[-1]:final[i]=[None]*D
    if u>1:final.update(pres)
    pool=blocks(spare(B,final)); wanted=set(range(k))
    for i in aux:
        if len(final[i])<D:
            c=Z[i][0]%D;wanted.remove(c)
    for i in aux:
        c=wanted.pop() if len(final[i])==D else Z[i][0]%D
        final[i]=[pool[c].pop()for _ in range(len(final[i])-1)]+[pool[extra].pop()]
    B.perm(final)
    for i in range(D):
        if i!=central:mv(i,central)
    B.check()
    assert all(len(t)==D-1 and len({a%D for a in t})==1 for t in Z)
    assert len({t[0]%D for t in Z})==D
    diff=B.moves-B.cut-B.core-4*((D-1)**2-(q-1)**2)
    assert abs(diff)<=100*b**3 and B.vol<=100*b**3 and B.vmax<=20*b**3
    print('PASS',b,h,seed,'n,m',q-1,D-1,'moves',B.moves,'cuts volume',B.vol,'regular delta',diff,flush=True)
if __name__=='__main__':
    for b in range(8,65):
        for h in range(2,b//4+1):layout(b,h)
    print('layouts up to b=64 OK',flush=True)
    args=list(map(int,sys.argv[1:]))
    if args:test(*args)
    else:
        for case in [(8,2,1),(12,3,2),(13,3,7),(16,4,1),(20,5,9),(24,6,5)]:test(*case)
