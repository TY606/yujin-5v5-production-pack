#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《余烬》星球第二大区 熔核裂谷能源工业大区 工程包 批次C
D05崖顶高原居住区 F041-F050 + D06跨谷交通网 F051-F060，共20元素。
每元素: 参数卡/照书施工步骤/边角规格 + 图11张PIL程序工程图 + 子件4 + 材质包2材质x4通道1024程序化。
如实标注: 拓扑/UV/LOD/碰撞为程序示意非真实网格导出; 材质为程序化非烘焙; 尺寸坐标为建议冻结值。
无人物/HUD/现代元素; 珍珠白+青蓝光轨+玄武岩裂谷; 三层互通无限制。
"""
import os, math, shutil, hashlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.expanduser("~/workspace/proactivity/planet-region2-engineering/03-元素层")
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
FONTB = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
def F(s, b=False):
    try: return ImageFont.truetype(FONTB if b else FONT, s)
    except Exception: return ImageFont.load_default()

# code,name,zone,shape,L,W,H,func,subs,mats,pos,link
E = [
("F041","环形电站","D05崖顶高原居住区","ring",180,180,28,"崖顶环形地热电站:同心环厂房+中央青蓝能量池,向高原居住区与磁轨环线供电,池边环廊可步行绕行一圈",
 ["外环厂房环","中央能量池","环廊与检修桥","四座冷却塔"], ["珍珠白环形厂房壳","青蓝能量池液面"], (0.72,0.30),"F043环线磁轨高原段/F049冷却池"),
("F042","高原尖塔群","D05崖顶高原居住区","spire",220,140,165,"7座珍珠白弧刃尖塔居住群,竖向青蓝光缝,塔基弧形裙楼互通,最高塔165m为高原地标",
 ["弧刃主塔","次塔群","塔基裙楼","竖向光缝"], ["珍珠白弧刃塔身","深蓝玻璃幕墙"], (0.82,0.18),"F044居住弧形楼群/F045观景台"),
("F043","环线磁轨高原段","D05崖顶高原居住区","track_arc",640,14,9,"磁轨环线沿崖顶高原弧段,双线高架,连接电站/尖塔/枢纽,桥下步行道互通",
 ["双线磁轨梁","Y形支墩","青蓝导向光带","检修步道"], ["珍珠白磁轨梁","青蓝导向光带"], (0.62,0.24),"F055磁轨环线主线/F058交通枢纽站"),
("F044","居住弧形楼群","D05崖顶高原居住区","arc_bld",260,90,42,"5栋弧形退台居住楼沿崖缘排布,层层退台露台面朝裂谷,楼间连廊与地面街道互通",
 ["弧形主楼","退台露台","楼间连廊","底层商业弧廊"], ["珍珠白退台楼体","暖光居住窗带"], (0.76,0.42),"F042尖塔群/F047绿化带"),
("F045","高原观景台","D05崖顶高原居住区","terrace",70,46,12,"悬挑崖缘的三层观景台,弧形挑台+玻璃栏板,俯瞰裂谷与熔核环,坡道无台阶互通",
 ["悬挑挑台","玻璃栏板","弧形坡道","遮阳弧棚"], ["珍珠白挑台","青蓝玻璃栏板"], (0.58,0.38),"F044楼群/F051步行桥"),
("F046","跨区航线停泊坪","D05崖顶高原居住区","pad",150,110,16,"跨区航线停泊坪:3个圆形停泊位+弧形候乘厅,接第一大区方向航线,坪下货运层互通",
 ["圆形停泊位","候乘弧厅","引导光圈","货运升降台"], ["玄武岩停泊坪面","青蓝引导光圈"], (0.90,0.34),"F057空中航线光带/F060大区入口门"),
("F047","高原绿化带","D05崖顶高原居住区","green",300,36,6,"沿崖缘的带状绿化:耐旱针叶林带+弧形步道+雾化灌溉环,分隔居住区与崖缘",
 ["针叶林带","弧形步道","雾化灌溉环","观景小节点"], ["高原针叶绿植","玄武岩步道面"], (0.66,0.50),"F044楼群/F045观景台"),
("F048","能源学院穹顶","D05崖顶高原居住区","dome",120,120,48,"半球玻璃穹顶学院:穹顶下环形教学楼+中央能量演示柱,穹顶肋骨青蓝光轨",
 ["玻璃穹顶","穹顶肋骨","环形教学楼","能量演示柱"], ["青蓝玻璃穹顶","珍珠白环形楼体"], (0.86,0.52),"F041环形电站/F042尖塔群"),
("F049","高原水塔与冷却池","D05崖顶高原居住区","watertower",90,70,58,"双水塔+阶梯冷却池:地热冷却水循环,池面蒸汽,检修环廊绕池互通",
 ["双水塔","阶梯冷却池","输水光管","检修环廊"], ["珍珠白水塔壳","冷却池水面"], (0.70,0.60),"F041环形电站冷却回路"),
("F050","崖顶警戒信标阵列","D05崖顶高原居住区","beacon",240,30,36,"沿崖顶一线9座警戒信标塔,青蓝扫描光束扇面覆盖裂谷,塔基步道串联",
 ["信标塔身","扫描光束头","塔基机房","串联步道"], ["珍珠白信标塔","青蓝扫描光束"], (0.52,0.30),"F057空中航线光带"),
("F051","跨谷步行桥","D06跨谷交通网","ped_bridge",420,10,8,"跨谷步行桥:珍珠白弧形桥面+Y形桥墩,青蓝扶手光带,两端接崖顶与梯田层步道",
 ["弧形桥面","Y形桥墩","青蓝扶手光带","两端桥头广场"], ["珍珠白桥面","青蓝扶手光带"], (0.44,0.44),"F045观景台/崖壁梯田层"),
("F052","跨谷磁轨桥","D06跨谷交通网","mag_bridge",520,16,14,"跨谷磁轨桥:双线磁轨直跨裂谷,下弦弧拱承重,列车与步行检修道分层",
 ["双线磁轨梁","下弦弧拱","吊杆阵列","检修道"], ["珍珠白磁轨桥体","青蓝磁轨导向面"], (0.40,0.56),"F055环线主线/F058枢纽站"),
("F053","跨谷货运桥","D06跨谷交通网","freight_bridge",460,22,18,"跨谷货运桥:宽桥面双向货运吊舱轨道+中央货运带,两端接工业梯田与高原仓储",
 ["宽幅桥面","货运吊舱轨","中央货运带","两端装卸台"], ["玄武岩货运桥面","珍珠白桥体结构"], (0.36,0.68),"崖壁梯田工业区/F046停泊坪货运层"),
("F054","崖壁升降梯系统","D06跨谷交通网","elevator",60,24,180,"崖壁升降梯:3座玻璃升降井贴崖壁,连通谷底-梯田-崖顶三层,每层停靠平台互通",
 ["玻璃升降井","升降舱","三层停靠平台","崖壁锚固架"], ["青蓝玻璃升降井","珍珠白锚固架"], (0.48,0.62),"三层互通主节点"),
("F055","磁轨环线主线","D06跨谷交通网","mag_main",900,14,10,"磁轨环线主线:绕裂谷一圈的双线环线,串联电站/枢纽/跨谷桥,高架与贴崖段交替",
 ["环线双轨梁","贴崖段支架","车站接口段","导向光带"], ["珍珠白环线梁体","青蓝导向光带"], (0.50,0.50),"F043高原段/F052跨谷磁轨桥/F058枢纽"),
("F056","磁轨列车(能源版)","D06跨谷交通网","train",96,4,5,"能源版磁轨列车:4节编组珍珠白流线车体,青蓝光带,无轮悬浮,全景窗带",
 ["流线头车","中间车厢","悬浮裙板","全景窗带"], ["珍珠白车体壳","深蓝全景窗带"], (0.56,0.46),"运行于F055环线/F052跨谷桥"),
("F057","空中航线光带","D06跨谷交通网","lightband",800,60,120,"空中航线光带:青蓝光带束在空中标示跨区航线走廊,信标节点悬浮,无实体遮挡",
 ["主光带束","航线信标节点","分叉光带","地面投影带"], ["青蓝航线光带","信标节点壳体"], (0.64,0.14),"F046停泊坪/F060入口门"),
("F058","交通枢纽站","D06跨谷交通网","hub",200,130,36,"交通枢纽站:环形站厅+4条磁轨进出线+步行/升降梯换乘层,三层换乘互通",
 ["环形站厅","磁轨站台层","换乘连廊","站顶光环"], ["珍珠白环形站厅","青蓝站顶光环"], (0.60,0.66),"F055环线/F054升降梯/F051步行桥"),
("F059","桥墩与锚固结构","D06跨谷交通网","pier",40,30,90,"跨谷桥通用桥墩与崖壁锚固: Y形墩身+锚固靴+检修爬梯,适用于F051-F053",
 ["Y形墩身","锚固靴","检修爬梯","墩顶支座"], ["珍珠白墩身","玄武岩锚固基座"], (0.42,0.50),"F051/F052/F053共用结构"),
("F060","大区入口门与接第一大区通道","D06跨谷交通网","gate",160,40,72,"大区入口门:双弧刃门塔+青蓝光幕门洞,后接通往第一大区的磁轨/步行通道",
 ["双弧刃门塔","青蓝光幕门洞","通道廊桥","门前广场"], ["珍珠白弧刃门塔","青蓝光幕"], (0.94,0.58),"接第一大区通道/F046停泊坪"),
]
AI = {
 "F041":"~/workspace/imagine_media/media-generation-use-the-first-image-only-as-st-0-e9d1c63b-71ba-42e6-ad3a-cdc1b51377aa.webp",
 "F051":"~/workspace/imagine_media/media-generation-use-the-first-image-only-as-st-0-2bbd22cc-5c95-4c17-93db-5b4ccbaae401.webp",
 "F056":"~/workspace/imagine_media/media-generation-use-the-first-image-only-as-st-0-596f2976-5f5b-4499-ae44-6e268a51bc3d.webp",
 "F042":"~/workspace/imagine_media/media-generation-use-the-first-image-only-as-st-0-7bc04f9f-a7c2-4a5f-837e-d65e82224b63.webp",
}
PEARL=(238,240,242); CYAN=(64,200,255); BASALT=(52,50,54); INK=(30,34,40); GLASS=(40,90,130)

def canvas(title, sub):
    im=Image.new("RGB",(1280,860),(246,247,248)); d=ImageDraw.Draw(im)
    for x in range(0,1280,64): d.line([(x,90),(x,790)],fill=(225,228,232))
    for y in range(90,800,64): d.line([(0,y),(1280,y)],fill=(225,228,232))
    d.rectangle([0,0,1280,86],fill=(24,30,38))
    d.text((28,16),title,font=F(30,True),fill=(255,255,255))
    d.text((28,52),sub,font=F(19),fill=(170,220,245))
    d.rectangle([0,796,1280,860],fill=(235,237,240))
    d.text((28,808),"珍珠白+青蓝光轨+玄武岩裂谷 | 三层互通无限制 | 无人物/HUD/现代元素 | 拓扑/UV/LOD/碰撞为程序示意,非真实网格导出",font=F(18),fill=INK)
    d.text((28,834),"比例尺:图中标尺段=10m(建议冻结值) | 1.8m参照杆见右下",font=F(16),fill=(90,96,104))
    # scale bar + 1.8m ref
    d.rectangle([980,818,1080,828],fill=INK); d.text((1090,812),"10m",font=F(17),fill=INK)
    d.line([(1220,828),(1220,800)],fill=(200,60,60),width=4); d.text((1160,800),"1.8m",font=F(15),fill=(200,60,60))
    return im,d

def cliff(d, y=640):
    pts=[(0,y),(180,y-14),(340,y+8),(520,y-10),(700,y+16),(900,y-6),(1100,y+10),(1280,y-4),(1280,796),(0,796)]
    d.polygon(pts,fill=(74,70,72))
    for i in range(26):
        x=30+i*49; d.line([(x,y+18),(x-14,y+120)],fill=(52,50,54),width=3)
    d.text((36,y+128),"玄武岩崖壁/裂谷",font=F(17),fill=(220,220,220))

def blade(d,cx,base,h,w,fill,outline=INK):
    pts=[]
    for t in [i/20 for i in range(21)]:
        pts.append((cx-w/2*(1-t)**0.7+18*t*t, base-h*t))
    for t in [i/20 for i in range(20,-1,-1)]:
        pts.append((cx+w/2*(1-t)**0.7+18*t*t, base-h*t))
    d.polygon(pts,fill=fill,outline=outline)
    d.line([(cx+6,base-8),(cx+20,base-h+16)],fill=CYAN,width=4)

def draw_shape(d,shape,box,style="elev"):
    x0,y0,x1,y1=box; cx=(x0+x1)/2; base=y1; w=x1-x0; h=y1-y0
    fill = (255,255,255) if style=="white" else PEARL
    if style=="topo": fill=(235,240,245)
    if style=="collision": fill=(255,225,225)
    plan = style=="plan"
    if shape=="ring":
        if plan:
            for r in [0.46,0.36,0.24]:
                d.ellipse([cx-w*r,base-h/2-w*r*0.62,cx+w*r,base-h/2+w*r*0.62],outline=INK,width=4,fill=fill if r>0.3 else None)
            d.ellipse([cx-w*0.20,base-h/2-w*0.124,cx+w*0.20,base-h/2+w*0.124],fill=CYAN)
            for a in range(0,360,45):
                d.line([(cx,base-h/2),(cx+w*0.46*math.cos(math.radians(a)),base-h/2+w*0.285*math.sin(math.radians(a)))],fill=(150,160,170),width=2)
        else:
            d.ellipse([x0,base-h*0.42,x1,base],fill=fill,outline=INK,width=4)
            d.ellipse([x0+w*0.14,base-h*0.52,x1-w*0.14,base-h*0.10],fill=(225,232,238),outline=INK,width=3)
            d.ellipse([cx-w*0.20,base-h*0.46,cx+w*0.20,base-h*0.16],fill=CYAN,outline=INK,width=3)
            for dx in [-0.38,-0.13,0.13,0.38]:
                tx=cx+w*dx; d.polygon([(tx-22,base-h*0.30),(tx+22,base-h*0.30),(tx+14,base-h*0.72),(tx-14,base-h*0.72)],fill=fill,outline=INK)
                d.ellipse([tx-14,base-h*0.78,tx+14,base-h*0.66],fill=(240,248,255),outline=CYAN,width=3)
    elif shape=="spire":
        if plan:
            for i,dx in enumerate([-0.36,-0.22,-0.08,0.06,0.20,0.33]):
                d.ellipse([cx+w*dx-34,base-h/2-26+i%2*36,cx+w*dx+34,base-h/2+26+i%2*36],fill=fill,outline=INK,width=3)
            d.arc([x0,base-h*0.72,x1,base-h*0.05],0,180,fill=CYAN,width=6)
        else:
            for dx,hh,ww in [(-0.38,0.55,64),(-0.24,0.78,78),(-0.08,1.0,92),(0.10,0.86,84),(0.26,0.66,70),(0.40,0.48,56)]:
                blade(d,cx+w*dx,base,h*hh,ww,fill)
            d.rectangle([x0,base-46,x1,base],fill=(225,232,238),outline=INK)
    elif shape in ("track_arc","mag_main"):
        if plan:
            for r in [0.30,0.40]:
                d.arc([cx-w*r,base-h/2-w*r*0.55,cx+w*r,base-h/2+w*r*0.55],200,520,fill=INK,width=5)
                d.arc([cx-w*r,base-h/2-w*r*0.55,cx+w*r,base-h/2+w*r*0.55],200,520,fill=CYAN,width=2)
            for a in range(210,520,38):
                px=cx+w*0.35*math.cos(math.radians(a)); py=base-h/2+w*0.19*math.sin(math.radians(a))
                d.ellipse([px-9,py-9,px+9,py+9],fill=fill,outline=INK,width=3)
        else:
            pts=[(x0+i*w/40, base-h*0.45-70*math.sin(i/40*math.pi)) for i in range(41)]
            d.line(pts,fill=INK,width=16); d.line(pts,fill=fill,width=11); d.line([(x,y-8) for x,y in pts],fill=CYAN,width=4)
            for i in range(1,8):
                px,py=pts[i*5]; d.line([(px,py),(px-26,base),(px,py),(px+26,base)],fill=INK,width=6)
    elif shape=="arc_bld":
        if plan:
            for i in range(5):
                d.arc([x0+i*26,base-h*0.78+i*18,x1-i*26,base-h*0.02+i*10],180,360,fill=INK,width=14)
                d.arc([x0+i*26,base-h*0.78+i*18,x1-i*26,base-h*0.02+i*10],180,360,fill=CYAN,width=3)
        else:
            for i in range(5):
                bx=x0+30+i*(w-60)/5; bh=h*(0.45+0.13*((i*2)%3))
                d.rounded_rectangle([bx,base-bh,bx+(w-60)/5-16,base],18,fill=fill,outline=INK,width=3)
                for r in range(4): d.line([(bx+10,base-bh+26+r*34),(bx+(w-60)/5-26,base-bh+26+r*34)],fill=(255,190,110),width=5)
    elif shape=="terrace":
        if plan:
            d.pieslice([x0,base-h*0.95,x1,base+h*0.25],180,360,fill=fill,outline=INK,width=4)
            for r in [0.18,0.30,0.42]: d.arc([cx-w*r,base-h*0.55-w*r*0.5,cx+w*r,base-h*0.55+w*r*0.5],180,360,fill=CYAN,width=4)
        else:
            for i in range(3):
                d.polygon([(x0+40+i*36,base-40-i*52),(x1-40-i*36,base-40-i*52),(x1-90-i*36,base-72-i*52),(x0+90+i*36,base-72-i*52)],fill=fill,outline=INK)
                d.line([(x0+90+i*36,base-72-i*52),(x1-90-i*36,base-72-i*52)],fill=CYAN,width=5)
            d.line([(cx,base-40),(cx,base)],fill=INK,width=10)
    elif shape=="pad":
        if plan:
            d.rounded_rectangle([x0,base-h*0.82,x1,base-h*0.08],40,fill=(90,88,92),outline=INK,width=4)
            for dx in [-0.30,0,0.30]:
                d.ellipse([cx+w*dx-72,base-h*0.62,cx+w*dx+72,base-h*0.20],outline=CYAN,width=7)
                d.ellipse([cx+w*dx-14,base-h*0.47,cx+w*dx+14,base-h*0.35],fill=CYAN)
        else:
            d.polygon([(x0,base-70),(x1,base-70),(x1-60,base),(x0+60,base)],fill=(90,88,92),outline=INK)
            d.arc([cx-w*0.30,base-h*0.78,cx+w*0.30,base-40],180,360,fill=INK,width=8)
            for dx in [-0.30,0,0.30]: d.ellipse([cx+w*dx-58,base-88,cx+w*dx+58,base-58],outline=CYAN,width=6)
    elif shape=="green":
        if plan:
            d.rounded_rectangle([x0,base-h*0.66,x1,base-h*0.24],60,fill=(62,110,72),outline=INK,width=3)
            pts=[(x0+i*w/40,base-h*0.45+34*math.sin(i/40*math.pi*2)) for i in range(41)]
            d.line(pts,fill=(210,205,195),width=14)
            for i in range(24):
                px=x0+30+i*(w-60)/24; py=base-h*0.45+( -52 if i%2 else 52)
                d.polygon([(px,py-30),(px-16,py+18),(px+16,py+18)],fill=(38,84,52),outline=INK)
        else:
            d.rectangle([x0,base-26,x1,base],fill=(62,110,72),outline=INK)
            for i in range(16):
                px=x0+34+i*(w-68)/16; hh=70+((i*37)%70)
                d.polygon([(px,base-26-hh),(px-24,base-26),(px+24,base-26)],fill=(38,84,52),outline=INK)
            pts=[(x0+i*w/40,base-96-26*math.sin(i/40*math.pi*3)) for i in range(41)]
            d.line(pts,fill=CYAN,width=3)
    elif shape=="dome":
        if plan:
            for r in [0.44,0.34,0.22]: d.ellipse([cx-w*r,base-h/2-w*r*0.62,cx+w*r,base-h/2+w*r*0.62],outline=INK,width=4)
            for a in range(0,360,30): d.line([(cx,base-h/2),(cx+w*0.44*math.cos(math.radians(a)),base-h/2+w*0.27*math.sin(math.radians(a)))],fill=CYAN,width=3)
            d.ellipse([cx-26,base-h/2-26,cx+26,base-h/2+26],fill=CYAN)
        else:
            d.pieslice([cx-w*0.42,base-h*0.96,cx+w*0.42,base+h*0.10],180,360,fill=(170,220,245) if style=="elev" else fill,outline=INK,width=4)
            for dx in [-0.30,-0.15,0,0.15,0.30]:
                d.arc([cx-w*0.42+abs(dx)*w*0.5,base-h*0.96,cx+w*0.42-abs(dx)*w*0.5,base+h*0.10],180,360,fill=CYAN,width=4)
            d.rectangle([cx-w*0.34,base-72,cx+w*0.34,base],fill=fill,outline=INK,width=3)
            d.line([(cx,base-72),(cx,base-h*0.62)],fill=CYAN,width=8)
    elif shape=="watertower":
        if plan:
            for dx in [-0.26,0.02]: d.ellipse([cx+w*dx-52,base-h*0.72,cx+w*dx+52,base-h*0.30],fill=fill,outline=INK,width=4)
            for i in range(3): d.rectangle([cx+w*0.18,base-h*0.72+i*52,cx+w*0.44,base-h*0.72+i*52+40],fill=CYAN,outline=INK)
        else:
            for dx,hh in [(-0.26,0.92),(0.02,0.72)]:
                tx=cx+w*dx
                d.polygon([(tx-40,base),(tx+40,base),(tx+26,base-h*hh),(tx-26,base-h*hh)],fill=fill,outline=INK)
                d.ellipse([tx-44,base-h*hh-26,tx+44,base-h*hh+22],fill=fill,outline=INK,width=3)
                d.line([(tx,base-20),(tx,base-h*hh)],fill=CYAN,width=5)
            for i in range(3):
                d.rectangle([cx+w*0.16,base-44-i*40,cx+w*0.46,base-12-i*40],fill=(150,215,245),outline=INK)
    elif shape=="beacon":
        if plan:
            d.line([(x0,base-h/2),(x1,base-h/2)],fill=INK,width=5)
            for i in range(9):
                px=x0+40+i*(w-80)/8; d.ellipse([px-20,base-h/2-20,px+20,base-h/2+20],fill=fill,outline=INK,width=3)
                d.pieslice([px-86,base-h/2-86,px+86,base-h/2+86],300,420,fill=(180,235,255))
        else:
            for i in range(9):
                px=x0+44+i*(w-88)/8; hh=h*(0.55+0.07*(i%3))
                blade(d,px,base,hh,34,fill)
                d.line([(px+14,base-hh+8),(px+120,base-hh-44)],fill=CYAN,width=3)
    elif shape in ("ped_bridge","mag_bridge","freight_bridge"):
        bw={"ped_bridge":13,"mag_bridge":20,"freight_bridge":30}[shape]
        if plan:
            d.rectangle([x0,base-h/2-bw*2,x1,base-h/2+bw*2],fill=fill,outline=INK,width=4)
            d.line([(x0,base-h/2-bw*2),(x1,base-h/2-bw*2)],fill=CYAN,width=5)
            d.line([(x0,base-h/2+bw*2),(x1,base-h/2+bw*2)],fill=CYAN,width=5)
            if shape!="ped_bridge": d.line([(x0,base-h/2),(x1,base-h/2)],fill=INK,width=6)
            for i in range(1,6): d.line([(x0+i*w/6,base-h/2-bw*2),(x0+i*w/6,base-h/2+bw*2)],fill=(160,168,176),width=2)
        else:
            pts=[(x0+i*w/48, base-h*0.62-44*math.sin(i/48*math.pi)) for i in range(49)]
            d.line(pts,fill=INK,width=bw+7); d.line(pts,fill=fill,width=bw)
            d.line([(x,y-bw//2-4) for x,y in pts],fill=CYAN,width=4)
            if shape=="mag_bridge":
                arc=[(x0+i*w/48, base-h*0.18-150*math.sin(i/48*math.pi)) for i in range(49)]
                d.line(arc,fill=INK,width=10)
                for i in range(4,48,6): d.line([pts[i],arc[i]],fill=(120,128,136),width=3)
            elif shape=="freight_bridge":
                for i in range(6):
                    px=x0+w*(0.14+i*0.145); d.rounded_rectangle([px-38,base-h*0.62-92,px+38,base-h*0.62-34],10,fill=(225,232,238),outline=INK,width=3)
                    d.line([(px,base-h*0.62-34),(px,base-h*0.62-6)],fill=INK,width=5)
            for fx in [0.24,0.5,0.76]:
                px=x0+w*fx; py=base-h*0.62-44*math.sin(fx*math.pi)
                d.line([(px,py),(px-42,base),(px,py),(px+42,base)],fill=INK,width=9)
    elif shape=="elevator":
        if plan:
            d.rectangle([cx-w*0.36,base-h*0.72,cx+w*0.36,base-h*0.20],fill=(90,88,92),outline=INK)
            for dx in [-0.22,0,0.22]: d.ellipse([cx+w*dx-42,base-h*0.60,cx+w*dx+42,base-h*0.32],fill=(170,220,245),outline=INK,width=4)
        else:
            d.polygon([(x0,base),(x0+w*0.30,base),(x0+w*0.22,y0),(x0,y0)],fill=BASALT)
            for i,dx in enumerate([0.42,0.60,0.78]):
                tx=x0+w*dx
                d.rounded_rectangle([tx-30,y0+18,tx+30,base],14,fill=(170,220,245) if style=="elev" else fill,outline=INK,width=4)
                cy=base-h*(0.25+0.24*i); d.rounded_rectangle([tx-24,cy-34,tx+24,cy+34],8,fill=fill,outline=CYAN,width=4)
            for fy in [0.06,0.48,0.90]:
                py=base-h*fy; d.rectangle([x0+w*0.28,py-10,x1,py+10],fill=fill,outline=INK)
    elif shape=="train":
        if plan:
            d.rounded_rectangle([x0,base-h/2-52,x1,base-h/2+52],52,fill=fill,outline=INK,width=4)
            for i in range(1,4): d.line([(x0+i*w/4,base-h/2-52),(x0+i*w/4,base-h/2+52)],fill=INK,width=4)
            d.line([(x0+30,base-h/2),(x1-30,base-h/2)],fill=CYAN,width=6)
        else:
            d.rounded_rectangle([x0,base-h*0.58,x1,base-h*0.16],60,fill=fill,outline=INK,width=4)
            d.polygon([(x1-150,base-h*0.58),(x1,base-h*0.30),(x1-40,base-h*0.16),(x1-150,base-h*0.16)],fill=fill,outline=INK)
            d.rectangle([x0+36,base-h*0.50,max(x0+40,x1-170),base-h*0.34],fill=GLASS)
            d.line([(x0+24,base-h*0.26),(x1-60,base-h*0.26)],fill=CYAN,width=8)
            for i in range(1,4): d.line([(x0+i*w/4,base-h*0.58),(x0+i*w/4,base-h*0.16)],fill=INK,width=4)
            d.rectangle([x0+20,base-h*0.14,x1-20,base-h*0.04],fill=(70,76,84))
            d.line([(x0,base),(x1,base)],fill=CYAN,width=6)
    elif shape=="lightband":
        if plan:
            for off in [-46,0,46]:
                pts=[(x0+i*w/40,base-h/2+off+70*math.sin(i/40*math.pi)) for i in range(41)]
                d.line(pts,fill=CYAN,width=7 if off==0 else 3)
            for i in range(6):
                px=x0+w*(0.1+i*0.16); py=base-h/2+70*math.sin((0.1+i*0.16)*math.pi)
                d.ellipse([px-16,py-16,px+16,py+16],fill=fill,outline=CYAN,width=4)
        else:
            for off in [-70,-34,0,34]:
                pts=[(x0+i*w/40,base-h*0.62+off-90*math.sin(i/40*math.pi)) for i in range(41)]
                d.line(pts,fill=CYAN,width=8 if off==0 else 3)
            for i in range(6):
                px=x0+w*(0.1+i*0.16); py=base-h*0.62-90*math.sin((0.1+i*0.16)*math.pi)
                d.polygon([(px,py-26),(px+18,py),(px,py+26),(px-18,py)],fill=fill,outline=CYAN,width=3)
                d.line([(px,py+26),(px,base)],fill=(170,225,250),width=2)
    elif shape=="hub":
        if plan:
            for r in [0.44,0.32,0.18]: d.ellipse([cx-w*r,base-h/2-w*r*0.60,cx+w*r,base-h/2+w*r*0.60],outline=INK,width=4,fill=fill if r>0.3 else None)
            for a in [200,250,290,340]:
                d.line([(cx,base-h/2),(cx+w*0.52*math.cos(math.radians(a)),base-h/2+w*0.34*math.sin(math.radians(a)))],fill=CYAN,width=8)
        else:
            d.ellipse([x0,base-h*0.40,x1,base],fill=fill,outline=INK,width=4)
            d.arc([cx-w*0.34,base-h*0.84,cx+w*0.34,base-h*0.20],180,360,fill=CYAN,width=10)
            d.rectangle([cx-w*0.36,base-h*0.46,cx+w*0.36,base-h*0.14],fill=(225,232,238),outline=INK)
            for dx in [-0.24,-0.08,0.08,0.24]: d.rectangle([cx+w*dx-26,base-h*0.40,cx+w*dx+26,base-h*0.18],fill=GLASS)
    elif shape=="pier":
        if plan:
            d.ellipse([cx-120,base-h/2-80,cx+120,base-h/2+80],fill=(90,88,92),outline=INK,width=4)
            d.polygon([(cx,base-h/2),(cx-90,base-h/2+70),(cx+90,base-h/2+70)],fill=fill,outline=INK,width=3)
            for dx in [-70,0,70]: d.ellipse([cx+dx-18,base-h/2+34,cx+dx+18,base-h/2+70],fill=CYAN,outline=INK)
        else:
            d.polygon([(cx-26,base-h*0.52),(cx+26,base-h*0.52),(cx+18,base),(cx-18,base)],fill=fill,outline=INK,width=3)
            d.line([(cx,base-h*0.52),(cx-w*0.34,base-h*0.94)],fill=INK,width=18)
            d.line([(cx,base-h*0.52),(cx+w*0.34,base-h*0.94)],fill=INK,width=18)
            d.rectangle([cx-w*0.42,base-h*0.99,cx+w*0.42,base-h*0.90],fill=fill,outline=INK,width=3)
            d.polygon([(cx-150,base),(cx+150,base),(cx+90,base-56),(cx-90,base-56)],fill=BASALT,outline=INK)
            for i in range(8): d.line([(cx+34,base-60-i*52),(cx+58,base-60-i*52)],fill=CYAN,width=4)
    elif shape=="gate":
        if plan:
            d.rectangle([x0,base-h*0.60,x1,base-h*0.34],fill=fill,outline=INK,width=4)
            d.rectangle([cx-w*0.16,base-h*0.66,cx+w*0.16,base-h*0.28],fill=CYAN,outline=INK)
            pts=[(cx,base-h*0.34),(cx,base-h*0.02)]; d.line(pts,fill=CYAN,width=14)
        else:
            blade(d,cx-w*0.28,base,h*0.96,110,fill); blade(d,cx+w*0.28,base,h*0.96,110,fill)
            d.arc([cx-w*0.30,base-h*0.92,cx+w*0.30,base-h*0.10],180,360,fill=CYAN,width=9)
            d.rectangle([cx-w*0.17,base-h*0.62,cx+w*0.17,base],fill=(185,238,255),outline=CYAN,width=4)
            d.rectangle([x0,base-22,x1,base],fill=(225,232,238),outline=INK)
    else:
        d.rectangle([x0,base-h*0.6,x1,base],fill=fill,outline=INK,width=4)
    if style=="topo":
        for i in range(1,10):
            d.line([(x0+i*w/10,y0+30),(x0+i*w/10,base)],fill=(90,160,210),width=1)
        for i in range(1,7):
            d.line([(x0,y0+i*h/7),(x1,y0+i*h/7)],fill=(90,160,210),width=1)
    if style=="collision":
        d.rectangle([x0+8,y0+8,x1-8,base-4],outline=(220,50,50),width=5)
        d.line([(x0+8,y0+8),(x1-8,base-4)],fill=(220,50,50),width=2)
        d.line([(x1-8,y0+8),(x0+8,base-4)],fill=(220,50,50),width=2)

def labels(d, items):
    y=118
    for t in items:
        d.rounded_rectangle([28,y,28+min(560,18*len(t)+30),y+34],8,fill=(255,255,255),outline=(180,190,200))
        d.text((42,y+5),t,font=F(19),fill=INK); y+=44

def fig(el, kind, title, notes, path):
    code,name,zone,shape,L,W,H = el[:7]
    im,d = canvas(f"{code} {name} · {title}", f"{zone} | {L}m×{W}m×{H}m | 熔核裂谷能源工业大区 批次C")
    box=(300,150,1120,640)
    if kind=="plan":
        draw_shape(d,shape,box,"plan"); d.text((640,668),"平面图(俯视,北向朝上) 青蓝=光轨/能量面",font=F(20),fill=INK)
        d.polygon([(1180,150),(1196,196),(1164,196)],fill=INK); d.text((1172,200),"N",font=F(22,True),fill=INK)
    elif kind=="elev":
        cliff(d,640); draw_shape(d,shape,box,"elev")
    elif kind=="section":
        cliff(d,640); draw_shape(d,shape,box,"elev")
        d.rectangle([690,150,724,640],fill=(255,240,200),outline=(220,150,40),width=3)
        d.text((732,170),"剖切面A-A",font=F(20,True),fill=(180,110,20))
        for yy in range(180,640,46): d.line([(690,yy),(724,yy+22)],fill=(220,150,40),width=2)
    elif kind=="white":
        d.rectangle([260,120,1160,680],fill=(210,214,220))
        draw_shape(d,shape,box,"white"); d.text((520,688),"白膜:只看形体比例,无材质无光效",font=F(20),fill=INK)
    elif kind=="topo":
        draw_shape(d,shape,box,"topo")
        d.text((430,688),"拓扑示意(程序网格线,非真实网格导出,正式建模须真实回填)",font=F(20),fill=(180,60,60))
    elif kind=="explode":
        subs=el[8]
        for i,s in enumerate(subs):
            bx=(330+i*205,210+(i%2)*190,510+i*205,390+(i%2)*190)
            draw_shape(d,shape,bx,"white")
            d.ellipse([bx[0]-8,bx[1]-44,bx[0]+34,bx[1]-2],fill=(220,60,60))
            d.text((bx[0]+4,bx[1]-38),str(i+1),font=F(24,True),fill=(255,255,255))
            d.text((bx[0],bx[3]+10),f"{i+1}.{s}",font=F(19),fill=INK)
            if i<3: d.line([(bx[2]+6,(bx[1]+bx[3])//2),(bx[2]+52,(bx[1]+bx[3])//2)],fill=CYAN,width=6)
        d.text((430,688),"爆炸编号图:按1→4顺序组装,子件详见子件/目录",font=F(20),fill=INK)
    elif kind=="dims":
        cliff(d,640); draw_shape(d,shape,box,"elev")
        d.line([(300,700),(1120,700)],fill=(220,60,60),width=3)
        for x in [300,1120]: d.line([(x,686),(x,714)],fill=(220,60,60),width=3)
        d.text((620,706),f"总长/总宽 {L}m",font=F(22,True),fill=(220,60,60))
        d.line([(1160,150),(1160,640)],fill=(220,60,60),width=3)
        d.text((1168,380),f"高{H}m",font=F(22,True),fill=(220,60,60))
        d.text((330,706),f"进深{W}m",font=F(20),fill=(220,60,60))
    elif kind=="lod":
        for i,(lab,sc) in enumerate([("LOD0 近景全细节",1.0),("LOD1 中景简化",0.72),("LOD2 远景剪影",0.46)]):
            bx=(300+i*285,640-430*sc,560+i*285,640)
            draw_shape(d,shape,bx,"white" if i else "elev")
            d.text((bx[0]+10,656),lab,font=F(19,True),fill=INK)
            d.text((bx[0]+10,686),["面数100%","面数约40%","面数约12%"][i],font=F(18),fill=(90,96,104))
        d.text((430,724),"LOD示意(程序缩放示意,非真实减面网格)",font=F(19),fill=(180,60,60))
    elif kind=="collision":
        cliff(d,640); draw_shape(d,shape,box,"collision")
        d.text((400,688),"碰撞体示意:红框=简化碰撞盒,步行面/桥面单独做地面碰撞(示意)",font=F(20),fill=(180,60,60))
    elif kind=="uv":
        # UV展开示意: 岛屿矩形排布
        d.rectangle([330,150,1090,640],fill=(28,32,40),outline=INK,width=3)
        rng=np.random.RandomState(abs(hash(code))%9999)
        cols=[CYAN,(255,190,110),(140,230,160),(240,160,220),(200,210,230),(255,240,160)]
        for i,s in enumerate(el[8]+el[9]):
            x=360+(i%3)*240; y=185+(i//3)*215; ww=190-rng.randint(0,50); hh=150-rng.randint(0,40)
            d.rectangle([x,y,x+ww,y+hh],outline=cols[i%6],width=4)
            for gx in range(x,x+ww,24): d.line([(gx,y),(gx,y+hh)],fill=(70,90,110),width=1)
            for gy in range(y,y+hh,24): d.line([(x,gy),(x+ww,gy)],fill=(70,90,110),width=1)
            d.text((x+6,y+6),s[:10],font=F(17),fill=(255,255,255))
        d.text((400,668),"UV展开示意(程序岛屿排布,非真实UV导出,正式建模须真实展开)",font=F(20),fill=(180,60,60))
    elif kind=="pos":
        # 大区位置对照: 裂谷三层示意地图
        d.rectangle([300,140,1140,680],fill=(58,56,60))
        # canyon
        pts=[(300,430),(520,380),(700,460),(900,400),(1140,450),(1140,560),(900,520),(680,580),(480,510),(300,560)]
        d.polygon(pts,fill=(34,32,36))
        river=[(310,500),(520,450),(700,520),(900,465),(1130,505)]
        d.line(river,fill=CYAN,width=9)
        d.text((880,180),"崖顶高原层(D05)",font=F(21,True),fill=(255,255,255))
        d.text((330,600),"谷底能源河层",font=F(20),fill=(170,220,245))
        d.text((880,600),"崖壁梯田层",font=F(20),fill=(255,255,255))
        # ring landmark
        d.ellipse([640,300,800,430],outline=CYAN,width=7); d.text((668,352),"熔核环",font=F(20,True),fill=CYAN)
        px=300+840*el[10][0]; py=140+540*el[10][1]
        d.ellipse([px-20,py-20,px+20,py+20],fill=(255,70,70),outline=(255,255,255),width=4)
        d.text((min(px+28,900),py+26),f"{code} {name}",font=F(21,True),fill=(255,120,120))
        d.text((330,700),f"位置对照(示意坐标):接{el[11]}",font=F(20),fill=INK)
    labels(d,notes)
    im.save(path)

FIGS=[("01-平面","plan"),("02-立面","elev"),("03-剖面","section"),("04-白膜","white"),("05-拓扑","topo"),
      ("06-爆炸编号","explode"),("07-尺寸","dims"),("08-LOD","lod"),("09-碰撞","collision"),("10-UV","uv"),("11-位置对照","pos")]

def mat_texture(matname, channel, seed):
    rng=np.random.RandomState(seed); S=1024
    yy,xx=np.mgrid[0:S,0:S].astype(np.float32)
    noise=rng.rand(S//8,S//8).astype(np.float32)
    noise=np.kron(noise,np.ones((8,8),np.float32))
    noise=(noise+np.roll(noise,4,0)+np.roll(noise,4,1))/3
    panel=((xx%256<4)|(yy%256<4)).astype(np.float32)
    diag=(np.sin((xx+yy)/46.0)>0.86).astype(np.float32)
    if "玄武岩" in matname: base=np.stack([58,55,58],0)[:,:,None].transpose(2,0,1) if False else None
    # base color by keyword
    if "珍珠白" in matname: col=np.array([238,240,242],np.float32); rough=0.32; emis=0
    elif "青蓝" in matname and ("光" in matname or "能量" in matname or "扫描" in matname or "光幕" in matname or "引导" in matname or "导向" in matname or "扶手" in matname):
        col=np.array([30,70,95],np.float32); rough=0.25; emis=1
    elif "玻璃" in matname or "窗" in matname: col=np.array([42,96,138],np.float32); rough=0.12; emis=0
    elif "玄武岩" in matname: col=np.array([56,53,57],np.float32); rough=0.92; emis=0
    elif "绿植" in matname: col=np.array([52,102,64],np.float32); rough=0.95; emis=0
    elif "水" in matname or "液面" in matname or "池" in matname: col=np.array([52,170,220],np.float32); rough=0.08; emis=1
    elif "暖光" in matname: col=np.array([120,96,70],np.float32); rough=0.5; emis=1
    else: col=np.array([210,214,218],np.float32); rough=0.45; emis=0
    height=noise*0.7+panel*0.3
    if channel=="BaseColor":
        img=np.ones((S,S,3),np.float32)*col
        img*= (0.86+0.28*noise)[:,:,None]
        img[panel>0]*=0.72
        if emis: img[diag>0]=np.array([90,220,255],np.float32)
        if "绿植" in matname: img[:,:,1]+=40*noise
    elif channel=="Normal":
        gx=np.gradient(height,axis=1); gy=np.gradient(height,axis=0)
        img=np.stack([128+gx*900,128-gy*900,np.full((S,S),235,np.float32)],2)
    elif channel=="Roughness":
        v=(rough*255*(0.8+0.4*noise)).clip(0,255)
        if emis: v[diag>0]=40
        img=np.stack([v,v,v],2)
    else: # Emissive
        img=np.zeros((S,S,3),np.float32)
        if emis:
            glow=diag*(0.7+0.3*noise)
            img[:,:,0]=60*glow; img[:,:,1]=200*glow; img[:,:,2]=255*glow
            if "暖光" in matname: img[:,:,0]=255*glow; img[:,:,1]=180*glow; img[:,:,2]=90*glow
    return Image.fromarray(np.clip(img,0,255).astype(np.uint8))

def write_docs(el, edir):
    code,name,zone,shape,L,W,H,func,subs,mats,pos,link = el
    tris=int(L*W*6+H*900)
    with open(f"{edir}/参数卡.md","w",encoding="utf-8") as f:
        f.write(f"""# {code} {name} 参数卡
