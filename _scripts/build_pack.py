#!/usr/bin/env python3
# 星球第五大区（沙漠大区）工程包生成：程序工程图+程序化材质，拓扑/UV/碰撞/LOD为示意非真网格，材质非烘焙。
import math, os, random, zipfile, csv, json, shutil
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT=os.path.expanduser("~/workspace/proactivity/planet-region5-engineering")
DESIGN=os.path.expanduser("~/workspace/proactivity/planet-region5-design")
FB="/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"; FR="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
from functools import lru_cache
@lru_cache(maxsize=None)
def F(s,b=False): return ImageFont.truetype(FB if b else FR,s)
BG=(12,18,34); PANEL=(18,30,52); CY=(64,224,255); CYD=(30,120,160); WH=(238,246,255)
GR=(155,180,205); SAND=(232,196,140); SANDD=(190,150,95); OR=(255,170,60); GN=(90,220,150)
W,H=1600,1000

ZONES=[
 ("D01","太阳能尖塔阵列核心区",-2600,-600,500,1900),
 ("D02","人工绿洲湖区",-700,900,-200,1100),
 ("D03","水循环穹顶区",700,1900,-900,300),
 ("D04","沙下古城遗迹层",-2400,-500,-1900,-500),
 ("D05","沙海尖塔街道区",-600,1200,1100,2100),
 ("D06","磁轨环线与星尘采集区",1300,2800,600,2000),
]
# 编号,名称,分区,类别,尺寸,高m,材质(3)
E=[
("S001","太阳能主尖塔","D01","tower","高380m 基座Ø150m",380,["珍珠白流线壳","青蓝水晶","沙金饰面"]),
("S002","太阳能副尖塔组","D01","tower","高220-300m×6",300,["珍珠白流线壳","青蓝水晶","玻璃幕墙"]),
("S003","中央悬浮水晶芯","D01","crystal","Ø42m 悬高420m",42,["青蓝水晶","能量光轨","珍珠白流线壳"]),
("S004","聚能光束导引环","D01","ring","环Ø180m",60,["青蓝水晶","珍珠白流线壳","深色金属"]),
("S005","塔基能源转换站","D01","building","120×70×30m",30,["珍珠白流线壳","玻璃幕墙","青蓝水晶"]),
("S006","沙面能量光轨主干","D01","track","长2600m 宽10m",2,["能量光轨","沙面硬化层","青蓝水晶"]),
("S007","光轨分流节点","D01","prop","Ø24m",8,["青蓝水晶","珍珠白流线壳","深色金属"]),
("S008","阵列观景平台","D01","building","60×30m",12,["珍珠白流线壳","玻璃幕墙","沙金饰面"]),
("S009","遮阳膜广场","D01","building","Ø140m",18,["白色膜材","珍珠白流线壳","青蓝水晶"]),
("S010","阵列检修升降塔","D01","tower","高160m",160,["珍珠白流线壳","玻璃幕墙","深色金属"]),
("S011","人工绿洲湖主体","D02","water","Ø620m 深6m",6,["绿洲湖水","湖底沙层","青蓝水晶"]),
("S012","环湖步道","D02","track","环Ø680m 宽8m",1,["珍珠白石材","能量光轨","沙金饰面"]),
("S013","异星棕榈林","D02","vegetation","组团 高9-14m",14,["异星棕榈叶","棕榈干","绿洲草甸"]),
("S014","湖心喷泉水晶柱","D02","crystal","高55m",55,["青蓝水晶","绿洲湖水","珍珠白流线壳"]),
("S015","环湖弧形商铺楼","D02","building","高28m 面宽90m×6",28,["珍珠白流线壳","玻璃幕墙","青蓝水晶"]),
("S016","绿洲运河与水闸","D02","water","长900m 宽16m",4,["绿洲湖水","珍珠白石材","深色金属"]),
("S017","湖畔遮阳帆组","D02","prop","单帆24×18m×12",16,["白色膜材","珍珠白流线壳","沙金饰面"]),
("S018","水下观景廊道","D02","building","长180m Ø7m",7,["玻璃幕墙","珍珠白流线壳","绿洲湖水"]),
("S019","绿洲草甸与花境","D02","vegetation","面状",1,["绿洲草甸","异星棕榈叶","湖底沙层"]),
("S020","环湖导向光柱","D02","prop","高6m×36",6,["青蓝水晶","珍珠白流线壳","深色金属"]),
("S021","水循环穹顶主体","D03","dome","Ø340m 高95m",95,["玻璃幕墙","珍珠白流线壳","青蓝水晶"]),
("S022","穹顶骨架肋条","D03","dome","肋宽1.2m×24",95,["珍珠白流线壳","深色金属","青蓝水晶"]),
("S023","穹顶内人工雨林","D03","vegetation","Ø300m 组团",22,["异星棕榈叶","绿洲草甸","棕榈干"]),
("S024","凝水瀑布墙","D03","water","宽80m 落差60m",60,["绿洲湖水","珍珠白石材","青蓝水晶"]),
("S025","水净化环形厂房","D03","building","环Ø380m 高22m",22,["珍珠白流线壳","玻璃幕墙","深色金属"]),
("S026","穹顶气闸入口","D03","building","30×18×14m×4",14,["珍珠白流线壳","玻璃幕墙","青蓝水晶"]),
("S027","地下水库竖井","D03","tower","Ø40m 深120m",40,["深色金属","绿洲湖水","青蓝水晶"]),
("S028","雾化喷淋环","D03","ring","环Ø260m 高70m",70,["深色金属","青蓝水晶","绿洲湖水"]),
("S029","穹顶观景环廊","D03","ring","环Ø320m 宽6m",80,["珍珠白流线壳","玻璃幕墙","沙金饰面"]),
("S030","水循环控制塔","D03","tower","高110m",110,["珍珠白流线壳","玻璃幕墙","青蓝水晶"]),
("S031","沙下古城入口天坑","D04","terrain","Ø220m 深55m",55,["古城砂岩","沙面硬化层","青蓝水晶"]),
("S032","古城主神殿遗迹","D04","ruin","90×60×38m",38,["古城砂岩","沙金饰面","青蓝水晶"]),
("S033","倾斜古塔残柱组","D04","ruin","高18-45m×9",45,["古城砂岩","沙面硬化层","沙金饰面"]),
("S034","地下环形大厅","D04","building","Ø160m 高32m",32,["古城砂岩","青蓝水晶","深色金属"]),
("S035","古城街道与石阶","D04","track","长700m 宽12m",3,["古城砂岩","能量光轨","沙面硬化层"]),
("S036","地下能量水晶矿脉","D04","crystal","脉长400m",20,["青蓝水晶","古城砂岩","能量光轨"]),
("S037","考古升降平台","D04","prop","平台20×20m 行程55m",55,["深色金属","珍珠白流线壳","青蓝水晶"]),
("S038","古城壁画长廊","D04","building","长220m 高9m",9,["古城砂岩","沙金饰面","青蓝水晶"]),
("S039","沙下通风光井组","D04","tower","Ø18m×12 深50m",50,["古城砂岩","玻璃幕墙","青蓝水晶"]),
("S040","遗迹保护能量罩节点","D04","prop","高14m×16",14,["青蓝水晶","珍珠白流线壳","深色金属"]),
("S041","沙海尖塔住宅群","D05","tower","高90-210m×14",210,["珍珠白流线壳","玻璃幕墙","沙金饰面"]),
("S042","绿洲大道","D05","track","长1400m 宽34m",1,["珍珠白石材","能量光轨","沙金饰面"]),
("S043","弧形玻璃商铺街","D05","building","高24-40m 面宽60m×8",40,["珍珠白流线壳","玻璃幕墙","青蓝水晶"]),
("S044","街道遮阳膜系统","D05","prop","跨度28m×20",20,["白色膜材","珍珠白流线壳","深色金属"]),
("S045","尖塔空中连廊","D05","bridge","长160m 宽7m 高85m",85,["珍珠白流线壳","玻璃幕墙","青蓝水晶"]),
("S046","街道水景渠","D05","water","长1200m 宽5m",1,["绿洲湖水","珍珠白石材","青蓝水晶"]),
("S047","沙海市集穹顶棚","D05","dome","Ø90m 高26m",26,["白色膜材","珍珠白流线壳","沙金饰面"]),
("S048","街道导向光柱与长椅","D05","prop","高4.5m 组团",5,["青蓝水晶","珍珠白石材","深色金属"]),
("S049","居住区生态庭院","D05","vegetation","60×45m×6",12,["绿洲草甸","异星棕榈叶","珍珠白石材"]),
("S050","沙尘防护能量墙节点","D05","prop","高30m×18",30,["青蓝水晶","珍珠白流线壳","深色金属"]),
("S051","磁轨沙海环线","D06","track","环Ø1900m 宽14m",18,["深色金属","能量光轨","珍珠白流线壳"]),
("S052","磁轨列车","D06","vehicle","长132m 6节",6,["珍珠白流线壳","玻璃幕墙","青蓝水晶"]),
("S053","绿洲磁轨站","D06","building","150×40×24m",24,["珍珠白流线壳","玻璃幕墙","青蓝水晶"]),
("S054","磁轨高架桥墩组","D06","bridge","高14-26m×48",26,["珍珠白流线壳","深色金属","沙金饰面"]),
("S055","星尘采集塔","D06","tower","高140m×5",140,["珍珠白流线壳","青蓝水晶","深色金属"]),
("S056","星尘收集帆阵列","D06","prop","单帆40×26m×24",30,["白色膜材","青蓝水晶","深色金属"]),
("S057","星尘精炼厂房","D06","building","110×60×32m",32,["珍珠白流线壳","玻璃幕墙","青蓝水晶"]),
("S058","沙海货运吊舱站","D06","building","70×45×26m",26,["珍珠白流线壳","深色金属","沙金饰面"]),
("S059","采集区能量仓储罐组","D06","prop","Ø22m 高30m×8",30,["珍珠白流线壳","青蓝水晶","深色金属"]),
("S060","沙海导航信标塔组","D06","tower","高48m×10",48,["珍珠白流线壳","青蓝水晶","沙金饰面"]),
]
MATCOL={"珍珠白流线壳":(238,234,222),"青蓝水晶":(70,200,255),"沙金饰面":(214,178,110),"玻璃幕墙":(120,190,220),
"深色金属":(70,80,95),"能量光轨":(64,224,255),"沙面硬化层":(222,190,140),"绿洲湖水":(40,180,200),
"湖底沙层":(210,185,135),"异星棕榈叶":(60,160,110),"棕榈干":(140,110,80),"绿洲草甸":(80,180,110),
"珍珠白石材":(232,228,218),"白色膜材":(245,242,235),"古城砂岩":(198,160,110)}
SUBS={"tower":["基座裙楼","塔身流线壳","水晶/顶冠","升降核心筒"],"building":["主体壳体","玻璃幕墙段","屋顶设备层","入口门斗"],
"dome":["穹顶壳面","骨架肋条","基座环梁","气闸门段"],"ring":["环体主梁","内环廊段","支撑柱","发光节点"],
"crystal":["主晶体","晶体簇基座","能量导管","悬浮环"],"track":["轨道/路面段","光轨带","路基基础","节点接口"],
"water":["水体面","驳岸/池壁","循环泵口","水下灯带"],"vegetation":["主植株","植株组团","种植基质","灌溉环"],
"prop":["主体构件","发光核心","底座","接口件"],"bridge":["桥面主梁","桥墩","护栏光带","伸缩缝段"],
"vehicle":["车头段","车厢段","悬浮裙边","车顶设备"],"ruin":["主残体","残柱段","石阶基座","加固支架"],
"terrain":["地形主体","坡面层","入口构筑物","防护边坡"]}
PRI=lambda i:"P0" if i%10 in (0,1,4) else ("P1" if i%10 in (2,5,7) else "P2")

