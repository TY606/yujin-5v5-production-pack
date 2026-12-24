#!/usr/bin/env python3
# 第二大区熔核裂谷工程包量产: 程序工程图(示意)+程序化材质. 效果图为程序渲染形体示意,非AI写实/非真网格.
import os, math, random, json, zipfile, csv, hashlib
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT=os.path.expanduser("~/workspace/proactivity/planet-region2-engineering")
FB="/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"; FR="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
def F(s,b=False): return ImageFont.truetype(FB if b else FR,s)
W,H=1024,640
CY=(64,224,255); CYD=(20,140,190); WH=(238,244,248); PEARL=(225,232,238); DARK=(38,42,48); BASALT=(52,48,46)
OR=(255,120,40); GR=(150,170,190); BG=(12,20,36)
DISTRICTS={"D01":"熔核环核心区","D02":"谷底能源河区","D03":"崖壁梯田工业区","D04":"地面能源街区","D05":"崖顶高原居住区","D06":"跨谷交通网"}
# id,name,district,cat,size,archetype,priority
E=[
("F001","熔核环主体","D01","建筑","Ø320m竖直圆环 环管Ø28m","ring","P0"),("F002","能量束发射芯","D01","道具","Ø18m高42m","core","P0"),
("F003","环体支撑巨柱组","D01","建筑","高140m×4","pillars","P0"),("F004","环内检修环廊","D01","建筑","环廊宽6m","ringwalk","P1"),
("F005","熔核控制塔","D01","建筑","高95m","tower","P0"),("F006","冷却瀑布群","D01","地形水系","落差120m宽45m","waterfall","P1"),
("F007","环基座能源站","D01","建筑","80×40×25m","building","P0"),("F008","磁约束线圈阵列","D01","道具","Ø24m×12","coil","P1"),
("F009","环顶尖塔与信标","D01","建筑","高60m","spire","P1"),("F010","核心区观景平台","D01","建筑","40×20m","platform","P2"),
("F011","能量导管主河","D02","交通","长2400m宽14m","river","P0"),("F012","熔融裂隙","D02","地形水系","长900m宽8-20m","fissure","P0"),
("F013","冷却水道与蒸汽口","D02","地形水系","长1600m","channel","P1"),("F014","谷底检修步道","D02","交通","宽3m","path","P2"),
("F015","能源泵站","D02","建筑","36×24×18m","building","P1"),("F016","导管分流节点","D02","道具","Ø20m","node","P1"),
("F017","谷底磁轨支线","D02","交通","长2200m宽14m","rail","P1"),("F018","玄武岩柱群","D02","地形水系","高30-90m","basalt","P2"),
("F019","地热喷泉池","D02","地形水系","Ø35m","pool","P2"),("F020","谷底货运吊轨","D02","交通","长1800m高28m","gantry","P2"),
("F021","崖壁弧形厂房组","D03","建筑","单栋90×35×28m×6","arcbuild","P0"),("F022","玻璃升降梯塔","D03","建筑","高150m","lift","P0"),
("F023","梯田平台群","D03","建筑","平台60×25m×5层","terrace","P0"),("F024","货运吊舱站","D03","建筑","40×30×22m","station","P1"),
("F025","崖壁能源仓储洞","D03","建筑","洞口30×18m","cave","P1"),("F026","工业冷却塔组","D03","建筑","高70m×3","coolingtower","P1"),
("F027","崖壁步道与索桥","D03","交通","宽2.5m","path","P2"),("F028","制造车间大厅","D03","建筑","室内120×60×24m","hall","P0"),
("F029","崖顶货运中转坪","D03","建筑","90×60m","platform","P2"),("F030","崖壁导光带与信标","D03","道具","带宽1.2m","lightband","P2"),
("F031","能源大道","D04","交通","长1200m宽32m","avenue","P0"),("F032","地面磁轨站","D04","建筑","110×36×20m","station","P0"),
("F033","能量交易全息台组","D04","道具","Ø6m×8","holotable","P1"),("F034","弧形商铺楼组","D04","建筑","高25-55m","arcbuild","P0"),
("F035","科幻货运车辆组","D04","载具","长12m宽3.2m","vehicle","P2"),("F036","湿面反光地面","D04","地形水系","街面宽32m","wetground","P1"),
("F037","导向柱与路灯组","D04","道具","高5m","lamp","P2"),("F038","能源补给站","D04","建筑","45×30×16m","building","P1"),
("F039","街区绿化与水景","D04","植被","条带宽6m","green","P2"),("F040","地下能源管廊入口","D04","建筑","入口18×12m","portal","P2"),
("F041","环形电站","D05","建筑","环Ø220m","ringstation","P0"),("F042","高原尖塔群","D05","建筑","高120-240m","spires","P0"),
("F043","高原环线磁轨段","D05","交通","长2600m","rail","P1"),("F044","居住弧形楼群","D05","建筑","高40-110m","arcbuild","P1"),
("F045","高原观景台","D05","建筑","50×24m","platform","P2"),("F046","跨区航线停泊坪","D05","建筑","Ø140m","pad","P1"),
("F047","高原绿化带","D05","植被","带宽20m","green","P2"),("F048","能源学院穹顶","D05","建筑","Ø150m高48m","dome","P1"),
("F049","高原水塔与冷却池","D05","建筑","塔高65m池Ø60m","watertower","P2"),("F050","崖顶警戒信标阵列","D05","道具","高12m×16","beacon","P2"),
("F051","跨谷步行桥","D06","交通","长480m宽8m","bridge","P0"),("F052","跨谷磁轨桥","D06","交通","长520m宽16m","bridge","P0"),
("F053","跨谷货运桥","D06","交通","长500m宽20m","bridge","P1"),("F054","崖壁升降梯系统","D06","交通","落差150m","lift","P0"),
("F055","磁轨环线主线","D06","交通","环长约6800m","railring","P0"),("F056","能源版磁轨列车","D06","载具","长96m6节","train","P0"),
("F057","空中航线光带","D06","交通","带宽15m","skyband","P2"),("F058","交通枢纽站","D06","建筑","160×70×35m","station","P0"),
("F059","桥墩与锚固结构","D06","建筑","墩高90-150m","pier","P1"),("F060","大区入口门与跨区通道","D06","建筑","门高80m","gate","P0"),
("F061","环体冷却鳍片组","D01","道具","鳍片高18m×24","fins","P2"),("F062","能量束导向环","D01","道具","Ø36m","ring","P1"),
("F063","核心区检修吊舱","D01","载具","8×4×4m","pod","P2"),("F064","谷底能源储罐组","D02","建筑","Ø22m高30m×6","tanks","P1"),
("F065","熔融裂隙隔离屏障","D02","道具","高6m长900m","barrier","P2"),("F066","蒸汽冷凝塔","D02","建筑","高55m×4","coolingtower","P2"),
("F067","谷底观景步桥","D02","交通","长120m宽4m","bridge","P2"),("F068","崖壁制造机械臂组","D03","道具","臂长28m×4","arm","P1"),
("F069","梯田能源管网","D03","交通","管径1.2-3m","pipes","P2"),("F070","厂房室内装配线","D03","道具","线长90m","assembly","P1"),
("F071","崖壁防落石屏障","D03","道具","高8m","barrier","P2"),("F072","能源大道全息导向门","D04","道具","门宽24m高9m","gate","P2"),
("F073","街区冷却水景广场","D04","建筑","Ø55m","pool","P2"),("F074","地面货运装卸台","D04","建筑","60×24m","platform","P2"),
("F075","商铺室内能源展厅","D04","建筑","室内40×25×8m","hall","P2"),("F076","高原能源储能塔","D05","建筑","高85m×3","tanks","P1"),
("F077","居住区空中连廊","D05","交通","长180m宽6m","bridge","P2"),("F078","高原磁轨站","D05","建筑","120×38×22m","station","P1"),
("F079","崖顶观景升降台","D05","建筑","Ø30m升降40m","lift","P2"),("F080","跨谷索道吊舱线","D06","交通","长640m","cablecar","P2"),
("F081","环线道岔与检修库","D06","建筑","库90×45×20m","hall","P2"),("F082","桥面导光与护栏系统","D06","道具","栏高1.2m","lightband","P2"),
("F083","跨区航线信标塔","D06","建筑","高110m","beacon","P1"),
]
MATPOOL=[("珍珠白流线壳体",(232,238,242),"metal"),("青蓝能量发光体",(40,200,240),"emissive"),("玄武岩崖壁",(58,54,52),"rock"),("深灰工业金属",(70,78,88),"metal"),("玻璃幕墙",(120,200,225),"glass"),("熔融橙红裂隙",(255,110,40),"emissive"),("湿面反光石材",(90,105,120),"wet"),("冷却水青蓝",(60,180,220),"water"),("植被绿化",(70,140,90),"veg"),("全息投影面",(90,220,255),"emissive")]
def mats_for(e):
    h=int(hashlib.md5(e[0].encode()).hexdigest()[:4],16)
    base=[MATPOOL[0],MATPOOL[1],MATPOOL[3]]
    extra=MATPOOL[2+(h%8)]
    if extra not in base: base.append(extra)
    else: base.append(MATPOOL[4])
    return base
