# 离线构建说明

[返回作品主页](../README.md) · [查看审计记录](../audit/Workshop-Integrity.md)

[pack.py](tools/pack.py) 将原画、原生像素帧和区域索引合成一个 `art.js`。[hands.py](tools/hands.py) 生成两组手部姿态，[eye.py](tools/eye.py) 生成眨眼帧，[glass.py](tools/glass.py) 限定雨景范围。四个文件均保留本地 V1.0.1 原始字节。运行壁纸时不调用这些工具。

## 构建所需输入

独立重建需要作者留存的下列文件，公开仓库未包含这些输入。从仓库根目录看，位置如下。

```text
src/
  source/
    wallpaper_native.png          960 × 540 RGB
    assets/masks/
      eye.png           cup.png          display.png
      lamp.png          star_pin.png     code.png
      hand_far.png      hand_near.png    kitten.png
```

[构建依赖](requirements-build.txt) 固定了 Pillow、NumPy、SciPy。审计复现环境为 Windows、Python 3.13.5、Pillow 11.1.0、NumPy 2.1.3、SciPy 1.15.3。原工程用于自动测试浏览器的 websocket-client 不参与打包。已有输入和上述环境时，在仓库根目录的独立副本中运行以下命令。

```powershell
python -B .\src\tools\pack.py
Get-FileHash -Algorithm SHA256 -LiteralPath .\src\wallpaper\art.js
```

脚本在导入时就会开始构建，请只在独立工作目录运行。它写入 `src/wallpaper/art.js`、`src/wallpaper/preview.png` 和 `src/work/areas.npz`，创建 `src/checks/`，并可覆盖这些输出。网页从 `runtime/` 加载。单独运行 `eye.py` 的研究模式另需 `eye_gold.png`。

## 图集格式

`art.js` 是一行 `window.HarborArt=<JSON>;`，发布版本行尾为 CRLF。对象中的 `image` 为一张 960 × 861 的 RGB PNG。图集前 540 行是原始画面，其后按像素顺序排列 93 帧，末尾 108 个像素补零。每组 `cels` 依次给出左边界、上边界、宽、高、帧数、起始像素偏移。

| 组 | 帧大小 | 帧数 | 起始偏移 |
| --- | --- | ---: | ---: |
| near | 71 × 59 | 22 | 518400 |
| far | 76 × 56 | 22 | 610558 |
| blink | 52 × 42 | 6 | 704190 |
| breathing | 57 × 47 | 10 | 717294 |
| whale | 48 × 52 | 33 | 744084 |

`project` 是场景像素与 104 × 136 虚拟编辑器之间的像素映射。`glass`、`beads`、`water`、`city` 限定玻璃和海湾动效。`clear` 用来恢复蒸汽遮住的底色，`prism` 与 `lamp` 标记发饰和灯光区域。

本次独立构建输出的 `art.js` 摘要为 `4c0fa405bc5dfc333bcdaa3ab8ec5634f8e856508b25747800067ca118509393`。换行方式和 PNG 编码环境可能影响文件摘要。检查订阅副本时须比较原始字节，不要先改写换行。
