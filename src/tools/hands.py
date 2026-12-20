"""Pixel easings for six overlapping digits. Author in the native hand crop.
A pad rests on its own key. Each curled digit has a pad, distal joint, middle
joint and locked knuckle. Edge coverage is resolved back to front at build time.
"""
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'source'
CROPS=((355,406,435,465),(419,376,499,436))
# One set of hand-traced silhouette runs per digit. The upper and lower ink
# coordinates are inclusive. Keep keyboard highlights out of the outlines.
def strip(x,top,bottom):
    a=list(map(int,top.split()));b=list(map(int,bottom.split()))
    assert len(a)==len(b) and all(s<=t for s,t in zip(a,b))
    return [(x+i,s,t) for i,(s,t) in enumerate(zip(a,b))]
NEAR=[
 strip(376,'442 439 438 436 435 434 431 430 428 427 425 424 423 422 421 420 419 418 418 417 417 416 415 414 414 413 412 411 411 411 411',
           '443 444 444 444 443 443 442 440 437 435 434 433 432 431 430 429 428 427 426 425 424 424 423 423 423 423 423 423 423 424 424'),
 strip(381,'447 445 443 440 437 435 434 433 432 431 430 429 428 427 426 425 425 424 424 424 424 424 424 424 425 425 425 426 426 426 427 427 427 427 428',
           '449 450 450 450 449 449 447 446 445 443 442 441 440 439 438 437 436 435 435 434 433 433 434 434 434 434 435 435 435 436 436 436 436 437 437'),
 strip(387,'451 450 449 448 447 446 445 445 444 443 442 442 441 440 440 439 439 438 438 438 438 438 438 438 438 438 438 438 438 439 439 439 439 439 439 439 439',
           '453 454 454 454 454 453 453 453 452 452 452 451 451 450 450 450 449 449 448 448 448 448 448 448 448 448 448 449 449 449 449 450 450 451 451 452 453')]
FAR=[
 strip(432,'410 408 406 403 401 399 397 396 395 394 393 392 391 391 390 389 389 388 387 386 385 385 385 385 385 386 386 386 386 386',
           '413 414 414 413 413 412 411 410 409 407 405 404 403 402 401 400 399 399 398 397 396 395 395 394 394 393 393 393 393 393'),
 strip(440,'414 412 410 408 406 404 402 401 400 400 399 398 397 396 396 395 395 394 394 394 394 394 393 393 393 393 393 393 393 393 393',
           '417 418 418 418 417 417 416 415 413 411 410 409 408 407 406 406 405 404 403 403 403 403 403 403 403 403 403 403 403 403 403'),
 strip(455,'417 416 415 415 415 414 414 413 413 413 413 412 412 411 411 411 411 411 411 411 411 411 411 411 411 411 411 411 410 410 410 410',
           '422 422 423 423 423 423 423 423 423 423 423 422 422 422 422 422 421 421 421 421 421 421 421 421 421 421 421 422 422 422 422 423')]
# pad, DIP, PIP, base projected onto x; flexion is measured in logical pixels
JOINTS=(((378,384,392,404),(383,390,398,412),(390,398,406,418)),
        ((434,440,447,460),(442,449,456,469),(457,463,471,484)))
# Native, inclusive scanlines of each physical switch: crown, highlight, bevel,
# then exposed face. Side walls end at the fixed lip of the next row. Apertures
# are traced on the keyboard, not centered on a moving fingertip.
def cap(y,rows):
    return tuple((y+j,*map(int,pair.split(':'))) for j,pair in enumerate(rows.split()))

