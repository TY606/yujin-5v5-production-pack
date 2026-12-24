#!/usr/bin/env python3
import os,json,zipfile,csv,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from build_region2 import E,DISTRICTS,ROOT,coord,mats_for
from PIL import Image
base=os.path.join(ROOT,"03-元素层")
dirs={d[:4]:d for d in os.listdir(base)}
rows=[]; total_img=0; total_files=0; mat_count=0; zip_count=0; zip_bad=[]; img_bad=[]; ai_count=0
per={}
for e in E:
    eid=e[0]; d=dirs.get(eid)
    if not d: rows.append((e,None,0,0)); continue
    p=os.path.join(base,d); imgs=0; files=0; mats=0
    for root,ds,fs in os.walk(p):
        for f in fs:
            files+=1; fp=os.path.join(root,f)
            if f.lower().endswith((".webp",".png",".jpg")):
                imgs+=1
                if "效果-AI" in f: ai_count+=1
                try:
                    with Image.open(fp) as im: im.verify()
                except Exception: img_bad.append(os.path.relpath(fp,ROOT))
            if f.endswith(".zip"):
                zip_count+=1
                try:
                    with zipfile.ZipFile(fp) as z:
                        if z.testzip(): zip_bad.append(fp)
                except Exception: zip_bad.append(fp)
    matdir=os.path.join(p,"材质包")
    if os.path.isdir(matdir):
        mats=len([x for x in os.listdir(matdir) if os.path.isdir(os.path.join(matdir,x))])
    per[eid]={"dir":d,"imgs":imgs,"files":files,"mats":mats}
    total_img+=imgs; total_files+=files; mat_count+=mats; rows.append((e,d,imgs,mats))
# region/district imgs
extra=0
for layer in ("01-大区层","02-分区层"):
    for root,ds,fs in os.walk(os.path.join(ROOT,layer)):
        extra+=len([f for f in fs if f.lower().endswith((".webp",".png"))])
