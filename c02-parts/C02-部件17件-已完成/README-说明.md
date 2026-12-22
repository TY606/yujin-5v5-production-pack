# C-02 狙击手部件17件（最高档）

TRELLIS.2 1536_cascade / steps30 / 纹理4096 / 减面2M，逐件单独生成。每件原始 zip 含 GLB + preview_contact + preview_front + result.json。
因单 zip 超过 GitHub 100MB 上限，每件拆为 45MB 分卷（.part00、.part01、.part02）。

## 合并（Linux/macOS）
```bash
for z in *.zip; do :; done
# 对每件执行，例如：
cat "M01-头模面部_1536最高档.zip.part"* > "M01-头模面部_1536最高档.zip"
# 全部合并：
for p in *.zip.part00; do base="${p%.part00}"; cat "$base.part"* > "$base"; done
sha256sum -c SHA256.txt   # 注：SHA256.txt 行尾含大小注释，校验前取前两列，或用下方 python
```

## 合并（Windows PowerShell）
```powershell
Get-ChildItem *.zip.part00 | ForEach-Object { $base=$_.Name -replace '\.part00$',''; cmd /c "copy /b `"$base.part*`" `"$base`"" }
```

清单见 清单.md；未完成11件（M05/M06/M09/M10/M12/M13/M14/M15/M16/M18/M20）1536最高档多次OOM、天池额度告急停机，未降级、未包含在本包。