- 所属:第二大区 熔核裂谷能源工业大区 / {zone}(批次C)
- 功能:{func}
- 尺寸(建议冻结值):长{L}m × 宽/进深{W}m × 高{H}m;1.8m人物参照,门洞净高≥3.2m,步行面净宽≥3m
- 位置(大区示意坐标):x={pos[0]:.2f}, y={pos[1]:.2f}(见图/11-位置对照);衔接:{link}
- 三层互通:本元素与相邻层以步道/坡道/升降梯/桥面无台阶或缓坡衔接,无区域限制门禁
- 风格:珍珠白流线壳体 + 青蓝能量光轨 + 玄武岩基座/崖壁;禁止现代元素(现代车辆/招牌/空调外机等)、禁止人物/HUD
- 子件(4):{'、'.join(subs)}(详见 子件/)
- 材质(2):{'、'.join(mats)}(详见 材质包/,程序化1024四通道,非烘焙)
- 面数预算:LOD0≤{tris:,} tris,LOD1约40%,LOD2约12%(示意,正式建模实测回填)
- 命名:{code}_{shape}_LOD0/1/2,材质 M_{code}_01/02,碰撞 UCX_{code}
- 如实标注:本包图为PIL程序工程图;拓扑/UV/LOD/碰撞为示意非真实网格导出;材质程序化非烘焙;尺寸坐标为建议冻结值,落地前与大区总图对齐复核。
""")
    steps=[]
    steps.append(f"新建集合 {code}_{name},单位米,原点设元素中心地面,北向朝+Y。判定:场景单位显示Meters。")
    steps.append(f"按图/01-平面 以{L}m×{W}m画占地轮廓线,吸附0.5m网格。判定:轮廓闭合,尺寸标注与参数卡一致。")
    steps.append(f"按图/07-尺寸 拉高至{H}m做体量盒,开启线框对照图/02-立面。判定:剪影与立面图重合误差<2%。")
    for i,s in enumerate(subs,1):
        steps.append(f"子件{i}「{s}」:按 子件/0{i}-{s}.md 的尺寸单独建模,先做大形不做细节。判定:单体剪影对子件图,偏差<3%。")
        steps.append(f"子件{i}「{s}」:加青蓝光轨槽(宽0.18m,深0.06m)或对应光带,槽内赋自发光材质。判定:夜景预览光带连续不断点。")
        steps.append(f"子件{i}「{s}」:倒角0.04-0.12m(珍珠白壳体大倒角),删除内部不可见面。判定:无锐利90°外露边。")
    steps += [
        "按图/06-爆炸编号 1→4顺序组装子件,接缝留0.03m工艺缝。判定:爆炸图编号与场景集合顺序一致。",
        "玄武岩基座/崖壁接触面做锚固裙边,埋入崖体≥1.5m防悬空。判定:侧视无悬空缝隙。",
        "赋材质:材质包/ 两材质按参数表赋BaseColor/Normal/Roughness/Emissive,UV按图/10-UV示意岛屿真实展开。判定:贴图无拉伸,光轨自发光强度2.5。",
        "做步行面/桥面地面碰撞与护栏碰撞(图/09-碰撞示意),栏高1.1m。判定:角色胶囊(半径0.35m,高1.8m)全程可走通,无卡点。",
        "减面做LOD1(约40%)与LOD2(约12%),保留剪影与光带。判定:50m/200m距离切换无明显跳变。",
        "灯光:青蓝光轨点光/面光烘焙进光照贴图,夜景与图04夜景俯瞰氛围一致。判定:夜景截图光网可读。",
        "粒子:蒸汽/雾气喷口按边角规格布置,密度低。判定:帧率影响<2%。",
        "导出FBX/GLB:命名按参数卡,轴向Y-up,单位米。判定:导入UE5/Unity尺寸与参数卡一致。",
        "验收:对照图/00效果(如有)/02立面/04白膜逐项打勾,截图存验收/。判定:边角规格验收清单全过。",
    ]
    with open(f"{edir}/照书施工步骤.md","w",encoding="utf-8") as f:
        f.write(f"# {code} {name} 照书施工步骤\n照编号一步一动作做,不用自己选方案;每步末尾为完成判定。\n\n")
        for i,s in enumerate(steps,1): f.write(f"{i}. {s}\n")
        f.write("\n注:拓扑/UV/LOD/碰撞图为程序示意,施工时以真实网格数据为准回填;材质为程序化贴图非烘焙,可直接用或作占位后替换烘焙版。\n")
    with open(f"{edir}/边角规格.md","w",encoding="utf-8") as f:
        f.write(f"""# {code} {name} 边角规格
