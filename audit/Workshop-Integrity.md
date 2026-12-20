# 《哈基米 · 雨夜编程》V1.0.2 订阅副本自查

[返回 README](../README.md) · [Steam 工坊](https://steamcommunity.com/sharedfiles/filedetails/?id=3856686335) · [订阅清单](Steam_SHA256SUMS.txt) · [逐文件比对](file-comparison.csv) · [测试记录](measurements.json)

**结论**　实际安装副本的入口和全部四个 JS 文件与本地 V1.0.2 逐字节一致。预览与发布配置的差异均已逐项核对。本次范围内未发现未说明的运行文件、外联行为或真实键盘监听。

This author review covers Steam Workshop item 3856686335, installed manifest 5251963254924115615. Five page files match the V1.0.2 build. The two isolated browser tests used the installed page directly. Neither session showed external requests. The Steam client and Wallpaper Engine host were outside the scope of this review.

## 快照边界

- 核验区间为 2026-12-20T13:29:18+08:00 至 2026-12-20T13:30:49+08:00，使用本机时间。
- Steam 应用 431960，作品 3856686335。已安装清单和客户端缓存的最新清单均为 5251963254924115615。
- 递归盘点得到 7 个常规文件，合计 2,466,505 字节，与安装记录相符。前后两次文件名、长度、时间戳和 SHA-256 一致。未见额外目录、隐藏文件、重解析点、其他硬链接、命名数据流或 EXE、DLL、额外脚本。
- [本地 V1.0.2 清单](../SHA256SUMS.txt) 对应 7 个文件，合计 1,725,861 字节。完整工程与发布 ZIP 中的壁纸文件均与本地目录相符。

## 订阅目录 SHA-256

| 文件 | 字节 | SHA-256 |
| --- | ---: | --- |
| art.js | 1,448,163 | `4c816236c9dec0eff0bf301ee7c72ea7b92c6e12f2a27b034d41285208916008` |
| index.html | 877 | `0669592d0fe9c6c3a7163775dc0862519c9efcce49aa92d93f9ab304ee3cecb8` |
| player.js | 3,642 | `91a746be7ef6fb930f8d5cd5c9411be4249939c5ad173e7ed6d77fb2e3e50ce8` |
| preview.gif | 993,450 | `1b27dd5c3187214bbecead16a9924fcf0e732dfd42a4284b149a50c81889f50b` |
| project.json | 3,759 | `0eeef0e134f4fb77c98601b3b4af7ee82e2d6a063eb2fb9e54870714979d777a` |
| scene.js | 9,988 | `c2cb31513946cbb325d889f830624d83b9248c9d3b155b40c2dc53f35ba781d0` |
| terminal.js | 6,626 | `e0620a2ee686257390619b4c3e61e6d68c49d6808a16bffa98e694c12b2d0d53` |

## 配置与预览差异

1. 本地包的 preview.png 为 480 × 270，Steam 版的 preview.gif 为 160 × 160，共 50 帧、2 秒。GIF 与编辑器预览和 [v1.0.1 分发记录](https://github.com/madoscp/Gemini-Rainy-Night-Coding/blob/v1.0.1/audit/Steam_SHA256SUMS.txt) 一致。已解析所有帧、扩展块和文件结尾。
2. [project.json](../runtime/project.json) 中，标题、说明、标签、可见性、预览名、内容分级附加项、配置版本、工坊编号与链接有差异。订阅版和本地版均指向 index.html，类型均为 web。工坊链接使用 Steam 协议，指向本作品。页面未读取该字段。
3. 14 项共有设置包括总开关、帧率及 12 项动效。去除编辑器补写的 index 和 order 排序差异后，各项的类型、文字、可选值和默认值完全一致。额外的 schemecolor 为主题色。
4. 对比上一版订阅副本，文件列表一致。index.html 和 preview.gif 保持原样，四个 JS 与 project.json 已更新。判定版本时使用实际安装清单和文件摘要。配置中的数值 version 并非作品发行号。

## 运行代码与图集

- Steam 订阅副本的入口及四个脚本与本地 V1.0.2 发布包逐字节相同。相较 V1.0.1，入口没有变化。四个脚本均通过 Node.js v24.18.0 语法检查。
- 入口依次加载 art.js、terminal.js、scene.js、player.js。内容安全策略限制脚本来源为本地，connect-src 为 'none'。打字与终端共用模拟时间线。检查未发现外部依赖、真实键盘监听、任意文件读取、动态执行脚本、系统命令或上传路径。
- art.js 为单次赋值，包含 48,413 个整数和一张 960 × 886 的内嵌 RGB PNG。严格解析 JSON，检查 PNG 签名、块顺序、CRC、解压结束和尾部。使用原画及九张遮罩独立重建，结果与本地包和实际订阅副本完全一致。
- 逐帧恢复两版本的逻辑坐标后，960 × 540 底图与全部区域映射未变。双手各 22 帧中静止帧不变，各有 21 帧发生变化。眨眼 6 帧、白猫 10 帧、鲸鱼 33 帧均未变化。

## 隔离页面测试

在 Chrome/159.0.8154.112 中直接加载已核对的**Steam 实际订阅副本**。分别启用离线模式和保留在线标志并阻断外联的模式。两个独立配置均禁用缓存，控制测试分别持续 15.585 秒和 15.58 秒。

- 每轮只观察到入口、四个本地脚本以及内嵌图集。未观察到外部请求、弹窗、下载或存储变化。浏览器调试连接由测试工具在本机建立。
- 遍历 12 个动效开关，检查 15、30、60 FPS 设置、20 FPS 宿主上限、暂停及恢复。总开关关闭后，两轮 3840 × 2160 截图与原始 4K 图的 RGB 差异均为 0 像素。
- 离线模式另用固定种子 24279 回放 19,613 帧，覆盖 3,287 个模拟打字事件。
- 扫描在订阅配置的英文更新日志中匹配到单词 keypress。该词位于 description 文本中。页面仅监听可见性和页面显示、隐藏事件。

本次为作者自查。结论仅适用于列明的快照与测试条件，未监控 Steam 或 Wallpaper Engine 宿主进程，也无法覆盖所有运行时状态或未来更新。

## 如何复查

使用 [verify.py](../verify.py) 核对完整订阅目录，再用 [inspect_art.py](../inspect_art.py) 检查图集。命令见 [README](../README.md)。[仓库清单](SOURCE_SHA256SUMS.txt) 覆盖除此清单自身外的公开文件。清单用于比较指定快照的文件字节，不提供独立数字签名。
