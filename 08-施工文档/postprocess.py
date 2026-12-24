# -*- coding: utf-8 -*-
"""v37 后处理:UV图/尺寸标注图/分件表/施工文档/查看版/zip/验收"""
import os, json, csv, base64, zipfile, io
from PIL import Image, ImageDraw, ImageFont
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def font(sz):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf","/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        if os.path.exists(p): return ImageFont.truetype(p,sz)
    return ImageFont.load_default()
# UV layouts from real mesh UV data
uv=json.load(open(os.path.join(ROOT,"06-拓扑UV","uv-data.json")))
for part,polys in sorted(uv.items()):
    img=Image.new("RGB",(900,900),(24,26,30)); d=ImageDraw.Draw(img)
    for poly in polys:
        pts=[((u%1.0)*860+20,(1-(v%1.0))*860+20) for u,v in poly]
        d.line(pts+[pts[0]],fill=(120,220,255),width=1)
    d.rectangle([20,20,880,880],outline=(255,255,255),width=2)
    d.text((30,28),f"{part} UV layout (real mesh) polys={len(polys)}",fill=(255,255,255),font=font(26))
    img.save(os.path.join(ROOT,"06-拓扑UV","分件UV",f"{part}-UV布局.png"))
# dimension annotated side renders: ortho 100cm across 1600px, center cx=42
def annotate(src,dst,label,marks,cx=42,ortho=100):
    img=Image.open(src).convert("RGB"); W,H=img.size
    d=ImageDraw.Draw(img)
    def X(cm): return (cm-cx)/ortho*W+W/2
    y=H-70
    d.line([(X(marks[0][0]),y),(X(marks[-1][0]),y)],fill=(200,30,30),width=4)
    for cm,txt in marks:
        d.line([(X(cm),y-18),(X(cm),y+18)],fill=(200,30,30),width=4)
        d.text((X(cm)-40,y+24),txt,fill=(160,0,0),font=font(30))
    d.text((30,26),label,fill=(20,20,20),font=font(36))
    img.save(dst)
annotate(os.path.join(ROOT,"01-形态效果图","步枪形态-84cm-效果侧面.png"),
         os.path.join(ROOT,"07-尺寸标注","步枪形态-尺寸标注.png"),
         "Rifle 84cm  core slide 34  stock slide 10  ring pitch 21",
         [(0,"0 stock"),(34,"34 core tail"),(48,"48 ring"),(69,"69 ring"),(84,"84 muzzle")])
annotate(os.path.join(ROOT,"01-形态效果图","狙击形态-128cm-效果侧面.png"),
         os.path.join(ROOT,"07-尺寸标注","狙击形态-尺寸标注.png"),
         "Sniper 128cm = 84 + core 34 + stock 10, shrouds fixed",
         [(-10,"-10 stock"),(68,"68 core tail"),(82,"82 ring"),(103,"103 ring"),(118,"118 muzzle")],cx=54,ortho=142)
annotate(os.path.join(ROOT,"01-形态效果图","光块装弹-84cm-效果侧面.png"),
         os.path.join(ROOT,"07-尺寸标注","光块装弹-尺寸标注.png"),
         "Light cell above grip x21.25-28.75, lift 4.6, hatch flip 68deg",
         [(0,"0"),(21.25,"21.25 cell"),(28.75,"28.75"),(84,"84")])
