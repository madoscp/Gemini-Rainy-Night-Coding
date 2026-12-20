# 哈基米 · 雨夜编程 | Gemini · Rainy Night Coding

**V1.0.2 · Wallpaper Engine Web · Canvas 2D · 4K 像素壁纸**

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

## V1.0.2 更新

六枚键帽现在分别完整下沉和回弹。延长最快节奏下的按住时间，减少 15 FPS 时漏掉触底帧的情况。修正雨景与水面采样时序，并让总开关控制本地扩展动效。静态画面和其他动画图集帧保持原样。

Keycaps move as a unit, with clearer presses at 15 FPS. Rain and reflections use more consistent frame timing. The master switch also controls local effects.

## 订阅副本核验

2026-12-20，作者对 Steam Workshop **3856686335** 的实际安装副本完成自查。安装清单编号为 **5251963254924115615**，目录包含 7 个文件，共 2,466,505 字节。

- 页面加载的 5 个文件与本地 V1.0.2 逐字节一致，重新构建的 `art.js` 也与订阅副本一致。
- `project.json` 的发布信息与选项排序有差异，14 项共有设置的类型、选项和默认值保持一致。Steam 提供 GIF 预览，本地包提供 PNG 预览。
- 两次隔离页面测试只观察到 5 个本地文件和一张内嵌 PNG，未观察到外部请求。检查未发现真实键盘监听、额外可执行程序或下载执行代码的路径。
- 结论限于本次安装快照和测试条件，未覆盖 Steam、Wallpaper Engine 宿主进程或后续版本。详见[审计摘要](audit/Workshop-Integrity.md)和[测试记录](audit/measurements.json)。

The five page files match the local V1.0.2 build byte for byte. The published configuration and preview differ. No external requests were observed in either isolated browser session. This author review covers one installed snapshot.

[上一版 v1.0.1](https://github.com/madoscp/Gemini-Rainy-Night-Coding/tree/v1.0.1) · [上一版 Steam 清单](https://github.com/madoscp/Gemini-Rainy-Night-Coding/blob/v1.0.1/audit/Steam_SHA256SUMS.txt)

## 核对自己的订阅目录

在仓库根目录打开 PowerShell，把第一行替换成实际的订阅目录。以下两个可选工具仅使用 Python 3.9+ 标准库，只读文件，不执行壁纸脚本。

```powershell
$item = 'D:\SteamLibrary\steamapps\workshop\content\431960\3856686335'
python -B .\verify.py "$item"
python -B .\inspect_art.py "$item\art.js"
```

[verify.py](verify.py) 默认按 [Steam 清单](audit/Steam_SHA256SUMS.txt) 检查文件名和主数据流 SHA-256。完全一致时显示 `PASS steam 7/7 matching files`。若看见 `CHANGED`、`EXTRA` 或 `MISSING`，先确认版本及目录，再逐项检查差异。额外子目录和链接会被标记，工具不会跟随它们。检查本地发布包的 `wallpaper` 目录时加 `--local`，对应[本地 V1.0.2 清单](SHA256SUMS.txt)。

[inspect_art.py](inspect_art.py) 只解析已核验摘要的 `art.js`，检查单次 JSON 赋值、PNG 块边界及 CRC。两份壁纸清单的路径都从各自完整壁纸目录算起。[仓库文件清单](audit/SOURCE_SHA256SUMS.txt) 单独记录公开文件的摘要。

## 源码与美术资源

`runtime/` 中的 5 个文件直接复制自实际订阅副本。全部动画逻辑都在仓库里。体积较大的 `art.js` 含原画和帧图，仓库未附该文件、预览图、原始遮罩或视频。单独克隆仓库无法播放完整壁纸。

如需在本机复现，请先核验订阅目录，再将其中的 `art.js` 和 `preview.gif` **复制**到仓库的 `runtime/`。打开 `runtime/index.html` 即可在浏览器预览，预览 GIF 仅供宿主展示。请保留 Steam 管理的原文件。

作品使用 AI 辅助创作，动画通过程序实现。仓库用于阅读、学习和完整性核验。公开代码不代表授予美术素材的再分发许可。
