# 《余烬》个人竞技

这是个人竞技总入口分支 `personal-arena`。5v5 爆破隶属于个人竞技，只是个人竞技下面的一个模式，不再挂仓库名、不与人物/星球混层级。

## 仓库分支结构

```
余烬（仓库 TY606/yujin-production-pack）
├─ 总策划书        master-plan
├─ 人物            characters（总索引）
├─ 个人竞技        personal-arena（本分支，总索引）
│  └─ 5v5爆破
│     ├─ 核电站（最初设计） main
│     ├─ 地图1 沉没都市     map1-sunken-city-10262
│     ├─ 地图2 沙漠绿洲     map2-desert-oasis-8752
│     └─ 地图3 极地科研站   map3-polar-station-9549
└─ 星球            planet（总索引）
   └─ 六大区       planet-region1 … planet-region6
```

## 5v5 整包直达下载

点链接直接下载整包 zip，不用理解分支。仓库已改名 `yujin-production-pack`，旧链接会自动跳转。

| 地图 | 规模 | 整包下载 |
|---|---|---|
| 核电站（最初设计，669张生产包） | 669图 | https://github.com/TY606/yujin-production-pack/archive/refs/heads/main.zip |
| 地图1 沉没都市 | 10262图 / 2048×2048原生 | https://github.com/TY606/yujin-production-pack/archive/refs/heads/map1-sunken-city-10262.zip |
| 地图2 沙漠绿洲 | 8752图 / 2048×1152原生 | https://github.com/TY606/yujin-production-pack/archive/refs/heads/map2-desert-oasis-8752.zip |
| 地图3 极地科研站 | 9549图 / 2048×1152原生 | https://github.com/TY606/yujin-production-pack/archive/refs/heads/map3-polar-station-9549.zip |

本总索引分支整包：https://github.com/TY606/yujin-production-pack/archive/refs/heads/personal-arena.zip
（本分支只放总索引，不重复打包三图数万张工程文件；工程文件在上表各自整包里。）

## 设计口径

240×180m、对角出生、中央断视线、折线≤35m、水可游（游速2.2m/s、潜约3秒、爬岸1.2秒固定点）。

## 如实边界

- 三图拓扑为AI工程示意，待真网格回填后才是可直接进引擎的拓扑数据。
