"""Replay individual LIFO transfers in isolated P/D and Y rectangles.
The surrounding stack allocator, calendar and size asymptotics are not simulated.
"""
from itertools import product
from collections import Counter
if not __debug__: raise RuntimeError("enable assertions")
class Replay:
    def __init__(self,rows,colors):
        self.rows=rows;self.colors=colors
        self.stacks={('R',i):[i*colors+j for j in reversed(range(colors))]for i in range(rows)}
        self.capacity={s:colors for s in self.stacks}
        self.moves=bytearray(rows*colors)
    def pop(self,s):
        return self.stacks[s].pop()
    def push(self,s,b,cap):
        stack=self.stacks.setdefault(s,[])
        assert self.capacity.setdefault(s,cap)==cap and len(stack)<cap
        stack.append(b)
        self.moves[b]+=1
    def close(self):
        assert set(self.moves)=={4}
        for key,stack in self.stacks.items():
            if key[0]=='T':
                j=key[1]
                assert len(stack)==self.rows and sorted(stack)==list(range(j,len(self.moves),self.colors))
            else:assert not stack
        assert sum(1 for key in self.stacks if key[0]=='T')==self.colors
        print('LIFO hits all endpoints once:',self.rows,self.colors,len(self.moves)*4,'single-ball moves')
def reverse_w(F,x,h):
    C=h*F*x**4;U=F*C*C;V=U//x;R=V//F;W=U//h;Z=V*R//U;b=C*x*F
    assert Z==h*x*b and b*R==C*U
    g=Replay(R,V)
    # A logical W edge may be two distinct tops. Pop every old edge by column.
    for group in range(R//(h*x)):
        for i in range(h):
            for ri in range(x):
                r=(group*h+i)*x+ri
                for c in range(V):
                    ball=g.pop(('R',r));assert ball%V==c
                    j=c//(W//x);split=((j-i)%h)*W//h
                    offset=ri*(W//x)+c%(W//x)
                    part=int(offset>=split)
                    g.push(('W',i,j,part),ball,W-split if part else split)
        for j,i,part in product(range(h),range(h),range(2)):
            edge=('W',i,j,part)
            while g.stacks.get(edge):
                ball=g.pop(edge);c=ball%V
                g.push(('Z',group,c//b),ball,Z)
    assert sum(key[0]=='Z' for key in g.stacks)==U
    for c0 in range(V//b):
        for group in range(R//(h*x)):
            for _ in range(Z):
                ball=g.pop(('Z',group,c0));r,c=divmod(ball,V)
                g.push(('C',r//(C//x),c//x),ball,C)
        for xs in range(c0*b//x,(c0+1)*b//x):
            for rowblock in range(R//(C//x)):
                for _ in range(C):
                    ball=g.pop(('C',rowblock,xs));c=ball%V
                    assert c//x==xs
                    g.push(('T',c),ball,R)
    g.close()
def forward_w(F,x,h,K):
    C=h*F*x**4;U=K*C*C;V=U//x;R=V//F;W=U//h;Z=V*R//U;b=h*x
    assert h%F==0 and Z==K*b*C*x
    g=Replay(R,V)
    groups=R//(C*x);tables=R//b
    # Each actual block of C*x rows gets a different cyclic order of Z slices.
    # Rotate the palette index within bands of K full tables.
    assert tables%K==0
    def palette(tab,age):return tab*F+age
    def address(group,tab,age):
        return (group,age,tab//K),(tab+group)%K
    for group in range(groups):
        # Assign one C to each group of U/Z palettes that must fill the same layer.
        # The group is taken across Z towers, never along a single tower.
        towers=[(age,chunk)for age in range(F)for chunk in range(tables//K)]
        width=U//Z
        assert len(towers)%width==0
        for ri in range(C*x):
            r=group*C*x+ri
            for c in range(V):
                ball=g.pop(('R',r));assert ball%V==c
                tab,age=divmod(c//b,F)
                key,layer=address(group,tab,age)
                tower=age*(tables//K)+tab//K
                g.push(('C',ri//x,tower//width,layer),ball,C)
        for batch in range(len(towers)//width):
            for layer in reversed(range(K)):
                for block in range(C):
                    for _ in range(C):
                        ball=g.pop(('C',block,batch,layer));c=ball%V
                        tab,age=divmod(c//b,F);key,actual=address(group,tab,age)
                        assert actual==layer
                        g.push(('Z',key),ball,Z)
    assert sum(key[0]=='Z' for key in g.stacks)==U
    # Unwind a block of K tables in the order specific to each row group.
    # Table addresses are kept distinct in this local test of incidence.
    for chunk in range(tables//K):
        for layer in range(K):
            for group,age in product(range(groups),range(F)):
                tab=chunk*K+(layer-group)%K
                key,_=address(group,tab,age)
                for _ in range(Z//K):
                    ball=g.pop(('Z',key));r,c=divmod(ball,V)
                    assert c//b==palette(tab,age)
                    i=age*(h//F)+r//(W//x)
                    g.push(('W',tab,i,c%b//x),ball,W)
        for tab in range(chunk*K,(chunk+1)*K):
            for j,age in product(range(h),range(F)):
                for s in range(h//F):
                    i=age*h//F+s
                    for _ in range(W):
                        ball=g.pop(('W',tab,i,j));c=ball%V
                        assert c//x==palette(tab,age)*h+j
                        g.push(('T',c),ball,R)
    g.close()
if __name__=='__main__':
    for args in [(2,1,4),(4,1,4),(2,2,1)]:reverse_w(*args)
    for args in [(2,1,4,2),(4,1,4,2),(2,2,2,1)]:forward_w(*args)
