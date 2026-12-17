# 烬火熔炉 · A 点反应堆视觉样板

![试验大厅](hall.jpg)

本次验证两件事：原图的机械层次需要哪些结构，简化到游戏预算后会损失哪些特征。对照的是施工包 01 卷中的总体全景、A 点白模和反应堆单体图。全景里的列车横穿近景，而坐标表把轨道放在 X=80。地图保留文档位置，样板没有为构图把列车搬到 A 点。

## 文件与用途

- [Furnace-A2.blend](Furnace-A2.blend) 是独立打光样板。Reactor 集合包含六组反应堆零件，Hall 包含采光井、桥架和墙地结构。近景使用程序化材质、局部灯光、低密度体积散射和静态火花。
- [Furnace-integrated.blend](Furnace-integrated.blend) 已将六组反应堆装回 [三层初版](../Furnace3D.zip) 的 (30,60,0)。保留原地图的灯光、大厅、周围阀门与通道。单独样板的大厅没有覆盖全图。下图使用 Blender 的全图相机，尚未在游戏引擎实测。
- 三个 GLB 是独立的精简几何版本。均含主体与底座，位置共用地面原点。贴图、特效、物理和 LOD 切换仍需引擎侧制作。

![全图中的反应堆](ingame_layout.jpg)

## 造型评审

| 检查项 | 已调整 | 下一道工序 |
|---|---|---|
| 轮廓 | 上盖、纵向肋柱、分段套筒、环形基座分层。外侧弯管连接壳体与底座 | 按实际通行宽度验证外伸件。基座直径 14 米，台阶突出约 2 米。连同检修盖的总高 9.68 米，高出底座加核心建议值 0.48 米 |
| 表面 | 有色金属、镍边、护套与地面采用不同的粗糙度，叠加两档表面噪声 | 制作有明确热源、接触位置和水流方向的热变色、油痕、划痕遮罩，增加维修编号。避免把均匀噪点当成磨损 |
| 光线 | 降低雾密度与自发光覆盖面积，采光井冷光照亮背光外缘，暖光集中在设备内部 | 锁定实机曝光。逐一切换顶光、核心灯、体积雾，在相同机位检查暗处敌我轮廓。当前亮部仍有细节损失 |
| 场景 | 大厅层叠钢梁、弯管、检修平台和地沟把近景和远景分开 | 仍需统一工业标识、道具密度和老化方向。开放地图中的色调与封闭样板不同 |

![上盖与管路](core.jpg)
![管线近景](detail.jpg)

## 几何预算

四张图依次为左上精修、右上 LOD0、左下 LOD1、右下 LOD2。固定布光和镜头，关闭周围大厅与雾，特意保留了未烘焙的差别。精修六组模型在渲染倒角之前有 161116 个三角面，包含演示用静态火花。

![同机位比较](LOD.jpg)

| 文件 | 主体三角面 | 底座三角面 | 合计 |
|---|---:|---:|---:|
| [Reactor_LOD0.glb](Reactor_LOD0.glb) | 22424 | 5580 | 28004 |
| [Reactor_LOD1.glb](Reactor_LOD1.glb) | 9904 | 2892 | 12796 |
| [Reactor_LOD2.glb](Reactor_LOD2.glb) | 4184 | 1428 | 5612 |

LOD0 低于文档的 25000 和 6000 三角面上限。三档保留了外轮廓与台阶边界，未严格按 100/50/25 等比缩减。导入验证只检查网格、材质引用、三角面数和包围盒。尚未完成无重叠 UV、光照 UV、高模法线烘焙、碰撞体、动态粒子和 1080p 144 帧性能验收。

## 复现

Blender 4.3.2，从本目录执行。请在工作副本中使用后台命令，生成脚本会写入同名文件。先把上级目录的 Furnace3D.zip 解压到其所在目录，得到同级 Furnace3D/Furnace.blend。

```sh
blender -b -P A2.py -- hall core detail
blender -b -P assemble.py
blender -b Furnace-integrated.blend -P check.py
blender -b -P game.py
blender -b -P audit.py
blender -b Furnace-A2.blend -P compare.py
```

Cycles 原始输出为 PNG。展示图用 Intel Open Image Denoise 2.5.1 的 LDR sRGB 模式降噪后导出为 JPEG。工程无需外部材质库。

## 引擎迁移参考

- [Epic Games · Physically Based Materials](https://dev.epicgames.com/documentation/en-us/unreal-engine/physically-based-materials-in-unreal-engine)
- [Epic Games · Volumetric Fog](https://dev.epicgames.com/documentation/en-us/unreal-engine/volumetric-fog-in-unreal-engine)
