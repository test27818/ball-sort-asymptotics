"""Physical checks for the lifting lemma. Uses deliberately slow adjacent swaps.
No asymptotic bound or optimality claim for the test implementation itself.
"""
from collections import defaultdict
import hashlib
if not __debug__: raise RuntimeError('enable assertions')
SIX="""17 27 37 47 67 62 63 57 65 14 61 61 67
46 26 46 26 24 52 56 54 52 52 56 56
35 45 45 45 25 42 45 43 45
24 24 24 24 64 54 25 26 24
62 62 32 36 12 32 32 31 36 32
13 53 53 13 53 15 15 13 13 41 41 41 21 24 54 25 71 32 62"""
def board(n):return [list(range(1,n+2)) for _ in range(n)]+[[]]
def replay(n,moves):
    s=board(n)
    for i,j in moves:
        assert 0<=i<=n and 0<=j<=n and i!=j and s[i] and len(s[j])<n+1
        s[j].append(s[i].pop())
    assert all(len(c)==n and len(set(c))==1 for c in s)
    assert sorted(c[0] for c in s)==list(range(1,n+2))
    return [c[0] for c in s]

def lift(n,steps,k,chunk):
    target=replay(n,steps);N=n+1;M=N+k
    t=board(n);extra=[];events=[];seen=set()
    for i,j in steps:
        t[j].append(t[i].pop());extra.append((i,j))
        if i<n and i not in seen and len(t[i])==1:
            q=next(col for col in range(N) if col!=i and len(t[col])<N)
            extra.append((i,q));events.append((len(extra),i));extra.append((q,i))
            seen.add(i)
    assert len(events)==n and replay(n,extra)==target
    # The test adds a detour at first singleton on every row to stress the interfaces.
    initial=board(n+k)
    order=list(range(n))+[M-1]+list(range(n,M-1))
    p=[initial[j] for j in order];moves=[]
    def mv(i,j):
        assert i!=j and p[i] and len(p[j])<M
        p[j].append(p[i].pop());moves.append((order[i],order[j]))
    def at(pos):return p[pos[0]][pos[1]]
    def exchange(x,y,H):
        if x==y:return
        assert H not in (x[0],y[0]) and not p[H] and all(len(c)==M for i,c in enumerate(p) if i!=H)
        def adj(A,idx):
            C=next(i for i in range(M) if i not in (A,H))
            a=M-2-idx
            for _ in range(a):mv(A,H)
            for i,j in [(C,H),(A,C),(A,H),(C,A),(H,A),(H,C)]:mv(i,j)
            for _ in range(a):mv(H,A)
        i,a=x;j,b=y
        r,z=at(x),at(y)
        if i==j:
            a,b=sorted((a,b))
            for v in range(a,b):adj(i,v)
            for v in range(b-2,a-1,-1):adj(i,v)
        else:
            for v in range(a,M-1):adj(i,v)
            for v in range(b,M-1):adj(j,v)
            mv(i,H);mv(j,i);mv(H,j)
            for v in reversed(range(b,M-1)):adj(j,v)
            for v in reversed(range(a,M-1)):adj(i,v)
        assert at(x)==z and at(y)==r
    top=[(N,M-1-i) for i in range(k)]
    def give(H):
        for _ in range(k):mv(N,H)
    def park(H):
        for _ in range(k):mv(H,N)
    for q in top:
        src=next((i,a)for i in range(N,M)for a in range(M) if (i,a) not in top and p[i][a]==target[n]+k) if at(q)!=target[n]+k else q
        exchange(q,src,n)
    give(n)
    def addr(e):
        return [(i,a)for i in range(N,M)for a,v in enumerate(p[i]) if v==target[e]+k]
    transition=defaultdict(list)
    # Assemble a recursive lending tree with frozen positions, using the exact minima.
    states=[tuple([N]*n+[0])]
    for i,j in extra:
        s=list(states[-1]);s[i]-=1;s[j]+=1;states.append(tuple(s))
    levels=0
    def plan(ids,avoid,depth):
        nonlocal levels
        levels=max(levels,depth)
        if len(ids)==1:return (ids,[])
        lo,hi=events[ids[0]][0],events[ids[-1]][0]
        minimum=[min(row[j] for row in states[lo:hi+1])for j in range(N)]
        places=[(j,k+h) for j,v in sorted(enumerate(minimum),key=lambda x:-x[1]) if j not in avoid for h in reversed(range(v))]
        if len(places)<len(ids)*k:raise ValueError('short toy tree')
        children=[];off=0;mid=len(ids)//2
        for sub in [ids[:mid],ids[mid:]]:
            spots=places[off:off+len(sub)*k];off+=len(spots)
            ban=avoid|{v[0] for v in places[:len(ids)*k]}
            children.append((spots,plan(sub,ban,depth+1)))
        return (ids,children)
    def register(node,storage):
        ids,children=node
        lo,hi=events[ids[0]][0],events[ids[-1]][0]
        if not children:
            transition[lo].append(list(zip(storage,top)))
        else:
            pairs=list(zip(storage,[p for sp,_ in children for p in sp]))
            transition[lo].append(pairs)
            for sp,ch in children:register(ch,sp)
            transition[hi].append(pairs[::-1])
    t=0
    for i in range(0,n,chunk):
        group=list(range(i,min(n,i+chunk)))
        plan0=plan(group,set(),0)
        regs=[q for m in group for q in addr(events[m][1])]
        assert len(regs)==len(group)*k
        register(plan0,regs)
        for moment,H in [events[m] for m in group]:
            for j,l in extra[t:moment]:mv(j,l)
            t=moment
            for pairs in transition[t]:
                park(H)
                for a,b in pairs:exchange(a,b,H)
                give(H)
            assert p[H]==[target[H]+k]*k
    for j,l in extra[t:]:mv(j,l)
    for i in range(N):assert p[i]==[target[i]+k]*(n+k)
    assert all(v<=k for c in p[N:] for v in c)
    # Clear one core temporarily, fix all low colors, then restore padding.
    spare=[]
    for i in range(1,M):
        while len(p[i])<M:mv(0,i);spare.append(i)
    assert not p[0]
    places=[(j,a)for j in range(N,M)for a,v in enumerate(p[j])if v<=k]
    assert len(places)==k*(M-1)
    # Move low tokens to the bottom M-1 positions while preserving the number of parking balls.
    # Reassign parking to exactly one per helper for the final withdrawal.
    for j in range(N,M):
        while sum(v>k for v in p[j])>1:
            i=next(i for i in range(N,M)if all(v<=k for v in p[i]))
            a=next(a for a,v in enumerate(p[j]) if v>k)
            exchange((j,a),(i,M-1),0)
    for j in range(N,M):
        a=next(a for a,v in enumerate(p[j])if v>k)
        exchange((j,a),(j,M-1),0)
    for j in range(N,M):
        col=j-N+1
        for a in range(M-1):
            if p[j][a]!=col:
                nxt=next((r,s)for r in range(j+1,M)for s in range(M-1)if p[r][s]==col)
                exchange((j,a),nxt,0)
    for j in range(1,M):mv(j,0)
    replay(n+k,moves)
    checksum=hashlib.sha256(repr(moves).encode()).hexdigest()[:16]
    print(f'{n} -> {n+k}: {len(moves)} single-ball moves; tree depth {levels}; replay OK; checksum {checksum}')
    return moves
if __name__=='__main__':
    six=[(int(a)-1,int(b)-1)for a,b in SIX.split()]
    assert len(six)==72
    for k,c in [(1,1),(1,3),(2,2),(2,4),(3,2)]:
        lift(6,six,k,c)
