#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《余烬》星球第二大区 熔核裂谷能源工业大区 工程包 批次A (F001-F020)
程序工程图(PIL) + 文档 + 程序化材质。拓扑/UV/碰撞/LOD均为示意,非真实网格导出;材质为程序化生成,非烘焙。
"""
import math, os, random, shutil
from PIL import Image, ImageDraw, ImageFont
import numpy as np

ROOT = os.path.expanduser("~/workspace/proactivity/planet-region2-engineering/03-元素层")
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
W, H = 2048, 1152
BG=(13,20,32); PANEL=(20,32,48); LINE=(90,200,235); CYAN=(0,210,255); PEARL=(238,242,245)
GRAY=(170,178,186); DARK=(52,58,66); BASALT=(38,40,46); ORANGE=(255,110,40); RED=(255,80,80)
GREEN=(90,230,160); TXT=(225,238,248); MUT=(150,175,195)

def F(s): return ImageFont.truetype(FONT, s)

# id, name, zone, category, shape, dims(L,W,H m), coord(x,y,z), yaw, mats[(key,name)], subparts[(name,desc,dims)], desc
E = [
("F001","熔核环主体","D01 熔核环核心区","地标构筑物","ring",(340,60,360),(0,0,0),0,
 [("pearl","珍珠白流线环体"),("cyan","青蓝能量光轨")],
 [("环体分段壳体","36段弧形壳体拼成整环,段间留2m检修缝","弧长约28m/段"),("内环光轨带","内缘连续青蓝发光带","宽6m"),("环体肋骨架","外缘径向加强肋","高8m 间距10°"),("底部汇流座","环底与支撑柱/基座衔接的汇流结构","80×60×30m")],
 "竖直圆环Ø320m(外径),环体截面约28×24m,跨谷底矗立,能量束沿环面竖直轴线贯穿至谷底熔融裂隙。夜景水平圆盘形态作废,统一竖直圆环。"),
("F002","能量束发射芯","D01 熔核环核心区","能量装置","beam",(24,24,300),(0,0,40),0,
 [("cyan","青蓝能量束芯"),("darkmetal","深色约束合金")],
 [("上发射锥","环顶内侧向下发射锥","Ø18×22m"),("束流柱体","半透明青蓝束流(粒子+体积光)","Ø6m"),("下接收座","谷底裂隙上方接收/扩散座","Ø24×10m"),("约束环箍","沿束流每60m一道磁约束箍","Ø10m")],
 "环顶发射芯向谷底熔融裂隙发射青蓝能量束,束径6m,外层辉光Ø14m,粒子沿束下行。"),
("F003","环体支撑巨柱组","D01 熔核环核心区","结构支撑","pillars",(220,70,150),(0,0,0),0,
 [("pearl","珍珠白流线柱体"),("basalt","玄武岩基岩")],
 [("左主柱","流线收分巨柱,柱顶托环体左下象限","底Ø34m 高150m"),("右主柱","与左主柱镜像","底Ø34m 高150m"),("柱间连梁","两柱间弧形连梁兼检修通道","跨120m"),("柱脚扩底","扩底承台锚入玄武岩","Ø48×12m")],
 "双巨柱托举熔核环,柱身珍珠白流线收分,青蓝光轨沿柱身竖向走线汇入基座能源站。"),
("F004","环内检修环廊","D01 熔核环核心区","步行系统","ringcorridor",(280,18,280),(0,0,20),0,
 [("pearl","珍珠白环廊壳体"),("glass","青蓝透光幕墙")],
 [("环廊通道段","沿内环的弧形步行通道,分24段","宽8m 高5m"),("观景窗带","朝环心连续窗带","高2.6m"),("升降节点舱","每90°一处垂直交通节点","12×12×14m"),("外挂检修轨","环廊外侧检修小车轨道","轨距2.4m")],
 "沿熔核环内缘的环形检修/观景环廊,人物可步行绕环一周,四处升降节点连通谷底与崖顶。"),
("F005","熔核控制塔","D01 熔核环核心区","建筑","tower",(46,46,190),(210,-160,0),15,
 [("pearl","珍珠白塔身"),("glass","青蓝玻璃幕墙")],
 [("塔身主体","流线收分塔身","底Ø40m 顶Ø18m"),("指挥舱环层","顶部环形指挥舱,全景窗","Ø34×12m"),("塔顶信标桅","信标与传感桅杆","高26m"),("裙房基座","与谷底步道相连的裙房","70×70×16m")],
 "控制熔核环运行的指挥塔,位于环东南侧谷底,指挥舱正对环心,青蓝光轨沿塔身螺旋上升。"),
("F006","冷却瀑布群","D01 熔核环核心区","水体/冷却系统","waterfall",(420,90,210),(-320,240,0),-20,
 [("pearl","珍珠白冷却塔壳"),("water","冷却水体")],
 [("崖顶蓄水环池","崖顶环形蓄水池","Ø90×8m"),("流线导水槽塔","5座弧形导水塔","高120-210m"),("瀑布水幕","水幕面(流动UV+粒子)","宽18-30m/道"),("谷底冷却池","青蓝发光冷却池群","Ø60m×3")],
 "崖顶蓄水经5座流线导水塔跌落谷底冷却池,水汽蒸腾,池水青蓝发光,兼作裂谷景观与冷却循环。"),
("F007","环基座能源站","D01 熔核环核心区","建筑/能源","station",(260,180,54),(0,150,0),0,
 [("pearl","珍珠白穹顶壳体"),("cyan","青蓝能量光轨")],
 [("主穹顶","扁穹顶主站房","Ø150×42m"),("副穹顶组","3座副穹顶","Ø60m"),("汇流母线廊","连接环体与导管主河的母线廊","长180m"),("散热鳍墙","背崖散热鳍片墙","高36m")],
 "熔核环基座能源转换站,穹顶群卧于谷底,汇流母线廊把环体能量送入谷底导管主河。"),
("F008","磁约束线圈阵列","D01 熔核环核心区","能量装置","coils",(300,40,300),(0,0,20),0,
 [("darkmetal","深色约束合金"),("cyan","青蓝线圈发光带")],
 [("线圈环组","沿环体外缘均布的约束线圈","Ø36m×12组"),("线圈支臂","线圈与环体的连接支臂","长14m"),("冷却管束","线圈间冷却管束","Ø1.2m"),("控制节点盒","每组线圈的控制盒","4×3×5m")],
 "12组磁约束线圈沿熔核环外缘均布,青蓝发光带随能量脉冲呼吸明暗。"),
("F009","环顶尖塔与信标","D01 熔核环核心区","地标构筑物","spire",(30,30,120),(0,0,340),0,
 [("pearl","珍珠白尖塔"),("cyan","青蓝信标光")],
 [("尖塔主体","环顶向上收分的尖塔","底Ø26m 高96m"),("信标光球","塔顶青蓝信标球","Ø8m"),("传感环","塔身中部传感环","Ø20m"),("避雷导能针","塔尖导能针","高24m")],
 "熔核环顶部尖塔,信标光球为全区制高点标识,夜间光柱可见于崖顶高原。"),
("F010","核心区观景平台","D01 熔核环核心区","步行系统","platform",(120,60,36),(260,120,60),-30,
 [("pearl","珍珠白平台壳体"),("glass","青蓝透光栏板")],
 [("悬挑平台板","崖壁悬挑观景平台","90×42m"),("弧形雨棚","流线雨棚","跨60m"),("透明栏板带","青蓝透光栏板","高1.4m"),("崖壁锚固座","锚入玄武岩的锚固结构","30×20×18m")],
 "崖壁梯田层悬挑观景平台,正对熔核环与能量束,连通崖壁升降梯与梯田步道。"),
("F011","能量导管主河","D02 谷底能源河区","管线系统","conduit",(1600,36,14),(-700,0,0),0,
 [("pearl","珍珠白导管渠壳"),("cyan","青蓝能量流体")],
 [("主渠壳体","三并行导管渠壳,分段拼装","段长40m"),("能量流体面","渠内青蓝流动能量面","宽7m×3"),("跨渠步桥","每160m一座步行跨桥","跨36m"),("渠侧光轨带","渠沿连续光轨","宽0.6m")],
 "三并行青蓝能量导管沿谷底蜿蜒如光河,自环基座能源站向下游分流至各分区,人物可沿渠岸步行。"),
("F012","熔融裂隙","D02 谷底能源河区","地貌/能量","fissure",(520,90,26),(60,-40,-6),8,
 [("basalt","玄武岩裂谷岩体"),("lava","熔融橙红裂隙")],
 [("裂隙主缝","锯齿状熔融主缝","宽6-18m"),("熔岩流面","缝内流动熔岩面","长520m"),("冷却岩壳板","半凝固岩壳板块","Ø10-30m"),("警戒光轨环","裂隙边缘警戒光轨","沿缝双侧")],
 "谷底玄武岩裂隙,熔融橙红光自缝中透出,能量束落点位于裂隙中段,边缘设警戒光轨与检修步道。"),
("F013","冷却水道与蒸汽口","D02 谷底能源河区","水体/冷却系统","waterway",(900,28,10),(-500,90,0),0,
 [("pearl","珍珠白水道渠壳"),("water","冷却水体")],
 [("水道渠体","与导管主河平行的冷却水道","宽16m"),("蒸汽喷口组","沿渠均布蒸汽口","Ø4m×18"),("格栅盖板段","可步行格栅盖板","段长20m"),("回水泵井","回水提升泵井","Ø12×8m")],
 "冷却水道与导管主河并行,蒸汽口周期喷涌白汽,格栅段可步行穿越。"),
("F014","谷底检修步道","D02 谷底能源河区","步行系统","walkway",(1400,8,6),(-600,-70,2),0,
 [("pearl","珍珠白步道板"),("darkmetal","深色防滑格栅")],
 [("步道板段","架空步道板,分段拼装","段长24m 宽6m"),("支撑短柱","步道支撑柱","高2-6m"),("边缘光带","步道双侧青蓝光带","宽0.3m"),("休息节点台","每200m休息/检修节点","14×10m")],
 "沿导管主河与裂隙的架空检修步道,全谷底贯通,连接泵站/分流节点/磁轨支线站。"),
("F015","能源泵站","D02 谷底能源河区","建筑/能源","pump",(90,70,38),(-820,60,0),10,
 [("pearl","珍珠白泵站穹顶"),("darkmetal","深色泵机组")],
 [("泵站穹顶","主泵房穹顶","Ø64×30m"),("泵机组排","外露泵机组与管束","6组"),("进出导管口","与主河对接的导管口","Ø9m×3"),("检修吊装梁","穹顶内吊装梁","跨48m")],
 "导管主河中段加压泵站,穹顶+外露泵机组,青蓝光轨在泵机组间跳线。"),
("F016","导管分流节点","D02 谷底能源河区","管线系统","node",(110,110,30),(-1180,0,0),0,
 [("pearl","珍珠白节点环壳"),("cyan","青蓝能量流体")],
 [("节点环池","圆形分流环池","Ø84×12m"),("分流闸门组","6向分流闸门","宽10m/向"),("中央控制柱","节点中央控制柱","Ø14×30m"),("支管接口","向各分区的支管接口","Ø6m×6")],
 "导管主河六向分流节点,环池+中央控制柱,支管分别去往崖壁梯田/地面街区/崖顶高原。"),
("F017","谷底磁轨支线","D02 谷底能源河区","交通系统","maglev",(1500,16,18),(-650,-150,8),0,
 [("pearl","珍珠白磁轨梁"),("cyan","青蓝磁轨光轨")],
 [("磁轨梁段","双线磁轨梁,分段拼装","段长48m"),("支撑墩组","流线支撑墩","高8-18m"),("支线车站台","谷底支线站台","120×24m"),("道岔节点","与环线对接的道岔","长80m")],
 "谷底磁轨支线沿裂谷走向,连接核心区与下游分区,站台与检修步道同层换乘。"),
("F018","玄武岩柱群","D02 谷底能源河区","地貌","basalt",(600,300,180),(-350,-320,0),0,
 [("basalt","玄武岩柱体"),("cyan","青蓝矿物光脉")],
 [("主柱群","六棱柱状玄武岩柱束","Ø6-14m 高60-180m"),("倾倒柱体","倾倒横卧柱体","长40-90m"),("光脉嵌缝","柱缝青蓝矿物光脉","宽0.2-0.8m"),("碎石坡裙","柱群底部碎石坡","高8-20m")],
 "谷底南侧玄武岩柱群,六棱柱束林立,柱缝嵌青蓝矿物光脉,为裂谷地貌标志。"),
("F019","地热喷泉池","D02 谷底能源河区","水体/地貌","fountain",(160,160,22),(-980,-180,0),0,
 [("basalt","玄武岩池岸"),("water","地热水体")],
 [("主喷泉池","圆形地热池","Ø110×6m"),("喷泉柱群","周期喷涌水柱","高18-42m×7"),("梯田小池组","池外梯田小池","Ø14-26m×9"),("环池步道","环池步行道","宽5m")],
 "地热喷泉池群,水柱周期喷涌,池水青蓝微光,环池步道与谷底检修步道相连。"),
("F020","谷底货运吊轨","D02 谷底能源河区","交通系统","crane",(1100,24,64),(-600,190,40),0,
 [("pearl","珍珠白吊轨梁"),("darkmetal","深色吊舱机组")],
 [("吊轨主梁","架空货运吊轨梁","段长60m"),("吊舱组","悬挂货运吊舱","12×6×6m×8"),("支撑塔架组","吊轨支撑塔架","高64m 间距180m"),("装卸节点台","吊舱装卸平台","60×30m")],
 "架空货运吊轨沿谷底北侧运行,吊舱往返核心区与下游工业区,装卸节点与步道/磁轨换乘。"),
]

AI_MAP = {  # src in imagine_media -> (element, filename, note)
 "media-generation-use-the-first-and-second-image-0-a0657fb5-a53f-4947-8cc0-d1497017dbb6.webp":
   ("F001","00-效果-AI-熔核环正面.webp","AI效果图(参考设计图01/03):竖直圆环正面,环顶尖塔出画,作氛围/形体参考"),
 "media-generation-use-the-first-and-second-image-0-b28ffb41-47fb-47a5-be51-35dcb37822b8.webp":
   ("F001","00-效果-AI-熔核环侧面45度.webp","AI效果图(参考设计图01/03):竖直圆环斜侧俯瞰,匝道感偏公路,作氛围参考"),
 "media-generation-use-the-first-and-second-image-0-04346093-f07a-436a-9c2b-93ce935e4656.webp":
   ("F011","00-效果-AI-能量导管主河.webp","AI效果图(参考设计图01/03):导管主河谷底视角,远景熔核环"),
 "media-generation-use-the-first-and-second-image-0-12144269-2c57-444b-b11f-b558089bbd02.webp":
   ("F006","00-效果-AI-冷却瀑布.webp","AI效果图(参考设计图01/03):冷却瀑布群,右上环体局部入画"),
}

# ---------- drawing helpers ----------
def canvas(title, sub):
    img = Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img,"RGBA")
    for x in range(0,W,128): d.line([(x,0),(x,H)],fill=(255,255,255,14))
    for y in range(0,H,128): d.line([(0,y),(W,y)],fill=(255,255,255,14))
    d.rectangle([0,0,W,104],fill=PANEL); d.line([(0,104),(W,104)],fill=CYAN,width=3)
    d.text((48,14),title,font=F(40),fill=TXT); d.text((48,66),sub,font=F(22),fill=MUT)
    d.text((48,H-46),"程序工程示意图 · 拓扑/UV/碰撞/LOD为示意非真实网格导出 · 尺寸为建议冻结值",font=F(22),fill=MUT)
    # scale figure 1.8m
    return img,d

def person(d,x,y,s=1.0,col=MUT):
    h=54*s; d.ellipse([x-7*s,y-h,x+7*s,y-h+14*s],outline=col,width=3)
    d.line([(x,y-h+14*s),(x,y-22*s)],fill=col,width=4)
    d.line([(x,y-22*s),(x-11*s,y)],fill=col,width=4); d.line([(x,y-22*s),(x+11*s,y)],fill=col,width=4)
    d.line([(x,y-h+22*s),(x-13*s,y-h+38*s)],fill=col,width=3); d.line([(x,y-h+22*s),(x+13*s,y-h+38*s)],fill=col,width=3)

def glow_line(d,pts,w=6):
    for ww,a in [(w*3,40),(w*2,80),(w,255)]:
        d.line(pts,fill=CYAN+(a,),width=ww,joint="curve")

def shape_elev(d,shape,box,style="effect"):
    """style: effect/white/wire/collision ; box=(x0,y0,x1,y1) ground=y1"""
    x0,y0,x1,y1=box; cx=(x0+x1)/2; w=x1-x0; h=y1-y0
    fill = PEARL+(255,) if style=="effect" else (200,206,212,255) if style=="white" else None
    dark = BASALT+(255,) if style=="effect" else (150,156,164,255) if style=="white" else None
    out = LINE+(255,) if style!="white" else (120,130,140,255)
    lw = 4
    def R(b,f=fill,o=out,wd=lw): d.rectangle(b,fill=f,outline=o,width=wd)
    def E_(b,f=fill,o=out,wd=lw): d.ellipse(b,fill=f,outline=o,width=wd)
    def P(pts,f=fill,o=out,wd=lw): d.polygon(pts,fill=f,outline=o,width=wd)
    if shape=="ring":
        r=min(w,h)*0.46; cy=y1-r-6
        E_([cx-r,cy-r,cx+r,cy+r]); E_([cx-r*0.72,cy-r*0.72,cx+r*0.72,cy+r*0.72],f=BG+(255,))
        if style=="effect":
            d.arc([cx-r*0.86,cy-r*0.86,cx+r*0.86,cy+r*0.86],0,360,fill=CYAN+(255,),width=10)
            glow_line(d,[(cx,cy-r*0.72),(cx,y1)],7)
            for a in range(0,360,30):
                t=math.radians(a); d.line([(cx+math.cos(t)*r*0.72,cy+math.sin(t)*r*0.72),(cx+math.cos(t)*r,cy+math.sin(t)*r)],fill=LINE+(160,),width=3)
        P([(cx-r*0.55,y1),(cx-r*0.28,cy+r*0.62),(cx-r*0.05,y1)]); P([(cx+r*0.55,y1),(cx+r*0.28,cy+r*0.62),(cx+r*0.05,y1)])
    elif shape=="beam":
        P([(cx-w*0.16,y0),(cx+w*0.16,y0),(cx+w*0.05,y0+h*0.2),(cx-w*0.05,y0+h*0.2)])
        if style=="effect":
            glow_line(d,[(cx,y0+h*0.2),(cx,y1-h*0.08)],12)
            for i in range(1,5):
                yy=y0+h*0.2+i*h*0.15; E_([cx-w*0.11,yy-14,cx+w*0.11,yy+14],f=None,o=CYAN+(255,),wd=5)
            for i in range(14):
                yy=y0+h*0.24+i*h*0.05; d.ellipse([cx-5,yy,cx+5,yy+16],fill=(180,240,255,220))
        else: R([cx-w*0.035,y0+h*0.2,cx+w*0.035,y1-h*0.08])
        P([(cx-w*0.2,y1),(cx-w*0.08,y1-h*0.08),(cx+w*0.08,y1-h*0.08),(cx+w*0.2,y1)])
    elif shape=="pillars":
        for s in (-1,1):
            px=cx+s*w*0.3
            P([(px-w*0.11,y1),(px-w*0.045,y0+h*0.18),(px+w*0.045,y0+h*0.18),(px+w*0.11,y1)])
            E_([px-w*0.14,y1-26,px+w*0.14,y1+6],f=dark)
            if style=="effect": glow_line(d,[(px,y1-10),(px,y0+h*0.2)],5)
        d.arc([cx-w*0.3,y0+h*0.05,cx+w*0.3,y0+h*0.62],15,165,fill=out,width=16)
        d.arc([cx-w*0.42,y0-h*0.5,cx+w*0.42,y0+h*0.34],35,145,fill=out,width=10)  # ring hint
    elif shape=="ringcorridor":
        r=min(w,h)*0.46; cy=y1-r-6
        d.arc([cx-r,cy-r,cx+r,cy+r],0,360,fill=out,width=34)
        d.arc([cx-r*0.88,cy-r*0.88,cx+r*0.88,cy+r*0.88],0,360,fill=CYAN+(255,) if style=="effect" else out,width=6)
        for a in (45,135,225,315):
            t=math.radians(a); px,py=cx+math.cos(t)*r,cy+math.sin(t)*r
            R([px-30,py-30,px+30,py+30])
        E_([cx-r*0.7,cy-r*0.7,cx+r*0.7,cy+r*0.7],f=None,o=MUT+(140,),wd=3)
    elif shape=="tower":
        P([(cx-w*0.2,y1),(cx-w*0.09,y0+h*0.24),(cx+w*0.09,y0+h*0.24),(cx+w*0.2,y1)])
        E_([cx-w*0.19,y0+h*0.1,cx+w*0.19,y0+h*0.27])
        if style=="effect":
            for i in range(9):
                yy=y1-i*h*0.085; ww=w*(0.2-i*0.012)
                d.arc([cx-ww,yy-26,cx+ww,yy+26],0,180,fill=CYAN+(200,),width=4)
        d.line([(cx,y0+h*0.1),(cx,y0)],fill=out,width=6)
        E_([cx-12,y0-6,cx+12,y0+18],f=CYAN+(255,) if style=="effect" else fill)
        R([cx-w*0.34,y1-h*0.1,cx+w*0.34,y1])
    elif shape=="waterfall":
        P([(x0,y1),(x0,y0+h*0.25),(x0+w*0.55,y0+h*0.25),(x0+w*0.62,y1)],f=dark)  # cliff
        for i,fx in enumerate((0.14,0.3,0.46)):
            tx=x0+w*fx; th=h*(0.62-i*0.1)
            P([(tx-16,y1-th-h*0.24),(tx+34,y1-th-h*0.24),(tx+22,y1-th),(tx-6,y1-th)])
            if style=="effect":
                for k in range(5):
                    d.line([(tx-8+k*9,y1-th),(tx-14+k*10,y1-24)],fill=(170,225,255,210),width=6)
                E_([tx-70,y1-30,tx+90,y1+4],f=(0,170,220,190),o=CYAN+(255,),wd=3)
                for k in range(6):
                    ex=tx-50+k*26; d.arc([ex,y1-90-k*8,ex+52,y1-30],180,360,fill=(255,255,255,120),width=5)
            else: R([tx-14,y1-th,tx+26,y1-20],f=(190,205,215,255))
        E_([x0+w*0.02,y0+h*0.12,x0+w*0.3,y0+h*0.3])
    elif shape=="station":
        d.pieslice([cx-w*0.34,y1-h*0.86,cx+w*0.34,y1+h*0.1],180,360,fill=fill,outline=out,width=lw)
        for s in (-1,1):
            d.pieslice([cx+s*w*0.36-w*0.13,y1-h*0.5,cx+s*w*0.36+w*0.13,y1+h*0.06],180,360,fill=fill,outline=out,width=lw)
        R([x0,y1-h*0.12,x1,y1])
        if style=="effect":
            d.arc([cx-w*0.34,y1-h*0.86,cx+w*0.34,y1+h*0.1],180,360,fill=CYAN+(255,),width=6)
            glow_line(d,[(x0+10,y1-h*0.06),(x1-10,y1-h*0.06)],5)
            for i in range(7):
                fx=cx-w*0.27+i*w*0.09; R([fx,y1-h*0.34,fx+w*0.045,y1-h*0.14],f=(0,190,235,220),o=None,wd=1)
    elif shape=="coils":
        r=min(w,h)*0.42; cy=y1-r-h*0.06
        d.arc([cx-r,cy-r,cx+r,cy+r],0,360,fill=MUT+(160,),width=8)
        for a in range(0,360,30):
            t=math.radians(a); px,py=cx+math.cos(t)*r,cy+math.sin(t)*r
            E_([px-52,py-52,px+52,py+52],f=dark if style=="effect" else fill)
            E_([px-30,py-30,px+30,py+30],f=BG+(255,),o=CYAN+(255,) if style=="effect" else out,wd=6)
        if style=="effect": glow_line(d,[(cx,cy-r*0.6),(cx,y1)],6)
    elif shape=="spire":
        P([(cx-w*0.14,y1),(cx-w*0.035,y0+h*0.3),(cx,y0+h*0.06),(cx+w*0.035,y0+h*0.3),(cx+w*0.14,y1)])
        E_([cx-w*0.11,y0+h*0.42,cx+w*0.11,y0+h*0.56],f=None,o=CYAN+(255,) if style=="effect" else out,wd=7)
        E_([cx-26,y0+h*0.14,cx+26,y0+h*0.14+52],f=CYAN+(255,) if style=="effect" else fill)
        if style=="effect":
            glow_line(d,[(cx,y0+h*0.14),(cx,y0)],5)
            for i in range(5): d.line([(cx-w*0.1+i*8,y1-i*h*0.12),(cx+w*0.1-i*8,y1-i*h*0.12)],fill=CYAN+(160,),width=4)
        d.arc([cx-w*0.4,y1-h*0.1,cx+w*0.4,y1+h*0.5],200,340,fill=MUT+(150,),width=10)
    elif shape=="platform":
        P([(x0+w*0.05,y1),(x0+w*0.05,y0+h*0.1),(x0+w*0.3,y0+h*0.1),(x0+w*0.3,y1)],f=dark)  # cliff
        P([(x0+w*0.24,y0+h*0.52),(x1-w*0.04,y0+h*0.62),(x1-w*0.04,y0+h*0.72),(x0+w*0.24,y0+h*0.66)])
        P([(x0+w*0.3,y0+h*0.66),(x1-w*0.2,y0+h*0.72),(x0+w*0.3,y1-h*0.05)])
        d.arc([x0+w*0.3,y0+h*0.14,x1-w*0.02,y0+h*0.78],200,345,fill=out,width=14)
        if style=="effect":
            glow_line(d,[(x0+w*0.26,y0+h*0.54),(x1-w*0.05,y0+h*0.64)],5)
            for i in range(8):
                fx=x0+w*0.34+i*w*0.075; d.line([(fx,y0+h*0.56+i*3),(fx,y0+h*0.47+i*3)],fill=(0,200,240,200),width=5)
    elif shape in ("conduit","waterway","walkway","maglev","crane"):
        gy=y1-h*0.22
        if shape=="conduit":
            P([(x0,gy),(x0+w*0.42,gy-h*0.1),(x1,gy-h*0.02),(x1,gy+h*0.14),(x0,gy+h*0.16)])
            if style=="effect":
                for k in range(3):
                    off=-h*0.045+k*h*0.055
                    glow_line(d,[(x0+16,gy+off),(x0+w*0.42,gy-h*0.1+off),(x1-16,gy-h*0.02+off)],9)
            for i in range(5):
                fx=x0+w*(0.12+i*0.19); R([fx,gy-h*0.2,fx+w*0.07,gy-h*0.12])
        elif shape=="waterway":
            P([(x0,gy),(x1,gy-h*0.06),(x1,gy+h*0.13),(x0,gy+h*0.15)])
            if style=="effect":
                glow_line(d,[(x0+16,gy+h*0.03),(x1-16,gy-h*0.01)],10)
                for i in range(6):
                    fx=x0+w*(0.1+i*0.16)
                    for k in range(3): d.arc([fx-30+k*8,gy-h*0.34-k*22,fx+44-k*8,gy-h*0.06],180,360,fill=(255,255,255,150),width=6)
            for i in range(9):
                fx=x0+w*(0.06+i*0.11); d.line([(fx,gy-h*0.02),(fx,gy+h*0.13)],fill=out,width=4)
        elif shape=="walkway":
            R([x0,gy,x1,gy+h*0.07])
            for i in range(9):
                fx=x0+w*(0.05+i*0.11); d.line([(fx,gy+h*0.07),(fx,y1)],fill=out,width=8)
                d.line([(fx,gy),(fx,gy-h*0.13)],fill=out,width=4)
            d.line([(x0,gy-h*0.13),(x1,gy-h*0.13)],fill=out,width=4)
            if style=="effect": glow_line(d,[(x0,gy+h*0.035),(x1,gy+h*0.035)],5)
        elif shape=="maglev":
            R([x0,gy-h*0.16,x1,gy-h*0.08])
            if style=="effect": glow_line(d,[(x0,gy-h*0.12),(x1,gy-h*0.12)],6)
            for i in range(7):
                fx=x0+w*(0.07+i*0.14); P([(fx-16,y1),(fx-7,gy-h*0.08),(fx+7,gy-h*0.08),(fx+16,y1)])
            # train
            tx=x0+w*0.38; P([(tx,gy-h*0.3),(tx+w*0.24,gy-h*0.3),(tx+w*0.3,gy-h*0.2),(tx+w*0.02,gy-h*0.18)])
            if style=="effect": glow_line(d,[(tx+14,gy-h*0.24),(tx+w*0.24,gy-h*0.24)],6)
        else:  # crane
            R([x0,y0+h*0.16,x1,y0+h*0.22])
            if style=="effect": glow_line(d,[(x0,y0+h*0.19),(x1,y0+h*0.19)],5)
            for i in range(5):
                fx=x0+w*(0.08+i*0.21)
                P([(fx-14,y1),(fx-6,y0+h*0.22),(fx+6,y0+h*0.22),(fx+14,y1)])
            for i,fx in enumerate((0.2,0.52,0.8)):
                px=x0+w*fx; d.line([(px,y0+h*0.22),(px,y0+h*0.42)],fill=out,width=5)
                R([px-w*0.055,y0+h*0.42,px+w*0.055,y0+h*0.58],f=dark if style=="effect" else fill)
                if style=="effect": glow_line(d,[(px-w*0.055,y0+h*0.5),(px+w*0.055,y0+h*0.5)],4)
    elif shape=="fissure":
        P([(x0,y1),(x0+w*0.1,y0+h*0.55),(x0+w*0.3,y0+h*0.66),(x0+w*0.5,y0+h*0.5),(x0+w*0.72,y0+h*0.64),(x0+w*0.9,y0+h*0.54),(x1,y1)],f=dark)
        pts=[(x0+w*0.06,y1-h*0.1),(x0+w*0.24,y0+h*0.72),(x0+w*0.42,y1-h*0.16),(x0+w*0.58,y0+h*0.68),(x0+w*0.76,y1-h*0.12),(x0+w*0.94,y0+h*0.74)]
        if style=="effect":
            for ww,a in [(26,60),(15,140),(8,255)]: d.line(pts,fill=ORANGE+(a,),width=ww,joint="curve")
            glow_line(d,[(cx,y0),(cx,y0+h*0.6)],7)
            for i in range(10):
                fx=x0+w*(0.1+i*0.085); d.ellipse([fx,y0+h*0.6-(i%3)*26,fx+12,y0+h*0.6-(i%3)*26+12],fill=(255,160,60,220))
        else: d.line(pts,fill=out,width=8,joint="curve")
    elif shape=="pump":
        d.pieslice([cx-w*0.3,y1-h*0.92,cx+w*0.3,y1+h*0.08],180,360,fill=fill,outline=out,width=lw)
        R([x0+w*0.08,y1-h*0.14,x1-w*0.08,y1])
        for i in range(3):
            fx=cx-w*0.36+i*w*0.3
            R([fx,y1-h*0.34,fx+w*0.13,y1-h*0.12],f=dark if style=="effect" else fill)
            d.arc([fx,y1-h*0.52,fx+w*0.13,y1-h*0.2],180,360,fill=out,width=9)
        if style=="effect":
            d.arc([cx-w*0.3,y1-h*0.92,cx+w*0.3,y1+h*0.08],180,360,fill=CYAN+(255,),width=6)
            glow_line(d,[(x0+8,y1-h*0.07),(x1-8,y1-h*0.07)],5)
    elif shape=="node":
        E_([cx-w*0.34,y1-h*0.42,cx+w*0.34,y1+h*0.02])
        E_([cx-w*0.25,y1-h*0.36,cx+w*0.25,y1-h*0.04],f=(0,170,220,200) if style=="effect" else (190,205,215,255),o=CYAN+(255,) if style=="effect" else out,wd=4)
        P([(cx-w*0.05,y1-h*0.3),(cx-w*0.03,y0+h*0.14),(cx+w*0.03,y0+h*0.14),(cx+w*0.05,y1-h*0.3)])
        E_([cx-20,y0+h*0.06,cx+20,y0+h*0.06+40],f=CYAN+(255,) if style=="effect" else fill)
        for a in range(0,360,60):
            t=math.radians(a); px,py=cx+math.cos(t)*w*0.44,y1-h*0.2+math.sin(t)*h*0.1
            d.line([(cx+math.cos(t)*w*0.3,y1-h*0.2+math.sin(t)*h*0.07),(px,py)],fill=CYAN+(255,) if style=="effect" else out,width=13)
    elif shape=="basalt":
        rnd=random.Random(18)
        for i in range(26):
            fx=x0+w*(0.04+0.92*i/25)+rnd.uniform(-8,8); hh=h*rnd.uniform(0.35,0.98); bw=w*rnd.uniform(0.02,0.038)
            P([(fx-bw,y1),(fx-bw*0.8,y1-hh),(fx,y1-hh-14),(fx+bw*0.8,y1-hh),(fx+bw,y1)],f=dark)
            if style=="effect" and i%3==0: glow_line(d,[(fx,y1-6),(fx+rnd.uniform(-6,6),y1-hh*0.8)],3)
        P([(x0,y1),(x0+w*0.2,y1-h*0.12),(x0+w*0.55,y1-h*0.06),(x1,y1)],f=(60,64,72,255) if style=="effect" else fill)
    elif shape=="fountain":
        E_([cx-w*0.36,y1-h*0.34,cx+w*0.36,y1+h*0.04],f=dark)
        E_([cx-w*0.3,y1-h*0.3,cx+w*0.3,y1-h*0.02],f=(0,175,225,205) if style=="effect" else (190,205,215,255),o=CYAN+(255,) if style=="effect" else out,wd=4)
        for i,fx in enumerate((-0.2,-0.1,0,0.1,0.2)):
            px=cx+w*fx; top=y0+h*(0.08+0.16*abs(fx)*2.2)
            if style=="effect":
                d.line([(px,y1-h*0.16),(px,top)],fill=(190,235,255,230),width=9)
                d.arc([px-56,top,px+56,y1-h*0.14],180,360,fill=(190,235,255,150),width=5)
            else: d.line([(px,y1-h*0.16),(px,top)],fill=out,width=6)
        for s in (-1,1):
            E_([cx+s*w*0.42-w*0.09,y1-h*0.2,cx+s*w*0.42+w*0.09,y1],f=(0,150,205,180) if style=="effect" else fill)
    if style=="wire":
        # topology grid overlay clipped roughly to bbox
        for gx in range(int(x0),int(x1),64): d.line([(gx,y0),(gx,y1)],fill=(120,230,190,70),width=2)
        for gy in range(int(y0),int(y1),64): d.line([(x0,gy),(x1,gy)],fill=(120,230,190,70),width=2)
        for gx in range(int(x0),int(x1)-64,128):
            for gy in range(int(y0),int(y1)-64,128):
                d.line([(gx,gy+64),(gx+64,gy)],fill=(120,230,190,60),width=2)
    if style=="collision":
        d.rectangle([x0+14,y0+14,x1-14,y1-4],outline=RED+(255,),width=6)
        d.rectangle([cx-w*0.22,y0+h*0.3,cx+w*0.22,y1-4],outline=(255,180,60,255),width=5)
        d.line([(x0+14,y0+14),(x1-14,y1-4)],fill=RED+(120,),width=3)
        d.line([(x1-14,y0+14),(x0+14,y1-4)],fill=RED+(120,),width=3)

def shape_plan(d,shape,box):
    x0,y0,x1,y1=box; cx,cy=(x0+x1)/2,(y0+y1)/2; w,h=x1-x0,y1-y0
    if shape in ("ring","ringcorridor","coils"):
        d.rounded_rectangle([cx-w*0.07,y0+30,cx+w*0.07,y1-30],40,fill=PEARL+(255,),outline=LINE+(255,),width=4)
        glow_line(d,[(cx,y0+50),(cx,y1-50)],6)
        d.text((cx+60,cy-16),"环体投影(竖直圆环平面图为窄带)",font=F(26),fill=TXT)
        for s in (-1,1): d.ellipse([cx+s*w*0.22-46,cy-46,cx+s*w*0.22+46,cy+46],fill=BASALT+(255,),outline=LINE+(255,),width=4)
    elif shape in ("conduit","waterway","walkway","maglev","crane","fissure"):
        pts=[(x0+40,cy+h*0.22),(x0+w*0.3,cy-h*0.18),(x0+w*0.62,cy+h*0.14),(x1-40,cy-h*0.2)]
        d.line(pts,fill=PEARL+(255,),width=54,joint="curve")
        if shape=="fissure":
            for ww,a in [(20,90),(10,255)]: d.line(pts,fill=ORANGE+(a,),width=ww,joint="curve")
        else: d.line(pts,fill=CYAN+(255,),width=10,joint="curve")
        for i in range(6):
            t=i/5; px=x0+60+t*(w-120); py=cy+math.sin(t*9)*h*0.13
            d.ellipse([px-16,py-16,px+16,py+16],fill=BG+(255,),outline=LINE+(255,),width=4)
    elif shape in ("station","pump","node","fountain"):
        d.ellipse([cx-h*0.42,cy-h*0.42,cx+h*0.42,cy+h*0.42],fill=PEARL+(255,),outline=LINE+(255,),width=5)
        d.ellipse([cx-h*0.27,cy-h*0.27,cx+h*0.27,cy+h*0.27],outline=CYAN+(255,),width=7)
        for a in range(0,360,60):
            t=math.radians(a); d.line([(cx+math.cos(t)*h*0.42,cy+math.sin(t)*h*0.42),(cx+math.cos(t)*h*0.58,cy+math.sin(t)*h*0.58)],fill=CYAN+(255,),width=12)
    elif shape=="basalt":
        rnd=random.Random(7)
        for i in range(60):
            px=x0+rnd.uniform(0.05,0.95)*w; py=y0+rnd.uniform(0.08,0.92)*h; r=rnd.uniform(16,44)
            pts=[(px+math.cos(math.radians(a))*r,py+math.sin(math.radians(a))*r) for a in range(0,360,60)]
            d.polygon(pts,fill=BASALT+(255,),outline=LINE+(200,),width=3)
    elif shape=="waterfall":
        d.rectangle([x0+40,y0+40,x1-40,y0+h*0.34],fill=BASALT+(255,),outline=LINE+(255,),width=4)
        d.text((x0+70,y0+70),"崖顶蓄水 / 崖壁",font=F(28),fill=TXT)
        for i in range(5):
            px=x0+w*(0.14+i*0.18)
            d.polygon([(px-40,y0+h*0.34),(px+40,y0+h*0.34),(px+62,y1-90),(px-62,y1-90)],fill=(120,205,245,170),outline=CYAN+(255,),width=3)
            d.ellipse([px-84,y1-120,px+84,y1-40],fill=(0,170,220,190),outline=CYAN+(255,),width=3)
    elif shape=="platform":
        d.rectangle([x0+40,y0+40,x0+w*0.3,y1-40],fill=BASALT+(255,),outline=LINE+(255,),width=4)
        d.pieslice([x0+w*0.05,y0+60,x0+w*0.85,y1-60],-70,70,fill=PEARL+(255,),outline=LINE+(255,),width=5)
        d.arc([x0+w*0.12,y0+110,x0+w*0.78,y1-110],-70,70,fill=CYAN+(255,),width=7)
    else:  # tower/spire/beam/pillars
        d.ellipse([cx-h*0.34,cy-h*0.34,cx+h*0.34,cy+h*0.34],fill=PEARL+(255,),outline=LINE+(255,),width=5)
        d.ellipse([cx-h*0.18,cy-h*0.18,cx+h*0.18,cy+h*0.18],outline=CYAN+(255,),width=6)
        for a in range(0,360,45):
            t=math.radians(a); d.line([(cx,cy),(cx+math.cos(t)*h*0.34,cy+math.sin(t)*h*0.34)],fill=LINE+(170,),width=3)
    # north + grid labels
    d.line([(x1-70,y0+90),(x1-70,y0+30)],fill=TXT+(255,),width=5)
    d.polygon([(x1-84,y0+44),(x1-56,y0+44),(x1-70,y0+14)],fill=TXT+(255,))
    d.text((x1-86,y0+98),"北",font=F(26),fill=TXT)

def dim_h(d,xa,xb,y,label):
    d.line([(xa,y),(xb,y)],fill=(255,210,90,255),width=4)
    for xx in (xa,xb):
        d.line([(xx,y-16),(xx,y+16)],fill=(255,210,90,255),width=4)
    tw=d.textlength(label,font=F(30)); d.rectangle([(xa+xb)/2-tw/2-10,y-46,(xa+xb)/2+tw/2+10,y-6],fill=BG+(235,))
    d.text(((xa+xb)/2-tw/2,y-42),label,font=F(30),fill=(255,220,130,255))
def dim_v(d,x,ya,yb,label):
    d.line([(x,ya),(x,yb)],fill=(255,210,90,255),width=4)
    for yy in (ya,yb): d.line([(x-16,yy),(x+16,yy)],fill=(255,210,90,255),width=4)
    d.text((x+18,(ya+yb)/2-16),label,font=F(30),fill=(255,220,130,255))

def ground(d,y):
    d.line([(90,y),(W-90,y)],fill=MUT+(255,),width=4)
    for x in range(110,W-110,70): d.line([(x,y),(x-26,y+24)],fill=MUT+(150,),width=3)
    d.text((96,y+30),"谷底基准面 ±0.00",font=F(24),fill=MUT)

def save(img,path): img.convert("RGB").save(path,compress_level=1)

def diagrams(el,edir):
    eid,name,zone,cat,shape,dims,coord,yaw,mats,subs,desc=el
    L,Wd,Ht=dims; gdir=os.path.join(edir,"图"); os.makedirs(gdir,exist_ok=True)
    box=(430,250,1620,930); gy=930
    defs=[
     ("01-平面布局.png","平面布局",f"{eid} {name} · {zone}"),
     ("02-立面.png","立面",f"{eid} {name} · 正立面"),
     ("03-剖面.png","剖面",f"{eid} {name} · 纵剖面 A-A"),
     ("04-白膜示意.png","白膜示意",f"{eid} {name} · 白膜(无材质看形体)"),
     ("05-拓扑示意.png","拓扑示意",f"{eid} {name} · 拓扑布线示意(非真实网格)"),
     ("06-爆炸拆解.png","爆炸拆解",f"{eid} {name} · 子件爆炸拆解"),
     ("07-尺寸标注.png","尺寸标注",f"{eid} {name} · 尺寸标注(建议冻结值)"),
     ("08-LOD分档.png","LOD分档",f"{eid} {name} · LOD0-3 分档示意"),
     ("09-碰撞体.png","碰撞体",f"{eid} {name} · 碰撞体示意(非真实碰撞网格)"),
     ("10-UV展开示意.png","UV展开示意",f"{eid} {name} · UV展开示意(非真实UV)"),
     ("11-大区位置对照.png","大区位置对照",f"{eid} {name} · 在熔核裂谷大区中的位置"),
    ]
    for fn,kind,sub in defs:
        img,d=canvas(f"{eid} {name} — {kind}",sub+"  |  珍珠白流线+青蓝能量光轨+玄武岩裂谷")
        if kind=="平面布局":
            shape_plan(d,shape,(300,190,1750,980))
            dim_h(d,300,1750,1030,f"长 {L} m"); dim_v(d,1830,190,980,f"宽 {Wd} m")
        elif kind in ("立面","白膜示意","拓扑示意","碰撞体","尺寸标注","剖面"):
            style={"立面":"effect","白膜示意":"white","拓扑示意":"wire","碰撞体":"collision","尺寸标注":"effect","剖面":"white"}[kind]
            if kind=="拓扑示意": shape_elev(d,shape,box,"white")
            shape_elev(d,shape,box,style if kind!="拓扑示意" else "wire")
            ground(d,gy); person(d,300,gy,1.4); d.text((252,gy+8),"1.8m",font=F(22),fill=MUT)
            if kind=="剖面":
                cx=(box[0]+box[2])/2
                d.line([(cx,190),(cx,gy)],fill=(255,120,120,255),width=4)
                for yy in range(280,920,56): d.line([(cx,yy),(cx+120,yy+40)],fill=(255,160,90,170),width=4)
                d.text((cx+150,300),"剖切面 A-A\n内部结构/通道\n(示意)",font=F(28),fill=TXT)
                d.text((150,300),"A",font=F(44),fill=(255,120,120,255)); d.text((1860,300),"A",font=F(44),fill=(255,120,120,255))
            if kind=="尺寸标注":
                dim_h(d,box[0],box[2],990,f"{L} m"); dim_v(d,1700,box[1],gy,f"{Ht} m")
                dim_h(d,box[0],(box[0]+box[2])/2,180,f"{L/2:.0f} m")
            if kind=="碰撞体":
                d.text((150,300),"红框=主碰撞盒\n橙框=核心阻挡体\n步行区留净空≥2.4m\n(示意,非真实碰撞网格)",font=F(28),fill=TXT)
            if kind=="拓扑示意":
                d.text((150,300),"四边面为主\n曲面环向分段\n硬边加支撑环\n(示意,非真实网格)",font=F(28),fill=TXT)
        elif kind=="爆炸拆解":
            cx=1024
            for i,(sn,sd,sdim) in enumerate(subs):
                yy=250+i*185; ww=760-i*90
                d.rounded_rectangle([cx-ww/2,yy,cx+ww/2,yy+118],26,fill=PANEL+(255,),outline=CYAN+(255,),width=4)
                d.text((cx-ww/2+28,yy+18),f"S{i+1} {sn}",font=F(34),fill=TXT)
                d.text((cx-ww/2+28,yy+66),sdim,font=F(26),fill=MUT)
                if i<3: d.line([(cx,yy+118),(cx,yy+185)],fill=(255,210,90,255),width=5)
            d.text((150,300),"沿装配轴\n逐件拆开\n编号与子件\n文件夹对应",font=F(28),fill=TXT)
        elif kind=="LOD分档":
            budgets=face_budgets(el)
            for i in range(4):
                bx0=150+i*470; bx1=bx0+420
                d.rectangle([bx0,230,bx1,880],outline=MUT+(160,),width=3)
                shape_elev(d,shape,(bx0+40,300,bx1-40,800),"effect" if i<2 else "white")
                d.text((bx0+30,830),f"LOD{i}  {budgets[i]:,} 面",font=F(30),fill=TXT)
                d.text((bx0+30,255),["近景全细节","中景减分段","远景剪影","极远代理体"][i],font=F(24),fill=MUT)
        elif kind=="UV展开示意":
            rnd=random.Random(hash(eid)%9999)
            d.rectangle([420,220,1620,940],outline=CYAN+(255,),width=5)
            d.text((440,235),"UV 0-1 空间(示意)",font=F(28),fill=MUT)
            x,y=460,300
            for i,(sn,sd,sdim) in enumerate(subs*2):
                ww=rnd.randint(300,520); hh=rnd.randint(120,200)
                if x+ww>1580: x=460; y+=230
                if y+hh>920: break
                d.rectangle([x,y,x+ww,y+hh],fill=(30,70,95,255),outline=LINE+(255,),width=3)
                for gx in range(x,x+ww,56): d.line([(gx,y),(gx,y+hh)],fill=(120,230,190,80),width=2)
                for gy2 in range(y,y+hh,56): d.line([(x,gy2),(x+ww,gy2)],fill=(120,230,190,80),width=2)
                d.text((x+16,y+14),f"S{i%4+1} {sn}",font=F(26),fill=TXT)
                x+=ww+36
            d.text((150,300),"岛间留边\n≥8px@2K\n光轨带单独\nUV岛\n(示意)",font=F(28),fill=TXT)
        elif kind=="大区位置对照":
            # canyon schematic: valley along X, three layers
            d.polygon([(120,240),(1920,240),(1720,520),(320,520)],fill=(70,74,82,255),outline=MUT+(255,),width=3)
            d.text((150,265),"崖顶高原层",font=F(30),fill=TXT)
            d.polygon([(320,520),(1720,520),(1580,760),(460,760)],fill=(52,56,64,255),outline=MUT+(255,),width=3)
            d.text((490,545),"崖壁梯田层",font=F(30),fill=TXT)
            d.polygon([(460,760),(1580,760),(1500,990),(540,990)],fill=(36,40,48,255),outline=CYAN+(255,),width=3)
            d.text((570,785),"谷底层 · 导管主河/熔融裂隙/磁轨支线",font=F(28),fill=TXT)
            glow_line(d,[(560,905),(1480,905)],7)
            # ring marker at center
            d.ellipse([940,300,1100,460],outline=CYAN+(255,),width=9)
            d.text((965,470),"熔核环",font=F(26),fill=CYAN+(255,))
            # element marker from coord
            mx=1024+coord[0]*0.42; my=880-coord[2]*0.9-coord[1]*0.25
            mx=max(200,min(1850,mx)); my=max(270,min(960,my))
            d.ellipse([mx-26,my-26,mx+26,my+26],fill=(255,90,90,255),outline=(255,255,255,255),width=4)
            d.text((mx+36,my-18),f"{eid} {name}\n建议坐标 ({coord[0]},{coord[1]},{coord[2]})",font=F(28),fill=TXT)
            d.text((150,1010),"三层互通:谷底—崖壁梯田—崖顶高原 · 磁轨环线+跨谷桥+崖壁升降梯 · 无区域限制",font=F(26),fill=MUT)
        save(img,os.path.join(gdir,fn))

def face_budgets(el):
    L,Wd,Ht=el[5]; base=int(min(480000,max(18000,(L*Wd+Ht*120)*1.6)))
    return [base,int(base*0.45),int(base*0.16),int(base*0.04)]

# ---------- materials ----------
MAT_STYLE={
 "pearl":((238,242,245),"panel",0.32,False),"cyan":((10,60,80),"glow",0.25,True),
 "basalt":((42,44,50),"rock",0.92,False),"glass":((90,190,225),"panel",0.12,True),
 "darkmetal":((58,64,72),"panel",0.45,False),"water":((20,140,190),"wave",0.08,True),
 "lava":((40,22,18),"lava",0.7,True),
}
def material_set(el):
    eid=el[0]; mdir=os.path.join(ROOT,f"{eid}-{el[1]}","材质包"); os.makedirs(mdir,exist_ok=True)
    rows=[]
    for key,mname in el[8]:
        base,kind,rough,emis=MAT_STYLE[key]
        sub=os.path.join(mdir,mname); os.makedirs(sub,exist_ok=True)
        rnd=np.random.default_rng(abs(hash(eid+key))%99999)
        n=rnd.normal(0,7,(1024,1024,1))
        bc=np.clip(np.array(base)[None,None,:]+n,0,255).astype(np.uint8)
        img=Image.fromarray(bc); d=ImageDraw.Draw(img)
        if kind=="panel":
            for i in range(0,1025,170): d.line([(i,0),(i,1024)],fill=tuple(max(0,c-38) for c in base),width=4); d.line([(0,i),(1024,i)],fill=tuple(max(0,c-38) for c in base),width=4)
            for i in range(0,1025,170):
                for j in range(0,1025,170): d.ellipse([i+12,j+12,i+22,j+22],fill=tuple(max(0,c-60) for c in base))
        elif kind=="rock":
            r=random.Random(hash(eid+key)%9999)
            for _ in range(260):
                x,y=r.randint(0,1024),r.randint(0,1024); s=r.randint(24,110)
                pts=[(x+math.cos(a)*s*r.uniform(.5,1),y+math.sin(a)*s*r.uniform(.5,1)) for a in [i*math.pi/3 for i in range(6)]]
                g=r.randint(30,78); d.polygon(pts,fill=(g,g+2,g+8),outline=(22,24,28))
        elif kind in ("glow","wave","lava"):
            for k in range(7):
                y=90+k*140; pts=[(x,y+int(26*math.sin(x/140+k))) for x in range(0,1025,32)]
                col=(0,210,255) if kind!="lava" else (255,110,40)
                d.line(pts,fill=col,width=13 if kind=="glow" else 8)
        img.save(os.path.join(sub,f"{eid}-{key}-BaseColor.png"))
        # Normal: flat + pattern perturbation (procedural, not baked)
        nm=np.zeros((1024,1024,3),dtype=np.uint8); nm[:]=[128,128,255]
        nm[:,:,0]=np.clip(128+rnd.normal(0,14,(1024,1024)),0,255); nm[:,:,1]=np.clip(128+rnd.normal(0,14,(1024,1024)),0,255)
        Image.fromarray(nm).save(os.path.join(sub,f"{eid}-{key}-Normal.png"))
        rg=np.clip(rough*255+rnd.normal(0,16,(1024,1024)),0,255).astype(np.uint8)
        Image.fromarray(np.stack([rg]*3,-1)).save(os.path.join(sub,f"{eid}-{key}-Roughness.png"))
        em=Image.new("RGB",(1024,1024),(0,0,0))
        if emis:
            ed=ImageDraw.Draw(em)
            col=(0,210,255) if key!="lava" else (255,110,40)
            if kind=="panel":
                for i in range(85,1025,170): ed.line([(0,i),(1024,i)],fill=col,width=7)
            else:
                for k in range(7):
                    y=90+k*140; pts=[(x,y+int(26*math.sin(x/140+k))) for x in range(0,1025,32)]
                    ed.line(pts,fill=col,width=11)
        em.save(os.path.join(sub,f"{eid}-{key}-Emissive.png"))
        rows.append((mname,key,base,rough,emis))
    with open(os.path.join(mdir,"材质参数表.md"),"w",encoding="utf-8") as f:
        f.write(f"# {eid} {el[1]} 材质参数表\n\n> 材质贴图为**程序化生成(1024×1024),非烘焙**;正式生产须按真实UV重烘/重绘。\n\n")
        f.write("| 材质 | 通道文件 | BaseColor色值 | Roughness | Metallic | Emissive |\n|---|---|---|---|---|---|\n")
        for mname,key,base,rough,emis in rows:
            f.write(f"| {mname} | {eid}-{key}-BaseColor/Normal/Roughness/Emissive.png | #{base[0]:02X}{base[1]:02X}{base[2]:02X} | {rough} | {0.85 if key in('darkmetal','pearl') else 0.0} | {'青蓝 #00D2FF 强度3.0' if emis and key!='lava' else '橙红 #FF6E28 强度2.5' if emis else '无(黑)'} |\n")
        f.write("\n- 贴图平铺:建筑壳体 4m/平铺;光轨带沿走向拉伸,Emissive 用流动UV。\n- UE5:导入 sRGB(BaseColor/Emissive),Normal/Roughness 线性;压缩 BC7/BC5/BC4。\n")

# ---------- docs ----------
def docs(el,ai_notes):
    eid,name,zone,cat,shape,dims,coord,yaw,mats,subs,desc=el
    L,Wd,Ht=dims; edir=os.path.join(ROOT,f"{eid}-{name}"); b=face_budgets(el)
    ai = "\n".join(f"- {n}" for n in ai_notes.get(eid,[])) or "- 无AI效果图,形体以设计图01/03与本包工程图为准。"
    with open(os.path.join(edir,"参数卡.md"),"w",encoding="utf-8") as f:
        f.write(f"""# {eid} {name} 参数卡

