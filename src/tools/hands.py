"""Pixel easings for six overlapping digits. Author in the native hand crop.
A pad rests on its own key. Each curled digit has a pad, distal joint, middle
joint and locked knuckle. Edge coverage is resolved back to front at build time.
"""
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'source'
CROPS=((364,406,435,465),(423,376,499,432))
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
           '453 454 455 455 454 453 453 453 452 452 452 451 451 450 450 450 449 449 448 448 448 448 448 448 448 448 448 449 449 449 449 450 450 451 451 452 453')]
FAR=[
 strip(432,'410 408 406 403 401 399 397 396 395 394 393 392 391 391 390 389 389 388 387 386 385 385 385 385 385 386 386 386 386 386',
           '413 414 414 413 413 412 411 410 409 407 405 404 403 402 401 400 399 399 398 397 396 395 395 394 394 393 393 393 393 393'),
 strip(440,'414 412 410 408 406 404 402 401 400 400 399 398 397 396 396 395 395 394 394 394 394 394 393 393 393 393 393 393 393 393 393',
           '417 418 418 418 417 417 416 415 413 411 410 409 408 407 406 406 405 404 403 403 403 403 403 403 403 403 403 403 403 403 403'),
 strip(455,'417 416 415 415 415 414 414 413 413 413 413 412 412 411 411 411 411 411 411 411 411 411 411 411 411 411 411 411 410 410 410 410',
           '422 422 423 423 423 423 423 423 423 423 422 422 422 422 422 422 421 421 421 421 421 421 421 421 421 421 421 422 422 422 422 423')]
# pad, DIP, PIP, base projected onto x; flexion is measured in logical pixels
JOINTS=(((378,384,392,404),(383,390,398,412),(390,398,406,418)),
        ((434,440,447,460),(442,449,456,469),(457,463,471,484)))
# quadrilaterals derived from local key rows, clipped under the finger cels
KEYS=(((376,444,7),(382,450,7),(389,455,8)),((433,414,6),(442,418,7),(457,423,9)))
STEPS=(-2,-1,1,2,3,2,1)
def hand(src,side):
    l,t,r,b=CROPS[side]
    ref=np.array(Image.open(src/'wallpaper_native.png').convert('RGB').crop((l,t,r,b)))
    pack=[Image.fromarray(ref)]
    skin=[NEAR,FAR][side]
    Y,X=np.indices(ref.shape[:2]);Y+=t;X+=l
    owner=(Y<416+.65*(X-430)) if side else (Y>=416+.65*(X-430))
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
    # The keyboard plate is only seen through the few pixels a fingertip vacates.
    for finger in range(3):
        kx,ky,kw=KEYS[side][finger]
        slope=Y-ky-.15*(X-kx)
        key=(abs(X-kx+1.30*(Y-ky))<kw)&(slope>=-2.3)&(slope<3.6)
        for frame,level in enumerate(STEPS):
            release=frame>4
            out=clean.copy()
            if level>0:
                dep=1 if level<3 else 2
                under=key&np.roll(key,dep,axis=0)
                out[under]=np.roll(clean,dep,axis=0)[under]
                out[key&~under]=np.rint(clean[key&~under]*.76)
                shadow=under&(slope<level+1)&(abs(X-kx)<6)
                out[shadow]=np.rint(out[shadow]*(1-.047*level))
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
                    if d==0:edge[x]=z+u
                    if d==1 and x in edge and x>=trace[0][0]+6:
                        far=edge[x];rim=a+u-1
                        if rim>far:
                            out[far-t+1:rim-t+1,i]=(224,123,153)
                        if rim!=far and a-t+u>1:
                            out[rim-t,i]=(139,49,69) if not side else (107,39,65)
                            if rim>far+1:out[rim-t-1,i]=(183,83,104)
                    out[j+u:j+u+h,i]=ref[j:j+h,i]
            out[~owner]=ref[~owner]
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