from collections import Counter
pri=Counter(e[6] for e in E)
size=sum(os.path.getsize(os.path.join(r,f)) for r,ds,fs in os.walk(ROOT) for f in fs if "_scripts" not in r)
stats={"elements":len([r for r in rows if r[1]]),"region_items":4,"total_items":len([r for r in rows if r[1]])+4,
"priority":dict(pri),"element_imgs":total_img,"layer_imgs":extra,"total_imgs":total_img+extra,
"ai_effect_imgs":ai_count,"materials":mat_count,"zips":zip_count,"zip_bad":zip_bad,"img_bad":img_bad[:20],
"files_element_layer":total_files,"pack_bytes_excl_scripts":size,"per_element":per}
json.dump(stats,open(os.path.join(ROOT,"终审复扫.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
# csv/md
with open(os.path.join(ROOT,"元素总清单.csv"),"w",newline="",encoding="utf-8-sig") as fh:
    w=csv.writer(fh); w.writerow(["编号","元素","分区","类别","优先级","建议尺寸","坐标(m)","材质种数","图数","文件夹"])
    for e,d,imgs,mats in rows: w.writerow([e[0],e[1],f"{e[2]} {DISTRICTS[e[2]]}",e[3],e[6],e[4],coord(e),mats,imgs,d or "缺失"])
md=[f"# 星球第二大区 熔核裂谷能源工业大区 元素总清单\n",
f"共 **{stats['total_items']}项**(大区层R01-R04 + 元素{stats['elements']}项 F001-F083),P0 {pri['P0']} / P1 {pri['P1']} / P2 {pri['P2']}。有效图{stats['total_imgs']}张(元素层{total_img}+大区/分区层{extra}),其中AI效果图{ai_count}张,其余为程序工程图/程序渲染形体示意;材质{mat_count}种,材质zip{zip_count}个。拓扑/UV/LOD/碰撞程序示意非真网格,材质程序化非烘焙,尺寸坐标建议冻结值。人物/NPC/HUD不做。\n",
"|编号|元素|分区|类别|优先级|建议尺寸|图数|材质|","|---|---|---|---|---|---|---|---|"]
for e,d,imgs,mats in rows: md.append(f"|{e[0]}|{e[1]}|{e[2]} {DISTRICTS[e[2]]}|{e[3]}|{e[6]}|{e[4]}|{imgs}|{mats}|")
open(os.path.join(ROOT,"元素总清单.md"),"w",encoding="utf-8").write("\n".join(md)+"\n")
# total index
cards=""
for e,d,imgs,mats in rows:
    if d: cards+=f'<li><a href="03-元素层/{d}/查看版.html">{e[0]} {e[1]}</a> {e[2]} {DISTRICTS[e[2]]} {e[6]} · {imgs}图 · {mats}材质</li>'
open(os.path.join(ROOT,f"全地图总索引-{stats['total_items']}项.html"),"w",encoding="utf-8").write(
f'<!DOCTYPE html><html lang="zh"><meta charset="utf-8"><title>第二大区熔核裂谷总索引</title><style>body{{background:#0c1424;color:#e8f2fa;font-family:sans-serif;line-height:1.9}}a{{color:#64e0ff}}</style><h1>星球第二大区 熔核裂谷能源工业大区 · {stats["total_items"]}项总索引</h1><p>大区层R01-R04见01-大区层;元素{stats["elements"]}项,有效图{stats["total_imgs"]}张,材质{mat_count}种。程序工程图示意,拓扑/UV非真网格,材质程序化非烘焙。</p><ul>{cards}</ul></html>')
open(os.path.join(ROOT,"README.md"),"w",encoding="utf-8").write(f"""# 星球第二大区 熔核裂谷能源工业大区 工程包
同一星球珍珠白流线+青蓝能量光轨,玄武岩裂谷+地热能源+工业制造,谷底能源河—崖壁梯田厂房—崖顶高原三层互通无区域限制,熔核环竖直圆环地标(夜景水平圆盘作废)。写实科幻非卡通,无现代元素/游戏UI/地球仿制。人物/NPC/HUD不做(用户自理)。
- 规模:{stats['total_items']}项(大区层R01-R04+元素F001-F083),P0 {pri['P0']}/P1 {pri['P1']}/P2 {pri['P2']};有效图{stats['total_imgs']}张(AI效果图{ai_count}张+程序工程图/程序渲染形体示意);材质{mat_count}种,zip{zip_count}个。
- 结构:01-大区层(定版设计图01-04+R01总览/R02平面/R03交通/R04剖面)/02-分区层(D01-D06)/03-元素层(逐元素文件夹:图/子件/材质包/参数卡/照书施工/边角规格/子件卡/查看版.html/材质zip)。
- 每元素:主体效果正侧背俯+白膜正侧背俯+拓扑正侧背俯+爆炸/坐标/尺度1.8m标杆/动态/入口近景/夜晚/黄昏/雨雾/破损/剖面/LOD0-3/碰撞/UV/位置/尺寸/组装/接口/地基/状态/室内平面/灯光/粒子/音效/性能/命名导入/验收/平面;子件4件×12图;材质4种×(材质球+四通道)+zip。
- 如实边界:效果图除AI效果图外为程序渲染形体示意(只定剪影配色光轨,表面细节以定版设计图01-04为准);拓扑/UV/LOD/碰撞/剖面程序示意非真实网格/UV/碰撞,禁止照描,建模后回填;材质程序化非烘焙PBR;尺寸坐标建议冻结值。
- 互通路线:F060入口门→F058枢纽→F031能源大道→F051步行桥→F010观景平台→F001熔核环;环线F055串D03/D04/D05,升降F022/F054连三层。无空气墙。
""")
print(json.dumps({k:v for k,v in stats.items() if k!="per_element"},ensure_ascii=False,indent=1))