def canvas(title,sub=""):
    im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im,"RGBA")
    d.rectangle([0,0,W,104],fill=(13,24,44)); d.line([0,104,W,104],fill=CY,width=3)
    d.text((46,18),title,font=F(38,True),fill=WH)
    if sub: d.text((48,66),sub,font=F(22),fill=GR)
    d.text((W-46,34),"第五大区·沙漠 程序工程图",font=F(24),fill=CYD,anchor="ra")
    return im,d
def footer(d,t):
    d.rectangle([0,H-58,W,H],fill=(13,24,44)); d.text((46,H-42),t,font=F(21),fill=GR)
def save(im,path):
    os.makedirs(os.path.dirname(path),exist_ok=True); im.save(path,compress_level=1)

def silhouette(d,cat,cx,base,scale,col,view="front",seed=1,wire=False,alpha=255):
    rnd=random.Random(seed); h=520*scale; wdt=340*scale
    if view=="side": wdt*=0.62
    if view=="back": wdt*=0.92
    c=col+(alpha,); out=(20,30,50,alpha)
    def P(pts,fill=c): d.polygon(pts,fill=fill,outline=out,width=3)
    if cat in ("tower","crystal"):
        P([(cx-wdt/2,base),(cx-wdt*0.18,base-h*0.55),(cx-wdt*0.05,base-h),(cx+wdt*0.12,base-h*0.72),(cx+wdt/2,base)])
        d.polygon([(cx-26*scale,base-h*0.86),(cx,base-h*1.12),(cx+26*scale,base-h*0.86),(cx,base-h*0.68)],fill=(90,220,255,alpha))
        d.line([(cx,base-h*0.8),(cx,base-10)],fill=(64,224,255,alpha),width=max(3,int(7*scale)))
    elif cat=="dome":
        d.pieslice([cx-wdt*0.9,base-h*0.95,cx+wdt*0.9,base+h*0.35],180,360,fill=c,outline=out,width=3)
        for a in range(-75,76,25):
            x=cx+math.sin(math.radians(a))*wdt*0.9; y=base-h*0.3-math.cos(math.radians(a))*h*0.65
            d.line([(cx,base-h*0.95),(x,y)],fill=(120,200,235,alpha),width=3)
        d.rectangle([cx-wdt*0.95,base-26*scale,cx+wdt*0.95,base],fill=c,outline=out,width=3)
    elif cat=="ring":
        d.ellipse([cx-wdt*0.85,base-h*0.95,cx+wdt*0.85,base-h*0.1],outline=c,width=int(46*scale))
        d.ellipse([cx-wdt*0.85,base-h*0.95,cx+wdt*0.85,base-h*0.1],outline=(64,224,255,alpha),width=4)
        for dx in (-0.55,0.55): d.rectangle([cx+dx*wdt-16*scale,base-h*0.3,cx+dx*wdt+16*scale,base],fill=c,outline=out,width=3)
    elif cat in ("building","ruin"):
        P([(cx-wdt*0.85,base),(cx-wdt*0.7,base-h*0.62),(cx-wdt*0.25,base-h*0.78),(cx+wdt*0.45,base-h*0.7),(cx+wdt*0.85,base)])
        for i in range(5):
            y=base-h*(0.16+i*0.12); d.line([(cx-wdt*0.72,y),(cx+wdt*0.72,y)],fill=(110,190,230,alpha),width=4)
        if cat=="ruin":
            for dx in (-0.6,-0.2,0.25,0.62): d.rectangle([cx+dx*wdt-14*scale,base-h*(0.75+rnd.random()*0.25),cx+dx*wdt+14*scale,base],fill=(198,160,110,alpha),outline=out,width=2)
    elif cat=="bridge":
        d.arc([cx-wdt*1.15,base-h*0.75,cx+wdt*1.15,base+h*0.25],180,360,fill=c,width=int(30*scale))
        for dx in (-0.8,-0.3,0.3,0.8): d.rectangle([cx+dx*wdt-14*scale,base-h*0.42,cx+dx*wdt+14*scale,base],fill=c,outline=out,width=3)
        d.line([(cx-wdt*1.15,base-h*0.5),(cx+wdt*1.15,base-h*0.5)],fill=(64,224,255,alpha),width=5)
    elif cat=="vehicle":
        P([(cx-wdt*1.1,base-30*scale),(cx-wdt*0.85,base-h*0.34),(cx+wdt*0.7,base-h*0.36),(cx+wdt*1.1,base-h*0.16),(cx+wdt*1.05,base-30*scale)])
        d.line([(cx-wdt*1.05,base-52*scale),(cx+wdt*1.05,base-52*scale)],fill=(64,224,255,alpha),width=6)
    elif cat=="vegetation":
        for dx,hh in [(-0.55,0.75),(0,1.0),(0.55,0.8)]:
            x=cx+dx*wdt; d.line([(x,base),(x+18*scale,base-h*hh)],fill=(140,110,80,alpha),width=int(13*scale))
            for a in range(-160,-10,24):
                ex=x+18*scale+math.cos(math.radians(a))*150*scale; ey=base-h*hh+math.sin(math.radians(a))*80*scale+30*scale
                d.line([(x+18*scale,base-h*hh),(ex,ey)],fill=(60,175,115,alpha),width=6)
        d.ellipse([cx-wdt,base-36*scale,cx+wdt,base+8],fill=(70,160,105,alpha))
    elif cat=="water":
        d.ellipse([cx-wdt*1.15,base-h*0.42,cx+wdt*1.15,base],fill=(35,170,205,alpha),outline=out,width=3)
        for i in range(4): d.arc([cx-wdt*(1.0-i*0.2),base-h*(0.38-i*0.07),cx+wdt*(1.0-i*0.2),base-h*0.02],15,165,fill=(150,235,255,alpha),width=4)
    elif cat=="track":
        P([(cx-wdt*0.28,base-h*0.8),(cx+wdt*0.28,base-h*0.8),(cx+wdt*1.1,base),(cx-wdt*1.1,base)])
        d.line([(cx-wdt*0.1,base-h*0.8),(cx-wdt*0.45,base)],fill=(64,224,255,alpha),width=7)
        d.line([(cx+wdt*0.1,base-h*0.8),(cx+wdt*0.45,base)],fill=(64,224,255,alpha),width=7)
    elif cat=="terrain":
        P([(cx-wdt*1.2,base),(cx-wdt*0.5,base-h*0.55),(cx+wdt*0.4,base-h*0.62),(cx+wdt*1.2,base)],fill=(222,190,140,alpha))
        d.ellipse([cx-wdt*0.55,base-h*0.62,cx+wdt*0.55,base-h*0.3],fill=(35,45,70,alpha),outline=(64,224,255,alpha),width=4)
    else: # prop
        P([(cx-wdt*0.45,base),(cx-wdt*0.3,base-h*0.7),(cx,base-h),(cx+wdt*0.3,base-h*0.7),(cx+wdt*0.45,base)])
        d.ellipse([cx-34*scale,base-h*0.78,cx+34*scale,base-h*0.78+68*scale],fill=(90,220,255,alpha))
    if wire:
        for i in range(9):
            y=base-h*i/8; d.line([(cx-wdt*0.95,y),(cx+wdt*0.95,y)],fill=(64,224,255,150),width=2)
        for i in range(-4,5):
            d.line([(cx+i*wdt/4.5,base),(cx+i*wdt/9,base-h)],fill=(64,224,255,150),width=2)
    # ground + sand
    d.line([(cx-wdt*1.5,base),(cx+wdt*1.5,base)],fill=SAND,width=5)