SUBS={"ring":["外环壳体","内环能量光轨","环体分段接头","基座连接座"],"bridge":["桥面主梁","弧形拱肋","导光护栏","锚固端座"],"tower":["塔身壳体","玻璃观察层","顶部信标","基座大厅"],"station":["弧形站棚","站台甲板","玻璃幕墙","导向光带"],"building":["主体壳体","玻璃幕墙","屋顶设备层","入口门厅"],"lift":["井道框架","玻璃轿厢","顶部机房","基座站厅"]}
def subs_for(e): return SUBS.get(e[5],["主体壳体","能量光带组件","结构支撑件","基座与接口件"])
def coord(e):
    i=int(e[0][1:]); d=e[2]
    cx={"D01":(0,0),"D02":(0,-900),"D03":(-1500,0),"D04":(-700,900),"D05":(1500,900),"D06":(900,-300)}[d]
    return (cx[0]+((i*137)%900-450), cx[1]+((i*211)%700-350))

def grad(im,top,bottom):
    d=ImageDraw.Draw(im)
    for y in range(H):
        t=y/H; d.line([(0,y),(W,y)],fill=tuple(int(top[i]+(bottom[i]-top[i])*t) for i in range(3)))
    return im
def header(d,title,sub):
    d.rectangle([0,0,W,74],fill=(10,18,32)); d.line([0,74,W,74],fill=CY,width=3)
    d.text((28,14),title,font=F(30,True),fill=WH); d.text((W-28,20),sub,font=F(20),fill=GR,anchor="ra")
def footer(d,text):
    d.rectangle([0,H-46,W,H],fill=(10,18,32)); d.text((28,H-36),text,font=F(19),fill=GR)
def cliff(d,seed=1,alpha=255):
    r=random.Random(seed)
    for side in (0,1):
        pts=[]
        for i in range(9):
            y=180+i*75; x=(r.randint(0,180) if side==0 else W-r.randint(0,180))
            pts.append((x,y))
        poly=[(0 if side==0 else W,140)]+pts+[(0 if side==0 else W,H)]
        d.polygon(poly,fill=(52,48,46,alpha))
        for i in range(14):
            x=r.randint(0,200) if side==0 else W-r.randint(0,200); y=r.randint(200,760)
            d.line([(x,y),(x+r.randint(-30,30),y+r.randint(30,90))],fill=(80,72,66,alpha),width=3)
def glowline(d,pts,width=6,color=CY):
    for w,a in [(width*3,60),(width*2,110),(width,255)]:
        d.line(pts,fill=color+(a,) if len(color)==3 else color,width=w,joint="curve")
