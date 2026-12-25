# -*- coding: utf-8 -*-
"""程序工程示意渲染: 单物件单视角。非AI效果图, 定版效果以设计原图为准。"""
import math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=960,720
FONT="/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
def font(s=22):
    try: return ImageFont.truetype(FONT,s)
    except Exception: return ImageFont.load_default()
def lerp(a,b,t): return tuple(int(a[i]+(b[i]-a[i])*t) for i in range(3))
def grad(w,h,top,bot):
    col=Image.new("RGB",(1,h))
    col.putdata([lerp(top,bot,y/max(h-1,1)) for y in range(h)])
    return col.resize((w,h))
def silhouette(arch,seed,view="front"):
    """unit polygon list, y up 0..1"""
    r=random.Random(seed); wf={"front":1.0,"side":0.62,"back":0.94,"top":1.0}[view]
    cx=0.5
    def P(pts): return [(cx+(x-cx)*wf,y) for x,y in pts]
    if arch=="spire":
        pts=[(0.30,0),(0.38,0.25),(0.44,0.55),(0.48,0.85),(0.50,1.0),(0.53,0.82),(0.58,0.5),(0.64,0.22),(0.72,0)]
    elif arch=="tower":
        pts=[(0.34,0),(0.37,0.7),(0.40,0.92),(0.46,1.0),(0.56,1.0),(0.61,0.9),(0.64,0.65),(0.67,0)]
    elif arch=="towers":
        pts=[(0.12,0),(0.16,0.55),(0.20,0.72),(0.24,0.5),(0.30,0),(0.36,0),(0.40,0.8),(0.46,1.0),(0.52,0.78),(0.56,0),(0.64,0),(0.68,0.45),(0.74,0.62),(0.79,0.4),(0.84,0)]
    elif arch=="dome":
        pts=[(0.5+0.42*math.cos(math.pi*(1-t)),0.78*math.sin(math.pi*t)) for t in [i/24 for i in range(25)]]+[(0.92,0),(0.08,0)]
    elif arch=="arcbuild":
        pts=[(0.10,0),(0.10,0.42),(0.22,0.62),(0.45,0.72),(0.72,0.66),(0.90,0.45),(0.90,0)]
    elif arch=="arc":
        pts=[(0.08,0),(0.14,0.55),(0.35,0.88),(0.62,0.95),(0.86,0.6),(0.92,0),(0.80,0),(0.72,0.5),(0.5,0.78),(0.28,0.55),(0.20,0)]
    elif arch=="bridge":
        pts=[(0.04,0.42),(0.96,0.42),(0.96,0.52),(0.04,0.52)]
    elif arch=="rail":
        pts=[(0.03,0.10),(0.30,0.16),(0.62,0.13),(0.97,0.20),(0.97,0.30),(0.60,0.24),(0.28,0.27),(0.03,0.22)]
    elif arch=="train":
        pts=[(0.06,0.18),(0.10,0.42),(0.30,0.52),(0.78,0.52),(0.94,0.40),(0.97,0.22),(0.90,0.14),(0.14,0.14)]
    elif arch=="station":
        pts=[(0.08,0),(0.12,0.45),(0.35,0.68),(0.65,0.68),(0.88,0.45),(0.92,0),(0.82,0),(0.78,0.38),(0.22,0.38),(0.18,0)]
    elif arch=="crystal":
        pts=[(0.28,0),(0.34,0.45),(0.38,0.62),(0.43,0.3),(0.47,0),(0.50,0),(0.53,0.65),(0.58,1.0),(0.64,0.6),(0.68,0),(0.74,0),(0.78,0.38),(0.84,0.5),(0.88,0)]
    elif arch=="canyon":
        pts=[(0.02,0.75),(0.30,0.78),(0.38,0.35),(0.46,0.12),(0.56,0.12),(0.64,0.4),(0.72,0.76),(0.98,0.72),(0.98,0),(0.02,0)]
    elif arch=="lake":
        pts=[(0.06,0.16),(0.25,0.30),(0.55,0.34),(0.82,0.28),(0.95,0.15),(0.88,0.05),(0.15,0.05)]
    elif arch=="pool":
        pts=[(0.08,0.08),(0.30,0.08),(0.30,0.22),(0.52,0.22),(0.52,0.38),(0.74,0.38),(0.74,0.55),(0.92,0.55),(0.92,0.02),(0.08,0.02)]
    elif arch=="platform":
        pts=[(0.14,0.30),(0.86,0.30),(0.94,0.42),(0.82,0.52),(0.18,0.52),(0.06,0.42)]
    elif arch=="prop":
        pts=[(0.44,0),(0.46,0.62),(0.40,0.78),(0.50,1.0),(0.60,0.78),(0.54,0.62),(0.56,0)]
    elif arch=="terrain":
        pts=[(0.0,0.18),(0.16,0.42),(0.30,0.30),(0.44,0.62),(0.58,0.38),(0.72,0.55),(0.86,0.34),(1.0,0.48),(1.0,0),(0.0,0)]
    elif arch=="ring":
        pts=[(0.5+0.44*math.cos(2*math.pi*t),0.52+0.46*math.sin(2*math.pi*t)) for t in [i/40 for i in range(41)]]
    elif arch=="tunnel":
        pts=[(0.16,0),(0.16,0.55),(0.32,0.80),(0.68,0.80),(0.84,0.55),(0.84,0),(0.68,0),(0.68,0.48),(0.56,0.62),(0.44,0.62),(0.32,0.48),(0.32,0)]
    elif arch=="wall":
        pts=[(0.05,0),(0.08,0.55),(0.30,0.72),(0.70,0.72),(0.92,0.55),(0.95,0)]
    elif arch=="tree":
        pts=[]
        for i in range(7):
            y=0.12+i*0.12; wdt=0.34-i*0.04
            pts+=[(0.5-wdt,y),(0.5,y+0.16),(0.5+wdt,y)]
        pts+=[(0.54,0.10),(0.54,0),(0.46,0),(0.46,0.10)]
    elif arch=="sky":
        pts=[(0.05,0.25),(0.25,0.75),(0.45,0.95),(0.65,0.80),(0.85,0.55),(0.95,0.25),(0.80,0.38),(0.60,0.55),(0.40,0.62),(0.20,0.45)]
    elif arch=="pipe":
        pts=[(0.05,0.35),(0.95,0.35),(0.95,0.48),(0.05,0.48)]
    else:
        pts=[(0.25,0),(0.30,0.7),(0.5,0.95),(0.70,0.7),(0.75,0)]
    return P(pts)