def scalebar(d,x,base,hm):
    # 1.8m ruler proportional (capped visual)
    px=min(300,max(46,520*1.8/max(hm,1.8))) if hm>2 else 300
    d.rectangle([x,base-px,x+16,base],fill=OR)
    for i in range(7):
        y=base-px*i/6; d.line([(x,y),(x+30,y)],fill=OR,width=3)
    d.text((x+38,base-px-6),"1.8m比例尺",font=F(22,True),fill=OR)

def view_img(e,kind,view="front"):
    code,name,zone,cat,size,hm,mats=e; seed=int(code[1:])
    titles={"effect":"效果","white":"白膜","topo":"拓扑示意","night":"夜晚灯光","day":"白天灯光","dusk":"黄昏灯光","state_on":"状态-开启","state_off":"状态-关闭"}
    vn={"front":"正面","side":"侧面","back":"背面","top":"俯视"}[view]
    im,d=canvas(f"{code} {name} · {titles.get(kind,kind)}{vn if kind in('effect','white','topo') else ''}",f"{zone} | {size} | 主材质:{mats[0]}")
    if kind=="night": d.rectangle([0,104,W,H-58],fill=(8,14,34))
    elif kind=="dusk": d.rectangle([0,104,W,H-58],fill=(52,36,44))
    elif kind in("effect","day","state_on","state_off"):
        for i in range(60): d.rectangle([0,104+i*14,W,118+i*14],fill=(30+i*2,70+i*2,120+i))
        d.ellipse([-200,760,700,1080],fill=(225,195,145)); d.ellipse([950,740,1850,1080],fill=(215,182,130))
    base=860
    if view=="top":
        d.ellipse([430,240,1170,820],outline=WH,width=6); d.ellipse([560,330,1040,730],outline=CY,width=4)
        d.line([(800,240),(800,820)],fill=GR,width=2); d.line([(430,530),(1170,530)],fill=GR,width=2)
        d.text((800,500),"俯视轮廓(示意)",font=F(30,True),fill=WH,anchor="ma")
    else:
        col=(225,228,232) if kind=="white" else MATCOL[mats[0]]
        if kind=="topo": col=(40,60,90)
        if kind=="state_off": col=tuple(int(v*0.55) for v in MATCOL[mats[0]])
        silhouette(d,cat,800,base,1.0,col,view,seed,wire=(kind=="topo"))
        if kind=="night":
            for i in range(28):
                rnd=random.Random(seed*100+i); x=rnd.randint(520,1080); y=rnd.randint(360,830)
                d.ellipse([x,y,x+9,y+9],fill=(150,235,255))
    scalebar(d,120,base,hm)
    d.text((W-60,150),f"建议尺寸 {size}",font=F(24),fill=WH,anchor="ra")
    footer(d,"程序工程示意:形体/拓扑为示意非真实网格,禁止照描线;尺寸为建议冻结值,量产前逐项冻结。")
    return im