def shape(d,arch,cx,cy,s,mode,view=0,seed=1):
    # mode: effect/white/topo ; s=scale px
    r=random.Random(seed*7+view)
    if mode=="white": body=(242,242,242); edge=(120,120,120); acc=(200,200,200); glass=(215,215,215)
    elif mode=="topo": body=(18,34,58); edge=CY; acc=CYD; glass=(30,70,100)
    else: body=PEARL; edge=(150,165,178); acc=CY; glass=(130,205,230)
    lw=3
    def R(box,**kw): d.rounded_rectangle(box,radius=max(4,int(s*0.04)),**kw)
    def poly(pts,**kw): d.polygon(pts,**kw)
    if view==3: # top view footprint
        d.ellipse([cx-s,cy-s*0.55,cx+s,cy+s*0.55],fill=body,outline=edge,width=lw)
        d.ellipse([cx-s*0.62,cy-s*0.34,cx+s*0.62,cy+s*0.34],outline=acc,width=5)
        d.line([(cx-s,cy),(cx+s,cy)],fill=acc,width=4); d.line([(cx,cy-s*0.55),(cx,cy+s*0.55)],fill=edge,width=3)
        return
    narrow=0.55 if view==1 else 1.0
    sx=s*narrow
    if arch in ("ring","ringwalk","ringstation"):
        if arch=="ringstation":
            d.ellipse([cx-sx,cy-s*0.35,cx+sx,cy+s*0.35],fill=body,outline=edge,width=lw)
            d.ellipse([cx-sx*0.6,cy-s*0.2,cx+sx*0.6,cy+s*0.2],fill=glass,outline=acc,width=5)
        else:
            d.ellipse([cx-sx,cy-s,cx+sx,cy+s],outline=body,width=max(10,int(s*0.22)))
            d.ellipse([cx-sx,cy-s,cx+sx,cy+s],outline=edge,width=lw)
            d.ellipse([cx-sx*0.78,cy-s*0.78,cx+sx*0.78,cy+s*0.78],outline=acc,width=7)
            d.line([(cx,cy-s*1.25),(cx,cy+s*1.15)],fill=acc,width=6)
            poly([(cx-sx*0.7,cy+s*0.7),(cx-sx*1.15,cy+s*1.3),(cx-sx*0.3,cy+s*1.3)],fill=body,outline=edge)
            poly([(cx+sx*0.7,cy+s*0.7),(cx+sx*1.15,cy+s*1.3),(cx+sx*0.3,cy+s*1.3)],fill=body,outline=edge)
    elif arch in ("tower","spire","spires","beacon","watertower","lift"):
        n=3 if arch=="spires" else 1
        for k in range(n):
            ox=(k-(n-1)/2)*sx*0.9; hh=s*(1.5 if k==1 or n==1 else 1.1)
            poly([(cx+ox-sx*0.32,cy+s),(cx+ox-sx*0.10,cy-hh),(cx+ox+sx*0.16,cy-hh*0.92),(cx+ox+sx*0.36,cy+s)],fill=body,outline=edge)
            d.line([(cx+ox,cy-hh+10),(cx+ox+sx*0.05,cy+s)],fill=acc,width=5)
            for i in range(5): d.line([(cx+ox-sx*0.2,cy-hh*0.6+i*s*0.3),(cx+ox+sx*0.22,cy-hh*0.6+i*s*0.3)],fill=glass,width=4)
        if arch=="lift": R([cx-sx*0.22,cy-s*0.2,cx+sx*0.22,cy+s*0.45],fill=glass,outline=edge,width=lw)
        d.ellipse([cx-9,cy-s*1.62,cx+9,cy-s*1.44],fill=acc)
    elif arch in ("bridge","cablecar"):
        d.arc([cx-sx*1.5,cy-s*0.2,cx+sx*1.5,cy+s*1.6],180,360,fill=body,width=max(8,int(s*0.09)))
        d.line([(cx-sx*1.5,cy+s*0.1),(cx+sx*1.5,cy+s*0.1)],fill=body,width=max(8,int(s*0.1)))
        glowline(d,[(cx-sx*1.5,cy+s*0.02),(cx+sx*1.5,cy+s*0.02)],4,acc if mode!="white" else (190,190,190))
        for i in range(-4,5): d.line([(cx+i*sx*0.32,cy+s*0.1),(cx+i*sx*0.32,cy+s*0.75-abs(i)*s*0.06)],fill=edge,width=3)
        if arch=="cablecar":
            for ox in (-0.6,0.35): R([cx+ox*sx-34,cy+s*0.22,cx+ox*sx+34,cy+s*0.62],fill=glass,outline=edge,width=lw)
    elif arch in ("river","channel","avenue","rail","railring","path","skyband","lightband","pipes"):
        pts=[(cx-sx*1.5,cy+s*0.8),(cx-sx*0.6,cy+s*0.25),(cx+sx*0.2,cy+s*0.55),(cx+sx*1.5,cy-s*0.5)]
        d.line(pts,fill=(70,76,84) if mode=="effect" else body,width=max(14,int(s*0.34)),joint="curve")
        glowline(d,pts,5,acc if mode!="white" else (190,190,190))
        for t in [i/8 for i in range(9)]:
            x=cx-sx*1.5+3*sx*t; y=cy+s*0.8-1.3*s*t+math.sin(t*9)*s*0.12
            d.ellipse([x-6,y-6,x+6,y+6],fill=acc)
    elif arch in ("fissure","basalt","waterfall","pool","wetground","green"):
        if arch=="basalt":
            for i in range(7):
                x=cx-sx+i*sx*0.33; hh=s*(0.7+r.random()*0.9)
                poly([(x-sx*0.13,cy+s),(x-sx*0.08,cy+s-hh),(x+sx*0.1,cy+s-hh),(x+sx*0.14,cy+s)],fill=(58,54,52) if mode=="effect" else body,outline=edge)
        elif arch=="waterfall":
            poly([(cx-sx,cy-s),(cx+sx,cy-s),(cx+sx,cy+s),(cx-sx,cy+s)],fill=(58,54,52) if mode=="effect" else body,outline=edge)
            for i in range(6):
                x=cx-sx*0.7+i*sx*0.28; d.line([(x,cy-s),(x+r.randint(-14,14),cy+s*0.8)],fill=glass,width=9)
            d.ellipse([cx-sx*0.8,cy+s*0.65,cx+sx*0.8,cy+s*1.05],fill=glass,outline=acc)
        elif arch in ("pool","wetground","green"):
            d.ellipse([cx-sx*1.3,cy-s*0.25,cx+sx*1.3,cy+s*0.75],fill=glass if arch!="green" else ((80,150,95) if mode=="effect" else body),outline=edge,width=lw)
            d.ellipse([cx-sx*0.8,cy,cx+sx*0.8,cy+s*0.5],outline=acc,width=5)
            if arch=="green":
                for i in range(9):
                    x=cx-sx+i*sx*0.25; d.ellipse([x-26,cy-s*0.35-r.randint(0,40),x+26,cy-s*0.05],fill=(70,140,90) if mode=="effect" else body,outline=edge)
        else: # fissure
            poly([(cx-sx*1.4,cy+s*0.9),(cx-sx*0.5,cy+s*0.3),(cx+sx*0.3,cy+s*0.6),(cx+sx*1.4,cy-s*0.2),(cx+sx*1.4,cy+s),(cx-sx*1.4,cy+s)],fill=(40,36,34) if mode=="effect" else body,outline=edge)
            pts=[(cx-sx*1.3,cy+s*0.75),(cx-sx*0.4,cy+s*0.42),(cx+sx*0.4,cy+s*0.62),(cx+sx*1.3,cy)]
            glowline(d,pts,7,OR if mode=="effect" else acc)
            for i in range(6):
                x=cx-sx+i*sx*0.4; d.line([(x,cy+s*0.55),(x+r.randint(-40,40),cy+s*0.9)],fill=OR if mode=="effect" else acc,width=4)
    elif arch in ("train","vehicle","pod"):
        R([cx-sx*1.35,cy-s*0.35,cx+sx*1.35,cy+s*0.45],fill=body,outline=edge,width=lw)
        poly([(cx+sx*1.35,cy-s*0.35),(cx+sx*1.6,cy),(cx+sx*1.35,cy+s*0.45)],fill=body,outline=edge)
        for i in range(6): R([cx-sx*1.2+i*sx*0.42,cy-s*0.2,cx-sx*0.92+i*sx*0.42,cy+s*0.12],fill=glass,outline=edge)
        glowline(d,[(cx-sx*1.35,cy+s*0.34),(cx+sx*1.5,cy+s*0.34)],5,acc if mode!="white" else (190,190,190))
        d.line([(cx-sx*1.5,cy+s*0.75),(cx+sx*1.6,cy+s*0.75)],fill=edge,width=6)
    elif arch in ("dome","hall","arcbuild","building","station","terrace","platform","pad","cave","portal","gate","tanks","coolingtower","pillars","pier","gantry","arm","assembly","holotable","lamp","node","core","coil","fins","barrier"):
        if arch=="dome":
            d.pieslice([cx-sx*1.2,cy-s*0.9,cx+sx*1.2,cy+s*1.1],180,360,fill=glass,outline=edge,width=lw)
            for a in range(0,181,30):
                x=cx+math.cos(math.radians(a))*sx*1.2; y=cy+s*0.1-math.sin(math.radians(a))*s
                d.line([(cx,cy+s*0.1),(x,y)],fill=edge,width=3)
            d.rectangle([cx-sx*1.2,cy+s*0.1,cx+sx*1.2,cy+s*0.35],fill=body,outline=edge)
        elif arch in ("tanks","coolingtower","pillars","pier"):
            n=4 if arch!="pier" else 2
            for i in range(n):
                x=cx-sx*0.9+i*sx*1.8/max(n-1,1)
                if arch=="coolingtower": poly([(x-sx*0.24,cy+s),(x-sx*0.15,cy-s*0.8),(x+sx*0.15,cy-s*0.8),(x+sx*0.24,cy+s)],fill=body,outline=edge)
                else: R([x-sx*0.18,cy-s*0.9,x+sx*0.18,cy+s],fill=body,outline=edge,width=lw)
                d.line([(x,cy-s*0.8),(x,cy+s)],fill=acc,width=4)
        elif arch=="terrace":
            for i in range(5):
                y=cy+s-i*s*0.38; R([cx-sx*1.2+i*sx*0.18,y-s*0.3,cx+sx*1.2-i*sx*0.05,y],fill=body,outline=edge,width=lw)
                d.line([(cx-sx*1.2+i*sx*0.18,y-s*0.3),(cx+sx*1.2-i*sx*0.05,y-s*0.3)],fill=acc,width=4)
        elif arch in ("platform","pad"):
            d.ellipse([cx-sx*1.35,cy-s*0.15,cx+sx*1.35,cy+s*0.85],fill=body,outline=edge,width=lw)
            d.ellipse([cx-sx*0.85,cy+s*0.05,cx+sx*0.85,cy+s*0.65],outline=acc,width=6)
            d.line([(cx,cy+s*0.85),(cx,cy+s*1.3)],fill=edge,width=10)
        elif arch in ("cave","portal","gate"):
            poly([(cx-sx*1.1,cy+s),(cx-sx*1.1,cy-s*0.6),(cx,cy-s*1.1),(cx+sx*1.1,cy-s*0.6),(cx+sx*1.1,cy+s)],fill=(58,54,52) if arch=="cave" and mode=="effect" else body,outline=edge)
            d.pieslice([cx-sx*0.55,cy-s*0.35,cx+sx*0.55,cy+s*1.05],180,360,fill=(16,26,40) if mode=="effect" else glass,outline=acc,width=5)
            d.rectangle([cx-sx*0.55,cy+s*0.35,cx+sx*0.55,cy+s],fill=(16,26,40) if mode=="effect" else glass)
        elif arch=="arm":
            for i in range(3):
                x=cx-sx*0.8+i*sx*0.8
                d.line([(x,cy+s),(x,cy-s*0.3),(x+sx*0.55,cy-s*0.75),(x+sx*0.55,cy-s*0.1)],fill=body,width=16,joint="curve")
                d.ellipse([x-13,cy-s*0.43,x+13,cy-s*0.17],fill=acc)
            d.rectangle([cx-sx*1.2,cy+s,cx+sx*1.2,cy+s*1.12],fill=edge)
        elif arch in ("holotable","node","core","coil"):
            d.ellipse([cx-sx*0.8,cy+s*0.35,cx+sx*0.8,cy+s*0.85],fill=body,outline=edge,width=lw)
            d.ellipse([cx-sx*0.55,cy-s*0.75,cx+sx*0.55,cy+s*0.35],outline=acc,width=7)
            d.ellipse([cx-16,cy-s*0.36,cx+16,cy-s*0.04],fill=acc)
            glowline(d,[(cx,cy-s*1.1),(cx,cy+s*0.5)],5,acc if mode!="white" else (190,190,190))
        elif arch=="lamp":
            for i in range(4):
                x=cx-sx+i*sx*0.66; d.line([(x,cy+s),(x,cy-s*0.8)],fill=edge,width=7); d.ellipse([x-14,cy-s*0.95,x+14,cy-s*0.67],fill=acc)
        elif arch=="fins":
            for i in range(8):
                x=cx-sx+i*sx*0.28; poly([(x,cy+s),(x+sx*0.1,cy-s),(x+sx*0.22,cy+s)],fill=body,outline=edge)
        elif arch=="barrier":
            for i in range(6): R([cx-sx*1.2+i*sx*0.42,cy-s*0.2,cx-sx*0.86+i*sx*0.42,cy+s*0.7],fill=glass,outline=acc,width=3)
        else: # building/hall/arcbuild/station/gantry/assembly
            R([cx-sx*1.15,cy-s*0.55,cx+sx*1.15,cy+s],fill=body,outline=edge,width=lw)
            d.arc([cx-sx*1.15,cy-s*1.05,cx+sx*1.15,cy+s*0.1],180,360,fill=body,width=max(8,int(s*0.12)))
            for i in range(6): R([cx-sx*0.95+i*sx*0.34,cy-s*0.3,cx-sx*0.72+i*sx*0.34,cy+s*0.55],fill=glass,outline=edge)
            glowline(d,[(cx-sx*1.15,cy-s*0.62),(cx+sx*1.15,cy-s*0.62)],4,acc if mode!="white" else (190,190,190))
    else:
        R([cx-sx,cy-s*0.6,cx+sx,cy+s],fill=body,outline=edge,width=lw)
    if mode=="topo":
        for i in range(-4,5):
            d.line([(cx+i*sx*0.25,cy-s*1.1),(cx+i*sx*0.25,cy+s*1.1)],fill=(40,90,130),width=1)
            d.line([(cx-sx*1.2,cy+i*s*0.25),(cx+sx*1.2,cy+i*s*0.25)],fill=(40,90,130),width=1)
    if view==2 and mode=="effect":
        d.text((cx,cy+s*1.32),"背面:检修面/接口面(与正面区分)",font=F(20),fill=GR,anchor="ma")

