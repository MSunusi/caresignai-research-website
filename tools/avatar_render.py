# Stylised avatar that imitates the hand path of one NSL sign (keyframes read by eye
# from the source video). The source person is not shown.
import cv2, numpy as np, math, subprocess, sys
S=2                      # supersample
W,H=720,900
FPS=30
SKIN=(60,90,140)         # BGR  brown skin
SKIN_D=(40,62,100)
SHIRT=(236,241,244); SHIRT_D=(150,160,168)
TROUS=(90,60,40); HAIR=(30,30,34)
BG1=np.array([51,59,18]); BG2=np.array([40,46,14])   # dark green BGR (#123B33 -> 18,59,51)

def P(x,y): return (int(round(x*S)),int(round(y*S)))
# body landmarks (avatar coords)
HEAD=(360,250); RSH=(262,410); LSH=(458,410)
UA,FA=170,150
# keyframes: t, R(x,y,shape,angle), L(x,y,shape,angle), face(eyes,brow,mouth,tilt)
K=[
 (0.00,(300,690,'flat',80),(420,700,'flat',100),(1,0,0,0)),
 (0.35,(395,478,'flat',0),(420,700,'flat',100),(1,0,0,0)),
 (1.05,(400,472,'flat',5),(420,700,'flat',100),(1,0,0,0)),
 (1.40,(178,250,'flat',-10),(420,700,'flat',100),(1,0,0,-3)),
 (1.75,(212,262,'flat',-5),(420,700,'flat',100),(1,0,0,-3)),
 (2.08,(300,335,'index',-30),(420,700,'flat',100),(1,0,1,0)),
 (2.40,(342,325,'bent',-20),(420,700,'flat',100),(1,0,1,0)),
 (2.78,(176,292,'index',-20),(425,690,'flat',100),(1,1,0,0)),
 (3.10,(228,218,'L',0),(334,305,'index',-172),(0,2,2,4)),
 (3.48,(222,212,'L',10),(338,300,'index',-168),(0,2,2,4)),
 (3.80,(232,220,'L',0),(334,304,'index',-172),(0,2,2,4)),
 (4.14,(252,520,'fist',0),(425,690,'flat',100),(0.5,1,0,6)),
 (4.50,(372,560,'fist',0),(420,700,'flat',100),(0.6,0,0,4)),
 (4.84,(360,690,'flat',90),(410,705,'flat',100),(1,0,0,0)),
 (5.20,(330,705,'flat',100),(400,708,'flat',100),(1,0,0,0)),
]
HOLD_START,HOLD_END=0.4,0.8
T=K[-1][0]+HOLD_START+HOLD_END
def ease(u): return u*u*(3-2*u)
def lerp(a,b,u): return a+(b-a)*u
def at(t):
    t=min(max(t-HOLD_START,0),K[-1][0])
    for i in range(len(K)-1):
        if K[i][0]<=t<=K[i+1][0]:
            a,b=K[i],K[i+1]; u=ease((t-a[0])/(b[0]-a[0]) if b[0]>a[0] else 0); break
    else: a=b=K[-1]; u=0
    def hand(ha,hb):
        return (lerp(ha[0],hb[0],u),lerp(ha[1],hb[1],u), ha[2] if u<0.5 else hb[2], lerp(ha[3],hb[3],u))
    face=tuple(lerp(x,y,u) for x,y in zip(a[3],b[3]))
    return hand(a[1],b[1]),hand(a[2],b[2]),face

def ik(sh,tg,side):
    dx,dy=tg[0]-sh[0],tg[1]-sh[1]; d=math.hypot(dx,dy); d=min(max(d,abs(UA-FA)+1),(UA+FA)*0.995)
    base=math.atan2(dy,dx); c=(UA*UA+d*d-FA*FA)/(2*UA*d); a=math.acos(max(-1,min(1,c)))
    cands=[]
    for s in (1,-1):
        ang=base+s*a; e=(sh[0]+UA*math.cos(ang), sh[1]+UA*math.sin(ang))
        out=(sh[0]-e[0]) if side=='R' else (e[0]-sh[0])
        wy,wo=(1.0,0.35) if side=='R' else (1.0,0.75)
        cands.append((e[1]*wy+out*wo,e))
    e=max(cands)[1]
    ux,uy=(tg[0]-sh[0]),(tg[1]-sh[1]); n=math.hypot(ux,uy)
    if n>(UA+FA)*0.995: tg=(sh[0]+ux/n*(UA+FA)*0.995, sh[1]+uy/n*(UA+FA)*0.995)
    return e,tg