## 拓扑(示意)
- 图/05-拓扑 为程序网格线示意,非真实网格导出;正式建模:四边面为主,光轨槽与弧面加密环线,极点藏于不可见面。
## UV(示意)
- 图/10-UV 为程序岛屿排布示意,非真实UV导出;正式展开:子件分岛,光轨面单独岛,texel密度约256px/m,光照UV第二通道。
## LOD
- LOD0全细节 / LOD1约40%面(50m切换) / LOD2约12%剪影(200m切换);图/08-LOD为缩放示意非真实减面。
## 碰撞
- 图/09-碰撞 红框为简化碰撞盒示意;步行面单独地面碰撞,护栏1.1m,崖缘防跌落隐形墙高2.2m(观景/桥面类)。
## 灯光
- 青蓝光轨自发光强度2.5,色温偏青(约#40C8FF);暖光窗带仅居住类;夜景光网与设计图04一致。
## 粒子
- 蒸汽/水雾喷口(电站/冷却/谷底衔接处)低密度粒子,单元素≤4个发射器;光带类用材质滚动UV不用粒子。
## 音效
- 环境:裂谷风声+远处能量嗡鸣;磁轨类加列车通过多普勒;桥面加脚步金属/石材分层。触发半径30-80m。
## 性能
- LOD0≤{tris:,} tris;材质2套1024四通道;DrawCall≤12;阴影投射仅LOD0。
## 验收清单
- [ ] 剪影对立面/白膜图 [ ] 尺寸对参数卡 [ ] 光带连续 [ ] 步行互通走通 [ ] 夜景光网可读
- [ ] 无现代元素/无人物/HUD [ ] LOD切换无跳变 [ ] 碰撞无卡点 [ ] 命名规范 [ ] 截图存档
## 如实标注
- 本包为工程示意包:PIL程序工程图+程序化材质(非烘焙)+AI效果图(仅F041/F042/F051/F056);拓扑/UV/LOD/碰撞非真实导出,落地建模须真实数据回填。
""")

def main():
    total_files=0
    for el in E:
        code,name,zone,shape,L,W,H,func,subs,mats,pos,link = el
        edir=os.path.join(ROOT,f"{code}-{name}")
        for sub in ["图","子件","材质包"]: os.makedirs(os.path.join(edir,sub),exist_ok=True)
        write_docs(el,edir)
        notes=[f"功能:{func[:26]}…",f"子件:{' / '.join(subs)}",f"衔接:{link}"]
        for fname,kind in FIGS:
            fig(el,kind,fname.split('-',1)[1],notes,os.path.join(edir,"图",fname+".png"))
        # 子件
        for i,s in enumerate(subs,1):
            with open(os.path.join(edir,"子件",f"0{i}-{s}.md"),"w",encoding="utf-8") as f:
                f.write(f"""# {code} 子件0{i} {s}
- 所属元素:{code} {name}({zone});组装顺序第{i}步(见图/06-爆炸编号)
- 建议尺寸:约{L//(5-i)+6}m × {max(W//3,4)}m × {max(H//(5-i),3)}m(建议冻结值,与总装对齐复核)
- 形体:珍珠白流线壳体/对应功能形,大倒角0.04-0.12m,青蓝光轨槽宽0.18m
- 材质:{mats[0]}(主体)+{mats[1]}(光效/功能面)
- 施工:单独建模→赋材质→按爆炸编号组装;判定:单体剪影对子件图偏差<3%,接缝0.03m
- 如实标注:子件图为PIL程序示意图,非真实网格渲染。
""")
            im,d=canvas(f"{code} 子件0{i} {s}",f"{name} | 组装顺序{i}/4 | 程序示意图")
            cliff(d,640); draw_shape(d,shape,(360,170,1020,640),"elev")
            d.ellipse([330,140,382,192],fill=(220,60,60)); d.text((346,150),str(i),font=F(28,True),fill=(255,255,255))
            labels(d,[f"子件:{s}",f"材质:{mats[0]}",f"光效:{mats[1]}"])
            im.save(os.path.join(edir,"子件",f"0{i}-{s}.png"))
        # 材质包
        with open(os.path.join(edir,"材质包","材质参数表.md"),"w",encoding="utf-8") as f:
            f.write(f"# {code} {name} 材质参数表\n程序化1024×1024四通道,非烘焙;可直接用或作占位后替换烘焙版。\n\n")
            for mi,m in enumerate(mats,1):
                emis="自发光强度2.5,色#40C8FF" if ("青蓝" in m or "暖光" in m or "液面" in m) else "无自发光"
                f.write(f"## M_{code}_0{mi} {m}\n- 通道:BaseColor/Normal/Roughness/Emissive(1024)\n- {emis};UV平铺1:1,texel约256px/m\n- 文件:M_{code}_0{mi}_{m}_<通道>.png\n\n")
        for mi,m in enumerate(mats,1):
            seed=int(hashlib.md5(f"{code}{m}".encode()).hexdigest()[:6],16)
            for ch in ["BaseColor","Normal","Roughness","Emissive"]:
                mat_texture(m,ch,seed).save(os.path.join(edir,"材质包",f"M_{code}_0{mi}_{m}_{ch}.png"))
        # AI效果图
        if code in AI:
            src=os.path.expanduser(AI[code])
            if os.path.exists(src):
                shutil.copy(src,os.path.join(edir,"图",f"00-效果-AI-{name}.webp"))
            else:
                print("AI源缺失",code,src)
        n=sum(len(fs) for _,_,fs in os.walk(edir)); total_files+=n
        print(code,name,"文件",n)
    print("批次C总文件",total_files,"元素",len(E))

if __name__=="__main__":
    main()