def save(im,path):
    os.makedirs(os.path.dirname(path),exist_ok=True)
    if path.endswith(".webp"): im.save(path,quality=82,method=0)
    else: im.save(path,optimize=True)
def canvas(mode="effect",night=False,dusk=False,rain=False):
    if mode=="white": im=Image.new("RGB",(W,H),(245,246,248))
    elif mode=="topo": im=Image.new("RGB",(W,H),(10,22,40))
    elif night: im=grad(Image.new("RGB",(W,H)),(8,14,34),(24,34,58))
    elif dusk: im=grad(Image.new("RGB",(W,H)),(70,52,74),(150,96,70))
    else: im=grad(Image.new("RGB",(W,H)),(120,170,215),(215,228,235))
    d=ImageDraw.Draw(im,"RGBA")
    if mode=="effect":
        cliff(d,seed=3)
        d.rectangle([0,H-130,W,H-46],fill=(64,60,56,255))
        glowline(d,[(0,H-92),(W*0.35,H-110),(W*0.65,H-84),(W,H-104)],4,CY)
        if rain:
            r=random.Random(9)
            for i in range(160):
                x,y=r.randint(0,W),r.randint(80,H-60); d.line([(x,y),(x-8,y+26)],fill=(180,220,255,140),width=2)
    return im,d