- 编号:{eid}
- 分区:{zone}(熔核裂谷能源工业大区,三层互通:谷底—崖壁梯田—崖顶高原,无区域限制)
- 类别:{cat}
- 形体说明:{desc}
- 建议尺寸(冻结值):长 {L} m × 宽 {Wd} m × 高 {Ht} m
- 坐标朝向建议:大区原点=熔核环环心地面投影;本元素建议坐标 ({coord[0]}, {coord[1]}, {coord[2]}) m,偏航 {yaw}°(X沿裂谷走向,Y横谷,Z向上)
- 材质色值:{'; '.join(f'{m[1]}(见材质包/{m[1]})' for m in mats)};珍珠白 #EEF2F5 / 青蓝光轨 #00D2FF / 玄武岩 #2A2C32
- 面数预算:LOD0 {b[0]:,} / LOD1 {b[1]:,} / LOD2 {b[2]:,} / LOD3 {b[3]:,} 面
- 碰撞:主碰撞盒包络本元素,步行可达面单独做简单碰撞,净空≥2.4m;碰撞图为示意,非真实碰撞网格
- 命名:SM_R2_{eid}_{name};材质 MI_R2_{eid}_<材质>;贴图 T_R2_{eid}_<材质>_<通道>
- UE5导入:单位米,原点在元素地面中心;Nanite 开启(地貌/岩体),光轨材质 Emissive+流动UV;LOD 按距离 80/220/600m 切换
- AI效果图:
{ai}
- 如实标注:本包工程图为程序绘制示意;拓扑/UV/碰撞/LOD为示意非真实网格导出;材质为程序化生成非烘焙;尺寸坐标为建议冻结值,正式建模须按真实网格回填。
""")
    steps=[]
    steps.append(f"新建场景,单位设为米,原点设在大区原点(熔核环环心地面投影)。完成判定:场景单位显示 m。")
    steps.append(f"按建议坐标 ({coord[0]}, {coord[1]}, {coord[2]}) 放置 {eid} 空物体,偏航 {yaw}°。完成判定:空物体坐标与参数卡一致。")
    steps.append(f"拉出包络盒 {L}×{Wd}×{Ht} m 作尺寸参照,命名 REF_{eid}。完成判定:包络盒三边与参数卡一致。")
    for i,(sn,sd,sdim) in enumerate(subs):
        steps.append(f"建子件 S{i+1}「{sn}」:{sd},尺寸 {sdim}。先做大形剪影,对照 图/02-立面 与 子件/S{i+1}-{sn}/子件图。完成判定:剪影与立面图一致,尺寸误差≤1%。")
        steps.append(f"给 S{i+1} 分UV:光轨/发光带单独UV岛,岛间留边≥8px@2K。完成判定:UV检查图无拉伸红区。")
        steps.append(f"给 S{i+1} 赋材质(见材质包/材质参数表.md),光轨带 Emissive 青蓝 #00D2FF 强度3.0。完成判定:预览中光轨连续不断。")
    steps.append(f"组装全部子件,对照 图/06-爆炸拆解 编号顺序落位。完成判定:子件无穿插,接缝≤0.05m。")
    steps.append(f"做 LOD1/2/3:面数分别压到 {b[1]:,}/{b[2]:,}/{b[3]:,} 面以内,保剪影。完成判定:各档面数达标,远观剪影不变。")
    steps.append("做碰撞:主碰撞盒+步行面简单碰撞,步行净空≥2.4m。完成判定:角色胶囊可通行预定路线,不穿模。")
    steps.append(f"命名 SM_R2_{eid}_{name} 导出 FBX(米, Y-up 转 Z-up 按UE5设置),导入UE5放建议坐标。完成判定:UE5中尺寸/朝向与参数卡一致。")
    steps.append("验收:对照设计图01/03与本包 图/00~11 逐项核对,1.8m人物比例尺站位检查。完成判定:验收清单全勾。")
    with open(os.path.join(edir,"照书施工步骤.md"),"w",encoding="utf-8") as f:
        f.write(f"# {eid} {name} 照书施工步骤\n\n> 一步一动作,照编号做;尺寸为建议冻结值。拓扑/UV图为示意,布线按本步骤文字执行。\n\n")
        for i,s in enumerate(steps,1): f.write(f"{i}. {s}\n")
    with open(os.path.join(edir,"边角规格.md"),"w",encoding="utf-8") as f:
        f.write(f"""# {eid} {name} 边角规格

