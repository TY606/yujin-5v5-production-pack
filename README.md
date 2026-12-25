# 《余烬》星球

这是星球总入口分支 `planet`。星球是独立游戏模块：入口像战甲游戏地图切换展示星球，点选区域接入场景，整个星球各区域互通、无区域限制。不与人物、个人竞技混层级。

![星球本体定版设计图](星球本体-定版设计图.webp)

## 仓库分支结构

```
余烬（仓库 TY606/yujin-production-pack）
├─ 总策划书        master-plan
├─ 人物            characters（总索引）
├─ 个人竞技        personal-arena（总索引）
│  └─ 5v5爆破      main（核电站）/ map1 / map2 / map3
└─ 星球            planet（本分支，总索引）
   ├─ 第一大区 首都Sector07        planet-region1-engineering-87
   ├─ 第二大区 熔核裂谷·能源工业   planet-region2-engineering-87
   ├─ 第三大区 澜渊海域·海洋       planet-region3-engineering-84
   ├─ 第四大区 极地                 planet-region4-engineering-87
   ├─ 第五大区 沙漠绿洲·太阳能     planet-region5-engineering-60
   └─ 第六大区 轨道港               planet-region6-engineering-87
```

## 六大区整包直达下载

点链接直接下载整包 zip，不用理解分支。仓库已改名 `yujin-production-pack`，旧链接会自动跳转。

| 大区 | 规模 | 整包下载 |
|---|---|---|
| 第一大区 首都Sector07 | 87项 / 9106图 / 333材质 | https://github.com/TY606/yujin-production-pack/archive/refs/heads/planet-region1-engineering-87.zip |
| 第二大区 熔核裂谷·能源工业 | 87项 / 10536图 / 372材质 | https://github.com/TY606/yujin-production-pack/archive/refs/heads/planet-region2-engineering-87.zip |
| 第三大区 澜渊海域·海洋 | 84项 / 8920图 / 336材质 | https://github.com/TY606/yujin-production-pack/archive/refs/heads/planet-region3-engineering-84.zip |
| 第四大区 极地 | 87项 / 6806图 / 261材质 | https://github.com/TY606/yujin-production-pack/archive/refs/heads/planet-region4-engineering-87.zip |
| 第五大区 沙漠绿洲·太阳能 | 60元素+大区层 / 3970图 / 180材质 | https://github.com/TY606/yujin-production-pack/archive/refs/heads/planet-region5-engineering-60.zip |
| 第六大区 轨道港 | 87项 / 10008图 / 348材质 | https://github.com/TY606/yujin-production-pack/archive/refs/heads/planet-region6-engineering-87.zip |

本总索引分支整包：https://github.com/TY606/yujin-production-pack/archive/refs/heads/planet.zip
（本分支只放总索引和星球定版图，不重复打包六大区数GB工程文件；各大区工程文件在上表各自整包里。）

## 每大区工程包内容（六区同标准）

逐元素单独文件夹：效果/白膜多视角、子件逐件多视角、坐标朝向/平面剖面路线、1.8米比例尺、室内单独拆、动作状态图、材质贴图包 zip、LOD/碰撞/面数/命名/UE5导入/灯光、拓扑侧背、参数卡/照书施工/边角规格。

## 如实边界

- 逐元素效果图多为程序工程示意渲染，AI写实图主要是每区设计原图（第二大区另有12张核心AI图），写实覆盖低于第一大区。
- 拓扑/UV/碰撞/LOD为示意非真实网格，禁止照描，建模后回填真数据。
- 材质贴图程序化非烘焙PBR；尺寸坐标为建议冻结值。
- 人物/NPC/HUD未进包（人物由作者本人处理）。