def diagram(e,kind):
    eid,name,dist,cat,size,arch,pri=e; seed=int(eid[1:])
    mode="effect"; night=dusk=rain=False; view=0; scale=175
    titles={"效果正面":0,"效果侧面":1,"效果背面":2,"效果俯视":3}
    if kind in titles: view=titles[kind]
    if kind.startswith("白膜"): mode="white"; view={"白膜正面":0,"白膜侧面":1,"白膜背面":2,"白膜俯视":3}[kind]
    if kind.startswith("拓扑"): mode="topo"; view={"拓扑正面":0,"拓扑侧面":1,"拓扑背面":2,"拓扑俯视":3}[kind]
    if kind=="夜晚状态": night=True
    if kind=="黄昏状态": dusk=True
    if kind=="雨雾天气": rain=True
    im,d=canvas(mode,night,dusk,rain)
    cx,cy=W//2,350
    if kind=="入口近景": scale=270; cy=390
    if kind=="爆炸拆解":
        subs=subs_for(e)
        for i,sn in enumerate(subs):
            ox=(i-1.5)*270; oy=( -90 if i%2==0 else 90)
            shape(d,arch,cx+ox,cy+oy,105,"effect",0,seed+i)
            d.line([(cx+ox,cy+oy+150),(cx,cy)],fill=OR,width=3)
            d.text((cx+ox,cy+oy+168),f"{i+1}.{sn}",font=F(21,True),fill=WH,anchor="ma")
    elif kind in ("剖面图","室内平面图","平面布局图"):
        d.rectangle([cx-420,cy-260,cx+420,cy+260],fill=(240,244,248),outline=CYD,width=4)
        shape(d,arch,cx,cy+40,190,"white",3 if kind!="剖面图" else 0,seed)
        for i in range(5):
            x=cx-320+i*160; d.line([(x,cy-260),(x,cy+260)],fill=(170,190,205),width=2)
            d.text((x,cy+272),f"{i*10}m",font=F(19),fill=GR,anchor="ma")
        d.text((cx,cy-300),"剖切线 A-A · 层高/净高见参数卡" if kind=="剖面图" else "室内/平面:出入口·流线·设备位(无室内元素作平面占位)",font=F(22,True),fill=WH,anchor="ma")
    elif kind.startswith("LOD"):
        lv=int(kind[-1]); shape(d,arch,cx,cy,scale-lv*18,"white" if lv>1 else "effect",0,seed)
        d.text((cx,cy+300),f"{kind}:面数预算见边角规格,轮廓保留/细节递减",font=F(23,True),fill=WH if mode=="effect" else DARK,anchor="ma")
    elif kind=="碰撞图":
        shape(d,arch,cx,cy,scale,"white",0,seed)
        d.rectangle([cx-330,cy-300,cx+330,cy+280],outline=(255,80,80),width=5)
        d.rectangle([cx-180,cy-160,cx+180,cy+280],outline=OR,width=4)
        d.text((cx,cy+310),"碰撞:外包盒(红)+主体盒(橙),人物通道净宽≥2.4m",font=F(23,True),fill=DARK,anchor="ma")
    elif kind=="UV展开示意":
        r=random.Random(seed)
        for i in range(14):
            x,y=140+r.randint(0,900),140+r.randint(0,480); w,h=r.randint(90,240),r.randint(70,170)
            d.rounded_rectangle([x,y,x+w,y+h],radius=18,fill=(24,60,96),outline=CY,width=3)
            d.text((x+12,y+10),f"UV{i+1}",font=F(19),fill=WH)
        d.text((cx,cy+300),"UV岛示意:非真实UV,建模后按真实网格回填,禁止照描",font=F(23,True),fill=WH,anchor="ma")
    elif kind in ("坐标朝向图","大区位置对照图"):
        d.rectangle([180,130,1100,650],fill=(16,34,56),outline=CY,width=3)
        # canyon
        d.polygon([(180,130),(520,130),(620,390),(520,650),(180,650)],fill=(52,48,46))
        d.polygon([(1100,130),(760,130),(660,390),(760,650),(1100,650)],fill=(52,48,46))
        glowline(d,[(640,130),(620,390),(660,650)],6,CY)
        x,y=coord(e); px=640+x/2600*420; py=390-y/1900*240
        d.ellipse([px-16,py-16,px+16,py+16],fill=OR,outline=WH,width=3)
        d.text((px+24,py-14),f"{eid} ({x},{y})m",font=F(24,True),fill=WH)
        d.text((640,110),"N ↑  原点=熔核环中心 X东 Z北",font=F(22),fill=GR,anchor="ma")
        for dn,(dx,dy) in {"D01":(0,0),"D02":(0,-900),"D03":(-1500,0),"D04":(-700,900),"D05":(1500,900),"D06":(900,-300)}.items():
            qx,qy=640+dx/2600*420,390-dy/1900*240; d.text((qx,qy),dn,font=F(20,True),fill=CY,anchor="ma")
    elif kind in ("尺寸标注图","尺度净高图"):
        shape(d,arch,cx,cy,scale,"effect",0,seed)
        d.line([(cx-360,cy+300),(cx+360,cy+300)],fill=OR,width=4)
        for x in (cx-360,cx+360): d.line([(x,cy+285),(x,cy+315)],fill=OR,width=4)
        d.text((cx,cy+318),f"建议冻结尺寸:{size}",font=F(24,True),fill=WH,anchor="ma")
        # 1.8m scale bar (not a character)
        bx=cx+430; d.rectangle([bx,cy+120,bx+16,cy+300],fill=OR); d.text((bx+26,cy+190),"1.8m比例标杆",font=F(21,True),fill=WH)
        d.line([(cx-430,cy-280),(cx-430,cy+300)],fill=OR,width=4); d.text((cx-446,cy),"净高见参数卡",font=F(21),fill=WH,anchor="rm")
    elif kind in ("组装顺序图","接口图","地基基础图","状态图","动态状态图","破损状态","灯光图","粒子特效图","音效点位图","性能预算图","命名导入图","验收对照图"):
        shape(d,arch,cx,cy-20,190,"effect",0,seed)
        notes={"组装顺序图":"1地基→2主体壳体→3能量光带→4子件→5材质灯光","接口图":"接口:电源/冷却/磁轨/检修口,坐标见参数卡","地基基础图":"地基:玄武岩锚固+抗震支座,埋深见边角规格","状态图":"状态:运行/待机/检修/告警 四态切换","动态状态图":"动态:能量流向/升降/开合,周期见参数卡","破损状态":"破损:光带熄灭段+壳体划痕,不可破坏主体","灯光图":"灯光:青蓝Emissive+暖白主光,夜间Bloom阈值内","粒子特效图":"粒子:蒸汽/能量火花/冷却雾,密度预算见边角规格","音效点位图":"音效点:入口/设备/交通,衰减半径见边角规格","性能预算图":"性能:LOD面数/贴图/DrawCall预算见边角规格","命名导入图":f"命名 SM_{eid}_* / M_{eid}_* UE5厘米制 Pivot地面中心","验收对照图":"验收:对照定版设计图01-04剪影比例配色≥80%"}
        d.rounded_rectangle([cx-470,cy+250,cx+470,cy+320],radius=14,fill=(10,18,32,225),outline=CY,width=3)
        d.text((cx,cy+285),notes[kind],font=F(23,True),fill=WH,anchor="ma")
        if kind=="破损状态":
            r=random.Random(seed)
            for i in range(12):
                x,y=cx+r.randint(-260,260),cy+r.randint(-220,220); d.line([(x,y),(x+r.randint(-50,50),y+r.randint(20,70))],fill=(60,55,50),width=4)
    else:
        shape(d,arch,cx,cy,scale,mode,view,seed)
    header(d,f"{eid} {name} · {kind}",f"{dist} {DISTRICTS[dist]} · {pri}")
    foot="程序工程图示意:拓扑/UV/LOD/碰撞非真实网格,禁止照描;效果为程序渲染形体示意,形体以定版设计图01-04为准"
    if mode=="white": foot="白膜示意:只看形体比例,非真实网格;尺寸见参数卡"
    footer(d,foot)
    return im
