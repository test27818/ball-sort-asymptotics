"""Independent exact and reduced checks for 08–11. No full-board simulation."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from math import log
from itertools import product
if not __debug__:raise RuntimeError('enable assertions')
class Pow(tuple):
    def __new__(cls,x,y=0):return tuple.__new__(cls,(x,y))
    def __mul__(self,o):return Pow(self[0]+o[0],self[1]+o[1])
    def __truediv__(self,o):return Pow(self[0]-o[0],self[1]-o[1])
    def __pow__(self,k):return Pow(self[0]*k,self[1]*k)
def exact():
    U=Pow(3716);B=Pow(1858);V=Pow(3293,303);x=U/V;R=Pow(3221,-357);T=Pow(0,3716)
    A=R/x;cx=A/x;Q=U*x*x/A;D=U*Q/V;L=cx/D;K=V/R
    assert (A,cx,Q,D,L,K)==((2798,-54),(2375,249),(1764,-552),(2187,-855),(188,1104),(72,660))
    VY=V*K;LY=Pow(62,878);VD=VY*LY;VP=V*L
    assert (VY,VD,VP)==((3365,963),(3427,1841),(3481,1407))
    assert V*U==Pow(7009,303)
    for name,v,c,l,w,zz in [
        ('P',VP,Pow(1858,-1858),Pow(0),A,Pow(3246,-902)),
        ('Y',VY,Pow(1827,-439),LY,V,Pow(3014,-1790)),
        ('D',VD,Pow(1858,-1858),Pow(0),VY**2/U/T,Pow(3138,-34))]:
        a=U/v; z=v**2/U/T; h=U/w; rr=v/T
        assert z==zz and z*U==rr*v and a*rr==U/T
        if name=='Y':
            assert c**2*l==U and w==c*l*a**4*T
            b=h*a
            assert c*a*l*b==z and b*U/z==c/a
            assert w/a/(c*a)==l*U/z and h/T*w/a==rr
            assert U/z==U/(VY**2/U/T)
            assert (rr/(c*a))[0]>0 and (w/a/(c*a))[0]>0
        else:
            assert c**2*T==U and w==c*a**4*T**2
            b=B*a*Pow(0,1858)
            assert z==h*a*b and w/a==b*U/z and c/a==U/z*h*a
            assert rr*b==U*c and b/a*c==U and rr/(h*a)>Pow(0)
        assert h*a<B and rr>B and U/z>Pow(0)
        print(name,'V,R,C,Z,W,h',v,rr,c,z,w,h)
    assert Q/x==U/A*x and D==x*Q
    assert x==K*(U/VY) and x==(U/VP)*L and x==K*LY*(U/VD)
    assert U/(VY**2/U/T)*x<B/x
    assert 2*3481<7009 and 3716+2187+495<7009 and 3716+702+423*2+351<7009
    assert 2*3293+62+351==6999 and 1858+1634<3716 and 3481-1858<1633
    for lg,mm in [(F(1),F(0)),(F(0),F(1))]:
        r=(423*lg-303*mm)/3716
        f=F(4,19)*(lg-r-7*lg/16)-21*mm/76
        A0=lg-3*r+f
        q=(A0-lg/2)/4-3*mm/8
        BB=A0-3*r+q
        zz=lg-2*f-mm
        zq=(zz-lg/2)/4-3*mm/8
        assert f==(351*lg-963*mm)/3716
        assert A0==(2798*lg-54*mm)/3716 and BB==(1764*lg-552*mm)/3716
        assert q==(235*lg-1407*mm)/3716 and zq==(289*lg-1841*mm)/3716
        assert A0+BB==lg+2*r and 47*r==9*lg/2+9*f-3*mm/2
        assert lg-r==7*lg/16+19*f/4+21*mm/16
    assert F(13)-3*F(303,76)==F(79,76)>0
    assert F(303,76)/(47+F(36,19))==F(303,3716)
    print('two independent coefficients OK',F(7009,3716),F(303,3716))
def days(f,m,k,x,stages):
    assert k%(f*m*x)==0
    rr=m*k;v=rr*f;cap=64*v
    i0=4;i1=i0+stages
    lo=i0//f*f;hi=((i1+f-2)//f+1)*f
    first=Counter(); initial=Counter(); G=Counter(); cohort=Counter(); marks=Counter()
    for j in range(lo,hi):
        b=j//f*f
        for y0 in range(m):
            for z in range(m*f):
                y=y0;e=z//f
                count=k//(m*f)
                initial[(b-6*f)*m+z]+=count
                first[(j-2*f)*m+y]+=count
                r=cap
                for a in range(j-2*f,j+6*f):
                    if i0<=a<i1 and a<=j<a+f:
                        r-=rr
                        marks[a,j,y,e]+=count
                    yn=(y+e)%m
                    u=a*m+y;vv=(a+1)*m+yn
                    assert 0<vv-u<2*m
                    G[u,vv]+=count*r
                    y=yn
                cohort[j]+=count*(cap-r)
        assert cohort[j]==rr*rr*len(set(range(i0,i1))&set(range(j-f+1,j+1)))
    assert set(first.values())=={k}==set(initial.values())
    assert all(g%(k*k)==0 and g<=10*64*f*f*k*k for g in G.values())
    assert len(marks)==stages*f*m*m and set(marks.values())=={k//m}
    for a in range(i0,i1):
        for y in range(m):
            for e in range(m):
                rsum=sum(marks[a,j,y,e]*(cap-(a-max(j-f+1,i0)+1)*rr) for j in range(a,a+f))
                assert rsum%(k*k)==0
    print('appointment cohorts',f,m,k,stages,'date pairs',len(G),'max squares',max(G.values())//(k*k))
def tiers():
    for n in (1,2,4,8,16,32):
        for sign in (-1,1):
            g=4096;d=g//n;g2=g//64;k=g*2
            eps2=-(-1)**(n-1)*sign
            pairs=defaultdict(Counter); short=defaultdict(Counter)
            for r in range(g):
                enter=20*g-sign*(r%g)
                a=[14*g-4*j*d+sign*(-1)**j*(r%d) for j in range(n)]
                end=5*g+eps2*(r%g)
                enter2=20*g2-eps2*(r%g2)
                for idx,(delta,mass) in enumerate([(32*g-enter,8*g),(enter-a[0],4*g),(a[-1]-end,2*g),(end-enter2,g),(end+g,g)]):
                    assert 3*g<=delta<=13*g
                    pairs[idx][delta]+=1
                    assert (k//g)*mass*k%(k*k)==0
                for j,(l,r2) in enumerate(zip(a,a[1:])):
                    assert 2*d<=l-r2<=6*d
                    short[j][l-r2]+=1
                    assert (3*g-(j+1)*d)%d==0
            assert all(max(row.values())<=2 for row in pairs.values())
            assert all(max(row.values())<=n for row in short.values())
    for P in (8,16,32,64):
        M=[0]+[1<<(max(1,i//P).bit_length()-1)for i in range(1,8193)]
        pref=[0]
        for val in M[1:]:pref.append(pref[-1]+val)
        for i in range(2*P,len(M)):assert 40*P*pref[i//2]>=i*i and M[i]*P<=i
    print('auxiliary gaps, modular counts, signed transitions and capacity OK')
def table(f,h,z,x):
    # A literal W table. Each row of the Y table covers 1 group of rows of 1 age.
    assert h%f==0
    before=Counter(); reads=defaultdict(set)
    for i in range(h):
        j=i//(h//f)
        for col in range(h):
            for r,c in product(range(z),range(x)):
                rr=(i%(h//f))*z+r
                key=j,rr,col*x+c
                before[key]+=1;reads[col,j].add(key)
    assert set(before.values())=={1} and len(before)==h*h*z*x
    assert all(len(reads[col,j])==h*z*x//f for col,j in product(range(h),range(f)))
    # Reverse W on P,D. Fill columns from h row groups, split complementary pieces.
    sticks=defaultdict(list)
    for i in range(h):
        for r in range(x):
            for c in range(h*z):sticks[i,c//z].append((i*x+r,c))
    got=Counter()
    for col in range(h):
        for i in range(h):
            stack=sticks[i,col]
            cut=((col-i)%h)*len(stack)//h
            for chunk in (stack[:cut],stack[cut:]):
                for r,c in reversed(chunk):got[r,c]+=1;assert c//z==col
    assert set(got.values())=={1} and len(got)==h*h*z*x
    print('Y table, reversed W stack pieces OK',f,h,z,x)
if __name__=='__main__':
    exact();tiers()
    for args in [(2,4,16,2,5),(4,8,64,2,11),(8,8,128,2,17),(16,4,128,2,7)]:days(*args)
    for args in [(2,8,6,2),(4,16,8,3),(8,32,4,4)]:table(*args)
