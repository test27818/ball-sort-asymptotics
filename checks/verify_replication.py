"""Finite checks of q-fold transfer. Each literal transfer is a legal top move.
Bulk permutations are applied as identity-checked macros of the top-segment
lemma, with ordinary and literal-expansion modes for comparison.
"""
from collections import Counter,defaultdict,deque
from random import Random
from math import gcd
import sys
if not __debug__:raise RuntimeError("enable assertions")
class Board:
    def __init__(self,N,literal=False):
        self.N=N
        self.cols=[list(range(i*N,(i+1)*N))if i else []for i in range(N)]
        self.literal=literal
        self.moves=self.macros=self.vol=self.peak=self.raw=0
    def check(self):
        assert all(len(x)<=self.N for x in self.cols)
        assert sorted(t for row in self.cols for t in row)==list(range(self.N,self.N**2))
    def send(self,i,j,n=1):
        if not n:return
        a,b=self.cols[i],self.cols[j]
        assert i!=j and n>0 and len(a)>=n and len(b)+n<=self.N
        b.extend(reversed(a[-n:]));del a[-n:];self.moves+=n
    def join(self,src,dst):
        # This expands an arbitrary-hole reordering using a slow physical method.
        # Pick column 0, empty its entire content into actual available positions.
        s=self.cols
        def empty(p):
            path=[]
            for j in range(1,self.N):
                while len(p[j])<self.N:
                    p[j].append(p[0].pop());path.append(j)
            assert not p[0]
            return path
        order=empty(dst)
        for j in range(1,self.N):self.send(0,j,self.N-len(s[j]))
        pos={v:(i,h) for i,row in enumerate(s)for h,v in enumerate(row)}
        def swap(cell,j):
            i,h=cell;n=self.N-h
            self.send(i,0,n);self.send(j,i);self.send(0,j);self.send(0,i,n-1)
        for i in range(1,self.N):
            for h,v in enumerate(dst[i]):
                a=(i,h);w=s[i][h]
                if w==v:continue
                b=pos[v];j=next(z for z in range(1,self.N) if z not in (i,b[0]))
                swap(a,j);swap(b,j);swap(a,j)
                pos[v]=a;pos[w]=b
        assert s==dst
        for j in reversed(order):self.send(j,0)
    def cut(self,plans):
        # Each key stores the height of its protected prefix, followed by its required suffix.
        items=set();goals=set();total=0;holes=[]
        for i,(h,layer) in plans.items():
            assert 0<=h<=len(self.cols[i]) and h+len(layer)<=self.N
            items.update(self.cols[i][h:]);total+=len(self.cols[i])-h
            for j,x in enumerate(layer):
                if x is None:holes.append((i,j))
                else:
                    assert x not in goals,(x,i)
                    goals.add(x)
        assert len(items)==total==len(goals)+len(holes) and goals<=items,(len(items),total,len(goals),len(holes))
        for (i,j),x in zip(holes,sorted(items-goals)):plans[i][1][j]=x
        if self.literal:
            dst=[row.copy()for row in self.cols]
            for i,(h,layer) in plans.items():dst[i][h:]=layer
            start=self.moves
            self.join(self.cols,dst)
            self.raw+=self.moves-start
        else:
            for i,(h,layer) in plans.items():self.cols[i][h:]=layer
        self.macros+=1;self.vol+=total;self.peak=max(self.peak,total)
    def replace(self,plans):
        self.cut({i:(len(self.cols[i])-len(v),v) for i,v in plans.items()})