# parts csv from measure report
rep=json.load(open(os.path.join(ROOT,"08-施工文档","measure-report.json")))
NAMES={'H01':'机匣主体','H02':'握把黑菱','H03':'扳机','H04':'扳机护圈','H05':'上护盖臂(固定)','H06':'下护盖臂(固定)',
'H07':'深红核心(滑移)','H08':'核心后环','H09':'核心前环','H10':'枪口环','H11':'青蓝光轨','H12':'后托框架',
'H13':'托底垫','H14':'贴腮板','H15':'双导杆','H16':'鳍形瞄具','H17':'悬浮镜投影环(虚拟)','H18':'光块舱盖',
'H19':'光块','H20':'光块舱座触点','H21':'核心滑道衬套','H22':'销钉组'}
BONES={'H07':'bone_core +34','H08':'bone_core +34','H09':'bone_core +34','H10':'bone_core +34',
'H12':'bone_stock -10','H13':'bone_stock -10','H15':'bone_stock -10','H14':'bone_cheek 翻16',
'H16':'bone_fin 升38','H18':'bone_hatch 翻68','H19':'bone_cell 升4.6','H03':'bone_trigger'}
with open(os.path.join(ROOT,"08-施工文档","分件表.csv"),"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["编号","名称","对象数","三角面(实测)","顶点(实测)","非流形边","骨骼/行程"])
    for part in sorted(rep["parts"]):
        p=rep["parts"][part]
        w.writerow([part,NAMES.get(part,''),len(p["objects"]),p["tris"],p["verts"],p["nonmanifold_edges"],BONES.get(part,'bone_receiver 固定')])
bb=rep["bbox"]
docs={
"README-工程包总索引.md":f"""# 余烬热武器落地工程包 v37(真建模版)

按 v31 定版图真建模:Blender loft 扫掠/剖面挤出真网格(非方盒代理、非2D轮廓重绘),逐张渲染检查。先查看,未上传 GitHub。冷兵器未动。

## 模型文件(09-模型文件)
- `yujin-hot-weapon-v37.blend` 源文件(22分件/8骨骼/90帧动画/碰撞代理UCX隐藏集合/材质贴图节点)
- `yujin-hot-weapon-v37-LOD0.glb` 含骨骼动画(帧1步枪/30狙击/60步枪/90装弹),LOD1(50%)/LOD2(22%)同目录
- `yujin-hot-weapon-v37-rifle.obj` 步枪态静态

## 实测
- 步枪包围盒 X {bb['1'][0]:.2f}~{bb['1'][1]:.2f} cm;狙击 X {bb['30'][0]:.2f}~{bb['30'][1]:.2f} cm(总长128);装弹同84
- 总三角面 {rep['total_tris']};分件面数/非流形边见 `08-施工文档/分件表.csv` 与 `measure-report.json`
- 变形:核心+双环+枪口整段前滑34(环距21冻结,尾嵌合16),后托后滑10(导杆嵌合),上下护盖臂固定呈内缩,鳍升起投影悬浮镜(虚拟无碰撞),光块握把正上方舱盖翻68°光块升4.6。无弹夹无脚架。

## 目录
01形态效果图(定版原图+真模型渲染)/02白膜多视角(三态×侧45顶正背)/03爆炸分解/04分件单图(22件×效果侧/45/白膜)/05材质PBR(5材质2048三通道)/06拓扑UV(线框渲染+分件真UV布局)/07尺寸标注/08施工文档/09模型文件

## 如实边界
- 这是可进引擎的真网格+骨骼+UV+PBR,但美术精修未到定版图照片级:曲面倒角/雕刻细节/熔融纹理深度需建模师在 blend 上精修;贴图沿用 v35 程序化2048,非烘焙。
- 与 v32/v35 冻结值的修正:导杆间距5.5→2.4(原下杆穿开放三角框外露,与定版图不符);光块上抬7→4.6(原值光块悬空脱离舱座);鳍升55°→38°、贴腮18°→16°(按定版图姿态)。核心前滑34/后托10/环距21/总长84→128不变。
- 碰撞为 UCX 盒代理(6件),正式版按引擎规范细化;悬浮镜为虚拟投影不计碰撞。
""",
"08-施工文档/照书施工步骤.md":"""# 照书施工步骤(精修/导入)
1. 打开 09-模型文件/yujin-hot-weapon-v37.blend,单位 cm(scale_length=0.01),X枪口/Z上/Y宽,原点在步枪托后端地面投影。
2. 动画帧:1步枪/30狙击/60步枪/90装弹,线性插值;导出引擎时烘焙骨骼动画,骨骼名 bone_receiver/core/stock/cheek/fin/hatch/cell/trigger 不改名。
3. 精修顺序:先 H05/H06 双臂曲面与尖喙倒角→H01 机匣分型线→H02 握把菱纹法线→H07 核心熔融雕刻/贴图→H12 托框内侧。精修不得改冻结尺寸:总长84/128、核心滑34、后托滑10、环距21、光块x21.25~28.75。
4. UV 已展开(loft 沿程U/截面V,剖面件平面UV);改拓扑后重展并保持 05-材质PBR 贴图通道对应 M01~M05。
5. LOD:LOD0 全量,LOD1 50%,LOD2 22%(已导出GLB);引擎内按距离切换,骨骼共用。
6. 碰撞:UCX 集合6盒代理,导入时设为碰撞体不渲染;H17 悬浮镜无碰撞。
7. 材质:M01珍珠白/M02深红熔融(自发光0.55)/M03黑菱/M04深色金属/M05青蓝发光(自发光2.2);引擎内按 PBR 贴图+参数表重建。
8. 验收:三态侧面与 01-形态效果图/定版原图 对照剪影;量包围盒84/128;播动画查核心尾嵌合>0、导杆不脱孔、护盖臂不动、裸核心段无青蓝线。
""",
"08-施工文档/拓扑UV规格.md":f"""# 拓扑UV规格
- 总三角面 {rep['total_tris']}(LOD0),分件实测见分件表.csv;非流形边逐件统计在 measure-report.json。
- 拓扑:loft 扫掠四边面为主(截面20~24段,核心/环48段),剖面挤出件带倒角层;平滑着色。
- UV:loft U=沿程长/12cm、V=截面周向;剖面件 XZ 平面投影/12;圆柱周向展开。分件真UV布局图在 06-拓扑UV/分件UV。
- 线框拓扑渲染:06-拓扑UV/*拓扑线框*.png(真网格 wireframe 叠加,非AI示意)。
""",
}
for rel,txt in docs.items():
    with open(os.path.join(ROOT,rel),"w",encoding="utf-8") as f: f.write(txt)
# viewer html embed images (resized jpeg)
imgs=[]
for dirpath,_,files in os.walk(ROOT):
    for fn in sorted(files):
        if fn.lower().endswith((".png",".webp")) and "05-材质PBR" not in dirpath:
            imgs.append(os.path.relpath(os.path.join(dirpath,fn),ROOT))
imgs.sort()
cards=[]
for rel in imgs:
    try:
        im=Image.open(os.path.join(ROOT,rel)).convert("RGB")
    except Exception: continue
    im.thumbnail((760,760))
    buf=io.BytesIO(); im.save(buf,"JPEG",quality=72)
    b64=base64.b64encode(buf.getvalue()).decode()
    cards.append(f'<figure data-name="{rel}"><img loading="lazy" src="data:image/jpeg;base64,{b64}"><figcaption>{rel}</figcaption></figure>')
html=f"""<!DOCTYPE html><html lang="zh"><head><meta charset="utf-8"><title>余烬热武器工程包 v37 真建模版</title>
<style>body{{background:#14161a;color:#eee;font-family:sans-serif;margin:16px}}input{{width:100%;padding:10px;font-size:16px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(340px,1fr));gap:12px}}figure{{margin:0;background:#1e2126;padding:8px;border-radius:8px}}
img{{width:100%;display:block}}figcaption{{font-size:12px;word-break:break-all;padding-top:6px;color:#bbb}}</style></head>
<body><h1>余烬热武器工程包 v37(真建模版,{len(cards)}张图)</h1>
<p>真网格渲染:步枪84/狙击128/光块装弹,分件22件,白膜/爆炸/拓扑线框/真UV/尺寸标注。模型文件在整包 zip 的 09-模型文件。</p>
<input placeholder="搜索图名,如 H05 / 白膜 / 狙击" oninput="document.querySelectorAll('figure').forEach(f=>f.style.display=f.dataset.name.includes(this.value)?'':'none')">
<div class="grid">{''.join(cards)}</div></body></html>"""
with open(os.path.join(ROOT,"查看版.html"),"w",encoding="utf-8") as f: f.write(html)
print("viewer images",len(cards))
# zip
zpath=ROOT+".zip"
with zipfile.ZipFile(zpath,"w",zipfile.ZIP_DEFLATED) as z:
    for dirpath,_,files in os.walk(ROOT):
        for fn in files:
            full=os.path.join(dirpath,fn)
            z.write(full,os.path.relpath(full,os.path.dirname(ROOT)))
print("zip",zpath,os.path.getsize(zpath)//1024//1024,"MB")
n=sum(len(f) for _,_,f in os.walk(ROOT)); print("files",n)