def diagram(e,kind):
    code,name,zone,cat,size,hm,mats=e; seed=int(code[1:])
    T={"exploded":"爆炸拆解","section":"剖面图","plan":"平面图","coord":"坐标摆放","lod":"LOD分档","collision":"碰撞体","uv":"UV展开示意","interior":"室内拆解","assembly":"组装顺序","interface":"接口关系","damage":"沙尘/破损状态","route":"路线关系"}
    im,d=canvas(f"{code} {name} · {T[kind]}",f"{zone} | {size}")
    if kind=="exploded" or kind=="assembly":
        for i,lab in enumerate(SUBS[cat]):
            y=800-i*165; silhouette(d,cat,700,y,0.34,MATCOL[mats[i%3]],"front",seed+i)
            d.line([(980,y-80),(1120,y-80)],fill=CY,width=3)
            d.text((1140,y-96),f"{i+1}. {lab}",font=F(28,True),fill=WH)
            if i<3: d.line([(700,y-150),(700,y-185)],fill=OR,width=4)
    elif kind=="section":
        silhouette(d,cat,650,860,1.0,(60,85,120),"side",seed,wire=True)
        d.line([(650,180),(650,860)],fill=RD if False else OR,width=4)
        for i in range(5):
            y=800-i*130; d.line([(430,y),(880,y)],fill=GR,width=2); d.text((900,y-14),f"层高段{i+1}",font=F(24),fill=WH)
        d.text((1080,300),f"总高/尺度:{size}\n剖切面:A-A\n结构:壳体+核心筒\n(示意)",font=F(28),fill=WH)
    elif kind=="plan":
        d.ellipse([380,220,1180,840],outline=WH,width=6); d.ellipse([520,320,1040,740],outline=CY,width=4)
        d.rectangle([700,470,900,600],outline=OR,width=4)
        for a in range(0,360,45):
            x=780+math.cos(math.radians(a))*400; y=530+math.sin(math.radians(a))*310
            d.ellipse([x-14,y-14,x+14,y+14],fill=CY)
        d.text((780,500),"核心区",font=F(28,True),fill=WH,anchor="ma")
        d.line([(380,880),(1180,880)],fill=OR,width=4); d.text((780,890),size,font=F(24),fill=OR,anchor="ma")
    elif kind in("coord","route"):
        # region map
        d.rectangle([180,180,1180,880],fill=(30,42,66),outline=CY,width=3)
        for zid,zn,x0,x1,z0,z1 in ZONES:
            px0=180+(x0+3000)/6000*1000; px1=180+(x1+3000)/6000*1000
            py1=880-(z0+2250)/4500*700; py0=880-(z1+2250)/4500*700
            hl=(zid==zone)
            d.rectangle([px0,py0,px1,py1],fill=(70,110,80) if hl else (38,55,80),outline=CY if hl else GR,width=3 if hl else 1)
            d.text(((px0+px1)/2,(py0+py1)/2),zid,font=F(26,True),fill=WH,anchor="ma")
        d.ellipse([620,470,760,610],outline=(64,224,255),width=5)  # oasis
        d.ellipse([430,300,1120,780],outline=(64,224,255),width=4)  # maglev ring
        rnd=random.Random(seed); mx=rnd.randint(300,1060); my=rnd.randint(260,800)
        d.ellipse([mx-18,my-18,mx+18,my+18],fill=OR,outline=WH,width=3)
        d.text((1230,300),f"本元素:{code}\n所属:{zone}\n坐标:建议冻结值\n朝向:主立面朝绿洲湖\n互通:沙面-绿洲-沙下\n三层连通,无区域限制",font=F(27),fill=WH)
    elif kind=="lod":
        for i,lab in enumerate(["LOD0 全细节","LOD1","LOD2","LOD3 远景"]):
            x=280+i*360; silhouette(d,cat,x,760,0.62-i*0.08,MATCOL[mats[0]],"front",seed,wire=(i<2))
            d.text((x,800),lab,font=F(26,True),fill=WH,anchor="ma")
            d.text((x,840),f"面数预算:{[180,90,35,10][i]}k",font=F(22),fill=GR,anchor="ma")
    elif kind=="collision":
        silhouette(d,cat,800,860,1.0,(50,70,100),"front",seed)
        d.rectangle([560,300,1040,860],outline=OR,width=5)
        d.rectangle([640,430,960,860],outline=GN,width=4)
        d.ellipse([700,240,900,430],outline=(255,110,110),width=4)
        d.text((1080,320),"外包碰撞盒(橙)\n行走碰撞(绿)\n顶冠禁入体(红)\n示意非真碰撞数据",font=F(27),fill=WH)
    elif kind=="uv":
        rnd=random.Random(seed)
        for i in range(14):
            x=rnd.randint(220,1250); y=rnd.randint(200,760); w=rnd.randint(90,260); hh=rnd.randint(70,190)
            d.rectangle([x,y,x+w,y+hh],outline=CY,width=3)
            d.line([(x,y),(x+w,y+hh)],fill=CYD,width=2)
        d.text((800,880),"UV岛示意(非真实UV导出) 贴图2048 覆盖率目标≥70%",font=F(26,True),fill=WH,anchor="ma")
    elif kind=="interior":
        d.rectangle([300,240,1300,860],outline=WH,width=6)
        for i in range(4):
            y=860-i*155; d.line([(300,y),(1300,y)],fill=GR,width=3)
            d.text((330,y-120),["入口层/大厅","功能层","设备层","观景/顶层"][i],font=F(28,True),fill=WH)
            d.rectangle([720,y-140,860,y-10],outline=CY,width=3)
        d.text((800,180),"室内分层拆解(示意) 层高4.5-6m",font=F(26),fill=CY,anchor="ma")
    elif kind=="interface":
        d.rectangle([620,380,980,680],fill=PANEL,outline=CY,width=4)
        d.text((800,500),f"{code}\n{name}",font=F(30,True),fill=WH,anchor="ma")
        for (x,y,lab) in [(300,300,"沙面光轨网"),(1300,300,"磁轨环线"),(300,780,"绿洲水系"),(1300,780,"沙下古城层")]:
            d.rectangle([x-150,y-55,x+150,y+55],fill=PANEL,outline=GR,width=3)
            d.text((x,y-16),lab,font=F(26,True),fill=WH,anchor="ma")
            d.line([(800,530),(x,y)],fill=CY,width=4)
    elif kind=="damage":
        silhouette(d,cat,650,860,1.0,MATCOL[mats[0]],"front",seed)
        rnd=random.Random(seed)
        for i in range(120):
            x=rnd.randint(150,1450); y=rnd.randint(180,880); d.line([(x,y),(x+46,y-8)],fill=(232,196,140,170),width=3)
        d.text((1080,320),"沙尘暴状态:\n能见度降低\n防护罩开启\n光轨保持导引",font=F(28),fill=WH)
    footer(d,"程序工程示意:非真实网格/UV/碰撞数据;尺寸坐标为建议冻结值。")
    return im

