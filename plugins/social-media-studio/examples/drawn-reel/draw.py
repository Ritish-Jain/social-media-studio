"""Scenes of the demo reel, drawn in code. Run it with the plugin's own tools, nothing to install:
python3 <plugin>/scripts/toolbox.py run draw.py render 0   (scenes 0 to 8, then sound.py, then make_reel.py plan.json)
Copy this file to your working folder, keep the helpers at the top (bg, rays, leaf, face) and write new scenes.
toolbox.py sets FONTS. caption() draws Latin letters only: Hindi and Punjabi break in it,
so put those words in "texts" in plan.json, where make_reel.py joins the letters correctly."""
import skia, math, os, subprocess, sys, random
from pathlib import Path
W,H,FPS=1080,1920,30
OUT=Path(__file__).parent/"src"; OUT.mkdir(exist_ok=True)
FONTS=Path(os.environ.get("FONTS") or Path(__file__).resolve().parents[2]/"fonts")
TF=skia.Typeface.MakeFromFile(str(FONTS/"NotoSans-Bold.ttf")); assert TF, f"no font in {FONTS}"
def C(h,a=255): return skia.Color((h>>16)&255,(h>>8)&255,h&255,a)
def fill(col,a=255,sh=None):
    p=skia.Paint(AntiAlias=True,Color=C(col,a)); 
    if sh: p.setShader(sh)
    return p
def line(col=0x1F3A2A,w=10,a=255):
    return skia.Paint(AntiAlias=True,Color=C(col,a),Style=skia.Paint.kStroke_Style,StrokeWidth=w,StrokeCap=skia.Paint.kRound_Cap,StrokeJoin=skia.Paint.kRound_Join)
def shape(c,path,col,w=10,sh=None):
    c.drawPath(path,fill(col,sh=sh)); 
    if w: c.drawPath(path,line(w=w))
def P(*pts):
    p=skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]:
        (p.lineTo if len(q)==2 else p.quadTo if len(q)==4 else p.cubicTo)(*q)
    return p