def limb(img,a,b,w,col,edge):
    cv2.line(img,P(*a),P(*b),edge,int((w+7)*S),cv2.LINE_AA)
    cv2.line(img,P(*a),P(*b),col,int(w*S),cv2.LINE_AA)

def capsule(img,base,ang,length,w,col):
    r=math.radians(ang); tip=(base[0]+length*math.cos(r),base[1]+length*math.sin(r))
    cv2.line(img,P(*base),P(*tip),SKIN_D,int((w+3)*S),cv2.LINE_AA)
    cv2.line(img,P(*base),P(*tip),col,int(w*S),cv2.LINE_AA)
    return tip

HS=1.7
def draw_hand(img,x,y,shape,ang):
    c=(x,y); r=math.radians(ang)
    q=lambda v: v*HS
    perp=(-math.sin(r),math.cos(r))
    if shape=='flat':
        for k,off in enumerate([q(-10.5),q(-3.5),q(3.5),q(10.5)]):
            b=(x+perp[0]*off,y+perp[1]*off)
            capsule(img,b,ang,q([30,36,34,26][k]),q(8),SKIN)
        capsule(img,(x-perp[0]*q(12),y-perp[1]*q(12)),ang-55,q(22),q(9),SKIN)
        cv2.ellipse(img,P(*c),(int(q(19)*S),int(q(17)*S)),ang,0,360,SKIN_D,-1,cv2.LINE_AA)
        cv2.ellipse(img,P(*c),(int(q(17)*S),int(q(15)*S)),ang,0,360,SKIN,-1,cv2.LINE_AA)
        return
    cv2.circle(img,P(*c),int(q(19)*S),SKIN_D,-1,cv2.LINE_AA)
    cv2.circle(img,P(*c),int(q(17)*S),SKIN,-1,cv2.LINE_AA)
    for off in (q(-8),0,q(8)):  # knuckles
        k=(x+math.cos(r)*q(10)+perp[0]*off,y+math.sin(r)*q(10)+perp[1]*off)
        cv2.circle(img,P(*k),int(q(5)*S),SKIN_D,2,cv2.LINE_AA)
    if shape in('index','L'):
        capsule(img,(x+math.cos(r)*q(8),y+math.sin(r)*q(8)),ang,q(34),q(9),SKIN)
    if shape=='L':
        capsule(img,(x+perp[0]*q(-6),y+perp[1]*q(-6)),ang-80,q(26),q(9),SKIN)
    if shape=='bent':
        m=capsule(img,(x+math.cos(r)*q(8),y+math.sin(r)*q(8)),ang,q(18),q(9),SKIN)
        capsule(img,m,ang+80,q(14),q(9),SKIN)

def draw_head(img,face):
    eyes,brow,mouth,tilt=face
    M=cv2.getRotationMatrix2D(P(*HEAD),-tilt,1.0)
    hd=np.zeros_like(img); mask=np.zeros(img.shape[:2],np.uint8)
    hx,hy=HEAD
    cv2.ellipse(hd,P(hx-78,hy+8),(int(13*S),int(20*S)),0,0,360,SKIN,-1,cv2.LINE_AA)
    cv2.ellipse(hd,P(hx+78,hy+8),(int(13*S),int(20*S)),0,0,360,SKIN,-1,cv2.LINE_AA)
    cv2.ellipse(hd,P(hx,hy),(int(78*S),int(96*S)),0,0,360,SKIN,-1,cv2.LINE_AA)
    cv2.ellipse(hd,P(hx,hy-38),(int(80*S),int(62*S)),0,180,360,HAIR,-1,cv2.LINE_AA)
    cv2.ellipse(hd,P(hx,hy),(int(78*S),int(96*S)),0,0,360,SKIN,0,cv2.LINE_AA)
    # brows
    fur=brow*5
    for sx in(-1,1):
        cv2.line(hd,P(hx+sx*46,hy-22+fur*0.2),P(hx+sx*16,hy-26+fur),HAIR,int(6*S),cv2.LINE_AA)
    # eyes
    for sx in(-1,1):
        ex,ey=hx+sx*31,hy+4
        if eyes>0.5:
            cv2.ellipse(hd,P(ex,ey),(int(12*S),int(8*S*min(1,eyes))),0,0,360,(250,250,250),-1,cv2.LINE_AA)
            cv2.circle(hd,P(ex,ey),int(5.5*S),(25,25,30),-1,cv2.LINE_AA)
        else:
            cv2.ellipse(hd,P(ex,ey+2),(int(12*S),int(5*S)),0,180,360,(25,25,30),int(3*S),cv2.LINE_AA)
    cv2.line(hd,P(hx,hy+10),P(hx-6,hy+38),SKIN_D,int(4*S),cv2.LINE_AA)
    cv2.ellipse(hd,P(hx,hy+82),(int(30*S),int(16*S)),0,0,180,HAIR,int(5*S),cv2.LINE_AA)  # beard line
    if mouth<0.5: cv2.ellipse(hd,P(hx,hy+56),(int(18*S),int(6*S)),0,10,170,(40,40,90),int(4*S),cv2.LINE_AA)
    elif mouth<1.5: cv2.ellipse(hd,P(hx,hy+58),(int(9*S),int(7*S)),0,0,360,(40,40,90),-1,cv2.LINE_AA)
    else: cv2.line(hd,P(hx-18,hy+60),P(hx+18,hy+56),(40,40,90),int(4*S),cv2.LINE_AA)
    cv2.ellipse(mask,P(hx,hy-10),(int(96*S),int(115*S)),0,0,360,255,-1)
    hd=cv2.warpAffine(hd,M,(img.shape[1],img.shape[0])); mask=cv2.warpAffine(mask,M,(img.shape[1],img.shape[0]))
    m=(hd.sum(2)>0)&(mask>0)
    img[m]=hd[m]