> 如实标注:拓扑/UV/碰撞/LOD图均为**程序示意,非真实网格导出**;材质贴图为**程序化生成,非烘焙**。正式生产须以真实网格回填后重新导出。

- 拓扑:四边面为主,曲面环向分段(大曲面≥64段),硬边加支撑环,三角面只允许出现在不可见面。
- UV:0-1空间,岛间留边≥8px@2K;光轨带沿走向单独UV岛配流动UV;光照UV单独通道,岛间留边≥4px。
- LOD:LOD0 {b[0]:,} / LOD1 {b[1]:,} / LOD2 {b[2]:,} / LOD3 {b[3]:,} 面;切换距离 80/220/600m;远景保剪影与光轨。
- 碰撞:主碰撞盒+步行面简单碰撞;可步行面坡度≤35°;净空≥2.4m;栏板碰撞高1.2m。
- 灯光:青蓝光轨 Emissive 为主光源视觉,夜间补 RectLight 沿光轨走向;熔融/地热处橙红点光,强度随脉冲呼吸。
- 粒子:能量流/蒸汽/水雾按元素类型配置(束流粒子下行、蒸汽口周期喷涌、瀑布水雾),粒子数单元素≤4000。
- 音效:能量嗡鸣低频底噪+水声/蒸汽声按距离衰减,衰减半径 60-180m(按元素尺度)。
- 性能:单元素 DrawCall ≤12;贴图 2K 为主(本包程序贴图1024为占位);Nanite 用于岩体/大构筑物。
- 验收:尺寸误差≤1%;剪影对设计图;光轨连续;步行路线贯通三层互通;无现代元素;无人物/HUD(用户自理)。
""")
    # subparts
    for i,(sn,sd,sdim) in enumerate(subs):
        sdir=os.path.join(edir,"子件",f"S{i+1}-{sn}"); os.makedirs(sdir,exist_ok=True)
        with open(os.path.join(sdir,"子件说明.md"),"w",encoding="utf-8") as f:
            f.write(f"# {eid} 子件 S{i+1} {sn}\n\n- 所属元素:{eid} {name}({zone})\n- 说明:{sd}\n- 尺寸:{sdim}\n- 材质:{mats[i%len(mats)][1]}(见 ../../材质包/)\n- 装配顺序:第 {i+1} 件(对照 图/06-爆炸拆解)\n- 如实标注:子件图为程序示意,非真实网格渲染。\n")
        img,d=canvas(f"{eid} S{i+1} {sn}",f"{eid} {name} 子件 · {sdim}")
        shape_elev(d,shape,(560,300,1490,900),"effect")
        # highlight band per subpart index
        yy=300+i*150; d.rectangle([520,yy,1530,yy+140],outline=(255,210,90,255),width=6)
        d.text((540,yy+16),f"S{i+1} {sn} 位置示意",font=F(30),fill=(255,220,130,255))
        ground(d,900); person(d,330,900,1.3)
        save(img,os.path.join(sdir,f"S{i+1}-{sn}-子件图.png"))

def main():
    ai_notes={}
    src_dir=os.path.expanduser("~/workspace/imagine_media")
    for src,(eid,fn,note) in AI_MAP.items():
        el=[e for e in E if e[0]==eid][0]
        gdir=os.path.join(ROOT,f"{eid}-{el[1]}","图"); os.makedirs(gdir,exist_ok=True)
        sp=os.path.join(src_dir,src)
        if os.path.exists(sp):
            shutil.copyfile(sp,os.path.join(gdir,fn)); ai_notes.setdefault(eid,[]).append(f"图/{fn} — {note}")
        else:
            ai_notes.setdefault(eid,[]).append(f"(缺失){fn} 源图不存在:{src}")
    import sys
    want=set(sys.argv[1:])
    for el in [e for e in E if not want or e[0] in want]:
        edir=os.path.join(ROOT,f"{el[0]}-{el[1]}"); os.makedirs(edir,exist_ok=True)
        diagrams(el,edir); material_set(el); docs(el,ai_notes)
        print("done",el[0],el[1])
    # counts
    ne=nf=ng=nm=0
    for e in E:
        edir=os.path.join(ROOT,f"{e[0]}-{e[1]}")
        if os.path.isdir(edir): ne+=1
        for r,ds,fs in os.walk(edir):
            nf+=len(fs)
            for fn in fs:
                if fn.lower().endswith((".png",".webp",".jpg")): ng+=1
                if any(c in fn for c in ("BaseColor","Normal","Roughness","Emissive")): nm+=1
    print(f"元素={ne} 文件={nf} 图={ng} 材质通道={nm}")

if __name__=="__main__": main()
