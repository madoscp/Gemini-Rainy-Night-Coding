"""Compile the approved art, offline native sprite cels and compact pixel indexes."""
from pathlib import Path
import base64,io,json
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as ndi
import hands,eye,glass
root=Path(__file__).resolve().parents[1]
src=root/'source';app=root/'wallpaper';checks=root/'checks';work=root/'work'
for p in (work,checks,app):p.mkdir(exist_ok=True)
im=Image.open(src/'wallpaper_native.png').convert('RGB')
W,H=im.size
assert (W,H)==(960,540)
rgb=np.array(im);r,g,b=rgb.astype('int16').transpose(2,0,1)
y,x=np.indices((H,W))
def idx(m):return np.flatnonzero(m).tolist()
def spans(m):
    flat=m.reshape(-1)
    return np.flatnonzero(np.diff(np.r_[0,flat,0])).tolist()
def mask(name):return np.array(Image.open(src/'assets/masks'/f'{name}.png'))>0
def polygon(p):
    temp=Image.new('1',(W,H))
    ImageDraw.Draw(temp).polygon(p,1)
    return np.array(temp)
def rect(l,t,w,h):return (x>=l)&(x<l+w)&(y>=t)&(y<t+h)
art={'w':W,'h':H,'cels':{}}
atlas=[rgb.reshape(-1,3)]
audit={}
def add(label,data,key):
    X,Y,frames=data
    w,h=frames[0].size
    f=np.stack([np.array(frame) for frame in frames])
    assert np.array_equal(f[0],rgb[Y:Y+h,X:X+w]),label
    diff=(f!=f[0]).any((0,3))
    m=np.zeros_like(r,dtype=bool);m[Y:Y+h,X:X+w]=diff
    audit[key]=audit.get(key,False)|m
    art['cels'][label]=[X,Y,w,h,len(frames),sum(len(z) for z in atlas)]
    atlas.append(f.reshape(-1,3))
    return m
a=add('near',hands.hand(src,0),'hands')
c=add('far',hands.hand(src,1),'hands')
assert not (a&c).any()
add('blink',eye.frames(src),'blink')
# A curled kitten's back moves by 0..2 whole pixels, keeping chin, ribbon, paws, tail still.
def kitten():
    box=(23,404,80,451)
    ref=rgb[404:451,23:80]
    rise=[Image.fromarray(ref)]
    for i in range(1,10):
        f=ref.copy()
        for j in range(5,57):
            top=round(np.interp(j,[5,9,14,22,32,42,52,56],[39,32,25,18,11,8,8,10]))-4
            end=round(np.interp(j,[5,12,22,32,42,56],[43,40,39,40,27,25]))
            amp=2.15*np.interp(j,[5,12,25,39,50,56],[0,.34,.8,1,.77,0])
            for k in range(top,end):
                d=int(np.round(i/9*amp*min(1,(end-k)/10)))
                f[k,j]=ref[k+d,j]
        rise.append(Image.fromarray(f))
    return 23,404,rise
add('breathing',kitten(),'breathing')
# The miniature game preview bobs, moves its tail and emits a short spout.
def whale():
    from math import sin,pi
    X,Y=296,286
    orig=rgb[Y:338,X:344]
    shape=polygon([(299,321),(301,317),(305,313),(311,309),(317,308),(322,310),(331,318),(333,316),(329,310),(330,306),(334,308),(339,306),(340,312),(337,316),(336,323),(330,330),(322,335),(315,336),(305,331),(299,326)])
    shape&=(g>61)|(r>116)
    shape|=polygon([(307,319),(315,312),(324,322),(313,329)])
    shape=ndi.binary_fill_holes(shape)[Y:338,X:344]
    sp=(rect(307,288,18,20)&((g>62)|(r>90)))[Y:338,X:344]
    seq=[Image.fromarray(orig)]
    bg=orig.copy()
    bg[sp|shape]=(25,29,95)
    bg[3:22,11:29]=(25,29,95)
    for n in range(32):
        phase=n/32*2*pi
        dy=round(-1.75*sin(phase))
        f=bg.copy()
        sy,sx=np.where(shape)
        offset=np.rint(np.clip((sx-32)/5,0,1)*np.sin(phase*2)*1.75).astype(int)
        f[sy+dy+offset,sx]=orig[sy,sx]
        if n<20:
            h=round(17*min(1,n/5,(20-n)/6))
            sy,sx=np.where(sp)
            ty=22+dy-np.rint((22-sy)*h/17).astype(int)
            f[ty,sx]=orig[sy,sx]
        seq.append(Image.fromarray(f))
    return X,Y,seq
add('whale',whale(),'whale')
# Exact screen inverse map in the perspective of the bezel. Keep both dividers.
quad=np.float64([(185,239),(282,251),(302,368),(212,375)])
M=[];D=[]
for (a,b0),(u,v) in zip(quad,[(0,0),(104,0),(104,136),(0,136)]):
    M.extend([[a,b0,1,0,0,0,-u*a,-u*b0],[0,0,0,a,b0,1,-v*a,-v*b0]])
    D.extend([u,v])
