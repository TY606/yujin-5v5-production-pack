# -*- coding: utf-8 -*-
"""v38 冷兵器后处理:UV图/尺寸标注/分件表/施工文档/查看版/zip"""
import os, json, csv, base64, zipfile, io
from PIL import Image, ImageDraw, ImageFont
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def font(sz):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf","/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        if os.path.exists(p): return ImageFont.truetype(p,sz)
    return ImageFont.load_default()
uv=json.load(open(os.path.join(ROOT,"06-拓扑UV","uv-data.json")))
for part,polys in sorted(uv.items()):
    img=Image.new("RGB",(900,900),(24,26,30)); d=ImageDraw.Draw(img)
    for poly in polys:
        pts=[((u%1.0)*860+20,(1-(v%1.0))*860+20) for u,v in poly]
        d.line(pts+[pts[0]],fill=(120,220,255),width=1)
    d.rectangle([20,20,880,880],outline=(255,255,255),width=2)
    d.text((30,28),f"{part} UV layout (real mesh) polys={len(polys)}",fill=(255,255,255),font=font(26))
    img.save(os.path.join(ROOT,"06-拓扑UV","分件UV",f"{part}-UV布局.png"))
def annotate(src,dst,label,marks,cx,ortho):
    img=Image.open(src).convert("RGB"); W,H=img.size; d=ImageDraw.Draw(img)
    def X(cm): return (cm-cx)/ortho*W+W/2
    y=H-70
    d.line([(X(marks[0][0]),y),(X(marks[-1][0]),y)],fill=(200,30,30),width=4)
    for cm,txt in marks:
        d.line([(X(cm),y-18),(X(cm),y+18)],fill=(200,30,30),width=4)
        d.text((X(cm)-40,y+24),txt,fill=(160,0,0),font=font(28))
    d.text((30,26),label,fill=(20,20,20),font=font(34)); img.save(dst)
A=os.path.join(ROOT,"01-形态效果图"); D=os.path.join(ROOT,"07-尺寸标注")
annotate(f"{A}/原型短棍-55cm-效果侧面.png",f"{D}/原型短棍-尺寸标注.png",
 "Staff 55 = frame15.5 + grip15 + red9 + frame15.5",[(-27.5,"-27.5"),(-12,"-12 grip"),(3,"3 red"),(12,"12"),(27.5,"27.5")],0,68)
annotate(f"{A}/短刃-55cm-效果侧面.png",f"{D}/短刃-尺寸标注.png",
 "Short blade 55 = tail3 + grip15 + red9 + blade28(14+14)",[(-15,"-15"),(-12,"-12"),(3,"3"),(12,"12 blade"),(26,"26 seam"),(40,"40 tip")],12.5,68)
annotate(f"{A}/长剑-85cm-效果侧面.png",f"{D}/长剑-尺寸标注.png",
 "Sword 85 = handle27 + blade58(30+28, overlap2)",[(-15,"-15"),(-12,"-12"),(3,"3"),(12,"12 blade"),(41,"41 seam"),(70,"70 tip")],27.5,100)
annotate(f"{A}/长枪-185cm-效果侧面.png",f"{D}/长枪-尺寸标注.png",
 "Spear 185 = blade20.5+shaft60 + center24 + shaft60+blade20.5",
 [(-92.5,"-92.5"),(-72,"-72"),(-12,"-12"),(12,"12"),(72,"72"),(92.5,"92.5")],0,205)
