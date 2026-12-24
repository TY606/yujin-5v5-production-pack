#!/usr/bin/env python3
# 第二大区 大区层+分区层+总清单 生成
import os, csv
from PIL import Image, ImageDraw, ImageFont
ROOT=os.path.expanduser("~/workspace/proactivity/planet-region2-engineering")
FONT="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
def F(s): return ImageFont.truetype(FONT,s)
W,H=2048,1152
BG=(10,16,24); PEARL=(235,238,240); CYAN=(70,210,255); ROCK=(70,66,64); RED=(255,110,60); DIM=(150,170,185)
ZONES=[("D01","熔核环核心区","F001-F010",0.50,0.42),("D02","谷底能源河区","F011-F020",0.50,0.78),
("D03","崖壁梯田工业区","F021-F030",0.22,0.55),("D04","地面能源街区","F031-F040",0.78,0.70),
("D05","崖顶高原居住区","F041-F050",0.80,0.22),("D06","跨谷交通网","F051-F060",0.50,0.60)]
ELEMENTS="""F001 熔核环主体 D01 建筑 Ø320m竖直圆环
F002 能量束发射芯 D01 道具 Ø18m
F003 环体支撑巨柱组 D01 建筑 高140m×4
F004 环内检修环廊 D01 建筑 环廊宽6m
F005 熔核控制塔 D01 建筑 高95m
F006 冷却瀑布群 D01 地形水系 落差120m
F007 环基座能源站 D01 建筑 80×40×25m
F008 磁约束线圈阵列 D01 道具 Ø24m×12
F009 环顶尖塔与信标 D01 建筑 高60m
F010 核心区观景平台 D01 建筑 40×20m
F011 能量导管主河 D02 交通 长2400m宽14m
F012 熔融裂隙 D02 地形水系 长900m宽8-20m
F013 冷却水道与蒸汽口 D02 地形水系 长1600m
F014 谷底检修步道 D02 交通 宽3m
F015 能源泵站 D02 建筑 36×24×18m
F016 导管分流节点 D02 道具 Ø20m
F017 谷底磁轨支线 D02 交通 长2200m
F018 玄武岩柱群 D02 地形水系 高30-90m
F019 地热喷泉池 D02 地形水系 Ø35m
F020 谷底货运吊轨 D02 交通 长1800m高28m
F021 崖壁弧形厂房组 D03 建筑 单栋90×35×28m×6
F022 玻璃升降梯塔 D03 建筑 高150m
F023 梯田平台群 D03 建筑 平台60×25m×5层
F024 货运吊舱站 D03 建筑 40×30×22m
F025 崖壁能源仓储洞 D03 建筑 洞口30×18m
F026 工业冷却塔组 D03 建筑 高70m×3
F027 崖壁步道与索桥 D03 交通 宽2.5m
F028 制造车间大厅 D03 建筑 室内120×60×24m
F029 崖顶货运中转坪 D03 建筑 90×60m
F030 崖壁导光带与信标 D03 道具 带宽1.2m
F031 能源大道 D04 交通 长1200m宽32m
F032 地面磁轨站 D04 建筑 110×36×20m
F033 能量交易全息台组 D04 道具 Ø6m×8
F034 弧形商铺楼组 D04 建筑 高25-55m
F035 科幻货运车辆组 D04 载具 长12m
F036 湿面反光地面 D04 地形水系 街面
F037 导向柱与路灯组 D04 道具 高5m
F038 能源补给站 D04 建筑 45×30×16m
F039 街区绿化与水景 D04 植被 条带宽6m
F040 地下能源管廊入口 D04 建筑 入口18×12m
F041 环形电站 D05 建筑 环Ø220m
F042 高原尖塔群 D05 建筑 高120-240m
F043 高原环线磁轨段 D05 交通 长2600m
F044 居住弧形楼群 D05 建筑 高40-110m
F045 高原观景台 D05 建筑 50×24m
F046 跨区航线停泊坪 D05 建筑 Ø140m
F047 高原绿化带 D05 植被 带宽20m
F048 能源学院穹顶 D05 建筑 Ø150m高48m
F049 高原水塔与冷却池 D05 建筑 塔高65m池Ø60m
F050 崖顶警戒信标阵列 D05 道具 高12m×16
F051 跨谷步行桥 D06 交通 长480m宽8m
F052 跨谷磁轨桥 D06 交通 长520m宽16m
F053 跨谷货运桥 D06 交通 长500m宽20m
F054 崖壁升降梯系统 D06 交通 落差150m
F055 磁轨环线主线 D06 交通 环长约6800m
F056 能源版磁轨列车 D06 载具 长96m6节
F057 空中航线光带 D06 交通 带宽15m
F058 交通枢纽站 D06 建筑 160×70×35m
F059 桥墩与锚固结构 D06 建筑 墩高90-150m
F060 大区入口门与跨区通道 D06 建筑 门高80m"""
rows=[l.split() for l in ELEMENTS.strip().splitlines()]

