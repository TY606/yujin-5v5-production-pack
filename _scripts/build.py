# -*- coding: utf-8 -*-
import os, sys, csv, json, zipfile, shutil, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from elements import E, DISTRICTS, DCENTER, SUBPARTS, MATERIALS
import draw as D

ROOT = os.path.expanduser("~/workspace/proactivity/planet-region4-engineering")
DESIGN = os.path.expanduser("~/workspace/proactivity/planet-region4-design")
SUB = "程序工程示意 · 非真网格"

def save(im, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path, quality=84)
def seed_of(code): return int(hashlib.md5(code.encode()).hexdigest()[:6], 16)
def coord_of(el, idx_in_district):
    code,name,dist = el[0],el[1],el[2]
    if dist=="R": return (0,0)
    cx,cz = DCENTER[dist]
    return (cx + (idx_in_district%4-1.5)*260, cz + (idx_in_district//4-1)*260)

def texture(base, rough, metal, seed, kind):
    r=np.random.RandomState(seed% (2**31))
    small=r.rand(32,32).astype(np.float32)
    img=Image.fromarray((small*255).astype(np.uint8)).resize((512,512),Image.BICUBIC).filter(ImageFilter.GaussianBlur(2))
    n=np.asarray(img).astype(np.float32)/255.0
    # crackle lines
    crack=(np.abs(n-0.5)<0.012).astype(np.float32)
    if kind=="BaseColor":
        arr=np.zeros((512,512,3),np.float32)
        for i in range(3): arr[:,:,i]=base[i]*(0.82+0.36*n)-crack*36
    elif kind=="Normal":
        gx=np.gradient(n,axis=1); gy=np.gradient(n,axis=0)
        arr=np.zeros((512,512,3),np.float32)
        arr[:,:,0]=128+gx*900; arr[:,:,1]=128-gy*900; arr[:,:,2]=235
    elif kind=="Roughness":
        v=np.clip((rough+(n-0.5)*0.25)*255,0,255); arr=np.stack([v]*3,-1)
    elif kind=="Emissive":
        glow=max(0.0, 1.0-rough*2.2) if base[2]>200 and base[0]<160 else 0.04
        arr=np.zeros((512,512,3),np.float32)
        for i in range(3): arr[:,:,i]=base[i]*glow*(0.4+0.9*crack+0.5*n)
    elif kind=="Metallic":
        v=np.clip((metal+(n-0.5)*0.08)*255,0,255); arr=np.stack([v]*3,-1)
    return Image.fromarray(np.clip(arr,0,255).astype(np.uint8))

def mat_ball(base, rough, seed):
    im=D.grad(512,512,(30,44,66),(12,20,36)); d=ImageDraw.Draw(im)
    for rad in range(190,0,-4):
        t=rad/190; c=D.lerp(tuple(min(255,int(b*1.25)) for b in base), tuple(int(b*0.35) for b in base), t)
        d.ellipse([256-rad-40*t,256-rad-55*t,256+rad-40*t,256+rad-55*t],fill=c)
    d.ellipse([150,120,225,175],fill=(255,255,255))
    im=im.filter(ImageFilter.GaussianBlur(1.2))
    return im

def docs(el, coord, folder, mats, parts):
    code,name,dist,cat,arch,prio,size,h,w,dep = el
    dist_name = DISTRICTS.get(dist,"大区层")
    faces = int(1800 + h*38 + w*6)
    lod=[faces, int(faces*0.55), int(faces*0.28), int(faces*0.12)]
    mat_lines="\n".join(f"- {m[0]}: BaseColor RGB{m[1]} / Roughness {m[2]} / Metallic {m[3]}（程序化贴图，非烘焙PBR）" for m in mats)
    part_lines="\n".join(f"{i+1}. {p}（子件文件夹 {i+1:02d}-{p}/，效果单体+白膜正/侧/背+拓扑正/侧）" for i,p in enumerate(parts))
    param=f"""# {code} {name} 参数卡

- 所属: {dist} {dist_name} | 类别: {cat} | 优先级: {prio}
- 建议尺寸（冻结建议值，量产前逐项冻结）: {size}；高 {h}m × 宽 {w}m × 深 {dep}m
- 大区坐标（原点=极光主尖塔基座，X东 Z北 Y上，米）: X={coord[0]:.0f}, Z={coord[1]:.0f}, 基准面 Y={'-80（冰下层）' if dist=='D04' else '0（冰面层）'}
- 朝向: 正面朝大区环线/主光轨方向，背面朝分区外缘；俯视以北为上
- 尺度基准: 人物 1.8m（仅比例尺参照，人物资产不在本包）；门高 2.4m，层高 4.5m，栏杆高 1.1m
- 面数预算: LOD0 {lod[0]} / LOD1 {lod[1]} / LOD2 {lod[2]} / LOD3 {lod[3]} 三角面
- LOD切换距离: 0-120m / 120-350m / 350-900m / 900m+
- 碰撞: UCX 凸包 3 块（主体/顶部/基座），可步行面单独做简单碰撞，见 28-碰撞体图
- UV: 展开图为程序示意（29-UV展开图），真UV以建模后网格回填；贴图密度 512px/m（近景）/ 256px/m（远景）
- 命名: SM_{code}_{name} / MI_{code}_材质名 / T_{code}_材质_通道；UE5 路径 /Game/Planet/Region4/{dist}/{code}/
- UE5导入: FBX 单位厘米（米×100），轴向 Z-up 转换，Pivot 在基座中心地面，导入后按坐标摆放
- 灯光: 昼景极光漫射+雪面反弹；夜景青蓝光轨自发光（Emissive 强度 2.5）+暖窗光（色温3200K）；见22/23灯光图
- 动作/状态: 开启态光轨/信标常亮+极光幕流动（见20）；关闭态仅环境光（见21）；雪载/融雪为材质参数切换
- 材质:
{mat_lines}
- 子件拆分:
{part_lines}
- 如实边界: 本文件夹工程图为程序工程示意渲染（单物件单视角），拓扑/UV/碰撞/LOD为示意非真实网格数据，禁止照描线；材质贴图程序化生成非烘焙；定版外观以设计原图（00-设计原图/）为准，建模后以真实网格回填拓扑/UV。
"""
    steps="\n".join(f"{i+1}. 制作子件「{p}」: 按子件文件夹效果单体定剪影，白膜正/侧/背定比例，尺寸按参数卡 {size} 的对应分量，完成后与相邻子件对接口。" for i,p in enumerate(parts))
    build=f"""# {code} {name} 照书施工

> 设计师照编号做，不用自行判断方案；数值以参数卡为准，图以工程图/子件图为准。

1. 建灰盒: 按高{h}m×宽{w}m×深{dep}m 拉主体体量，Pivot放基座中心地面，对照 05-白膜正面/06-白膜侧面/08-白膜俯视 修剪影。
2. 定朝向与坐标: 放入大区坐标 X={coord[0]:.0f} Z={coord[1]:.0f}，正面朝环线方向，对照 16-坐标摆放图/17-大区位置对照图 检查与相邻元素间距≥6m。
{steps}
{len(parts)+3}. 组装: 按 12-爆炸拆解图 编号自下而上拼合子件，接口缝隙≤0.05m，光轨带连续不断。
{len(parts)+4}. 剖面与室内: 对照 13-剖面图/19-室内内部拆解图 做内部层板与可进入空间，门高2.4m、层高4.5m。
{len(parts)+5}. 材质: 导入材质包zip内贴图，BaseColor/Normal/Roughness/Emissive/Metallic 五通道按参数卡色值建 MI_{code}_*，对照材质球图调 Roughness。
{len(parts)+6}. 拓扑: 按 09/10/11 拓扑示意密度布线（示意非真网格，禁止描线），四边面为主，曲面分段≥24。
{len(parts)+7}. LOD: 减面至 LOD0 {lod[0]} / LOD1 {lod[1]} / LOD2 {lod[2]} / LOD3 {lod[3]} 面，切换距离120/350/900m，对照24-27 LOD图。
{len(parts)+8}. 碰撞: 按 28-碰撞体图 建 UCX 凸包3块，可步行面单独简单碰撞，冰面摩擦系数0.35、室内地面0.8。
{len(parts)+9}. 灯光状态: 接入开启/关闭两态（20/21图），夜景 Emissive 强度2.5，昼夜对照22/23图验收。
{len(parts)+10}. 验收: 与设计原图同元素对照剪影/比例/配色/标志细节≥80%；正/侧/背/俯可区分；1.8m尺度对照（15图）无比例错误；路线连通（18图）可步行到达、无空气墙。
"""
    edge=f"""# {code} {name} 边角规格

- 雪载: 水平面雪层厚0.15-0.4m，屋面边缘冰挂长0.3-0.8m（远景LOD3可省略冰挂）
- 融雪湿面: 融冰湖/地热周边地面 Roughness 降至0.15 并加湿面反光，范围半径=元素宽×0.6
- 风雪遮挡: 背风面雪堆高1.2m，迎风面防风弧墙/导流肋按分区统一规格
- 极光反射: 玻璃/冰面材质开环境反射，极光幕为天空层（G079）统一驱动，不逐元素烘焙
- 破损状态: 冰裂纹贴花+局部雪崩堆积为可选状态层，默认关闭，开启时不改变碰撞
- 性能: 单元素DrawCall≤6（子件合并同材质），贴图总内存≤24MB，阴影投射仅LOD0/1
- 无障碍路线: 入口坡道坡度≤1:12，冰面步道加防滑光轨边带宽0.3m
- 与5v5地图3极地科研站关系: 不同模块，不共用资产与口径，本包为星球第四大区大世界场景
- 如实边界: 拓扑/UV/碰撞/LOD图为程序示意，材质程序化非烘焙，尺寸坐标为建议冻结值。
"""
    for fn,txt in [("参数卡.md",param),("照书施工.md",build),("边角规格.md",edge)]:
        with open(os.path.join(folder,fn),"w",encoding="utf-8") as f: f.write(txt)

def build_element(el, idx_in_district):
    code,name,dist,cat,arch,prio,size,h,w,dep = el
    seed=seed_of(code); coord=coord_of(el,idx_in_district)
    layer = "01-大区层" if dist=="R" else "03-元素层"
    folder=os.path.join(ROOT,layer,f"{code}-{name}")
    imgdir=os.path.join(folder,"工程图"); os.makedirs(imgdir,exist_ok=True)
    parts=SUBPARTS[arch]; mats=MATERIALS[arch]
    T=lambda s:f"{code} {name} {s}"
    main=[
      ("01-效果-正面.jpg", D.effect(arch,seed,"front",title=T("效果正面"),sub=SUB)),
      ("02-效果-侧面.jpg", D.effect(arch,seed,"side",title=T("效果侧面"),sub=SUB)),
      ("03-效果-背面.jpg", D.effect(arch,seed,"back",title=T("效果背面"),sub=SUB)),
      ("04-效果-俯视.jpg", D.plan(arch,seed,title=T("效果俯视"),sub=SUB)),
      ("05-白膜-正面.jpg", D.white(arch,seed,"front",title=T("白膜正面"),sub=SUB)),
      ("06-白膜-侧面.jpg", D.white(arch,seed,"side",title=T("白膜侧面"),sub=SUB)),
      ("07-白膜-背面.jpg", D.white(arch,seed,"back",title=T("白膜背面"),sub=SUB)),
      ("08-白膜-俯视.jpg", D.plan(arch,seed,title=T("白膜俯视"),sub=SUB)),
      ("09-拓扑-正面.jpg", D.topo(arch,seed,"front",34,T("拓扑正面"),SUB)),
      ("10-拓扑-侧面.jpg", D.topo(arch,seed,"side",34,T("拓扑侧面"),SUB)),
      ("11-拓扑-背面.jpg", D.topo(arch,seed,"back",34,T("拓扑背面"),SUB)),
      ("12-爆炸拆解.jpg", D.exploded(arch,seed,parts,T("爆炸拆解"),SUB)),
      ("13-剖面图.jpg", D.section(arch,seed,T("剖面图"),SUB)),
      ("14-平面图.jpg", D.plan(arch,seed,title=T("平面图"),sub=SUB,coord=f"X={coord[0]:.0f} Z={coord[1]:.0f}")),
      ("15-尺度对照-1.8米.jpg", D.scale_img(arch,seed,size,T("尺度对照"),"1.8m比例尺")),
      ("16-坐标摆放图.jpg", D.region_map(dist,f"X={coord[0]:.0f} Z={coord[1]:.0f}",T("坐标摆放"),SUB)),
      ("17-大区位置对照.jpg", D.region_map(dist,f"{dist} {DISTRICTS.get(dist,'大区层')}",T("大区位置"),SUB)),
      ("18-路线连通图.jpg", D.plan(arch,seed,title=T("路线连通"),sub="冰面-冰裂-冰下互通",route=True)),
      ("19-室内内部拆解.jpg", D.interior(arch,seed,T("室内/内部拆解"),SUB)),
      ("20-状态-开启.jpg", D.effect(arch,seed,"front",night=True,glow=True,title=T("状态开启"),sub=SUB)),
      ("21-状态-关闭.jpg", D.effect(arch,seed,"front",night=True,glow=False,title=T("状态关闭"),sub=SUB)),
      ("22-昼景灯光.jpg", D.effect(arch,seed,"front",night=False,title=T("昼景灯光"),sub=SUB)),
      ("23-夜景灯光.jpg", D.effect(arch,seed,"front",night=True,title=T("夜景灯光极光"),sub=SUB)),
      ("24-LOD0.jpg", D.topo(arch,seed,"front",22,T("LOD0"),SUB)),
      ("25-LOD1.jpg", D.topo(arch,seed,"front",38,T("LOD1"),SUB)),
      ("26-LOD2.jpg", D.topo(arch,seed,"front",58,T("LOD2"),SUB)),
      ("27-LOD3.jpg", D.topo(arch,seed,"front",88,T("LOD3"),SUB)),
      ("28-碰撞体图.jpg", D.collision(arch,seed,T("碰撞体"),SUB)),
      ("29-UV展开图.jpg", D.uv_img(seed,T("UV展开示意"),SUB)),
      ("30-尺寸标注-正面.jpg", D.dim_img(arch,seed,size,T("尺寸标注正面"),SUB)),
    ]
    for fn,im in main: save(im,os.path.join(imgdir,fn))
    # subparts
    for i,p in enumerate(parts):
        sd=os.path.join(folder,"子件",f"{i+1:02d}-{p}"); os.makedirs(sd,exist_ok=True)
        sseed=seed+i*131
        save(D.effect(arch,sseed,"front",title=f"{code} 子件{i+1} {p} 效果单体",sub=SUB),os.path.join(sd,"01-效果-单体.jpg"))
        save(D.white(arch,sseed,"front",title=f"{code} 子件{i+1} {p} 白膜正面",sub=SUB),os.path.join(sd,"02-白膜-正面.jpg"))
        save(D.white(arch,sseed,"side",title=f"{code} 子件{i+1} {p} 白膜侧面",sub=SUB),os.path.join(sd,"03-白膜-侧面.jpg"))
        save(D.white(arch,sseed,"back",title=f"{code} 子件{i+1} {p} 白膜背面",sub=SUB),os.path.join(sd,"04-白膜-背面.jpg"))
        save(D.topo(arch,sseed,"front",40,f"{code} 子件{i+1} {p} 拓扑正面",SUB),os.path.join(sd,"05-拓扑-正面.jpg"))
        save(D.topo(arch,sseed,"side",40,f"{code} 子件{i+1} {p} 拓扑侧面",SUB),os.path.join(sd,"06-拓扑-侧面.jpg"))
        with open(os.path.join(sd,"子件说明.md"),"w",encoding="utf-8") as f:
            f.write(f"# {code} {name} 子件{i+1} {p}\n\n- 单物件单视角: 效果单体1+白膜正/侧/背3+拓扑正/侧2\n- 尺寸: 按参数卡 {size} 对应分量，接口与相邻子件缝隙≤0.05m\n- 如实边界: 程序工程示意，非真网格，禁止描线。\n")
    # materials
    mdir=os.path.join(folder,"材质包"); os.makedirs(mdir,exist_ok=True)
    for mi,(mname,base,rough,metal) in enumerate(mats):
        md=os.path.join(mdir,mname); os.makedirs(md,exist_ok=True)
        save(mat_ball(base,rough,seed+mi),os.path.join(md,"材质球.jpg"))
        for kind in ["BaseColor","Normal","Roughness","Emissive","Metallic"]:
            texture(base,rough,metal,seed+mi*17,kind).save(os.path.join(md,f"{kind}.png"))
    zpath=os.path.join(folder,f"{code}-材质包.zip")
    with zipfile.ZipFile(zpath,"w",zipfile.ZIP_DEFLATED) as z:
        for base_dir,_,files in os.walk(mdir):
            for fn in files:
                full=os.path.join(base_dir,fn)
                z.write(full,os.path.relpath(full,folder))
    docs(el,coord,folder,mats,parts)
    return folder

def main():
    os.makedirs(ROOT,exist_ok=True)
    # design originals into pack
    ddir=os.path.join(ROOT,"00-设计原图"); os.makedirs(ddir,exist_ok=True)
    for fn in sorted(os.listdir(DESIGN)):
        if fn.endswith(".webp"): shutil.copy(os.path.join(DESIGN,fn),os.path.join(ddir,fn))
    counters={}; jobs=[]
    for el in E:
        dist=el[2]; idx=counters.get(dist,0); counters[dist]=idx+1
        jobs.append((el,idx))
    from multiprocessing import Pool
    with Pool(6) as pool:
        for folder in pool.starmap(build_element,jobs):
            print("done",folder,flush=True)
    # district layer
    for dist,dname in DISTRICTS.items():
        folder=os.path.join(ROOT,"02-分区层",f"{dist}-{dname}"); os.makedirs(folder,exist_ok=True)
        els=[e for e in E if e[2]==dist]
        save(D.region_map(dist,f"{dist} {dname}",f"{dist} {dname} 分区位置",SUB),os.path.join(folder,"分区位置图.jpg"))
        save(D.plan("terrain",seed_of(dist),title=f"{dist} {dname} 平面路线",sub="分区互通无限制",route=True),os.path.join(folder,"分区平面路线图.jpg"))
        with open(os.path.join(folder,"分区说明.md"),"w",encoding="utf-8") as f:
            f.write(f"# {dist} {dname}\n\n中心坐标 {DCENTER[dist]}（米，原点=极光主尖塔基座）。整个大区互通、无区域限制、无空气墙；冰面—冰裂—冰下三层经坡道/升降梯/磁轨连通。\n\n元素:\n"+"\n".join(f"- {e[0]} {e[1]}（{e[5]}，{e[6]}）" for e in els)+"\n")
    # lists
    rows=[]
    for el in E:
        rows.append([el[0],el[1],el[2],DISTRICTS.get(el[2],"大区层"),el[3],el[5],el[6]])
    with open(os.path.join(ROOT,"元素总清单.csv"),"w",newline="",encoding="utf-8-sig") as f:
        wcsv=csv.writer(f); wcsv.writerow(["编号","元素","分区","分区名","类别","优先级","建议尺寸"]); wcsv.writerows(rows)
    pcount={p:sum(1 for e in E if e[5]==p) for p in ("P0","P1","P2")}
    with open(os.path.join(ROOT,"元素总清单.md"),"w",encoding="utf-8") as f:
        f.write(f"# 星球第四大区 极地大区 元素总清单\n\n共 **{len(E)}** 项（大区层4+元素{len(E)-4}，8分区）。P0 {pcount['P0']} / P1 {pcount['P1']} / P2 {pcount['P2']}。\n\n每项标准: 工程图30（效果正/侧/背/俯、白膜正/侧/背/俯、拓扑正/侧/背、爆炸、剖面、平面、1.8m尺度、坐标、大区位置、路线、室内、状态开/关、昼/夜灯光、LOD0-3、碰撞、UV、尺寸标注）+ 子件5×6图 + 材质3种×（球+五通道）+材质zip + 参数卡/照书施工/边角规格。\n\n如实边界: 工程图为程序工程示意渲染，拓扑/UV/碰撞/LOD为示意非真网格，材质程序化非烘焙，尺寸坐标建议冻结值；定版外观以00-设计原图4张为准。人物/NPC/HUD不进包。\n\n|编号|元素|分区|类别|优先级|建议尺寸|\n|---|---|---|---|---|---|\n")
        for e in E: f.write(f"|{e[0]}|{e[1]}|{e[2]} {DISTRICTS.get(e[2],'大区层')}|{e[3]}|{e[5]}|{e[6]}|\n")
    # index html
    cards=""
    for e in E:
        layer="01-大区层" if e[2]=="R" else "03-元素层"
        cards+=f'<div class="card"><h3>{e[0]} {e[1]}</h3><p>{e[2]} {DISTRICTS.get(e[2],"大区层")} · {e[5]} · {e[6]}</p><img src="{layer}/{e[0]}-{e[1]}/工程图/01-效果-正面.jpg" loading="lazy"><p><a href="{layer}/{e[0]}-{e[1]}/参数卡.md">参数卡</a> · <a href="{layer}/{e[0]}-{e[1]}/{e[0]}-材质包.zip">材质包zip</a></p></div>\n'
    html=f"""<!DOCTYPE html><html lang="zh"><head><meta charset="utf-8"><title>星球第四大区 极地大区 工程包总索引</title>
<style>body{{font-family:sans-serif;background:#0d1626;color:#e8f2fc;margin:24px}} .grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px}} .card{{background:#16233c;border-radius:12px;padding:12px}} img{{width:100%;border-radius:8px}} a{{color:#7fd4ff}}</style></head>
<body><h1>星球第四大区 · 极地大区 工程包（{len(E)}项）</h1>
<p>冰原极光+冰下科研/能源。珍珠白流线尖塔+青蓝能量光轨/水晶，冰面—冰裂—冰下三层互通无区域限制。设计原图见 00-设计原图/。工程图为程序示意，拓扑/UV/碰撞/LOD非真网格，材质程序化非烘焙。</p>
<div class="grid">{cards}</div></body></html>"""
    with open(os.path.join(ROOT,"全大区总索引.html"),"w",encoding="utf-8") as f: f.write(html)
    print("ALL DONE",len(E))

if __name__=="__main__": main()