m=np.linalg.solve(M,D)
div=m[6]*x+m[7]*y+1
u=(m[0]*x+m[1]*y+m[2])/div
v=(m[3]*x+m[4]*y+m[5])/div
project=(u>=0)&(u<104)&(v>=0)&(v<136)&~audit['whale']
uv=np.floor(u).astype(int)+104*np.floor(v).astype(int)
art['project']=np.column_stack((idx(project),uv[project])).ravel().tolist()
audit['terminal']=project
# Isolate beads already illustrated on the glass. Continue the surrounding
# sky texture at their home positions underneath the moving bead sprites.
window=glass.mask(src)
for k in ('eye','cup','display','lamp','star_pin','code','hand_far','hand_near','kitten'):
    assert not (window&ndi.binary_dilation(mask(k))).any(),k
art['glass']=spans(window)
audit['rain']=audit['drops']=window
art['beads']=[]
for xx,yy in [(193,89),(206,90),(215,77),(221,70),(207,117),(210,138),(238,129),(262,115),(264,143),(284,108),(331,82),(336,97),(351,141),(370,70),(395,148),(439,126),(449,95),(466,99),(474,89),(485,83),(501,95),(514,71),(521,89)]:
    if not window[yy-5:yy+6,xx-5:xx+6].all():continue
    patch=[]
    for dy in range(-3,4):
        for dx in range(-2,3):
            if (dx/2.8)**2+(dy/3.8)**2>1:continue
            j=yy+dy;i=xx+dx
            t=i+(-3 if dx<0 else 3)
            if g[j,i]<g[j,t]+17:continue
            patch.extend([j*W+i,j*W+t])
    if len(patch)>4:art['beads'].append([xx,yy,patch])
water=polygon([(355,243),(417,238),(456,251),(517,254),(527,265),(526,285),(486,294),(463,299),(444,315),(411,317),(400,330),(365,327)])&window
audit['water']=water&((r>102)|(g>90))
art['water']=idx(audit['water'])
city=window&~water&(y>150)&(r>210)&(g>120)&(b<200)&((x>464)|(y>322)|(x>840))
labels,n=ndi.label(city)
art['city']=[idx(labels==k) for k,n in enumerate(np.bincount(labels.ravel())) if k and 2<=n<=41]
audit['city']=np.isin(x+W*y,sum(art['city'],[]))
# Steam crossing the bezel, stand, base, desktop and cup rim. Each row is
# continued from the corresponding plane, with oblique boundaries kept intact.
art['clear']=[]
left=[(401,211),(405,215),(409,220),(412,219),(416,218),(421,212),(427,203),(433,200),(440,200),(444,204),(447,211),(453,214),(459,215)]
right=[(401,219),(405,231),(409,237),(416,238),(423,234),(427,227),(434,220),(440,221),(446,226),(452,226),(459,222)]
for j in range(401,461):
    l=int(np.interp(j,*zip(*left)));h=int(np.interp(j,*zip(*right)))
    for i in range(l,h+1):
        edge=413-.114*(i-180)
        if j<=408:
            if j<edge:pos=(j+round((i-198)*.115))*W+198
            else:pos=(j+2)*W+242
        elif j<432:
            # Upright face in muted violet and its dark, recessed side.
            if i<222-(j-409)*.39:
                pos=(j if j<421 else 420+(j%2))*W+205
            else:pos=j*W+239 if j<428 else (j-4)*W+238
        elif j<=441:
            pos=j*W+(198 if i<208 else 226)
        elif j<450:
            pos=(j+int(round((232-i)*.063)))*W+232
        elif j<456:
            pos=j*W+228
        else:
            pos=j*W+211
        art['clear'].extend([j*W+i,pos])
audit['steam']=rect(192,390,55,71)
pin=mask('star_pin')&(r+g+b>324)
audit['prism']=pin
art['prism']=idx(pin)
core=mask('lamp')&(r>140)
reflex=(rect(270,497,116,43)|rect(248,411,32,42)|rect(4,383,105,24))&(r>120)&(r>b)
audit['lamp']=core|reflex
art['lamp']=idx(core|reflex)
for k,m in audit.items():
    assert m.any(),k
    for z in audit:
        if k==z or {k,z}<={'rain','drops','water','city'}:continue
        assert not (m&audit[z]).any(),(k,z,int((m&audit[z]).sum()))
np.savez_compressed(work/'areas.npz',**audit)
a=np.concatenate(atlas);pad=(-len(a))%W
sheet=np.pad(a,((0,pad),(0,0))).reshape(-1,W,3)
buf=io.BytesIO();Image.fromarray(sheet).save(buf,format='PNG',optimize=True)
art['image']='data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode('ascii')
(app/'art.js').write_text('window.HarborArt='+json.dumps(art,default=int,separators=(',',':'))+';\n',encoding='utf8')
im.resize((480,270),Image.Resampling.NEAREST).save(app/'preview.png')
print('cells',art['cels'],'beads',len(art['beads']),'lights',len(art['city']))
print('areas',{k:int(v.sum()) for k,v in audit.items()})