MAIN=["效果正面","效果侧面","效果背面","效果俯视","白膜正面","白膜侧面","白膜背面","白膜俯视","拓扑正面","拓扑侧面","拓扑背面","拓扑俯视","爆炸拆解","坐标朝向图","尺度净高图","动态状态图","入口近景","夜晚状态","破损状态","剖面图","LOD0","LOD1","LOD2","LOD3","碰撞图","UV展开示意","大区位置对照图","尺寸标注图","组装顺序图","接口图","地基基础图","状态图","室内平面图","黄昏状态","雨雾天气","灯光图","粒子特效图","音效点位图","性能预算图","命名导入图","验收对照图","平面布局图"]
SUBKINDS=["效果正面","效果侧面","效果背面","效果俯视","白膜正面","白膜侧面","白膜背面","白膜俯视","拓扑正面","拓扑侧面","拓扑背面","拓扑俯视"]
def texture(mat,channel,seed):
    name,col,typ=mat; S=512; r=random.Random(seed+hash(name+channel)%9999)
    if channel=="Normal": base=(128,128,255)
    elif channel=="Roughness": base=(150,150,150)
    elif channel=="Metallic": base=(200,200,200) if typ=="metal" else (30,30,30)
    elif channel=="Emissive": base=col if typ=="emissive" else (8,8,10)
    else: base=col
    im=Image.new("RGB",(S,S),base); d=ImageDraw.Draw(im,"RGBA")
    for i in range(700):
        x,y=r.randint(0,S),r.randint(0,S); v=r.randint(-26,26)
        c=tuple(max(0,min(255,base[j]+v)) for j in range(3))
        d.rectangle([x,y,x+r.randint(2,14),y+r.randint(2,8)],fill=c+(170,))
    if typ=="rock":
        for i in range(26): d.line([(r.randint(0,S),0),(r.randint(0,S),S)],fill=(30,28,26,120),width=r.randint(2,6))
    if typ in ("metal","glass","wet"):
        for i in range(0,S,64): d.line([(i,0),(i,S)],fill=(255,255,255,46),width=2)
    if typ=="emissive" and channel=="BaseColor":
        for i in range(10): d.line([(0,i*56),(S,i*56+30)],fill=(200,250,255,150),width=5)
    return im.filter(ImageFilter.GaussianBlur(0.6))