def canvas(title,sub=""):
    im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
    d.text((60,45),title,font=F(64),fill=PEARL)
    if sub: d.text((60,130),sub,font=F(36),fill=DIM)
    d.text((60,H-70),"第二大区 熔核裂谷 · 工程示意图（尺寸为建议冻结值）",font=F(30),fill=DIM)
    return im,d

def save(im,path): os.makedirs(os.path.dirname(path),exist_ok=True); im.save(path)

# R02 平面布局
im,d=canvas("R02 大区平面布局图","约5.2×3.8km · 原点=熔核环中心 · X东 Z北 Y上 · 三层互通无限制")
# canyon
d.polygon([(300,900),(700,300),(1000,180),(1300,300),(1750,900),(1450,1000),(600,1000)],fill=(35,32,30),outline=ROCK,width=4)
d.line([(420,950),(1024,520),(1630,950)],fill=CYAN,width=14)
d.ellipse([1024-190,520-190,1024+190,520+190],outline=PEARL,width=10)
d.ellipse([1024-40,520-40,1024+40,520+40],fill=RED)
for code,name,fr,x,y in ZONES:
    cx,cy=int(x*W),int(y*H)
    d.ellipse([cx-16,cy-16,cx+16,cy+16],fill=CYAN)
    d.text((cx+26,cy-30),f"{code} {name}",font=F(40),fill=PEARL)
    d.text((cx+26,cy+18),fr,font=F(32),fill=DIM)
d.text((60,220),"崖顶高原 Y+150m",font=F(34),fill=DIM); d.text((60,980),"谷底 Y±0m",font=F(34),fill=DIM)
save(im,f"{ROOT}/01-大区层/R02-大区平面布局图.png")

# R03 交通环线
im,d=canvas("R03 大区交通环线网","磁轨环线+三跨谷桥+崖壁升降梯 · 步行可达全区")
d.ellipse([350,250,1700,950],outline=CYAN,width=12)
d.line([(350,600),(1700,600)],fill=PEARL,width=8)
for i,yy in enumerate([470,600,730]):
    d.line([(600,yy),(1450,yy)],fill=(255,200,90),width=7)
    d.text((1460,yy-22),["步行桥F051","磁轨桥F052","货运桥F053"][i],font=F(34),fill=PEARL)
for x,y,t in [(1024,250,"F058枢纽"),(350,600,"F022升降梯"),(1700,600,"F054升降系统"),(1024,950,"F017谷底支线"),(1024,600,"F001熔核环")]:
    d.ellipse([x-18,y-18,x+18,y+18],fill=RED); d.text((x+28,y-24),t,font=F(36),fill=PEARL)
d.text((360,180),"F055 磁轨环线主线 环长约6800m",font=F(40),fill=CYAN)
save(im,f"{ROOT}/01-大区层/R03-大区交通环线网.png")

# R04 地形剖面骨架
im,d=canvas("R04 地形能源骨架剖面","崖顶+150m — 梯田+40~+110m — 谷底±0m · 能量河沿谷底")
pts=[(80,320),(520,320),(700,520),(820,880),(1220,880),(1340,520),(1520,320),(1960,320)]
d.polygon(pts+[(1960,1020),(80,1020)],fill=(42,38,36),outline=ROCK,width=4)
d.line([(820,880),(1220,880)],fill=CYAN,width=18)
d.ellipse([1024-230,300,1024+230,760],outline=PEARL,width=12)
d.line([(1024,530),(1024,880)],fill=CYAN,width=10)
for x,y,t in [(200,250,"D05崖顶高原+150"),(620,430,"D03梯田"),(900,920,"D02能源河±0"),(1500,250,"D05/D04街区"),(1024,220,"F001熔核环Ø320")]:
    d.text((x,y),t,font=F(36),fill=PEARL)
for yy,lab in [(320,"+150m"),(600,"+75m"),(880,"±0m")]:
    d.line([(60,yy),(1980,yy)],fill=(60,75,90),width=2); d.text((1880,yy-44),lab,font=F(32),fill=DIM)
save(im,f"{ROOT}/01-大区层/R04-地形能源骨架剖面.png")

# R01 总览标注图（程序图，不冒充效果图）
im,d=canvas("R01 第二大区总览（工程标注）","效果以01-04设计图为准 · 熔核环统一竖直圆环")
d.polygon([(150,950),(650,420),(1024,300),(1400,420),(1900,950)],outline=ROCK,width=6)
d.ellipse([1024-260,180,1024+260,700],outline=PEARL,width=14)
d.ellipse([1024-55,385,1024+55,495],fill=RED)
d.line([(300,950),(1024,760),(1750,950)],fill=CYAN,width=14)
for code,name,fr,x,y in ZONES:
    cx,cy=int(x*W),int(y*H)+80
    d.text((cx-110,cy),f"{code}\n{name}",font=F(34),fill=PEARL)
