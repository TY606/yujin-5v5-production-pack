# 余烬 · 烬火熔炉 A3

在 [A2](../A2) 的几何与灯光基础上，接入[余烬材质库的固定版本](https://github.com/TY606/yujin-texture-assets/tree/3706afcee63b08e1c6f429ad5e0f1c682d5d1406)。下图由 Blender 4.3.2 Cycles 使用 2048 × 2048 原图渲染，经过 OIDN 降噪。尚未在游戏引擎中验证帧率、碰撞和自动 LOD 切换。

## A 点独立样板

Furnace-A3.blend 使用 17 套材质，含细化的反应堆、基座、管线和穹顶。对象与材质编号见 [hall.json](hall.json)。

![主厅](hall.jpg)

![反应堆与检修平台](core.jpg)

## 全图场景

Furnace-A3-Map.blend 使用 26 套材质，分区记录在 [map.json](map.json)。A 点保留全图原有结构与灯光，细节密度和独立样板有差异。

![全图内的 A 点](map.jpg)

![磁轨站](train.jpg)

![B 点](hub.jpg)

## 打开场景

保留本目录的文件结构。在此目录使用 Python 3.9 或更新版本执行以下任一命令，完成后再打开 blend 文件。

- 离线预览用 `python preview.py`。从 Maps-1.zip、Maps-2.zip、Maps-3.zip 校验并展开 512 像素贴图，保留已有原图。
- 还原上图用 `python setup_2k.py`。按需读取材质库的 8 个分卷，校验 Git 对象与 PNG 的 SHA-256，安装两个场景合用的 83 张原图，共 27 套材质。可直接从空目录结构安装，也可升级预览图。已修改的同名文件会阻止覆盖。
- 如已有原始分卷，用 `python setup_2k.py --source "分卷所在目录"`。运行 `python setup_2k.py --verify` 可只读核验 2K 文件。

两个场景共用相对路径 Maps/。如果打开后有粉色表面，检查 Maps/01_D.png 等文件是否在 blend 同级的 Maps 目录中，重新载入场景。

## 独立反应堆

三个 GLB 内嵌 512 像素贴图，可单独导入。各档仅包含底座与反应堆主体，样板的环境、灯光和程序化污渍留在 Blender 场景内。

| 文件 | 三角面 |
| --- | ---: |
| [Reactor_PBR_LOD0.glb](Reactor_PBR_LOD0.glb) | 28,004 |
| [Reactor_PBR_LOD1.glb](Reactor_PBR_LOD1.glb) | 12,796 |
| [Reactor_PBR_LOD2.glb](Reactor_PBR_LOD2.glb) | 5,612 |

## 复现与检查

按物体和原材质槽分配贴图。使用按米平铺的盒式投影 UV，接缝处仍可进一步手工展开，未生成独立光照贴图 UV。颜色及发光使用 sRGB，粗糙度与法线使用非颜色数据。金属度按材质设定。根据凹凸方向对照，法线按 G = 1 − G 转换，场景内使用节点，GLB 在导出前处理。原始贴图保持不变。11 和 20 号发光图为黑色，对应灯带使用独立发光色。

在 A3 目录执行。前两条只渲染，输出 PNG。提交的 JPG 使用 90% 分辨率，主厅与反应堆为 17 次采样，全图为 12 次，可用环境变量 SCALE 和 SAMPLES 设置。第三条检查场景外链、颜色空间以及 GLB 回读后的网格、UV 和面数。

```sh
blender -b Furnace-A3.blend --python-exit-code 1 -P shot.py -- hall core
blender -b Furnace-A3-Map.blend --python-exit-code 1 -P shot.py -- train hub map
blender -b --python-exit-code 1 -P validate.py
```

仅在需要从 A2 重新生成时执行下列命令。它们会重写 A3 场景、分配记录与 GLB，需保留相邻的 A2 目录并安装 ImageMagick 用于 GLB 贴图转换。

```sh
blender -b --python-exit-code 1 -P apply.py -- hall
blender -b --python-exit-code 1 -P apply.py -- map
python game_maps.py
blender -b --python-exit-code 1 -P apply.py -- game 0
blender -b --python-exit-code 1 -P apply.py -- game 1
blender -b --python-exit-code 1 -P apply.py -- game 2
```