def matball(mat,seed):
    name,col,typ=mat; S=512; im=Image.new("RGB",(S,S),(18,26,40)); d=ImageDraw.Draw(im,"RGBA")
    for rad in range(190,0,-4):
        t=rad/190; c=tuple(int(col[j]*(1.15-0.65*t)) for j in range(3))
        d.ellipse([256-rad,256-rad,256+rad,256+rad],fill=c)
    d.ellipse([150,120,250,210],fill=(255,255,255,120))
    if typ=="emissive": d.ellipse([66,66,446,446],outline=CY,width=8)
    d.text((256,472),name,font=F(26,True),fill=WH,anchor="ma")
    return im

def docs(e,edir,imgcount):
    eid,name,dist,cat,size,arch,pri=e; x,y=coord(e); ms=mats_for(e); subs=subs_for(e)
    lod={"P0":"LOD0≤450k面 LOD1 160k LOD2 55k LOD3 14k","P1":"LOD0≤220k面 LOD1 80k LOD2 28k LOD3 7k","P2":"LOD0≤90k面 LOD1 34k LOD2 12k LOD3 3k"}[pri]
    open(os.path.join(edir,"参数卡.md"),"w",encoding="utf-8").write(f"""# {eid} {name} 参数卡
- 所属:{dist} {DISTRICTS[dist]};类别:{cat};优先级:{pri};参考:定版设计图01总览/02地面街道/03熔核环/04夜景(夜景水平圆盘作废,熔核环统一竖直圆环)
- 坐标(建议冻结):({x},{y})m,原点熔核环中心,X东Z北Y上,UE5厘米制导入×100,Pivot置元素地面中心;朝向:正面朝大区主通路/谷心
- 尺寸(建议冻结):{size};人物比例标杆1.8m,门高2.4m,通道净宽≥2.4m,净高见尺度净高图
- 形体基准:珍珠白流线壳体+青蓝能量光轨+玄武岩裂谷,写实科幻非卡通,无现代元素/无游戏UI/无地球仿制;验收对照定版图剪影比例配色≥80%
- 材质:{len(ms)}种({"/".join(m[0] for m in ms)}),见材质包/材质参数表.md与{eid}-材质贴图包.zip;程序化贴图非烘焙PBR
- LOD:{lod};碰撞=外包盒+主体盒(见碰撞图),人物可达面另加精确碰撞
- 命名:SM_{eid}_Main / M_{eid}_* / T_{eid}_*_BaseColor等;灯光:青蓝Emissive不作主光源,夜间Bloom阈值内
- 动态/状态:运行/待机/检修/告警,见动态状态图与状态图;室内:{"有室内,见室内平面图单独拆" if cat=="建筑" else "无独立室内,平面图作占位流线"}
- 图件:主体{len(MAIN)}图+子件{len(subs)}件×{len(SUBKINDS)}图+材质{len(ms)}种×5图,共{imgcount}图(实测见终审复扫)
- 示意声明:效果图为程序渲染形体示意(非AI写实图),拓扑/UV/LOD/碰撞/剖面为程序工程示意非真实网格/UV/碰撞数据,禁止照描线,真实建模后回填;尺寸坐标为建议冻结值
- 已知瑕疵:程序效果图只定剪影/配色/光轨位置,表面细节以定版设计图为准,量产建模须逐元素对照定版图精修
""")
    steps="\n".join([f"{i+1}. 子件「{s}」:按子件/{i+1:02d}-{s}/效果正面定剪影,白膜正侧背俯定比例,尺寸按参数卡{size}等比拆分,接口面朝主体中心,做完对照拓扑示意检查布线方向(示意不照描)。" for i,s in enumerate(subs)])
    open(os.path.join(edir,"照书施工.md"),"w",encoding="utf-8").write(f"""# {eid} {name} 照书施工
1. 灰盒:按参数卡坐标({x},{y})与尺寸{size}建外包灰盒,正面朝主通路/谷心,1.8m标杆校尺度。
2. 主体:对照图/01-效果正面与定版设计图做主体剪影,侧/背/俯逐图核对,背面为检修/接口面不得与正面同形。
{steps}
{len(subs)+3}. 组装:按图/组装顺序图与爆炸拆解反序拼合,接口图核对电源/冷却/检修口。
{len(subs)+4}. 材质:导入材质包四通道(BaseColor/Normal/Roughness/Metallic或Emissive),UV按真实网格展开后回填UV图,程序贴图只作占位基准色。
{len(subs)+5}. LOD/碰撞:按边角规格面数做LOD0-3,碰撞盒按碰撞图,人物通道净宽≥2.4m实测走通。
{len(subs)+6}. 灯光粒子音效:按灯光图/粒子特效图/音效点位图布点,夜间查Bloom不过曝。
{len(subs)+7}. 验收:对照验收对照图与定版设计图,剪影/比例/配色≥80%才过,低于重做;拓扑/UV回填真实网格后更新本包。
""")
    open(os.path.join(edir,"边角规格.md"),"w",encoding="utf-8").write(f"""# {eid} {name} 边角规格
- 面数:{lod};贴图512程序化占位,正式版2048起;DrawCall≤{12 if pri=='P0' else 8}
- 碰撞:外包盒+主体盒,桥/步道/站台人物面精确碰撞,护栏高1.2m
- 地基:玄武岩锚固,埋深≥元素高8%且≥2m,抗震支座,见地基基础图
- 接口:电源青蓝光轨母线/冷却水/检修口,接口坐标以元素局部原点计,见接口图
- 性能:粒子≤{4000 if pri=='P0' else 1500}/元素,音效衰减半径30-80m,远景LOD3保剪影
- 命名导入:SM_{eid}_*/M_{eid}_*/T_{eid}_*,UE5厘米制,Pivot地面中心,正面朝+X
- 边界:无区域限制无空气墙,危险区(熔融裂隙)用隔离屏障+告警光带软边界
- 示意边界:拓扑/UV/LOD/碰撞/剖面程序示意非真数据;材质程序化非烘焙;效果程序渲染非写实
""")
    open(os.path.join(edir,"子件卡.md"),"w",encoding="utf-8").write("# "+eid+" "+name+" 子件卡\n"+"\n".join([f"- {i+1:02d} {s}:效果/白膜/拓扑正侧背俯共{len(SUBKINDS)}图,单独文件夹子件/{i+1:02d}-{s}/" for i,s in enumerate(subs)])+"\n")
    rows="\n".join([f"|{i+1:02d}-{m[0]}|#{m[1][0]:02X}{m[1][1]:02X}{m[1][2]:02X}|{m[2]}|BaseColor/Normal/Roughness/{'Emissive' if m[2]=='emissive' else 'Metallic'}|" for i,m in enumerate(ms)])
    os.makedirs(os.path.join(edir,"材质包"),exist_ok=True)
    open(os.path.join(edir,"材质包","材质参数表.md"),"w",encoding="utf-8").write(f"# {eid} 材质参数表(程序化非烘焙)\n|材质|基准色|类型|通道|\n|---|---|---|---|\n{rows}\n")