save(im,f"{ROOT}/01-大区层/R01-大区总览-工程标注.png")

# 分区层
for code,name,fr,x,y in ZONES:
    zdir=f"{ROOT}/02-分区层/{code}-{name}"; os.makedirs(zdir,exist_ok=True)
    elems=[r for r in rows if r[2]==code]
    with open(f"{zdir}/分区说明.md","w") as f:
        f.write(f"# {code} {name}\n\n元素范围 {fr}，共{len(elems)}项。整个大区互通、无区域限制；本分区与相邻分区以磁轨环线/跨谷桥/升降梯/步道连通，不做空气墙。\n\n## 元素\n")
        for r in elems: f.write(f"- {r[0]} {r[1]}（{r[3]}，{r[4]}）→ `../../03-元素层/{r[0]}-{r[1]}/`\n")
        f.write("\n## 施工顺序\n1. 地形/骨架与接口坐标先冻结。\n2. 主体建筑/交通先行，道具植被后摆。\n3. 材质统一珍珠白+青蓝光轨+玄武岩，色值见各元素参数卡。\n4. 拓扑/UV/LOD/碰撞为工程示意，建模后以真实网格回填。\n")
    im,d=canvas(f"{code} {name}",f"元素 {fr} · 平面示意")
    d.rectangle([200,260,1850,920],outline=ROCK,width=5)
    for i,r in enumerate(elems):
        cx=320+(i%5)*360; cy=420+(i//5)*300
        d.ellipse([cx-70,cy-70,cx+70,cy+70],outline=CYAN,width=6)
        d.text((cx-62,cy-58),r[0],font=F(38),fill=PEARL)
        d.text((cx-110,cy+85),r[1],font=F(30),fill=DIM)
    save(im,f"{zdir}/{code}-分区平面示意.png")

# 总清单 md/csv
with open(f"{ROOT}/元素总清单.md","w") as f:
    f.write("# 星球第二大区 熔核裂谷 元素总清单\n\n共60元素（6分区×10）+大区层R01-R04。标准对标第一大区包：每元素单独文件夹，参数卡/照书施工/边角规格/工程图/子件/材质包。拓扑UV为示意非真网格，材质程序化非烘焙，尺寸建议冻结值。先查看，未上传GitHub。人物/HUD不做（用户自理）。\n\n|编号|元素|分区|类别|建议尺寸|\n|---|---|---|---|---|\n")
    for r in rows: f.write(f"|{r[0]}|{r[1]}|{r[2]}|{r[3]}|{r[4]}|\n")
with open(f"{ROOT}/元素总清单.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["编号","元素","分区","类别","建议尺寸"]); w.writerows(rows)

with open(f"{ROOT}/总施工说明.md","w") as f:
    f.write("""# 星球第二大区 熔核裂谷能源工业大区 工程包总施工说明

> 按第一大区包标准落地：大区层→分区层→元素层，单元素单文件夹。先查看，未上传GitHub。
> 如实边界：工程图为程序绘制示意（平面/立面/剖面/白膜/拓扑/爆炸/尺寸/LOD/碰撞/UV/位置），拓扑UV非真实网格导出、禁止照描线；材质贴图程序化生成非烘焙PBR；尺寸坐标为建议冻结值。AI效果图只覆盖核心元素（见各元素图/00-效果-AI），其余元素效果以4张定版设计图+工程图对照，量产前逐元素补AI效果正/侧/背/俯并逐张检查。

## 层级
- 01-大区层：定版设计图01-04 + R01总览标注/R02平面/R03交通/R04剖面
- 02-分区层：D01熔核环核心 D02谷底能源河 D03崖壁梯田工业 D04地面能源街区 D05崖顶高原居住 D06跨谷交通（每区10元素）
- 03-元素层：F001-F060

## 尺度冻结建议
- 大区约5.2×3.8km，原点熔核环中心，X东Z北Y上，UE5厘米制×100。
- 熔核环Ø320m竖直圆环为地标基准（夜景图水平圆盘作废，只作光网氛围）。
- 谷底±0m、梯田+40~+110m、崖顶+150m；人物1.82m、门2.4m、街道宽32m。
- 互通路线：F060入口门→F058枢纽→F031能源大道→F051步行桥→F010观景平台→F001熔核环；环线F055串D03/D04/D05，升降F022/F054连三层。无区域限制、无空气墙。

## 组装顺序
1. R04地形裂谷与能源河骨架 2. D06交通环线与三桥 3. F001熔核环地标定材质 4. D03/D04建筑街区 5. D05高原居住 6. 道具植被信标 7. 灯光粒子音效与性能LOD联调。

## 验收
形体对照定版设计图剪影/比例/配色≥80%低于重做；参数卡数值写死不用猜；每图逐张检查；AI示意与程序图如实标注不冒充真网格/烘焙。
""")
print("region layer done", len(rows))
