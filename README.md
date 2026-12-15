# 哈基米 · 雨夜编程 | Gemini · Rainy Night Coding

**V1.0.1 · Wallpaper Engine Web · Canvas 2D · 4K 像素壁纸**

[Steam 创意工坊](https://steamcommunity.com/sharedfiles/filedetails/?id=3856686335) · [订阅副本审计](audit/Workshop-Integrity.md) · [Steam 校验清单](audit/Steam_SHA256SUMS.txt) · [逐文件对照](audit/file-comparison.csv)

雨落海湾，哈基米正为屏幕里的小鲸鱼写代码。两只手交替敲键，编辑器里的彩色代码也随之出现。窗上的水珠、咖啡的热气和睡着的小猫各有自己的节奏。

Gemini is coding a little world for a tiny whale on a rainy night. The typing and editor share a simulated timeline. The wallpaper does not read your keyboard. This repository contains the animation code, build scripts and integrity checks. Get the artwork with the [Steam release](https://steamcommunity.com/sharedfiles/filedetails/?id=3856686335).

## 运行方式

画面在 960 × 540 的网格上绘制，4K 屏幕以 4 倍整数显示为 3840 × 2160。默认 30 FPS，可选 15、30、60 FPS，并遵循宿主帧率上限与暂停设置。12 项动效可独立开关。壁纸本身不需要 Python、Node.js 或联网。

| 想了解的部分 | 对应文件 |
| --- | --- |
| 网页入口、资源顺序与内容安全策略 | [index.html](runtime/index.html) |
| 双手的按键节奏、屏幕代码、光标和滚动 | [terminal.js](runtime/terminal.js) |
| 像素图集、下雨、窗上水滴、反光、小鲸鱼和眨眼 | [scene.js](runtime/scene.js) |
| 帧率、暂停、总开关与各项设置 | [player.js](runtime/player.js) |
| 创意工坊标题、配置选项和预览文件名 | [project.json](runtime/project.json) |
| 离线制作图集、手部动作、眼睑与窗户遮罩 | [构建说明](src/README.md) · [源码](src/tools/) |

## 订阅副本核验

2026-12-15 对 Workshop **3856686335** 的本机订阅副本进行了作者自查。Steam 安装记录的清单编号为 `6444736175121794811`。订阅目录共 7 个文件，2,467,491 字节。

- `index.html`、`art.js`、`terminal.js`、`scene.js`、`player.js` 与本地 V1.0.1 逐字节相同。独立重建的 `art.js` 也得到相同的 SHA-256。
- `project.json` 有发布信息和设置排列差异。订阅版使用 `preview.gif`，本地版使用 `preview.png`。14 项共有设置的类型、文字、默认值及可选项一致。
- 在离线和保留在线标志但阻断外联的两次页面测试中，均只观察到 5 个本地文件及一张内嵌 PNG，没有观察到外部请求。未发现读取真实键盘输入、访问无关文件、下载执行代码的路径。未发现 EXE、DLL 或额外脚本。
- 结论限于上面的文件快照和页面测试，不涵盖 Steam、Wallpaper Engine 宿主进程或后续版本。详见[审计范围与证据](audit/Workshop-Integrity.md)。

The five files loaded by the page match the local V1.0.1 build byte for byte. The published metadata and preview differ. No external requests were observed in either isolated page test. This is an author review of one installed snapshot.

## 核对自己的订阅目录

在仓库根目录打开 PowerShell，把第一行替换成实际的订阅目录。以下两个可选工具仅使用 Python 3.9+ 标准库，只读文件，不执行壁纸脚本。

```powershell
$item = 'D:\SteamLibrary\steamapps\workshop\content\431960\3856686335'
python -B .\verify.py "$item"
python -B .\inspect_art.py "$item\art.js"
```

[verify.py](verify.py) 默认按 [Steam 清单](audit/Steam_SHA256SUMS.txt) 检查文件名和主数据流 SHA-256。完全一致时显示 `PASS steam 7/7 matching files`。若看见 `CHANGED`、`EXTRA` 或 `MISSING`，先确认版本及目录，再逐项检查差异。额外子目录和链接会被标记，工具不会跟随它们。检查本地发布包的 `wallpaper` 目录时加 `--local`，对应[本地 V1.0.1 清单](SHA256SUMS.txt)。

[inspect_art.py](inspect_art.py) 只解析已核验摘要的 `art.js`，检查单次 JSON 赋值、PNG 块边界及 CRC。两份壁纸清单的路径都从各自完整壁纸目录算起。[仓库文件清单](audit/SOURCE_SHA256SUMS.txt) 单独记录公开文件的摘要。

## 源码与美术资源

`runtime/` 中的 5 个文件直接复制自实际订阅副本。全部动画逻辑都在仓库里。体积较大的 `art.js` 含原画和帧图，仓库未附该文件、预览图、原始遮罩或视频。单独克隆仓库无法播放完整壁纸。

如需在本机复现，请先核验订阅目录，再将其中的 `art.js` 和 `preview.gif` **复制**到仓库的 `runtime/`。打开 `runtime/index.html` 即可在浏览器预览，预览 GIF 仅供宿主展示。请保留 Steam 管理的原文件。

作品使用 AI 辅助创作，动画通过程序实现。仓库用于阅读、学习和完整性核验。公开代码不代表授予美术素材的再分发许可。