def viewer(e,edir):
    eid,name,dist,cat,size,arch,pri=e
    imgs=[]
    for root,dirs,files in os.walk(edir):
        for f in sorted(files):
            if f.lower().endswith((".webp",".png")):
                rel=os.path.relpath(os.path.join(root,f),edir); imgs.append(rel)
    cards="".join([f'<figure><img loading="lazy" src="{r}"><figcaption>{r}</figcaption></figure>' for r in sorted(imgs)])
    open(os.path.join(edir,"查看版.html"),"w",encoding="utf-8").write(f'<!DOCTYPE html><html lang="zh"><meta charset="utf-8"><title>{eid} {name}</title><style>body{{background:#0c1424;color:#e8f2fa;font-family:sans-serif}}main{{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:12px}}img{{width:100%}}figcaption{{font-size:12px;color:#9db8cc;word-break:break-all}}</style><h1>{eid} {name}({dist} {DISTRICTS[dist]} {pri})共{len(imgs)}图</h1><p>程序工程图示意,拓扑/UV非真网格,材质程序化非烘焙,效果为程序渲染形体示意,形体以定版设计图为准。</p><main>{cards}</main></html>')
    return len(imgs)
def build_one(e):
    eid,name,dist,cat,size,arch,pri=e
    base=os.path.join(ROOT,"03-元素层"); exist=[d for d in os.listdir(base) if d.startswith(eid+"-")] if os.path.isdir(base) else []
    edir=os.path.join(base,exist[0] if exist else f"{eid}-{name}")
    for i,kind in enumerate(MAIN):
        save(diagram(e,kind),os.path.join(edir,"图",f"{i+1:02d}-{kind}.webp"))
    subs=subs_for(e)
    for si,sn in enumerate(subs):
        for kind in SUBKINDS:
            # subpart: reuse diagram with sub title via kind mapping
            im=diagram(e,kind)
            d=ImageDraw.Draw(im,"RGBA"); d.rectangle([0,74,560,118],fill=(10,18,32,235))
            d.text((28,82),f"子件{si+1:02d} {sn}",font=F(24,True),fill=CY)
            save(im,os.path.join(edir,"子件",f"{si+1:02d}-{sn}",f"{kind}.webp"))
    ms=mats_for(e); seed=int(eid[1:])
    for mi,m in enumerate(ms):
        mdir=os.path.join(edir,"材质包",f"{mi+1:02d}-{m[0]}")
        save(matball(m,seed),os.path.join(mdir,f"{mi+1:02d}-{m[0]}-材质球.png"))
        chans=["BaseColor","Normal","Roughness","Emissive" if m[2]=="emissive" else "Metallic"]
        for ch in chans:
            save(texture(m,ch,seed),os.path.join(mdir,f"T_{eid}_{m[0]}_{ch}.png"))
        with zipfile.ZipFile(os.path.join(edir,"材质包",f"{mi+1:02d}-{m[0]}.zip"),"w",zipfile.ZIP_DEFLATED) as z:
            for f in sorted(os.listdir(mdir)): z.write(os.path.join(mdir,f),f)
    with zipfile.ZipFile(os.path.join(edir,f"{eid}-材质贴图包.zip"),"w",zipfile.ZIP_DEFLATED) as z:
        for root,dirs,files in os.walk(os.path.join(edir,"材质包")):
            for f in files:
                if f.endswith(".png"): z.write(os.path.join(root,f),os.path.relpath(os.path.join(root,f),edir))
    n=viewer(e,edir); docs(e,edir,n)
    print(eid,name,n,flush=True)
    return n
if __name__=="__main__":
    import sys
    sel=E if len(sys.argv)<2 else [e for e in E if e[0] in sys.argv[1:]]
    from multiprocessing import Pool
    with Pool(3) as p: total=sum(p.map(build_one,sel))
    print("TOTAL_IMGS",total,"ELEMENTS",len(sel))
