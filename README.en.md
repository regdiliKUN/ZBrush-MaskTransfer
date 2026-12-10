[简体中文](README.md) | **English** | [日本語](README.ja.md)

# MaskTransfer · ZBrush Plugin

Transfers a mask painted on one SubTool to another SubTool by surface position. The two models can have completely different topology and polygon counts, as long as they line up.
Useful after retopology or DynaMesh when you don't want to repaint the mask, and also for projecting colour onto just one area.

- Tested on **ZBrush 2022.0.5 / 2024.0.4 / 2025.0.1 / 2026.1**, both Chinese and English builds
- v1.0.3 adds a Japanese build: only the UI text differs, the code is the same as the Chinese and English builds
- The target's existing PolyPaint, mesh, polygroups and subdivision levels stay unchanged
- No duplicated SubTools, no confirm dialogs, no leftover temporary files, no UVs needed
- No Python needed, no manual plugin loading

![Real head test](docs/head-test.png)

Left: source model, only the lips unmasked. Middle: transferred to a head rebuilt with DynaMesh. Right: one more colour-only projection, only the lips get coloured.

> If you find it useful, please give it a ⭐ Star!

## Installation

1. Download the zip from [Releases](../../releases) and extract all of it.
2. Close ZBrush, double-click `install.bat` and press **1 = Chinese**, **2 = English** or **3 = Japanese**.
   If ZBrush is not found, drag the ZBrush installation folder onto `install.bat`. If it says it cannot write, right-click and choose "Run as administrator".
3. Open ZBrush and use it from **ZPlugin → Mask Transfer**. It compiles automatically on first start.

Uninstall: close ZBrush and double-click `uninstall.bat`.

## Usage

<img src="docs/panel.png" width="300" alt="Plugin panel">

1. Select the model that has the mask and click **Set Source**.
2. Select the model that should receive the mask and click **Transfer Mask**.

| Button | Description |
|---|---|
| **Invert Result** | Off by default: what is masked on the source is masked on the target too. Turn on to invert |
| **Dist** | Projection distance, default 0.1. Raise it if the models are further apart; lower it if it projects onto a neighbouring surface |
| **Restore Old Mask** | Goes back to before the transfer. Not available if you did something else after the transfer; use Ctrl+Z instead |

If the source has no mask, source and target are the same, the source cannot be found or nothing gets projected, the plugin tells you and leaves the model unchanged. See [使用说明.txt](使用说明.txt) (Chinese) for the full guide.

## Limitations

- The result is a hard-edged mask; gradients on the source become crisp borders.
- Areas with no matching surface on the source stay unmasked, such as caps DynaMesh adds automatically.
- If the source or target has hidden polygons, they are all shown again after the transfer.
- ZBrush 2027 has not been tested.
- Measured with 8 GB RAM: a 11.35-million-point target with a 5.12-million-face source takes about 2 minutes. Larger meshes are limited mainly by memory; when memory runs low ZBrush asks to delete undo history — click "OK" to continue, and "Restore Old Mask" is then unavailable for that transfer.

## How it works

1. Create a temporary 3D layer on the source and paint the mask into black-and-white PolyPaint.
2. Create a temporary layer on the target too, fill it white, use Project All with colour only, then turn it into a mask with Mask By Intensity.
3. That mask disappears together with the layer, so while it still exists, nudge the unmasked points slightly, then delete the layer.
4. When the layer is deleted only those points return to their original place; select them with Mask Changed Points and invert — that is the final mask.

After the layer is deleted, the target's vertices and colours are restored bit for bit, so there is no need to back up colours and project them back.

ZBrush behaviours discovered while making this plugin:
- Deleting a layer that is recording returns vertices, colours and mask to their state when recording started.
- Mask Changed Points only compares with the previous step and adds to the existing mask. If a Clear Mask step is inserted in between, no points get selected.
- When the source's normals face inwards, Project All gives no error and does nothing.
- Button names must not contain a half-width colon; it is treated as a path separator. On 2026, closing such a button with IClose crashes.
- To make ZBrush compile a plugin automatically at start-up, put an older `.zsc` next to it. That file must be compiled with the oldest version you support, otherwise older versions show a version error.

## Acceptance

The same automated test suite ran on every version and language, exporting OBJ before and after the transfer and comparing point by point: all 145 checks passed. See [验收记录.md](验收记录.md) (Chinese).

## Modifying / building

```
python generate_plugin.py
```

The source file is `zscript/MaskTransfer_body.txt`, UI text lives in `generate_plugin.py`, and output goes to `build/{zh,en,ja}/{2022,2025}/`. The 2022 build is for 2022 and 2024; the 2025 build is for 2025 and 2026.
Add `--test` to also generate a test build with self-check buttons; test meshes and checking scripts are in `tests/`.

## License

[AGPL-3.0](LICENSE)