CAPS=(
    (cap(442,'364:375 363:376 360:376 359:376 358:376 363:375 367:374 367:373 367:372 367:370 367:368'),
     cap(450,'374:384 371:385 369:385 369:385 369:385 374:385 377:384 377:383 377:382 377:380 377:378 377:377'),
     cap(453,'394:403 389:405 388:405 388:405 388:404 393:403 397:402 397:401 397:400 397:398')),
    (cap(409,'432:433 430:436 429:437 427:437 425:436 424:435 424:433 430:432'),
     cap(418,'441:451 440:453 441:453 442:453 443:453 445:452 447:451 448:450'),
     cap(423,'454:465 453:465 451:465 450:464 451:464 452:464 454:463 454:462 456:461 457:460'))
)
# The foreground hand cuts across the front-left of the distant keyboard.
# Do not infer this edge from key colour: it includes dark outline pixels.
PALM_RIGHT=(423,423,429,436,438,439,441,441,443,445,446,447,448,450,452,453,454,455,456,457,458,459,460,462)
def palm(X,Y):
    n=np.clip(Y-414,0,len(PALM_RIGHT)-1)
    return (Y>=414)&(X<=np.asarray(PALM_RIGHT)[n])

def footprint(X,Y,rows):
    dst=np.zeros_like(X,bool)
    for y,left,right in rows:
        dst|=(Y==y)&(X>=left)&(X<=right)
    return dst

