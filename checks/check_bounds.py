"""Exact rational checks for the limiting price estimates; no instance search."""
from fractions import Fraction as F
if not __debug__: raise RuntimeError("assertions required")
r=F(423,3716); f=F(351,3716); q=F(235,3716)
def Q(w):
    return max(0,min((1-w)/2,(w-F(1,2))/4))
for old,new in [(F(0),F('.075')),(F('.075'),F('.085')),(F('.085'),F('.088')),(F('.088'),F('.090'))]:
    inc=new if not old else new-old
    v=F(1,2)+F(9,2)*new+inc
    print("area promotion",old,new,"margin",1-new-v)
    assert v<1-new
p=F('.095')
assert F('.090')<F(1,11)
assert 1-2*p-F('.005')==F('.805')
assert Q(F('.805'))==F('.07625')
assert F(1,2)+F(9,2)*p+F('.005')-Q(F('.805'))/2 < 1-p
assert f<p and F(1,12)<f
assert 1-r==F(7,16)+F(19,4)*f
assert F(1,2)+F(9,2)*f-Q(1-2*f)/2==1-r
A=1-3*r+f
B=1+2*r-A
assert q==Q(A) and q<f
assert B==A-3*r+q
assert F(1,2)<A<=1-2*F(1,11)<F(5,6)
assert 11*r-2*f-q==1
print("bound",2-r,float(2-r))
for name,x in [('r',r),('F',f),('I3',A),('I3short',B),('A-fee',q),('Z_F',1-2*f),('Z-fee',Q(1-2*f))]:
    print(name,x*3716)
# Constraint equalities in the formal candidate (not a feasibility test).
n=3716
for loss,W in [(351,3293),(235,2798),(289,3014)]:
    z=n-2*loss
    small=2*n+2*loss-W-z
    rho=max(0,(z-n//2)//4)
    assert W==n//2+4*loss+(loss-min(loss,rho))//2
    assert (2*n-loss)*2+W+z+small==6*n
    print("formal four-move layers",loss,small,z,W)
