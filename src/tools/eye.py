"""Export single-eye pixel cels for the profile in Rainy Harbor.
The inner corner is hidden behind a lock of hair. The outer lashes follow
the upper lid. Iris pigments are sampled at the original, stationary address.
"""
from pathlib import Path
from PIL import Image, ImageDraw

BOX=(600,217,652,259)
INK='#210f2c'
EDGE='#43204e'
RIM='#7a2134'
VIOLET='#2c1645'
BLUSH='#f8a4c3'
SKIN='#fcc6d2'
PX=(610,614,617,621,625,629,633,638,642,645)
# Positions of the lower edge of the upper lash at increasing closure.
RIDGE=(
    (235,234,232,231,231,233,235,237,237,235),
    (235,235,235,235,235,236,237,238,237,235),
    (236,237,238,239,239.8,240,240,239,238,236),
    (237,239,241,242.1,243,243,242.5,241,239,237),
    (238,241.4,243,244.6,245.5,245.5,244.6,242,239,237))
LOW=((238,239,241,250,255,253,250,244,239,237),
     (238,239,241,249,254,252.7,249.8,244,239,237),
     (238,239,241,248,250.4,250.1,248,243,239,237),
     (238,239,241,245,246.8,246.5,245,242,239,237))
THICK=(1,3.5,5.7,6.5,6.5,6.7,7,7.1,6.1,3.3)
def sample(v,x):
    for l,r,a,b in zip(PX,PX[1:],v,v[1:]):
        if l<=x<=r:return a+(b-a)*(x-l)/(r-l)
    return v[0] if x<PX[0] else v[-1]

def clean(img):
    f=img.copy()
    d=ImageDraw.Draw(f)
    d.polygon([(607,226),(611,223),(615,220),(624,221),(633,225),
               (643,226),(650,230),(650,234),(645,242),(637,251),
               (627,256),(623,257),(619,250),(617,241),(613,239),
               (609,237),(607,229)],SKIN)
    d.line((611,220,615,218,620,218,626,219),'#df7a87')
    d.line((611,221,615,219,620,219,625,220),SKIN)
    d.line((612,222,615,220,620,220,623,221),'#f9d2dc')
    d.rectangle((613,220,615,221),SKIN)
    d.line((609,227,609,231,611,235,615,240),'#fbbbcf',3)
    d.line((627,254,633,251,640,245,645,241),'#fbbbcf',2)
    return f

def draw(f,base,k):
    d=ImageDraw.Draw(f)
    row=RIDGE[k-1]
    press=(.99,.91,.76,.64,.58)[k-1]
    for x in range(610,646):
        low=round(sample(LOW[k-1],x)) if k<5 else 0
        y=round(sample(row,x))
        h=max(1,round(sample(THICK,x)*press))
        if k<5 and x>=617 and low>y:
            for j in range(y+1,low+1):
                r,g,b=base.getpixel((x,j))
                color=(r,g,b)
                if j-y<=2:
                    if min(color)>198:color=('#cea4eb' if k<4 else '#e0c0d6')
                    elif r>165:color=round(r*.91),round(g*.8),round(b*.85)
                if j==low and x>630:color=BLUSH
                if j==low and 620<=x<=630:color=tuple(round(.68*a+.32*b) for a,b in zip(color,(207,89,94)))
                d.point((x,j),color)
        elif k==5 and 616<=x<=638:
            d.point((x,y+1),BLUSH)
        if h>2:
            d.point((x,y-h),BLUSH)
        d.line((x,y-h+1,x,y),VIOLET if x>625 else INK)
        if h>2:d.point((x,y-h+1),EDGE)
        if h>3 and x>634:d.point((x,y),RIM)
    a=row[8]
    d.polygon([(637,a-3),(643,a-4),(649,a-5),(645,a),(641,a+1)],VIOLET)
    d.line((648,a-4,649,a-5),RIM)
    if k<5:
        x=635
        p=round(sample(row,x)-sample(THICK,x)*press)
        d.polygon([(x-2,p+1),(x+5,p-2-(k>=4)),(x+1,p+3)],VIOLET)
        d.line((x-2,p+1,x+5,p-2-(k>=4)),VIOLET)
    else:
        d.polygon([(635,241),(642,237),(638,243)],VIOLET)
    a=row[1]
    d.polygon([(608,a-4),(614,a-2),(614,a)],INK)
    d.line((608,a-4,612,a-1),INK)
    a=row[2]-round(press*5)
    d.polygon([(614,a-3),(619,a+1),(617,a+3)],INK)
    d.line((614,a-3,618,a+3),INK)
    if k==5:d.point((615,240),INK)
    if k>1:
        yy=row[4]-round(press*6)-4
        d.line((616,yy,622,yy-2+int(k>=4)*3,628,yy-1+int(k>=4)*3,634,yy),'#fbbbcf')
    
def frames(src):
    base=Image.open(Path(src)/'wallpaper_native.png').convert('RGB')
    out=[base.crop(BOX)]
    plate=clean(base)
    for k in range(1,6):
        f=plate.copy()
        draw(f,base,k)
        out.append(f.crop(BOX))
    return BOX[0],BOX[1],out

if __name__=='__main__':
    root=Path(__file__).resolve().parents[1]
    base=Image.open(root/'source/wallpaper_native.png').convert('RGB')
    x,y,seq=frames(root/'source')
    assert seq[0].tobytes()==base.crop(BOX).tobytes()
    gold=Image.open(root/'source/assets/masks/eye_gold.png').crop(BOX).convert('L')
    def visible(img):
        return sum(1 for i,t in enumerate(gold.getdata()) if t and img.getdata()[i][1]>img.getdata()[i][2]+13)
    coverage=[visible(im) for im in seq]
    assert coverage==sorted(coverage,reverse=True) and coverage[-1]==0
    print('Gold iris coverage:',coverage)
    sheet=Image.new('RGB',(2*80,3*66))
    for n,im in enumerate(seq):
        f=base.copy()
        f.paste(im,(x,y))
        sheet.paste(f.crop((588,206,668,272)),(n%2*80,n//2*66))
    sheet.resize((640,792),0).save(root/'work/eye_study.png')