def key_layer(clean,area,depth):
    """Translate the whole sprite in one blit, exposing only the dark switch
    well above it. Fixed foreground occlusion is resolved at the destination.
    No per-texel displacement, wrapping, brightness animation or interpolation.
    """
    if depth==0:return clean.copy()
    yy,xx=np.nonzero(area)
    assert yy.max()+depth<len(clean)
    out=clean.copy()
    # Each column is continuous. The bottom is where a fixed neighbouring
    # cap or the recess hides this switch. Its top line moves with the cap.
    cols=np.unique(xx)
    ceiling=area.argmax(axis=0)
    floor=len(area)-1-area[::-1].argmax(axis=0)
    assert np.all(area.sum(axis=0)[cols]==floor[cols]-ceiling[cols]+1)
    for k in range(depth):
        row=ceiling[cols]+k
        valid=row<=floor[cols]
        # Two stepped wall shades catch the same desk light as the key.
        # Derive this cutaway from its own column, not a flat black slit.
        xs=cols[valid]
        grade=np.clip(clean[ceiling[xs],xs,1]//44,0,4)
        ramp=((39,24,89),(48,28,105),(59,34,122),(68,39,137),(77,45,152))
        out[row[valid],xs]=np.asarray(ramp)[np.minimum(grade+k,4)]
    moving_y=yy+depth
    visible=moving_y<=floor[xx]
    out[moving_y[visible],xx[visible]]=clean[yy[visible],xx[visible]]
    # An edge-on sliver of the switch well stays between neighbouring rows
    # when the last highlight disappears under a foreground key.
    bottom=floor[cols]
    rim=(out[bottom,cols,1]>105)&(clean[bottom+1,cols,1]>85)
    out[bottom[rim],cols[rim]]=(113,68,176)
    return out

STEPS=(-2,-1,1,2,3,2,1)
TRAVEL=(0,0,0,1,2,1,0)

def hand(src,side,inspect=None):
    l,t,r,b=CROPS[side]
    ref=np.array(Image.open(src/'wallpaper_native.png').convert('RGB').crop((l,t,r,b)))
    pack=[Image.fromarray(ref)]
    skin=[NEAR,FAR][side]
    Y,X=np.indices(ref.shape[:2]);Y+=t;X+=l
    covered=palm(X,Y) if side else np.zeros_like(X,bool)
    # The three silhouettes are always painted in the same order. Where a pad
    # uncovers a key, continue that key's purple ramp, not a neighbouring finger.
    mask=np.zeros_like(X,bool)
    for trace in skin:
        for x,a,z in trace:mask[a-t:z+1-t,x-l]=True
    clean=ref.copy()
    for j,i in zip(*np.where(mask)):
        y=j+t;x=i+l
        best=200
        for k in range(max(j-6,0),min(j+7,len(ref))):
            if mask[k,i]:continue
            cr,cg,cb=map(int,ref[k,i])
            if cb<cr+22 or (cg<50 and cb<110):continue
            if abs(j-k)<best:clean[j,i]=ref[k,i];best=abs(j-k)
        if best==200:clean[j,i]=(55,32,104) if y>399 else (53,36,99)
    # Continue only the exposed facets under the nearest curled digit.
    # No nearest-sample dark speckles in the receding shadow.
    for d,trace in enumerate(skin):
        for x,a,z in trace:
            if d==2:
                off=455 if side else 387
                shade=(75,43,143) if x-off<10 else (64,35,117)
                if not side and x>=402:shade=(50,30,103)
                clean[z-t-1:z-t+1,x-l]=shade
                if x-off>1:clean[a-t:a-t+2,x-l]=(60,35,112) if side else (61,34,113)
    # Reconstruct the under-finger edge of each crown using only samples of
    # the same key. Never copy the adjacent key or the foreground hand.
    surfaces=[footprint(X,Y,rows) for rows in CAPS[side]]
    assert np.max(np.sum(surfaces,axis=0))==1
    for area in surfaces:
        visible=area&~mask&~covered
        ys,xs=np.nonzero(visible)
        for y,x in zip(*np.nonzero(area&mask)):
            j=np.argmin((ys-y)**2*3+(xs-x)**2)
            clean[y,x]=clean[ys[j],xs[j]]
    for finger,area in enumerate(surfaces):
        for frame,level in enumerate(STEPS):
            release=frame>4
            depth=TRAVEL[frame]
            out=key_layer(clean,area,depth)
            if inspect is not None:
                plate=out.copy()
                ink=np.zeros_like(X,bool)
            edge={}
            for d,trace in enumerate(skin):
                # Passive fingers are resting, with a very small sympathetic
                # flexion only between close fingers on a firm press.
                coupled=(d==1 and finger==0) or (d==0 and finger==1 and not side)
                pad=level if d==finger else (1 if level==3 and coupled else 0)
                dip=pad*(.79 if d!=2 else .69)
                pip=pad*(.38 if d!=2 else .29)
                if d==finger and release:dip+=.14;pip+=.23
                if d==finger and level<0:pip=pad*.33
                bend=np.interp([p[0] for p in trace],JOINTS[side][d],[pad,dip,pip,0])
                for (x,a,z),v in zip(trace,bend):
                    u=int(round(v))
                    j=a-t;h=z-a+1;i=x-l
                    # The mid finger slides over the rear one. Paint the revealed
                    # shadow at the junction instead of dragging a sliver of key.
                    if d==0:edge[x]=(z+u,u)
                    if d==1 and x in edge and x>=trace[0][0]+6:
                        far,shift=edge[x];rim=a+u-1
                        if not (shift or u):
                            rim=far
                        if rim>far:
                            out[far-t+1:rim-t+1,i]=(224,123,153)
                        if rim!=far and a-t+u>1:
                            out[rim-t,i]=(139,49,69) if not side else (107,39,65)
                            if rim>far+1:out[rim-t-1,i]=(183,83,104)
                    if inspect is not None:
                        ink[j+u:j+u+h,i]=True
                    out[j+u:j+u+h,i]=ref[j:j+h,i]
            out[covered]=ref[covered]
            if inspect is not None:
                inspect(finger,frame,area,clean,plate,ink,covered,out,ref)
            pack.append(Image.fromarray(out))
    return l,t,pack
def proof(src):
    sheet=Image.new('RGB',(5*235,6*178),'#19112d')
    for s in range(2):
        x,y,p=hand(src,s)
        for d in range(3):
            for j,i in enumerate([0,1,3,5,6]):
                f=p[7*d+i if i else 0]
                sheet.paste(f.resize((f.width*3,f.height*3),0),(235*j,(3*s+d)*178))
    sheet.save(ROOT/'work/hands.png')
if __name__=='__main__':proof(SRC)