# static background (drawn once)
bg=np.zeros((H*S,W*S,3),np.uint8)
for y in range(H*S):
    bg[y,:]=(BG1+(BG2-BG1)*(y/(H*S))).astype(np.uint8)
cv2.circle(bg,P(360,330),int(300*S),(60,72,26),-1,cv2.LINE_AA)
bg=cv2.GaussianBlur(bg,(0,0),40*S/4)

def frame(t):
    img=bg.copy()
    R,L,face=at(t)
    # trousers / lap
    cv2.ellipse(img,P(360,840),(int(230*S),int(110*S)),0,180,360,TROUS,-1,cv2.LINE_AA)
    cv2.rectangle(img,P(130,840),P(590,900),TROUS,-1)
    # torso (shirt)
    pts=np.array([P(RSH[0]-30,RSH[1]-5),P(LSH[0]+30,LSH[1]-5),P(500,780),P(220,780)],np.int32)
    cv2.fillPoly(img,[pts],SHIRT,cv2.LINE_AA)
    cv2.ellipse(img,P(360,400),(int(115*S),int(40*S)),0,180,360,SHIRT,-1,cv2.LINE_AA)
    cv2.line(img,P(360,372),P(360,770),SHIRT_D,int(2*S),cv2.LINE_AA)
    for yy in range(430,760,60): cv2.circle(img,P(360,yy),int(4*S),SHIRT_D,-1,cv2.LINE_AA)
    # neck + collar
    cv2.rectangle(img,P(330,320),P(390,385),SKIN,-1)
    cv2.ellipse(img,P(360,378),(int(42*S),int(20*S)),0,0,180,SHIRT_D,int(5*S),cv2.LINE_AA)
    draw_head(img,face)
    hands=[]
    for side,sh,h in(('L',LSH,L),('R',RSH,R)):
        e,tg=ik(sh,(h[0],h[1]),side)
        limb(img,sh,e,44,SHIRT,SHIRT_D)
        mid=(e[0]+(tg[0]-e[0])*0.25,e[1]+(tg[1]-e[1])*0.25)
        limb(img,e,mid,40,SHIRT,SHIRT_D)
        limb(img,mid,tg,30,SKIN,SKIN_D)
        hands.append((tg,h))
    for tg,h in hands: draw_hand(img,tg[0],tg[1],h[2],h[3])
    return cv2.resize(img,(W,H),interpolation=cv2.INTER_AREA)

if __name__=='__main__':
    out=sys.argv[1]
    n=int(T*FPS)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
        '-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
    for i in range(n):
        f=frame(i/FPS)
        p.stdin.write(cv2.cvtColor(f,cv2.COLOR_BGR2RGB).tobytes())
        if i==int(1.4*FPS): cv2.imwrite(out.replace('.mp4','-poster.jpg'),f,[cv2.IMWRITE_JPEG_QUALITY,85])
    p.stdin.close(); p.wait(); print('frames',n)