def ease(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def pop(x):  # stamp in with overshoot
    x=max(0,min(1,x)); return 0 if x==0 else 1+2.2*(x-1)**3+1.2*(x-1)**2
def bg(c,top,bot,floor=None,fy=1480,window=False,t=0):
    g=skia.GradientShader.MakeLinear([(0,0),(0,H)],[C(top),C(bot)]); c.drawRect(skia.Rect(0,0,W,H),fill(0,sh=g))
    if window:
        r=skia.Rect.MakeXYWH(90,560,330,470); c.drawRoundRect(r,24,24,fill(0x9ED8F0)); 
        c.drawCircle(330,660,52,fill(0xFFD84A))
        c.save(); c.clipRect(r); x=120+ (t*14)%60
        for dx,dy,s in((0,0,44),(50,-14,56),(104,4,40)): c.drawCircle(x+dx,830+dy,s,fill(0xFFFFFF))
        c.restore(); c.drawRoundRect(r,24,24,line(0xB77B4A,20)); c.drawLine(255,560,255,1030,line(0xB77B4A,12)); c.drawLine(90,800,420,800,line(0xB77B4A,12))
    if floor is not None:
        c.drawRect(skia.Rect(0,fy,W,H),fill(floor)); c.drawLine(0,fy,W,fy,line(w=8))
def rays(c,cx,cy,col,t,a=70):
    for i in range(14):
        k=i/14*2*math.pi+t*.35; p=P((cx,cy),(cx+1700*math.cos(k),cy+1700*math.sin(k)),(cx+1700*math.cos(k+.22),cy+1700*math.sin(k+.22))); c.drawPath(p,fill(col,a))
LEAF=P((0,0),(-.15,.2,-.64,.17,-.6,-.28),(-.56,-.68,-.16,-.86,0,-1.12),(.16,-.86,.56,-.68,.6,-.28),(.64,.17,.15,.2,0,0))
def leaf(c,x,y,s,ang,col=0x4FAE4A,hi=0x86D06A,w=10):
    c.save(); c.translate(x,y); c.rotate(ang); m=skia.Matrix(); m.setScale(s,s); p=skia.Path(LEAF); p.transform(m)
    c.drawPath(p,fill(col)); c.save(); c.clipPath(p,doAntiAlias=True)
    c.drawPath(P((0,0),(-.5*s,-.1*s,-.5*s,-.5*s),(-.3*s,-.5*s,0,-1.0*s)),fill(hi,130)); c.restore()
    if s<260: c.drawPath(P((0,-.03*s),(.04*s,-.5*s,0,-.9*s)),line(0x2F7A35,max(4,w*.5),170))
    c.drawPath(p,line(w=w)); c.restore()
def face(c,x,y,s,mood,t,look=(0,0)):
    """s = half distance of the eyes"""
    blink = (t%2.3)>2.18 and mood not in("panic",)
    for sx in(-1,1):
        ex=x+sx*s; ry={"panic":.72,"flat":.42,"sad":.55}.get(mood,.6)*s; rx=.56*s
        if mood=="happy" and blink or mood=="joy":
            c.drawPath(P((ex-rx,y+.1*s),(ex,y-.75*s,ex+rx,y+.1*s)),line(w=.17*s)); continue
        if blink: c.drawLine(ex-rx,y,ex+rx,y,line(w=.14*s)); continue
        o=skia.Rect(ex-rx,y-ry,ex+rx,y+ry); c.drawOval(o,fill(0xFFFFFF)); pr=.2*s if mood=="panic" else .29*s
        c.save(); pa=skia.Path(); pa.addOval(o); c.clipPath(pa,doAntiAlias=True); px,py=ex+look[0]*.25*s,y+look[1]*.25*s
        c.drawCircle(px,py,pr,fill(0x1F2A24)); c.drawCircle(px+pr*.35,py-pr*.4,pr*.35,fill(0xFFFFFF))
        if mood=="flat": c.drawRect(skia.Rect(ex-rx,y-ry,ex+rx,y-.1*s),fill(0x3E9440)); c.drawLine(ex-rx,y-.1*s,ex+rx,y-.1*s,line(w=.1*s))
        c.restore(); c.drawOval(o,line(w=.1*s))
        b={"panic":(-.35,.25),"sad":(-.3,.3),"flat":(0,0)}.get(mood,(0,0)); yb=y-ry-.3*s
        if mood!="happy": c.drawLine(ex-sx*rx*.8,yb+b[0]*s*.6,ex+sx*rx*.8,yb+b[1]*s*.6,line(w=.16*s))
    my=y+1.25*s
    if mood=="panic":
        o=.42*s+.14*s*math.sin(t*16); r=skia.Rect(x-.55*s,my-o,x+.55*s,my+o*1.25); c.drawOval(r,fill(0x6B1F2A)); 
        c.save(); pa=skia.Path(); pa.addOval(r); c.clipPath(pa,doAntiAlias=True); c.drawCircle(x,my+o*1.3,.45*s,fill(0xF0707A)); c.restore(); c.drawOval(r,line(w=.11*s))
    elif mood=="sad": c.drawPath(P((x-.5*s,my+.2*s),(x,my-.35*s,x+.5*s,my+.2*s)),line(w=.15*s))
    elif mood=="flat": c.drawLine(x-.45*s,my,x+.5*s,my-.06*s,line(w=.15*s))
    else:
        p=P((x-.7*s,my-.25*s),(x,my+1.0*s,x+.7*s,my-.25*s)); p.close(); c.drawPath(p,fill(0x6B1F2A)); c.drawPath(p,line(w=.12*s))
        for sx in(-1,1): c.drawCircle(x+sx*1.55*s,y+.85*s,.28*s,fill(0xFF8FA0,150))
def stem(c,x0,y0,x1,y1,b=0,w=22): 
    p=P((x0,y0),((x0+x1)/2+b,(y0+y1)/2,x1,y1)); c.drawPath(p,line(w=w+12)); c.drawPath(p,line(0x5DB04F,w))
def potpath(cx,top,w,h): p=P((cx-w/2,top),(cx-w*.37,top+h),(cx+w*.37,top+h),(cx+w/2,top)); p.close(); return p
def pot(c,cx,top,w,h,water=None,t=0,soil=.2,cut=True,rot=0,dry=False,roots=True):
    """cut-open pot. water = 0..1 of the height above the soil, None = no water"""
    body=potpath(cx,top,w,h); g=skia.GradientShader.MakeLinear([(cx-w/2,0),(cx+w/2,0)],[C(0xE58A5A),C(0xBF5B35)])
    shape(c,body,0xD9774A,sh=g)
    if cut:
        inn=potpath(cx,top+12,w*.84,h*.88); c.save(); c.clipPath(inn,doAntiAlias=True)
        c.drawRect(skia.Rect(cx-w,top,cx+w,top+h),fill(0xFFF4DC)); sy=top+h*soil
        c.drawRect(skia.Rect(cx-w,sy,cx+w,top+h),fill(0x9A6B45 if dry else 0x6A4327))
        rnd=random.Random(4)
        for _ in range(46): c.drawCircle(cx+(rnd.random()-.5)*w,sy+14+rnd.random()*h*.8,3+rnd.random()*7,fill(0xC79A6B if dry else 0x8B5E3C))
        if roots:
            rc=(0xF3E2B8,0x8A5A2E)[rot>.5]
            for i,dx in enumerate((-.26,-.13,0,.13,.26)):
                p=P((cx,sy),(cx+dx*w*.5,sy+h*.2,cx+dx*w+10*math.sin(t*2+i),sy+h*(.5-abs(dx)*.5))); c.drawPath(p,line(w=20)); c.drawPath(p,line(rc,11))
        if water is not None:
            wy=sy-water*(h*soil+10); p=skia.Path(); p.moveTo(cx-w,top+h); p.lineTo(cx-w,wy)
            for i in range(41): x=cx-w+i*w/20; p.lineTo(x,wy+9*math.sin(x/46+t*9))
            p.lineTo(cx+w,top+h); p.close(); c.drawPath(p,fill(0x3FA9F5,135))
            for i in range(9):
                k=(t*.55+i*.137)%1; c.drawCircle(cx+math.sin(i*2.4)*w*.3+8*math.sin(t*6+i),top+h*.85-k*(top+h*.85-wy),7+i%3*4,line(0xFFFFFF,5,220))
        c.restore(); c.drawPath(inn,line(w=7))
    r=skia.Rect.MakeXYWH(cx-w*.56,top-38,w*1.12,70); 
    return r,g
def rim(c,r,g): c.drawRoundRect(r,20,20,fill(0,sh=g)); c.drawRoundRect(r,20,20,line())
def mug(c,x,y,ang,s=1):
    c.save(); c.translate(x,y); c.rotate(ang); c.scale(s,s)
    c.drawArc(skia.Rect(85,-70,235,80),-90,180,False,line(w=46)); c.drawArc(skia.Rect(85,-70,235,80),-90,180,False,line(0xAEBBC6,26))
    g=skia.GradientShader.MakeLinear([(-130,0),(130,0)],[C(0xF2F6F9),C(0x93A3B0)]); r=skia.Rect(-130,-130,130,140)
    c.drawRoundRect(r,26,26,fill(0,sh=g)); c.drawRoundRect(r,26,26,line()); c.drawRoundRect(skia.Rect(-144,-150,144,-112),16,16,fill(0xDDE6EC)); c.drawRoundRect(skia.Rect(-144,-150,144,-112),16,16,line())
    c.drawLine(-80,-70,-80,90,line(0xFFFFFF,16,200)); c.restore()
def stream(c,x0,y0,x1,y1,t,w=62):
    p=skia.Path(); L=[];R=[]
    for i in range(21):
        k=i/20; x=x0+(x1-x0)*math.sqrt(k) ; y=y0+(y1-y0)*k; ww=w*(.75+.25*k)/2+5*math.sin(k*14-t*26); L.append((x-ww,y)); R.append((x+ww,y))
    p.addPoly([skia.Point(*q) for q in L+R[::-1]],True); c.drawPath(p,fill(0x4DB4FA)); c.drawPath(p,line(0x1C6FB0,8))
    for j in range(4):
        k=((t*2.6+j*.25)%1); x=x0+(x1-x0)*math.sqrt(k); y=y0+(y1-y0)*k; c.drawLine(x-6,y,x-6,y+50*min(1,(1-k)*3),line(0xDDF3FF,9,220))
    for j in range(10):
        k=(t*2.2+j*.1)%1; a=math.pi*(.08+.84*((j*7)%10)/9); r=60+170*k; c.drawCircle(x1+r*math.cos(a)*1.1,y1-r*math.sin(a)*.8+150*k*k,15*(1-k)+5,fill(0x4DB4FA)); 
def manu(c,cx,cy,s,mood,t,look=(0,0),tilt=0,yel=0,arms="wave",extra=True,base=None):
    """head leaf with its notch at cx,cy"""
    by=base or cy+200; sw=math.sin(t*3)*6
    if extra:
        cols=[(0x4FAE4A,0x86D06A),(0xE9C63A,0xF7E384)]
        stem(c,cx,by,cx-s*.85,cy-s*.05,-40); leaf(c,cx-s*.85,cy-s*.05,s*.5,-58+sw,*cols[yel>=1])
        stem(c,cx,by,cx+s*.85,cy+s*.02,40); leaf(c,cx+s*.85,cy+s*.02,s*.46,60-sw,*cols[yel>=2])
    stem(c,cx,by,cx,cy,0,30)
    if arms=="wave": a=math.sin(t*15)*26
    elif arms=="up": a=math.sin(t*7)*12
    else: a=None
    if a is not None:
        for sx in(-1,1):
            hx,hy=cx+sx*(s*.62+a*.3),cy-s*.1-(a if sx>0 else -a)*1.6-(70 if arms=="up" else 0); stem(c,cx,cy+50,hx,hy,sx*30,16); leaf(c,hx,hy,s*.19,sx*(25+a*.4),0x66C25A,w=8)
    leaf(c,cx,cy,s,tilt+sw*.5,0x4FAE4A if yel<3 else 0xC9C24A)
    c.save(); c.translate(cx,cy); c.rotate(tilt+sw*.5); face(c,0,-s*.47,s*.2,mood,t,look); c.restore()
def finger(c,x,y,mud=0,s=1):
    """hand from above, fingertip at x,y"""
    c.save(); c.translate(x,y); c.scale(s,s); sk=0xC98A5B
    def cap(x0,y0,x1,y1,w,col=sk): c.drawLine(x0,y0,x1,y1,line(w=w+20)); c.drawLine(x0,y0,x1,y1,line(col,w))
    c.drawRoundRect(skia.Rect(-10,-2000,300,-640),40,40,fill(0xF0516A)); c.drawRoundRect(skia.Rect(-10,-2000,300,-640),40,40,line())
    c.drawRoundRect(skia.Rect(-25,-700,315,-620),30,30,fill(0xFFD84A)); c.drawRoundRect(skia.Rect(-25,-700,315,-620),30,30,line())
    cap(40,-380,-95,-290,62)
    c.drawRoundRect(skia.Rect(-45,-630,290,-300),90,90,fill(sk)); c.drawRoundRect(skia.Rect(-45,-630,290,-300),90,90,line())
    for i,xx in enumerate((245,170,95)): cap(xx,-340,xx,-270+i*8,58)
    cap(0,-400,0,-42,70); c.drawRect(skia.Rect(-34,-470,34,-380),fill(sk))
    if mud: 
        p=P((-45,-150),(-20,-185,0,-160),(25,-135,45,-165),(50,-80,45,-20),(0,45,-45,-20)); p.close(); c.drawPath(p,fill(0x5A3820)); c.drawPath(p,line(w=8))
        for dx,dy,r in((-14,-90,9),(16,-60,11),(-4,-30,7)): c.drawCircle(dx,dy,r,fill(0x8B5E3C))
    else: c.drawRoundRect(skia.Rect(-20,-62,20,-14),16,16,fill(0xF6CDB0)); 
    c.restore()
def badge(c,x,y,r,ok,k):
    k=pop(k)
    if k<=0: return
    c.save(); c.translate(x,y); c.scale(k,k); c.drawCircle(0,0,r,fill(0x35B44A if ok else 0xE5383B)); c.drawCircle(0,0,r,line(0xFFFFFF,18)); c.drawCircle(0,0,r+12,line(w=9))
    if ok: c.drawPath(P((-.45*r,.02*r),(-.12*r,.36*r),(.48*r,-.34*r)),line(0xFFFFFF,.24*r))
    else: c.drawLine(-.38*r,-.38*r,.38*r,.38*r,line(0xFFFFFF,.24*r)); c.drawLine(.38*r,-.38*r,-.38*r,.38*r,line(0xFFFFFF,.24*r))
    c.restore()
def heart(c,x,y,s,a=255):
    p=P((x,y+.9*s),(x-1.3*s,y,x-.7*s,y-.9*s,x,y-.25*s),(x+.7*s,y-.9*s,x+1.3*s,y,x,y+.9*s)); c.drawPath(p,fill(0xFF4F6D,a)); c.drawPath(p,line(w=7,a=a))
# ---------------- scenes
def s0(c,t,d):
    bg(c,0xFFF3D6,0xFFE2AE,0xC98F5E,window=True,t=t); r,g=pot(c,520,1030,720,620,water=1.0,t=t,soil=.42)
    dy=10*math.sin(t*9); manu(c,500,1030+dy,420,"panic",t,(0,.1),4*math.sin(t*7),yel=1,base=1290)
    c.save(); c.clipPath(potpath(520,1042,605,545),doAntiAlias=True); c.drawRect(skia.Rect(0,1060,W,1300),fill(0x3FA9F5,120)); c.restore(); rim(c,r,g)
    for x0,l in((175,250),(330,120),(640,150),(845,290)):
        q=min(1,.35+t*.6); e=985+l*q; pp=P((x0-38,985),(x0-30,e),(x0-26,e+36,x0,e+38),(x0+26,e+36,x0+30,e),(x0+38,985)); pp.close(); c.drawPath(pp,fill(0x4DB4FA)); c.drawPath(pp,line(0x1C6FB0,7)); c.drawLine(x0-10,1010,x0-10,e-10,line(0xDDF3FF,8,220))
    stream(c,786,710,738,990,t); mug(c,965,655,-62+3*math.sin(t*5))
    for s_,y_,col in(("Bas! Main",300,0xFFFFFF),("doob raha hoon!",440,0xFFD400)):
        ft=skia.Font(TF,104); x_=540-ft.measureText(s_)/2; c.drawString(s_,x_,y_,ft,line(0x1F3A2A,30)); c.drawString(s_,x_,y_,ft,fill(col))
def s1(c,t,d):
    bg(c,0xFFD9C2,0xFFB98F); rays(c,540,900,0xFFFFFF,t,50); manu(c,540,1290,640,"sad",t,(-.7,.5) if t>.5 else (0,0),yel=0,arms=None,extra=False,base=1950)
    x=850; k=max(0,t-.75); y=760+430*k*k*1.15; stem(c,545,1640,x,770,190)
    yc=(0x4FAE4A,0x86D06A) if t<.35 else (0xE9C63A,0xF7E384); leaf(c,x+70*math.sin(k*5),y,235,38+k*130,*yc)
def s2(c,t,d):
    bg(c,0xBFE8E4,0x8FD3CE,0x5E9E9A); r,g=pot(c,470,1060,700,600,water=.6+.4*t/d,t=t,soil=.35); manu(c,440,1085,430,"flat",t,(.9,-.5) if t<1.0 else (0,0),yel=2,arms=None,base=1200); rim(c,r,g)
    k=ease(t/.35)
    if t>.3: stream(c,792,655,745,1030,t,84)
    mug(c,1080-90*k,560+20*k,-20-45*k,1.15)
    
def s3(c,t,d):
    g=skia.GradientShader.MakeLinear([(0,0),(0,H)],[C(0x5CC3F2),C(0x2B86C4)]); c.drawRect(skia.Rect(0,0,W,H),fill(0,sh=g)); rnd=random.Random(2)
    for _ in range(80): c.drawCircle(rnd.random()*W,rnd.random()*H,8+rnd.random()*26,fill(0x8A5B38,190))
    k=ease((t-1.5)/1.0)
    mix=lambda a,b:sum(int(((a>>i)&255)*(1-k)+((b>>i)&255)*k)<<i for i in(0,8,16)); col=mix(0xF7E7BE,0x8F6A33)
    for i,(x,y,b) in enumerate(((200,1120,-90),(540,1270,40),(880,1080,90))):
        y+=40*k-80; p=P((540,-60),(x-b,500,x+12*math.sin(t*4+i),y)); c.drawPath(p,line(w=180)); c.drawPath(p,line(col,158))
        for q,sg in((.45,-1),(.62,1)):
            X=(1-q)**2*540+2*q*(1-q)*(x-b)+q*q*x; Y=(1-q)**2*-60+2*q*(1-q)*500+q*q*y; pp=P((X,Y),(X+sg*100,Y+20,X+sg*(130),Y+130)); c.drawPath(pp,line(w=42)); c.drawPath(pp,line(col,24))
        face(c,x+12*math.sin(t*4+i),y-40,46,"panic" if t<1.7 else "sad",t+i*.4,(0,-.8))
    for i in range(16):
        q=(t*.6+i*.173)%1; 
        if t<2.0 or i%5==0: c.drawCircle((i*197)%W+14*math.sin(t*5+i),1500-q*1500,(12+i%4*9),line(0xFFFFFF,8,230))
def s4(c,t,d):
    bg(c,0xFFF3D6,0xFFE2AE,0xC98F5E,fy=1560); r,g=pot(c,540,1040,860,700,t=t,soil=.10); rim(c,r,g)
    manu(c,300,1000,300,"happy",t,(.8,.2),yel=0,arms=None,extra=False,base=1110)
    k=ease((t-.25)/.7); dip=8*math.sin(t*6) if t>1 else 0; y=880+(1330-880)*k+dip
    c.save(); c.clipRect(skia.Rect(0,0,W,1112)); finger(c,690,y); c.restore()
    if k>.5: 
        c.save(); c.clipRect(skia.Rect(0,1112,W,H)); finger(c,690,y); c.restore()
        c.drawLine(860,1116,860,y-10,line(0xFFD400,12)); 
        for yy in(1116,y-10): c.drawLine(835,yy,885,yy,line(0xFFD400,12))
def s5(c,t,d):
    bg(c,0xFFC9C4,0xFF9C95); rays(c,540,820,0xFFFFFF,t,55); finger(c,430,1230+10*math.sin(t*5),mud=1,s=1.35)
    badge(c,790,1120,150,False,(t-.75)/.3)
def s6(c,t,d):
    bg(c,0xCFF2C4,0x93DB8B); rays(c,540,820,0xFFFFFF,t,70); c.save(); c.translate(W,0); c.scale(-1,1); finger(c,430,1230+10*math.sin(t*5),s=1.35); c.restore()
    for i in range(6): 
        k=(t*.8+i/6)%1; c.drawCircle(650+60*math.sin(i*2),1250+190*k,8*(1-k)+2,fill(0xB98A5E))
    badge(c,290,1120,150,True,(t-.7)/.3)
def s7(c,t,d):
    bg(c,0xCDEBFF,0x9CD3F7,0xC98F5E,fy=1600); r,g=pot(c,540,760,720,560,water=max(0,.5-t*.35) if t<1.4 else None,t=t,soil=.2); rim(c,r,g); manu(c,540,745,290,"happy" if t>1.1 else "sad",t,(0,1),yel=0,arms=None,base=860)
    c.drawRoundRect(skia.Rect(500,1290,580,1330),10,10,fill(0x2A1A10)); 
    for dx in(-190,190): c.drawRoundRect(skia.Rect(540+dx-50,1322,540+dx+50,1520),16,16,fill(0xA9714A)); c.drawRoundRect(skia.Rect(540+dx-50,1322,540+dx+50,1520),16,16,line())
    stream(c,540,1325,540,1510,t,40); p=P((200,1510),(260,1590),(820,1590),(880,1510)); p.close(); shape(c,p,0xE58A5A); c.drawOval(skia.Rect(215,1490,865,1535),fill(0x4DB4FA)); c.drawOval(skia.Rect(215,1490,865,1535),line(w=8))
    k=pop((t-.35)/.3)
    if k>0: c.drawCircle(540,1312,95*k,line(0xFFD400,16))
def s8(c,t,d):
    bg(c,0xFFF0A8,0xFFD36B); rays(c,540,800,0xFFFFFF,t,90); c.drawRect(skia.Rect(0,1480,W,H),fill(0xC98F5E)); c.drawLine(0,1480,W,1480,line(w=8)); b=abs(math.sin(t*5.2))*26; c.save(); c.translate(0,-b)
    r,g=pot(c,540,1060,640,480,t=t,soil=.14); 
    k=pop((t-.5)/.5); stem(c,560,1150,800,700,70)
    if k>0: leaf(c,800,700,170*k,30+8*math.sin(t*6),0x8ADB5E,0xC4F29A)
    manu(c,520,1060,440,"joy" if t>1.2 else "happy",t,(0,0),8*math.sin(t*5.2),arms="up",base=1170); rim(c,r,g); c.restore()
    for i in range(8):
        q=(t*.42+i*.127)%1; heart(c,110+(i*241)%880+20*math.sin(t*3+i),1380-q*900,30+i%3*12,int(255*min(1,(1-q)*3)))
SC=[(s0,2.4),(s1,2.8),(s2,2.2),(s3,3.5),(s4,2.8),(s5,2.5),(s6,2.4),(s7,2.5),(s8,4.9)]
CAP=[(2.4,"Patta peela hua.","peela"),(3.6,"Aapko laga pyaas lagi hai?","pyaas"),(5.2,"Toh aur paani daal diya!","aur"),(7.4,"Jadon ko hawa nahi mili.","hawa"),(9.2,"Woh sadne lagi.","sadne"),(10.9,"Paani se pehle","pehle"),(12.0,"ungli mitti mein daalo.","ungli"),(13.7,"Geeli mitti chipki?","Geeli"),(14.95,"Aaj paani nahi.","nahi."),(16.2,"Sookhi nikli?","Sookhi"),(17.4,"Ab paani do.","do."),(18.6,"Gamle ke neeche","neeche"),(19.6,"chhed zaroori hai.","chhed"),(21.1,"Pyaar roz do,","Pyaar"),(22.2,"paani nahi.","nahi."),(23.4,"Roz paani dene wale","Roz"),(24.6,"ko bhejo!","bhejo!"),(99,"","")]
def caption(c,T):
    for (a,s,k),(b,_,_) in zip(CAP,CAP[1:]):
        if not a-1e-6<=T<b-1e-6: continue
        size=88; ft=skia.Font(TF,size); w=ft.measureText(s)
        if w>860: size*=860/w; ft=skia.Font(TF,size); w=ft.measureText(s)
        z=.9+.1*min(1,(T-a)/.1); c.save(); c.translate(540,345 if 18.6<=T<21.09 else 1400); c.scale(z,z)
        c.drawRoundRect(skia.Rect(-w/2-40,-72,w/2+40,72),36,36,fill(0x17352A,235)); x=-w/2
        for q in s.split(" "): c.drawString(q,x,size*.35,ft,fill(0xFFD400 if q==k else 0xFFFFFF)); x+=ft.measureText(q+" ")
        c.restore()
def render(i,stills=None):
    t0=sum(d for _,d in SC[:i])
    f,d=SC[i]; n=round(d*FPS); s=skia.Surface(W,H)
    if stills is not None:
        for t in stills:
            with s as c: c.clear(0xFFFFFFFF); f(c,t,d)
            s.makeImageSnapshot().save(str(OUT/f"still_{i}_{t:.1f}.png"),skia.kPNG)
        return
    p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgba","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","14","-pix_fmt","yuv420p",str(OUT/f"s{i}.mp4")],stdin=subprocess.PIPE)
    for k in range(n):
        with s as c: c.clear(0xFFFFFFFF); f(c,k/FPS,d); caption(c,t0+k/FPS)
        p.stdin.write(s.toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
    p.stdin.close(); p.wait(); print(i,n)
if __name__=="__main__":
    if sys.argv[1]=="still":
        for i,(f,d) in enumerate(SC): render(i,[0.0 if i==0 else d*.55])
    else: render(int(sys.argv[2]))
