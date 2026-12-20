# 余烬 C-01 突击兵人物完全体

C-01 突击兵人物完全体工程：素模 + 14 模块组装。含 Blender 工程、GLB、爆炸图与三视图。

> 说明：新建仓库被 GitHub 集成权限拦截（403），本包先放在现有公开仓库 `yujin-5v5-production-pack` 的 `c01-complete` 分支。仓库为公开，如需改私有请在 GitHub 仓库 Settings 里改。

## 文件清单（c01-complete/ 目录）

- `C-01-人物完全体.blend.part000/001/002` — Blender 工程分卷（原文件 207MB，单文件超 GitHub 100MB 上限故分卷）
- `C-01-人物完全体.glb.part000/001` — GLB 分卷（原文件 106MB）
- `C-01-爆炸图-front.png` — 爆炸图正面
- `C-01-完全体-front.png` / `side.png` / `back.png` — 完全体三视图

## 合并分卷

Windows（cmd，在 c01-complete 目录下）：

```bat
copy /b C-01-人物完全体.blend.part000+C-01-人物完全体.blend.part001+C-01-人物完全体.blend.part002 C-01-人物完全体.blend
copy /b C-01-人物完全体.glb.part000+C-01-人物完全体.glb.part001 C-01-人物完全体.glb
```

Linux / macOS：

```bash
cat C-01-人物完全体.blend.part000 C-01-人物完全体.blend.part001 C-01-人物完全体.blend.part002 > C-01-人物完全体.blend
cat C-01-人物完全体.glb.part000 C-01-人物完全体.glb.part001 > C-01-人物完全体.glb
```

SHA256 校验（合并后）：

- `C-01-人物完全体.blend`：`38b95db44d8ffd3124fefefd04816e763a37f5a22f9b4000cd62c6b32c1d9ec5`
- `C-01-人物完全体.glb`：`0f1d68488d3a24eaaefd1effcdbdb2f3e41f3c2d2dfbbe4808b23932e9b1e170`

## 打开方式

- `.blend`：用 **Blender** 打开编辑（工程源文件，模块可单独选中移动）。
- `.glb`：导入 **UE（Unreal Engine）** 或 Unity / Blender 查看使用。

## 已知残留

第一版完全体：平色材质无贴图、面罩无橙色 HUD、战靴略悬空。后续天池最高质量模块回来替换。