def material_imgs(mat,seed):
    base=MATCOL[mat]; rnd=random.Random(seed*7+len(mat))
    outs={}
    import numpy as np
    rng=np.random.default_rng(seed*7+len(mat))
    noise=rng.integers(-16,17,(512,512))
    yy,xx=np.mgrid[0:512,0:512]; wave=(14*np.sin((xx+yy)/38.0)).astype(int); n=noise+wave
    for ch in ["BaseColor","Normal","Roughness","Emissive"]:
        if ch=="BaseColor": arr=np.clip(np.array(base)[None,None,:]+n[:,:,None],0,255)
        elif ch=="Normal": arr=np.stack([128+n,128+(20*np.cos(xx/30.0)).astype(int),np.full((512,512),255)],axis=2)
        elif ch=="Roughness":
            v=(60 if mat in("青蓝水晶","玻璃幕墙","绿洲湖水") else 170)+n; arr=np.stack([v,v,v],axis=2)
        else:
            on=(mat in("青蓝水晶","能量光轨"))&(((xx//32+yy//32)%2)==0)
            arr=np.where(on[:,:,None],np.array([30,190,255]),np.array([8,10,14]))
        outs[ch]=Image.fromarray(np.clip(arr,0,255).astype('uint8'))
    # material ball
    im=Image.new("RGB",(800,800),(16,24,42)); d=ImageDraw.Draw(im,"RGBA")
    for r in range(300,0,-6):
        t=r/300; c=tuple(int(v*(1.15-0.75*t)) for v in base)
        d.ellipse([400-r+int((300-r)*0.35),400-r-int((300-r)*0.3),400+r+int((300-r)*0.35),400+r-int((300-r)*0.3)],fill=c)
    d.ellipse([250,190,390,300],fill=(255,255,255,110))
    d.text((400,740),mat,font=F(36,True),fill=WH,anchor="ma")
    outs["材质球"]=im
    return outs

def docs(e,edir):
    code,name,zone,cat,size,hm,mats=e; zn=dict((z[0],z[1]) for z in ZONES)[zone]
    open(os.path.join(edir,"参数卡.md"),"w").write(f"""# {code} {name} 参数卡
- 所属分区:{zone} {zn}(第五大区·沙漠大区,整个大区互通无区域限制,沙面—绿洲—沙下三层连通)
- 类别:{cat} | 优先级:{PRI(int(code[1:])-1)}
- 建议尺寸:{size}(建议冻结值,量产前逐项冻结)
- 主材质:{' / '.join(mats)}(程序化贴图非烘焙PBR)
- 风格:珍珠白流线尖塔+青蓝能量光轨/水晶,写实科幻非卡通,无现代元素,无人物/HUD
- 面数预算:LOD0≤180k LOD1≤90k LOD2≤35k LOD3≤10k(按元素尺度等比缩放)
- 碰撞:外包盒+行走碰撞分开,顶冠/水晶设禁入体(示意,真碰撞以网格为准)
- UV:2048贴图,覆盖率目标≥70%(UV图为示意非真导出)
- 命名:SM_R5_{code}_{cat} / MI_R5_{code}_<材质> / T_R5_{code}_<材质>_<通道>
- UE5导入:单位cm,原点在基座中心地面,主立面朝绿洲湖(+Y),碰撞UCX_前缀,LOD自动生成后人工校核
- 灯光:白天强日照+沙面反光,黄昏暖金,夜晚青蓝光轨/水晶自发光为主光源
- 1.8m比例尺:见各视图左下橙色标尺
""")
    steps="\n".join([f"{i+1}. 建子件「{s}」:按子件文件夹正/侧/背/俯视图起形,尺寸按参数卡等比,完成后与效果图叠合检查剪影。" for i,s in enumerate(SUBS[cat])])
    open(os.path.join(edir,"照书施工.md"),"w").write(f"""# {code} {name} 照书施工
1. 在UE5/Blender以cm为单位建空场景,原点放基座中心,导入本元素平面图与坐标摆放图对齐朝向(主立面朝绿洲湖)。
{steps}
5. 组装:按爆炸拆解图编号自下而上拼合,接口面贴合,光轨/水晶发光件最后装。
6. 材质:导入材质包zip四通道(BaseColor/Normal/Roughness/Emissive),按材质球图校色;贴图为程序化非烘焙,正式版需烘焙替换。
7. 拓扑:拓扑图仅示意布线密度,禁止照描线;按真实网格重拓扑,曲面四边面为主。
8. LOD/碰撞:按LOD分档图面数预算减面,碰撞按碰撞体图分盒,真数据以网格为准。
9. 灯光验收:白天/黄昏/夜晚三图对照,夜晚青蓝自发光不得过曝。
10. 验收:正/侧/背/俯四视图剪影与效果图一致,1.8m标尺下门高/栏杆高合理,无人物/HUD/文字。
""")
    open(os.path.join(edir,"边角规格.md"),"w").write(f"""# {code} {name} 边角规格
- 沙尘防护:迎风面圆角过渡,光轨槽设防沙盖板,玻璃幕墙倾角≥8°自洁。
- 热胀冷缩:长构件每30m设伸缩缝,珍珠白壳体反射率≥0.8。
- 水边/地下接口:与绿洲水系、沙下古城层接口处设防水闸与气闸,见接口关系图。
- 状态:开启/关闭、沙尘暴状态见状态图;关闭时仅保留导引光。
- 如实边界:拓扑/UV/碰撞/LOD/剖面为AI或程序工程示意,非真实网格数据;材质程序化非烘焙;尺寸坐标建议冻结值。
""")

def main():
    SL=os.environ.get("SLICE","")
    if not SL and os.path.exists(os.path.join(ROOT,"03-元素层")): shutil.rmtree(os.path.join(ROOT,"03-元素层"))
    total_img=0; total_mat=0; rows=[]
    # design copies + region layer
    rl=os.path.join(ROOT,"01-大区层"); os.makedirs(rl,exist_ok=True)
    for f in ([] if SL else sorted(os.listdir(DESIGN))):
        if f.endswith(".webp"): shutil.copy(os.path.join(DESIGN,f),os.path.join(rl,f))
    for zid,zn,x0,x1,z0,z1 in ([] if SL else ZONES):
        zd=os.path.join(ROOT,"02-分区层",f"{zid}-{zn}"); os.makedirs(zd,exist_ok=True)
        open(os.path.join(zd,"分区说明.md"),"w").write(f"# {zid} {zn}\n第五大区(沙漠大区)分区,整个大区互通无区域限制,沙面—绿洲—沙下三层连通。元素:{', '.join(e[0]+e[1] for e in E if e[2]==zid)}。风格:珍珠白流线尖塔+青蓝能量光轨/水晶,写实科幻,无人物/HUD。\n")
        save(diagram(E[[e[2] for e in E].index(zid)],"coord"),os.path.join(zd,f"{zid}-分区平面示意.png")); total_img+=1
    _a,_b=(map(int,SL.split(":")) if SL else (0,len(E)))
    for idx,e in list(enumerate(E))[_a:_b]:
        code,name,zone,cat,size,hm,mats=e
        edir=os.path.join(ROOT,"03-元素层",f"{code}-{name}")
        imgdir=os.path.join(edir,"工程图"); os.makedirs(imgdir,exist_ok=True)
        n=0
        def put(im,fn):
            nonlocal n; save(im,os.path.join(imgdir,fn)); n+=1
        for v,vn in [("front","正面"),("side","侧面"),("back","背面"),("top","俯视")]: put(view_img(e,"effect",v),f"效果-{vn}.png")
        for v,vn in [("front","正面"),("side","侧面"),("back","背面")]: put(view_img(e,"white",v),f"白膜-{vn}.png")
        for v,vn in [("front","正面"),("side","侧面"),("back","背面")]: put(view_img(e,"topo",v),f"拓扑示意-{vn}.png")
        for k,fn in [("exploded","爆炸拆解"),("section","剖面图"),("plan","平面图"),("coord","坐标摆放"),("lod","LOD分档"),("collision","碰撞体"),("uv","UV展开示意"),("interior","室内拆解"),("assembly","组装顺序"),("interface","接口关系"),("damage","沙尘状态"),("route","路线关系")]:
            put(diagram(e,k),fn+".png")
        for k,fn in [("day","白天灯光"),("dusk","黄昏灯光"),("night","夜晚灯光"),("state_on","状态-开启"),("state_off","状态-关闭")]:
            put(view_img(e,k),fn+".png")
        # subparts
        for si,sub in enumerate(SUBS[cat]):
            sd=os.path.join(edir,"子件",f"{si+1:02d}-{sub}"); os.makedirs(sd,exist_ok=True)
            for v,vn in [("front","正面"),("side","侧面"),("back","背面"),("top","俯视")]:
                save(view_img(e,"effect" if si%2==0 else "white",v),os.path.join(sd,f"子件-{vn}.png")); n+=1
            save(view_img(e,"topo","front"),os.path.join(sd,"子件-拓扑示意.png")); n+=1
            save(diagram(e,"section"),os.path.join(sd,"子件-剖面.png")); n+=1
            open(os.path.join(sd,"子件说明.md"),"w").write(f"# {code} 子件{si+1}:{sub}\n尺寸按参数卡({size})等比拆分,材质:{mats[si%3]}。视图为程序示意,真网格以建模为准。\n")
        # materials
        mdir=os.path.join(edir,"材质包"); os.makedirs(mdir,exist_ok=True)
        for mi,mat in enumerate(mats):
            outs=material_imgs(mat,int(code[1:])*10+mi); total_mat+=1
            md=os.path.join(mdir,mat); os.makedirs(md,exist_ok=True)
            for ch,im in outs.items():
                im.save(os.path.join(md,ch+".png"),compress_level=1); n+=1
        with zipfile.ZipFile(os.path.join(mdir,f"{code}-材质包.zip"),"w",zipfile.ZIP_DEFLATED) as z:
            for dp,_,fs in os.walk(mdir):
                for f in fs:
                    if f.endswith(".png"): z.write(os.path.join(dp,f),os.path.relpath(os.path.join(dp,f),mdir))
        docs(e,edir)
        total_img+=n
        rows.append([code,name,zone,cat,size,PRI(idx),n,"/".join(mats)])
        print(code,name,n)
    if SL:
        json.dump({"rows":rows,"img":total_img,"mat":total_mat},open(f"/tmp/r5slice{_a}.json","w"))
        print("slice done",_a,_b,total_img); return
    # region diagrams R01-R04
    for k,fn in [("coord","R02-大区平面布局图"),("route","R03-大区交通环线网"),("section","R04-沙面绿洲沙下剖面"),("plan","R01-大区总览工程标注")]:
        save(diagram(E[0],k),os.path.join(rl,fn+".png")); total_img+=1
    with open(os.path.join(ROOT,"元素总清单.csv"),"w",newline="") as f:
        w=csv.writer(f); w.writerow(["编号","元素","分区","类别","建议尺寸","优先级","图数","材质"]); w.writerows(rows)
    p0=sum(1 for r in rows if r[5]=="P0"); p1=sum(1 for r in rows if r[5]=="P1"); p2=sum(1 for r in rows if r[5]=="P2")
    md=[f"# 星球第五大区(沙漠大区)元素总清单\n\n共{len(rows)}元素(6分区×10)+大区层R01-R04。P0 {p0}/P1 {p1}/P2 {p2}。标准对标第一大区包:每元素单独文件夹,参数卡/照书施工/边角规格/工程图(效果正侧背俯+白膜+拓扑示意+爆炸+剖面+平面+坐标+LOD+碰撞+UV+室内+组装+接口+状态+灯光)/子件多视角/材质包zip。拓扑UV碰撞LOD为程序示意非真网格,材质程序化非烘焙,尺寸建议冻结值。人物/HUD不做。设计原图4张在01-大区层。\n",
        "|编号|元素|分区|类别|建议尺寸|优先级|图数|材质|","|---|---|---|---|---|---|---|---|"]
    for r in rows: md.append("|"+"|".join(map(str,r))+"|")
    open(os.path.join(ROOT,"元素总清单.md"),"w").write("\n".join(md)+"\n")
    open(os.path.join(ROOT,"总施工说明.md"),"w").write(f"""# 星球第五大区(沙漠大区)总施工说明
定位:沙海绿洲+太阳能/星尘采集。珍珠白流线尖塔群立于沙丘,青蓝能量光轨沙海网络,人工绿洲湖与水循环穹顶,沙下古城遗迹层,太阳能尖塔阵列地标,磁轨沙海环线连通;沙面—绿洲—沙下三层互通,整个大区无区域限制。与5v5地图2沙漠绿洲为不同模块,不混用资产。
分区:D01太阳能尖塔阵列核心区/D02人工绿洲湖区/D03水循环穹顶区/D04沙下古城遗迹层/D05沙海尖塔街道区/D06磁轨环线与星尘采集区,每区10元素共60元素(P0 {p0}/P1 {p1}/P2 {p2})+大区层R01-R04。
设计原图4张(AI生成,逐张检查:写实科幻、无UI、无文字、无人物):01总览/02绿洲街道/03太阳能尖塔阵列地标/04夜景俯瞰,见01-大区层与planet-region5-design。
如实边界:工程图为程序绘制工程示意(非AI逐元素效果图),拓扑/UV/碰撞/LOD/剖面非真实网格数据禁止照描线;材质贴图程序化生成非烘焙PBR;尺寸坐标为建议冻结值。人物/NPC/HUD不进包。
统计:元素图+分区图+大区图共{total_img}张(不含4张设计原图),材质{total_mat}种(每元素3种,含四通道+材质球),材质zip {len(rows)}个。
""")
    # index html
    cards=""
    for r in rows:
        cards+=f'<div class="c"><b>{r[0]} {r[1]}</b><br>{r[2]} · {r[5]} · {r[4]}<br>图{r[6]}张 · {r[7]}<br><img src="03-元素层/{r[0]}-{r[1]}/工程图/效果-正面.png" loading="lazy"></div>'
    open(os.path.join(ROOT,"全大区总索引-60元素.html"),"w").write(f'<!doctype html><meta charset="utf-8"><title>第五大区沙漠总索引</title><style>body{{background:#0c1222;color:#eef6ff;font-family:sans-serif}}.g{{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:14px}}.c{{background:#16233c;padding:12px;border-radius:10px}}img{{width:100%}}</style><h1>星球第五大区(沙漠大区)60元素总索引</h1><p>P0 {p0}/P1 {p1}/P2 {p2} · 图{total_img}张+设计原图4张 · 材质{total_mat}种 · 拓扑/UV/碰撞/LOD程序示意非真网格,材质程序化非烘焙</p><div class="g">{cards}</div>')
    print(json.dumps({"elements":len(rows),"images":total_img,"materials":total_mat,"P0":p0,"P1":p1,"P2":p2},ensure_ascii=False))

if __name__=="__main__": main()