rep=json.load(open(os.path.join(ROOT,"08-施工文档","measure-report.json")))
NAMES={'C01':'黑菱握把15','C02':'深红段9','C03':'左尾盖','C04':'左开放框架','C05':'右尾盖','C06':'右开放框架',
'C07':'刃段1(30)','C08':'刃段2带尖(30)','C09':'左杆段1(22)','C10':'左杆段2(22)','C11':'左杆段3(22)',
'C12':'右杆段1(22)','C13':'右杆段2(22)','C14':'右杆段3(22)','C15':'左枪刃(20.5)','C16':'右枪刃(20.5)',
'C17':'中央青蓝线','C18':'压缩叠环','C19':'接缝环销钉','C20':'内芯导杆'}
BONES={'C03':'bone_tailL','C04':'bone_frameL','C05':'bone_tailR','C06':'bone_frameR','C07':'bone_blade1','C08':'bone_blade2',
'C09':'bone_shaftL1','C10':'bone_shaftL2','C11':'bone_shaftL3','C12':'bone_shaftR1','C13':'bone_shaftR2','C14':'bone_shaftR3',
'C15':'bone_spearL','C16':'bone_spearR','C18':'bone_ring'}
with open(os.path.join(ROOT,"08-施工文档","分件表.csv"),"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["编号","名称","对象数","三角面(实测)","顶点(实测)","非流形边","骨骼"])
    for part in sorted(rep["parts"]):
        p=rep["parts"][part]
        w.writerow([part,NAMES.get(part,''),len(p["objects"]),p["tris"],p["verts"],p["nonmanifold_edges"],BONES.get(part,'bone_center 固定')])
bb=rep["bbox"]
def L(f): return bb[f][1]-bb[f][0]
docs={
"README-工程包总索引.md":f"""# 余烬冷兵器落地工程包 v38(真建模版)

按 v31 定版四态真建模:Blender loft 扫掠/剖面挤出真网格(非方盒代理、非2D轮廓重绘),与热武器 v37 同标准。珍珠白开放框架+黑菱握把15+深红段9+青蓝细线,简约科幻写实,无斧。

## 四态(冻结尺寸)
- 原型短棍 55:左框架15.5+黑握15+深红9+右框架15.5,双手持握两端闭合
- 短刃 55:尾3(尾盖2+压缩叠环1)+黑15+红9+刃28(14+14中部接缝),左段压缩回收不消失
- 长剑 85:柄27(约原棍一半)+刃58(段30+30重叠2,接缝居中)
- 长枪 185:中央24+两侧各80.5(内芯3段可见60,每段实体22重叠,段间2道缝+刃20.5),双向出刃,杆径=中央界面不变

## 模型文件(09-模型文件)
- `yujin-cold-weapon-v38.blend` 源文件(20分件/16骨骼/120帧动画/UCX碰撞隐藏集合/材质贴图节点)
- `yujin-cold-weapon-v38-LOD0.glb` 含骨骼动画(帧1原型/30短刃/60长剑/90长枪/120原型),LOD1(50%)/LOD2(22%)
- `yujin-cold-weapon-v38-staff.obj` 原型态静态

## 实测包围盒
- 原型 X {bb['1'][0]:.2f}~{bb['1'][1]:.2f} (长{L('1'):.2f});短刃 X {bb['30'][0]:.2f}~{bb['30'][1]:.2f} (长{L('30'):.2f})
- 长剑 X {bb['60'][0]:.2f}~{bb['60'][1]:.2f} (长{L('60'):.2f});长枪 X {bb['90'][0]:.2f}~{bb['90'][1]:.2f} (长{L('90'):.2f})
- 总三角面 {rep['total_tris']};分件面数/非流形边见 `08-施工文档/分件表.csv`

## 目录
01形态效果图(定版原图4+真模型渲染8)/02白膜多视角(四态×侧45顶正背)/03爆炸分解/04分件单图(20件×效果侧/45/白膜)/05材质PBR(5材质2048三通道)/06拓扑UV(线框渲染+分件真UV)/07尺寸标注/08施工文档/09模型文件

## 如实边界
- 可进引擎真网格+骨骼+UV+PBR,但美术精修未到定版图照片级:框架轨曲面倒角/菱纹/熔融纹理需建模师在 blend 精修;贴图沿用 v37 程序化2048非烘焙。
- 变形为刚性骨骼平移不缩放:刃双叶Y向错开嵌套藏于中央/框架内,杆段半径递减伸缩嵌套,框架滑入握把内回收,尾盖长枪态作枪刃根环。嵌套件在非展开态藏于不透明中央件内,引擎内同理不可见;正式版建议给藏件加显隐/LOD开关省面。
- 碰撞 UCX 盒代理6件(中央/双框架/剑刃/双枪杆),按形态启用对应盒;手部握持/碰撞穿插未做角色联调。
""",
"08-施工文档/照书施工步骤.md":"""# 照书施工步骤(精修/导入)
1. 打开 09-模型文件/yujin-cold-weapon-v38.blend,单位cm(scale_length=0.01),X长轴/Z上/Y宽,中央界面黑握-12..3+深红3..12冻结不改。
2. 动画帧:1原型55/30短刃55/60长剑85/90长枪185/120原型,线性插值;骨骼名 bone_center/tailL/tailR/frameL/frameR/blade1/blade2/shaftL1-3/shaftR1-3/spearL/spearR/ring 不改名。
3. 精修顺序:C04/C06框架轨曲面与槽口倒角→C07/C08刃轨收尖与接缝→C09-C14杆筒槽口→C01菱纹法线→C02熔融贴图。精修不得改冻结:四态总长55/55/85/185、黑15红9、刃58分2段、杆3段/侧、杆径=中央界面。
4. UV已展开(loft沿程U/截面V,剖面件平面UV);改拓扑后重展,保持05-材质PBR通道对应M01~M05。
5. LOD0全量/LOD1 50%/LOD2 22%已导出GLB,骨骼共用。
6. 碰撞:UCX集合6盒,按形态启用;藏件(非展开刃/杆)建议显隐开关。
7. 材质:M01珍珠白/M02深红(自发光0.35)/M03黑菱/M04深色金属/M05青蓝发光(2.2)。
8. 验收:四态侧面与01定版原图对照剪影;量包围盒55/55/85/185;播动画查接缝/段缝数量、框架回收不消失、杆径不变。
""",
"08-施工文档/拓扑UV规格.md":f"""# 拓扑UV规格
- 总三角面 {rep['total_tris']}(LOD0),分件实测见分件表.csv;非流形边逐件在measure-report.json。
- 拓扑:loft扫掠四边面为主(框架20段/握把杆筒36-40段),刃剖面挤出带倒角层;平滑着色。
- UV:loft U=沿程/12cm、V=截面周向;剖面件XZ平面/12。分件真UV图在06-拓扑UV/分件UV。
- 线框拓扑渲染:06-拓扑UV/*拓扑线框*.png(真网格wireframe叠加,非AI示意)。
"""}
for rel,txt in docs.items():
    with open(os.path.join(ROOT,rel),"w",encoding="utf-8") as f: f.write(txt)
imgs=[]
for dirpath,_,files in os.walk(ROOT):
    for fn in sorted(files):
        if fn.lower().endswith((".png",".webp")) and "05-材质PBR" not in dirpath:
            imgs.append(os.path.relpath(os.path.join(dirpath,fn),ROOT))
imgs.sort(); cards=[]
for rel in imgs:
    try: im=Image.open(os.path.join(ROOT,rel)).convert("RGB")
    except Exception: continue
    im.thumbnail((760,760)); buf=io.BytesIO(); im.save(buf,"JPEG",quality=72)
    cards.append(f'<figure data-name="{rel}"><img loading="lazy" src="data:image/jpeg;base64,{base64.b64encode(buf.getvalue()).decode()}"><figcaption>{rel}</figcaption></figure>')
html=f"""<!DOCTYPE html><html lang="zh"><head><meta charset="utf-8"><title>余烬冷兵器工程包 v38 真建模版</title>
<style>body{{background:#14161a;color:#eee;font-family:sans-serif;margin:16px}}input{{width:100%;padding:10px;font-size:16px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(340px,1fr));gap:12px}}figure{{margin:0;background:#1e2126;padding:8px;border-radius:8px}}
img{{width:100%;display:block}}figcaption{{font-size:12px;word-break:break-all;padding-top:6px;color:#bbb}}</style></head>
<body><h1>余烬冷兵器工程包 v38(真建模版,{len(cards)}张图)</h1>
<p>真网格渲染:原型55/短刃55/长剑85/长枪185,分件20件,白膜/爆炸/拓扑线框/真UV/尺寸标注。模型文件在整包09-模型文件。</p>
<input placeholder="搜索图名,如 C07 / 白膜 / 长枪" oninput="document.querySelectorAll('figure').forEach(f=>f.style.display=f.dataset.name.includes(this.value)?'':'none')">
<div class="grid">{''.join(cards)}</div></body></html>"""
with open(os.path.join(ROOT,"查看版.html"),"w",encoding="utf-8") as f: f.write(html)
print("viewer images",len(cards))
zpath=ROOT+".zip"
with zipfile.ZipFile(zpath,"w",zipfile.ZIP_DEFLATED) as z:
    for dirpath,_,files in os.walk(ROOT):
        for fn in files:
            full=os.path.join(dirpath,fn); z.write(full,os.path.relpath(full,os.path.dirname(ROOT)))
print("zip",zpath,os.path.getsize(zpath)//1024//1024,"MB")
print("files",sum(len(f) for _,_,f in os.walk(ROOT)))