def to_px(pts,box):
    x0,y0,x1,y1=box
    return [(x0+x*(x1-x0), y1-y*(y1-y0)) for x,y in pts]
def aurora(im,seed,alpha=110):
    r=random.Random(seed+7); ov=Image.new("RGBA",im.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
    for k,col in enumerate([(70,240,170),(150,110,240),(60,200,255)]):
        pts=[]
        for i in range(41):
            x=i/40*W; y=60+k*55+45*math.sin(i/6+k*1.7+r.random())
            pts.append((x,y))
        d.line(pts,fill=col+(alpha,),width=34-k*7)
    ov=ov.filter(ImageFilter.GaussianBlur(18))
    im.paste(Image.alpha_composite(im.convert("RGBA"),ov).convert("RGB"),(0,0))
def label(im,text,sub=""):
    d=ImageDraw.Draw(im); d.rectangle([0,H-64,W,H],fill=(12,20,34))
    d.text((22,H-50),text,font=font(26),fill=(235,245,255))
    if sub: d.text((W-22-d.textlength(sub,font=font(19)),H-44),sub,font=font(19),fill=(140,210,245))
def mask_of(pts_px):
    m=Image.new("L",(W,H),0); ImageDraw.Draw(m).polygon(pts_px,fill=255); return m
def fill_grad(im,pts_px,top,bot):
    m=mask_of(pts_px); g=grad(W,H,top,bot); im.paste(g,(0,0),m); return m
def details(im,pts_px,arch,seed,glow=True,windows=True):
    d=ImageDraw.Draw(im,"RGBA"); r=random.Random(seed+3)
    d.line(pts_px+[pts_px[0]],fill=(120,225,255,255) if glow else (90,110,130,255),width=3)
    xs=[p[0] for p in pts_px]; ys=[p[1] for p in pts_px]
    if windows:
        m=mask_of(pts_px)
        for _ in range(70):
            x=r.uniform(min(xs),max(xs)); y=r.uniform(min(ys),max(ys))
            if m.getpixel((int(x),int(y)))>0:
                c=(255,214,150,230) if r.random()<0.45 else (150,225,255,230)
                d.rectangle([x,y,x+5,y+3],fill=c)
    # vertical light seams
    for t in (0.35,0.5,0.65):
        x=min(xs)+(max(xs)-min(xs))*t
        d.line([(x,min(ys)+8),(x,max(ys)-6)],fill=(90,210,255,120 if glow else 40),width=2)
def ground(im,night=False):
    d=ImageDraw.Draw(im); gy=int(H*0.80)
    d.rectangle([0,gy,W,H-64],fill=(28,44,66) if night else (214,232,246))
    r=random.Random(5)
    for _ in range(26):
        y=r.randint(gy+6,H-74); x=r.randint(0,W-160)
        d.line([(x,y),(x+r.randint(60,170),y)],fill=(90,210,255) if night else (150,200,235),width=2)
    return gy
BOX=(150,70,810,590)
def effect(arch,seed,view="front",night=False,glow=True,title="",sub=""):
    if night: im=grad(W,H,(10,18,44),(38,70,110))
    else: im=grad(W,H,(96,160,215),(214,236,250))
    aurora(im,seed,120 if night else 70)
    gy=ground(im,night)
    pts=to_px(silhouette(arch,seed,view),BOX)
    if arch in ("bridge","rail","pipe"):
        d=ImageDraw.Draw(im)
        for x in (240,480,720): d.rectangle([x-14,430,x+14,gy],fill=(200,214,228))
    if arch=="ring":
        d=ImageDraw.Draw(im,"RGBA"); d.ellipse([190,90,770,560],outline=(110,235,205,200),width=10)
        d.ellipse([250,140,710,510],outline=(90,210,255,130),width=4)
    fill_grad(im,pts,(250,252,255) if not night else (120,150,190),(150,195,230) if not night else (40,70,110))
    _m=mask_of(pts); _ov=Image.new("RGBA",(W,H),(0,0,0,0)); _od=ImageDraw.Draw(_ov)
    _od.polygon([(480,40),(W,40),(W,H),(480,H)],fill=(30,70,120,70))
    _ov.putalpha(Image.composite(_ov.split()[3],Image.new("L",(W,H),0),_m))
    im.paste(Image.alpha_composite(im.convert("RGBA"),_ov).convert("RGB"),(0,0))
    details(im,pts,arch,seed,glow=glow)
    if glow and arch in ("spire","crystal","prop"):
        d=ImageDraw.Draw(im,"RGBA"); d.line([(480,70),(480,10)],fill=(140,235,255,220),width=5)
    label(im,title,sub); return im
def white(arch,seed,view="front",title="",sub=""):
    im=Image.new("RGB",(W,H),(238,240,242)); d=ImageDraw.Draw(im)
    d.rectangle([0,int(H*0.80),W,H-64],fill=(222,226,230))
    pts=to_px(silhouette(arch,seed,view),BOX)
    ImageDraw.Draw(im).polygon(pts,fill=(248,249,250),outline=(70,80,95))
    m=mask_of(pts); dd=ImageDraw.Draw(im)
    for x in range(160,810,54):
        for y in range(80,590,54):
            if m.getpixel((x,y)): dd.line([(x,y),(x+40,y)],fill=(200,206,214),width=1)
    label(im,title,sub); return im
def topo(arch,seed,view="front",density=34,title="",sub=""):
    import numpy as np
    im=Image.new("RGB",(W,H),(16,24,38)); pts=to_px(silhouette(arch,seed,view),BOX)
    m=np.asarray(mask_of(pts))>0; d=ImageDraw.Draw(im)
    for x in range(150,811,density):
        col=m[:,x]; idx=np.flatnonzero(col)
        if len(idx): d.line([(x,int(idx.min())),(x,int(idx.max()))],fill=(70,180,230),width=1)
    for y in range(70,591,density):
        row=m[y,:]; idx=np.flatnonzero(row)
        if len(idx): d.line([(int(idx.min()),y),(int(idx.max()),y)],fill=(50,140,200),width=1)
    d.line(pts+[pts[0]],fill=(160,235,255),width=2)
    label(im,title,sub); return im
def exploded(arch,seed,parts,title="",sub=""):
    im=Image.new("RGB",(W,H),(24,34,52)); pts=silhouette(arch,seed)
    for i,name in enumerate(parts):
        yoff=i*86; box=(300,60+yoff,660,60+yoff+150)
        # slice silhouette horizontally
        lo,hi=1-(i+1)/len(parts),1-i/len(parts)
        slice_pts=[(x, (y-lo)/(hi-lo)) for x,y in pts if lo-0.02<=y<=hi+0.02]
        if len(slice_pts)<3: slice_pts=[(0.3,0),(0.7,0),(0.62,1),(0.38,1)]
        px=to_px([(x,min(max(y,0),1)) for x,y in slice_pts],box)
        fill_grad(im,px,(245,248,252),(150,195,230))
        ImageDraw.Draw(im).line(px+[px[0]],fill=(120,225,255),width=2)
        d=ImageDraw.Draw(im); d.text((690,95+yoff),f"{i+1} {name}",font=font(21),fill=(220,240,255))
        d.line([(665,105+yoff),(685,105+yoff)],fill=(120,225,255),width=2)
    d=ImageDraw.Draw(im); d.line([(480,40),(480,620)],fill=(90,160,210),width=1)
    label(im,title,sub); return im
def section(arch,seed,title="",sub=""):
    import numpy as np
    im=Image.new("RGB",(W,H),(240,243,246)); pts=to_px(silhouette(arch,seed),BOX)
    fill_grad(im,pts,(250,252,255),(190,215,238))
    d=ImageDraw.Draw(im); m=np.asarray(mask_of(pts))>0
    for y in range(120,590,52):
        idx=np.flatnonzero(m[y,:])
        if len(idx): d.line([(int(idx.min()),y),(int(idx.max()),y)],fill=(90,130,170),width=2)
    d.line([(480,60),(480,600)],fill=(230,90,90),width=2)
    d.text((492,66),"剖切线",font=font(19),fill=(200,70,70))
    d.line(pts+[pts[0]],fill=(60,90,130),width=3)
    label(im,title,sub); return im
def plan(arch,seed,title="",sub="",route=False,coord=None):
    im=Image.new("RGB",(W,H),(226,238,248)); d=ImageDraw.Draw(im)
    for x in range(60,W-40,60): d.line([(x,40),(x,H-90)],fill=(195,215,232),width=1)
    for y in range(40,H-80,60): d.line([(60,y),(W-60,y)],fill=(195,215,232),width=1)
    if arch in ("rail","bridge","pipe","lake","terrain","canyon"):
        d.rounded_rectangle([140,270,820,390],radius=55,fill=(245,250,255),outline=(60,140,200),width=4)
        d.line([(140,330),(820,330)],fill=(60,190,240),width=5)
    elif arch in ("dome","ring","platform","sky"):
        d.ellipse([250,90,710,550],fill=(245,250,255),outline=(60,140,200),width=4)
        d.ellipse([340,170,620,470],outline=(60,190,240),width=3)
        d.ellipse([455,295,505,345],fill=(90,210,255))
    else:
        d.rounded_rectangle([330,110,630,530],radius=70,fill=(245,250,255),outline=(60,140,200),width=4)
        d.line([(480,110),(480,530)],fill=(60,190,240),width=3)
        d.line([(330,320),(630,320)],fill=(60,190,240),width=3)
    if route:
        pts=[(110,540),(300,430),(480,330),(660,220),(850,120)]
        d.line(pts,fill=(240,140,60),width=6)
        for x,y in pts: d.ellipse([x-11,y-11,x+11,y+11],fill=(240,140,60),outline=(255,255,255),width=3)
    d.text((W-120,48),"N ↑",font=font(26),fill=(40,90,140))
    if coord: d.text((70,48),coord,font=font(20),fill=(40,90,140))
    label(im,title,sub); return im
def scale_img(arch,seed,size_text,title="",sub=""):
    im=effect(arch,seed,title="",sub=""); d=ImageDraw.Draw(im)
    # 1.8m human scale silhouette (比例尺参照, 非人物资产)
    hx,gy=855,int(H*0.80)
    d.ellipse([hx-52,gy-168,hx+52,gy-64],outline=(230,90,90),width=3)
    d.text((hx-44,gy-196),"放大示意",font=font(18),fill=(200,60,60))
    d.ellipse([hx-11,gy-118,hx+11,gy-96],fill=(30,40,56))
    d.line([(hx,gy-96),(hx,gy-48)],fill=(30,40,56),width=13)
    d.line([(hx,gy-48),(hx-14,gy)],fill=(30,40,56),width=9)
    d.line([(hx,gy-48),(hx+14,gy)],fill=(30,40,56),width=9)
    d.line([(hx,gy-88),(hx-22,gy-55)],fill=(30,40,56),width=8)
    d.line([(hx,gy-88),(hx+22,gy-55)],fill=(30,40,56),width=8)
    d.text((hx-34,gy-150),"1.8m",font=font(20),fill=(20,40,70))
    d.line([(150,612),(810,612)],fill=(230,90,90),width=3)
    for x in (150,810): d.line([(x,600),(x,624)],fill=(230,90,90),width=3)
    d.text((480-d.textlength(size_text,font=font(21))//2,618),size_text,font=font(21),fill=(200,60,60))
    label(im,title,sub); return im
def region_map(district,coord,title="",sub=""):
    im=Image.new("RGB",(W,H),(214,232,246)); d=ImageDraw.Draw(im)
    zones={"D01":(480,320),"D02":(300,240),"D03":(610,390),"D04":(390,470),"D05":(700,220),"D06":(480,150),"D07":(170,430),"D08":(760,470)}
    # ice canyon + lake + ring
    d.line([(560,300),(700,430),(830,560)],fill=(90,180,235),width=34)
    d.ellipse([640,150,790,290],fill=(120,205,245),outline=(255,255,255),width=3)
    d.ellipse([190,90,770,560],outline=(60,190,240),width=5)
    for k,(x,y) in zones.items():
        c=(240,140,60) if k==district else (120,175,220)
        d.ellipse([x-42,y-42,x+42,y+42],fill=c,outline=(255,255,255),width=3)
        d.text((x-20,y-13),k,font=font(22),fill=(255,255,255))
    x,y=zones.get(district,(480,320))
    d.ellipse([x-9,y-9,x+9,y+9],fill=(220,50,50),outline=(255,255,255),width=3)
    d.text((60,44),f"极地大区 6.4×4.8km  坐标 {coord}",font=font(21),fill=(30,70,115))
    label(im,title,sub); return im
def interior(arch,seed,title="",sub=""):
    im=grad(W,H,(52,72,100),(24,36,56)); d=ImageDraw.Draw(im)
    # perspective room
    d.polygon([(90,90),(870,90),(760,560),(200,560)],outline=(170,220,250),width=3)
    d.polygon([(300,200),(660,200),(620,470),(340,470)],fill=(36,58,86),outline=(120,210,255),width=3)
    for x in (200,340,620,760): d.line([(x,560),(480,330)],fill=(90,160,210),width=2)
    for i in range(4):
        y=470-i*62; d.line([(340+i*8,y),(620-i*8,y)],fill=(255,214,150),width=3)
    for x in (390,480,570): d.rectangle([x-26,250,x+26,430],outline=(140,225,255),width=3)
    d.ellipse([430,120,530,190],outline=(120,240,205),width=4)
    label(im,title,sub); return im
def collision(arch,seed,title="",sub=""):
    im=white(arch,seed,title="",sub=""); d=ImageDraw.Draw(im,"RGBA")
    boxes=[(300,180,660,590),(380,90,580,300),(220,470,740,590)]
    for b in boxes: d.rectangle(b,outline=(240,130,40,255),width=4)
    d.text((310,150),"UCX 碰撞体(示意)",font=font(21),fill=(210,100,30))
    label(im,title,sub); return im
def uv_img(seed,title="",sub=""):
    im=Image.new("RGB",(W,H),(28,36,50)); d=ImageDraw.Draw(im); r=random.Random(seed)
    for gy in range(4):
        for gx in range(5):
            x,y=90+gx*160,60+gy*130; w,h=r.randint(90,140),r.randint(70,110)
            for cy in range(4):
                for cx in range(4):
                    c=(200,220,238) if (cx+cy)%2 else (90,140,190)
                    d.rectangle([x+cx*w//4,y+cy*h//4,x+(cx+1)*w//4,y+(cy+1)*h//4],fill=c,outline=(40,60,90))
            d.rectangle([x,y,x+w,y+h],outline=(140,235,255),width=2)
    label(im,title,sub); return im
def dim_img(arch,seed,size_text,title="",sub=""):
    im=white(arch,seed,title="",sub=""); d=ImageDraw.Draw(im)
    d.line([(150,612),(810,612)],fill=(220,70,70),width=3)
    for x in (150,810): d.line([(x,598),(x,626)],fill=(220,70,70),width=3)
    d.line([(852,70),(852,590)],fill=(220,70,70),width=3)
    for y in (70,590): d.line([(838,y),(866,y)],fill=(220,70,70),width=3)
    d.text((480-d.textlength(size_text,font=font(21))//2,618),size_text,font=font(21),fill=(200,60,60))
    label(im,title,sub); return im
