**简体中文** | [English](README.en.md) | [日本語](README.ja.md)

# 遮罩投射 MaskTransfer · ZBrush 插件

把一个 SubTool 上画好的遮罩，按表面位置转到另一个 SubTool 上。两个模型的拓扑和面数可以完全不同，只要位置贴合。
适合重拓扑、DynaMesh 之后不想重画遮罩的时候用，也适合只给某一块做局部颜色投射。

- 实测通过：**ZBrush 2022.0.5 / 2024.0.4 / 2025.0.1 / 2026.1**，中文版和英文版都测过
- v1.0.3 新增日文版（日本語）：只换界面文字，功能代码与中英文版相同
- 目标原有的 PolyPaint、网格、多边形组、细分级别都不变
- 不复制 SubTool，不弹确认框，不留临时文件，也不需要 UV
- 不需要 Python，不用手动载入插件

![真人头实测](docs/head-test.png)

左：源模型，只有嘴唇没遮住。中：投射到 DynaMesh 重建的头上。右：再做一次仅颜色投射，只有嘴唇上色。

<!-- GIF 占位 / GIF placeholder：录好后放到 docs/demo.gif，删掉下一行首尾的注释符号即可显示 -->
<!-- <p align="center"><img src="docs/demo.gif" width="720" alt="demo"></p> -->

> 觉得好用的话，点个 ⭐ Star 支持一下 · If you find it useful, please give it a ⭐ Star!

## 安装

1. 在 [Releases](../../releases) 里下载 zip，完整解压。
2. 关闭 ZBrush，双击 `install.bat`，按 **1 = 中文**、**2 = English** 或 **3 = 日本語**。
   没找到 ZBrush 时，把 ZBrush 的安装文件夹拖到 `install.bat` 上。提示写不进去时，右键选「以管理员身份运行」。
3. 打开 ZBrush，在 **Z插件 → 遮罩投射** 里使用。第一次启动会自动编译。

卸载：关闭 ZBrush，双击 `uninstall.bat`。

## 用法

<img src="docs/panel.png" width="300" alt="插件面板">

1. 选中带遮罩的模型，点 **设为源**。
2. 选中接收遮罩的模型，点 **投射遮罩**。

| 按钮 | 说明 |
|---|---|
| **反转结果** | 默认关：源上遮住的地方，目标上也遮住。打开后取反 |
| **距离**（Dist） | 投射距离，默认 0.1。模型离得远就调大，投到旁边的表面就调小 |
| **恢复投射前遮罩** | 回到投射之前。投射后做过别的操作时不能用，改用 Ctrl+Z |

源没有遮罩、源和目标相同、源找不到、投不到等情况都会给出提示，模型保持原样。完整说明见 [使用说明.txt](使用说明.txt)。

## 限制

- 结果是硬边遮罩，源上的渐变会变成清楚的边界。
- 源上没有对应表面的地方保持开放，比如 DynaMesh 自动补的封口。
- 源或目标有隐藏的面时，投射后会全部显示。
- 没有测过 ZBrush 2027。
- 实测 8GB 内存下，目标 1135 万点、源 512 万面约 2 分钟完成。再大主要受内存限制；内存不够时 ZBrush 会提示删除撤消历史，点「确定」继续，这次就不能用「恢复投射前遮罩」。

## 原理

1. 在源上建一个临时 3D 图层，把遮罩涂成黑白 PolyPaint。
2. 在目标上也建一个临时图层，填白后用 Project All 只投颜色，再用 Mask By Intensity 转成遮罩。
3. 这个遮罩会随图层一起消失，所以趁它还在，把没遮住的点轻轻推开，然后删掉图层。
4. 删图层时只有这些点回到原位，用 Mask Changed Points 选中它们再反转，就是最终的遮罩。

删掉图层后，目标的顶点和颜色会逐位还原，所以不用把颜色备份再投回去。

做这个插件时测出来的几条 ZBrush 规律：
- 删掉正在录制的图层，顶点、颜色、遮罩都会回到开始录制时的状态。
- Mask Changed Points 只和上一步比较，结果叠加在已有的遮罩上。中间插一步清除遮罩，就选不到点了。
- 源的法线朝里时，Project All 不报错，也不起作用。
- 按钮名里不能有半角冒号，它会被当成路径分隔符。2026 上用 IClose 关这种按钮会崩溃。
- 想让 ZBrush 启动时自动编译插件，可以在旁边放一个更旧的 `.zsc`。这个文件要用你支持的最老版本编译，否则老版本会弹版本错误。

## 验收

每个版本、每种语言都跑了同一套自动测试，投射前后导出 OBJ 逐点比较，145 项全部通过。详见 [验收记录.md](验收记录.md)。

## 修改 / 构建

```
python generate_plugin.py
```

源文件是 `zscript/MaskTransfer_body.txt`，界面文字在 `generate_plugin.py` 里，结果写到 `build/{zh,en,ja}/{2022,2025}/`。2022 版给 2022 和 2024 用，2025 版给 2025 和 2026 用。
加 `--test` 会另外生成带自检按钮的测试版，测试网格和核对脚本在 `tests/`。

---

## English

**MaskTransfer** copies the mask of one SubTool to another by surface position. The two meshes can have completely different topology and polygon counts, as long as they line up. Handy after retopology or DynaMesh, and for painting only one area with Project All.

- Tested on ZBrush 2022.0.5, 2024.0.4, 2025.0.1 and 2026.1, English and Chinese builds (Japanese build added in v1.0.3)
- The target keeps its polypaint, points, polygroups and subdivision levels exactly
- No duplicated SubTools, no confirm dialogs, no UVs, no Python

**Install:** download the zip from [Releases](../../releases), extract it, close ZBrush, run `install.bat` and press **2 = English**. If ZBrush is not found, drag its folder onto `install.bat`. Then open **ZPlugin > Mask Transfer**.

**Use:** select the model that has the mask and click **Set Source**. Select the model that should get it and click **Transfer Mask**. Raise **Dist** if the models are further apart. **Restore Old Mask** goes back to before the transfer, as long as nothing else was done since.

**Limits:** the result is a hard-edged mask. Areas with no matching surface on the source stay unmasked. Hidden polygons are shown again after a transfer. ZBrush 2027 is untested. With 8 GB RAM, an 11.3-million-point target takes about 2 minutes; when memory runs low ZBrush asks to drop undo history (click OK), and Restore Old Mask is then unavailable for that transfer.

## License

[AGPL-3.0](LICENSE)