def source(m,seed):
    # A genuine, deliberately nonoptimal complete word. Empty all rods in random order,
    # superpose some legal excursions that force the borrowed seats to change.
    rng=Random(seed);ev=list(range(1,m));rng.shuffle(ev);ev=[0]+ev
    V=Board(m,True);orig=V.send;word=[]
    def record(i,j,n=1):
        if n:word.append((i,j,n))
        orig(i,j,n)
    V.send=record
    for t,i in enumerate(ev[1:]):
        h=ev[t]
        if t<3:
            for x in ev[t+1:]:
                r=rng.randrange(m//3,m)
                V.send(x,h,r);V.send(h,x,r)
        V.send(i,h,m)
    dest=list(range(m));rng.shuffle(dest)
    by=defaultdict(list)
    for row in V.cols:
        for v in row:by[v%m].append(v)
    V.cut({i:(0,by[dest[i]]) for i in range(m)})
    V.check()
    # A preliminary empty might only have been visited during a proper prefix.
    assert all(len(row)==m-1 and {z%m for z in row}=={dest[i]}for i,row in enumerate(V.cols))
    return ev,word,dest
def test(b,q,p,delta,seed=2,literal=False):
    n=b*b;d=q-1;m=n+delta;R=d*n;r=d*m;D=q*m
    assert R%p==0
    ell=R//p
    assert p*p<2*R and ell*ell<q*n and delta>=0
    ev,word,dest=source(m,seed)
    L=max(1,int(m**.75))
    L=min((m-1)//q,L)
    W=Board(D,literal);stack=W.cols;send=W.send
    A=list(range(m))
    def BB(i):return list(range(m+d*i,m+d*(i+1)))
    # Low identities 0..d*delta-1 are fringe, followed by d*n main ones.
    def low(s):return s+d*delta
    V=[list(range(r,D))if i else []for i in A]
    retired={0};normal=ev[:n];extra=ev[n:]
    freq=Counter()
    for s,t,c in word:freq[s]+=c;freq[t]+=c
    bank=set(sorted(normal[1:-b],key=lambda i:freq[i])[:b])
    oldhosts=[j for i in A if i not in bank for j in BB(i)]
    assert len(bank)==b and len(oldhosts)>d*b*(b+1)//2
    def location(i,depth):
        if i in retired:return [i]*q
        if depth<=q*L:return [([i]+BB(i))[(depth-1)//L]]*q
        return [i]+BB(i)
    # Layer registration, including all affected top positions.
    remap={}
    for i in range(1,m):
        pair=[i]+BB(i);s={j:[]for j in pair}
        for depth in range(q*L,0,-1):
            for origin,j in zip(pair,location(i,depth)):s[j].append(stack[origin][-depth])
        remap.update(s)
    W.replace(remap)
    # The slow test keeps all bank slots other than the named B low reserve
    # physically in place. A request for a bank ticket uses a direct swap.
    Z=d*b*(b+1)//2;pool=[(j,a)for i in sorted(bank)for j in BB(i)for a in range(r)][:Z*b]
    assert len(pool)==Z*b
    available=[j for j in oldhosts if j not in BB(0)][:Z]
    assert len(available)==Z
    guards={s:pool[i*b:(i+1)*b] for i,s in enumerate(available)}
    # Digest of loans. The analytical version stores them in the offline inventory.
    debt={s:stack[s][-b:].copy()for s in guards}
    plans={j:(0,stack[j].copy())for i in bank for j in BB(i)}
    for s,cells in guards.items():
        for z,(j,h) in zip(debt[s],cells):plans[j][1][h]=z
    placeholders=[stack[j][t]for j,t in pool]
    nextdummy=iter(placeholders)
    loans=iter(available);queue=defaultdict(deque)
    # Plan seed rows and the special B at time zero as a joint permutation.
    for i in normal[-b:]:plans[i]=(0,stack[i].copy())
    for j in BB(0):plans[j]=(0,stack[j].copy())
    ph={};backup={}
    for a in range(d):
        host=BB(0)[a]
        for z in range(b):
            group=a*b+z
            material=[]
            for i in normal[n-(b-z):]:
                indices=[low(group*b+j) for j in range(b)]
                material.append([stack[i][j]for j in reversed(indices)])
                for j in indices:plans[i][1][j]=next(nextdummy)
            fake=[stack[host][r+z*b+j]for j in range(b)]
            for j,v in enumerate(fake):ph[v]=low(group*b+j)
            if z==0:
                plans[host][1][r:r+n]=sum([v[::-1]for v in material],[]);material=[]
            material.append(fake)
            for row in material:
                s=next(loans);plans[s]=(D-b,row);queue[group].append(s)
        for j,v in enumerate(stack[host][r+n:]):ph[v]=a*delta+j
    W.cut(plans);W.check()
    def col(ball):return ph.get(ball,ball%D)
    bankcost=0;switches=0;epoch=1;pre=Counter()
    for i in normal[-b:]:
        for a in range(d):
            for z in range(b):
                if normal.index(i)>=n-(b-z):pre[i,a*b+z]=1
    def topkey(s):return (s-m)//d
    def core_steps():
        for s,t,c in word:
            if len(retired)==m:
                assert len(V[s])>=c and len(V[t])+c<=m
                V[t].extend(reversed(V[s][-c:]))
                del V[s][-c:]
                send(s,t,c*q)
            else:
                for _ in range(c):yield s,t
    for src,dst in core_steps():
        if src in bank or dst in bank:bankcost+=q
        u=m-len(V[src])+1;v=m-len(V[dst])
        assert 1<=u<=m and 1<=v<=m
        x=V[src].pop();V[dst].append(x)
        for s,t in zip(location(src,u),location(dst,v)):
            assert s not in guards and t not in guards and stack[s][-1]%D==x
            send(s,t)
        if src not in retired and u==L:
            for old in BB(src):
                if old not in guards:continue
                nxt=next(j for j in oldhosts if j not in guards and (topkey(j)in retired or 2*(m-len(V[topkey(j)]))<=L))
                newitems=stack[nxt][-b:].copy()
                cells=guards.pop(old)
                plan={old:(D-b,debt.pop(old)),nxt:(D-b,stack[old][-b:].copy())}
                for (j,h),item in zip(cells,newitems):
                    if j not in plan:plan[j]=(0,stack[j].copy())
                    plan[j][1][h]=item
                W.cut(plan);guards[nxt]=cells;debt[nxt]=newitems
                for seq in queue.values():
                    if old in seq:seq[seq.index(old)]=nxt
                switches+=1
        if src not in retired and not V[src]:
            assert ev[epoch]==src and all(len(stack[z])==r for z in [src]+BB(src))
            if epoch<n:
                open_slots=[]
                for a,s in enumerate(BB(src)):
                    seq=queue[a*b+epoch%b]
                    take=[seq.popleft()for _ in range(b)]
                    take.sort(key=lambda j:int(any(v in ph for v in stack[j][-b:])))
                    for j in take:send(j,s,b)
                    open_slots.extend(take)
                for j in reversed(range(d*b)):
                    s=open_slots.pop();send(src,s,b);queue[j].append(s)
                for s in BB(src):send(src,s,delta)
            else:
                for s in BB(src):send(src,s,m)
            retired.add(src);epoch+=1
    assert epoch==m and all(len(stack[i])==D-q and set(x%D for x in stack[i])=={r+dest[i]} for i in A)
    assert {x for j in guards for x in stack[j][-b:]}==set(placeholders)
    loanplan={s:(D-b,debt[s])for s in guards}
    for (j,t),ball in zip(pool,placeholders):
        if j not in loanplan:loanplan[j]=(0,stack[j].copy())
        loanplan[j][1][t]=ball
    W.cut(loanplan);W.check()
    main=[BB(normal[y*b+z])[a] for a in range(d) for z in range(b) for y in range(b)]
    aux=[j for i in extra for j in BB(i)]
    for i,s in enumerate(main):
        assert Counter(col(x) for x in stack[s][r:r+n])==Counter({low(i//b*b+c):b for c in range(b)})
        assert all(col(x)<d*delta for x in stack[s][r+n:])
    # Next two phases have a separate slot layout; verify material in full, with a cut
    # permutation whenever the active set changes. Timing is tested by exact end states.
    report=(b,q,p,delta,sum(z for _,_,z in word),switches,bankcost)
    return W,report,main,aux,ph,dest
def finish(b,q,p,delta,seed=2,literal=False):
    board,report,main,aux,ph,dest=test(b,q,p,delta,seed,literal)
    D=board.N;n=b*b;m=n+delta;d=q-1;r=d*m;R=d*n;ell=R//p
    stack=board.cols;send=board.send
    A=list(range(m))
    # Identity-preserving layout change. Common bottom prefixes are never charged
    # when unchanged. On --literal cut(), every reorder also runs as stack transfers.
    def layout(rows):
        used={z for row in rows for z in row if z is not None}
        remaining=iter(sorted({z for row in stack for z in row}-used))
        plans={}
        for i,row in enumerate(rows):
            row=[next(remaining) if z is None else z for z in row]
            t=0
            while t<min(len(row),len(stack[i])) and row[t]==stack[i][t]:t+=1
            if t!=len(row) or t!=len(stack[i]):
                plans[i]=(t,row[t:])
        assert next(remaining,None) is None
        if plans:board.cut(plans)
        board.check()
    def low(c):return c+d*delta
    def color(z):return ph.get(z,z%D)
    wanted=[low((i-b)%R) for i in range(R)]
    block={c:(i-1)%p for i,c in enumerate(wanted)}
    base=[a.copy() for a in stack]
    held=max(b,p)
    nrun=R-held
    # pay[named color] consists of b monochromatic stacks, initially preselected.
    pay=defaultdict(list);roll=defaultdict(deque)
    for s in main[-b:]:
        chunks=defaultdict(list)
        for z in reversed(base[s][r:r+n]):chunks[color(z)].append(z)
        for c,arr in chunks.items():
            assert len(arr)==b and all(v not in ph for v in arr[1:])
            pay[c].append(arr)
    for j in range(p):
        for i in range(R-(p-1-j),R):
            roll[j].append([v for v in reversed(base[main[i]][d*delta:r]) if block[color(v)]==j])
    # 'stock' is the material held in the fringe inventory, ordered as a stack;
    # its live volume stays constant and the outgoing q*delta names are actual.
    stock=[]
    cash=q*delta
    if cash:
        material=defaultdict(list)
        for s in aux:
            for z in base[s]:material[z%D].append(z)
        for c in wanted:
            assert len(material[c])==cash
            stock.append(material.pop(c))
        reserve=[z for arr in material.values() for z in arr]
        stock=sum(reversed(stock),reserve[cash:])
        assert len(stock)==len(aux)*D-cash
    used=n+b+p*(p+1)//2
    spare=D-len(aux)-used
    assert spare>0,(q,b,p,spare)
    def distribute(w,arr):
        for j in reversed(aux):
            h=D-(cash if j==aux[-1]else 0)
            w[j]=arr[-h:];arr=arr[:-h]
        assert not arr
    def snapshot(labels,bank):
        return defaultdict(list,{c:[stack[j][-bank:]for j in cols]for c,cols in labels.items()})
    for a in range(0,nrun,spare):
        end=min(nrun,a+spare)
        hosts=iter([i for i in range(D) if i not in aux and i not in main[a:end]])
        rows=[row.copy()+[None]*(D-len(row))for row in base]
        for i in main[-held:]:rows[i]=[None]*D
        distribute(rows,stock[:])
        def load(labels,width,empty):
            out=defaultdict(list)
            for c,arrs in labels.items():
                for arr in arrs:
                    j=next(hosts);assert len(arr)==width
                    rows[j][-width:]=arr;out[c].append(j)
            free=[]
            for i in range(empty):
                j=next(hosts);rows[j]=rows[j][:-width];free.append(j)
            return out,free
        X,E=load(pay,b,b);Y,F=load(roll,ell,p)
        layout(rows)
        for i in range(a,end):
            s=main[i];c=wanted[i]
            assert stack[s]==base[s]
            if cash:send(s,aux[-1],delta)
            target={low(i//b*b+j):E.pop()for j in range(b)}
            for _ in range(n):
                send(s,target[color(stack[s][-1])])
            for v,j in target.items():X[v].append(j)
            target=[F.pop()for _ in range(p)]
            for _ in range(R):send(s,target[block[color(stack[s][-1])]])
            for v,j in enumerate(target):Y[v].append(j)
            if cash:
                send(s,aux[-1],d*delta);assert not stack[s]
                incoming=stack[aux[-1]][-cash:]
                stock=stack[aux[-1]][-cash:]+stock[:-cash]
                assert all(z%D==c for z in stack[aux[-1]][-2*cash:-cash])
                # Reorder the full fringe to expose the named items, then actually send.
                plan=[arr.copy()for arr in stack]
                full=stock+stack[aux[-1]][-2*cash:-cash]
                for j in aux:
                    plan[j]=full[:D];full=full[D:]
                layout(plan);send(aux[-1],s,cash)
            assert len(stack[s])==cash
            incoming=X.pop(c);assert len(incoming)==b
            incoming.sort(key=lambda j:int(stack[j][-b]in ph))
            for j in incoming:send(j,s,b);E.append(j)
            assert stack[s][-1] in ph and all(z%D==c for z in stack[s][:-1])
            group=i%p
            for _ in range(p):
                j=Y[group].pop(0);send(j,s,ell);F.append(j)
            assert len(stack[s])==D
            assert len(E)==b and len(F)==p
            assert all(block[z%D]==group for z in stack[s][-R:])
            base[s]=stack[s].copy()
        pay=snapshot(X,b);roll=snapshot(Y,ell)
    # Tail masking as in the general proof; all exceptional rods and borrowed
    # shallow seats are selected. Remaining top centers are grouped by block.
    clean=[[] for _ in range(D)]
    for i in A:clean[i]=base[i][:D-q]
    for s in main[:nrun]:clean[s]=base[s].copy()
    done={v for row in clean for v in row}
    bag=defaultdict(list)
    for z in sorted({v for row in stack for v in row}-done):
        if z not in ph:bag[z%D].append(z)
    for i in range(nrun,R):
        s=main[i];c=wanted[i]
        clip=next(z for z in ph if ph[z]==c)
        clean[s]=[bag[c].pop()for _ in range(n+cash-1)]+[clip]
    for i in range(nrun,R):
        for c in wanted:
            if block[c]==i%p:clean[main[i]]+=[bag[c].pop()for _ in range(p)]
    for j in aux:clean[j]=[None]*D
    layout(clean)
    # All main B have the fake object on the permanent part. The upper part
    # of the group z contains exactly the true objects owed to the next group.
    for i,s in enumerate(main):
        assert stack[s][-R-1] in ph
        assert Counter(z%D for z in stack[s][-R:])==Counter({c:p for c in wanted if block[c]==i%p})
    base=[a.copy()for a in stack]
    groups=[main[i::p] for i in range(p)]
    incoming=defaultdict(list)
    for s in groups[-1]:
        by=defaultdict(list)
        for z in reversed(stack[s][-R:]):by[z%D].append(z)
        for c,arr in by.items():incoming[c].append(arr)
    schedule=sum(groups[:-1],[])
    spare=min(m//2,D-1-ell**2-ell)
    assert spare>0
    for a in range(0,len(schedule),spare):
        chosen=schedule[a:a+spare]
        hosts=iter([s for s in range(1,D) if s not in chosen])
        rows=[arr.copy()+[None]*(D-len(arr))for arr in base]
        for s in groups[-1]:rows[s]=[None]*D
        rows[0]=[None]*R
        X=defaultdict(list)
        for c,blocks in incoming.items():
            for row in blocks:
                s=next(hosts);rows[s][-p:]=row;X[c].append(s)
        free=[]
        for _ in range(ell):
            j=next(hosts);del rows[j][-p:];free.append(j)
        layout(rows)
        for s in chosen:
            i=main.index(s);c=wanted[i]
            mem={v:free.pop()for v in wanted if block[v]==i%p}
            for _ in range(R):send(s,mem[stack[s][-1]%D])
            for v,j in mem.items():X[v].append(j)
            assert stack[s][-1] in ph
            send(s,0)
            picks=X.pop(c);assert len(picks)==ell
            for j in picks:send(j,s,p);free.append(j)
            assert len(stack[s])==D-1 and set(t%D for t in stack[s])=={c}
            base[s]=stack[s].copy()
        incoming=snapshot(X,p)
    rest=set(v for row in stack for v in row)
    final=[[]for _ in range(D)]
    for i in A:final[i]=base[i][:D-q]
    for s in schedule:final[s]=base[s]
    left=rest-set(v for row in final for v in row)
    by=defaultdict(list)
    for z in left:by[z%D].append(z)
    for i in A:final[i]+=by[r+dest[i]]
    for j in groups[-1]:final[j]=by[wanted[main.index(j)]]
    for c,j in enumerate(aux):final[j]=by[c]
    layout(final)
    board.check()
    assert all(len(row)==D-1 and len(set(z%D for z in row))==1 for row in stack)
    assert len(set(row[0]%D for row in stack))==D
    print('PASS b,q,p,delta,mother_length,switches,early_contacts',report,'D',D,'formal_moves',board.moves-board.raw,
      'macros',board.macros,'macro_items',board.vol,'expanded',board.raw,'peak',board.peak,flush=True)
if __name__=='__main__':
    if len(sys.argv)>1:finish(*map(int,sys.argv[1:]))
    else:
        for args in [(4,2,4,0,23,1),(5,2,5,2,3,1),(6,3,9,0),(6,3,9,3),(8,4,16,2)]:finish(*args)
