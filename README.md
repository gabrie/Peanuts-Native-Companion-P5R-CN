# Peanuts Native Companion - Persona 5 Royal CN

《女神异闻录5 皇家版》亚洲版下屏 companion 汉化适配包。

- 基础：igawa6/eden-duo-companions 官方发布包 1.1.1（官方只有国际版，亚洲版为本包适配）
- 适配：Lite+ 下屏 1280x960；模块按官方最新源码重编，只加亚洲版支持与中文解码
- 兼容游戏版本：亚洲版 1.0.2（TitleID `01004B10157F2000`，简体中文）
- 宿主要求：Peanuts 0.2.2.8 或更新（0.2.2.7 及更早不认亚洲版，会显示 Not Supported Yet）
- 汉化：下屏界面、地点名、日期时段、物品/技能/人格面具名与说明全部中文，术语按官方简中；自带中文字体图集，单 zip 自包含
- 实机验证：Retroid Pocket Duo Lite Plus 基本无问题
- 文件：`Persona5RoyalDS-1.1.1-official-lite-asia3-cn6.dsmod.zip`（2,122,591 字节）
- sha256：`6e9a29e26e4d81c3858f59ea4c149291d9e7ace9d3ece0bc498594df397b2585`

安装：游戏长按 → Add-ons → Install → Dual screen mods，选 zip。

下载：`Persona5RoyalDS-1.1.1-official-lite-asia3-cn6.dsmod.zip.b64` 是 zip 的 base64 文本，解码还原：

```sh
base64 -d Persona5RoyalDS-1.1.1-official-lite-asia3-cn6.dsmod.zip.b64 > Persona5RoyalDS-1.1.1-official-lite-asia3-cn6.dsmod.zip
```

源码：`source/` 目录（模块改动全文件 + 对上游 `d46ce94` 的 patch + 打包脚本，见 `source/README.md`）。

## License

GPL-3.0. See [LICENSE](LICENSE).

## 遇到的问题与解决（2026-12-23 补记）

- **亚洲版宿主不认**：官方 companion 与宿主只支持国际版（01005CA01580E000），亚洲版（01004B10157F2000）档案存在但不在发布列表。宿主侧把亚洲版加入发布列表（0.2.2.8 起，fork 仓库提交），companion 模块改亚洲版编号。
- **等长二进制补丁不够**：先试等长补丁改 TitleID，只改数据段不够——模块里还有 mov/movk 立即数编码的编号，漏改即失败（asia2 版）。最终按官方最新源码（与官方 1.1.1 包同版）重编模块：TitleID、`EN/`→`SC/`（简中目录是 SC 不是 CN）、`ALL_USEU.CPK`→`ALL_ASIA.CPK`、`region_useu`→`region_asia`。改动全文件与 patch 见 `source/`，说明见 `source/README.md`。
- **物品/技能名空白（原 companion 解码问题）**：亚洲版名称表把中文编码为 GB2312 顺序字形索引，官方解码器当不可解码丢弃，名字全空白。新增字形索引→UTF-8 表 `p5r_sc_glyphs.h`，名称表/说明/社交与状态标签都走它。
- **地图标记缺失**：玩家箭头/POI/敌人标记不显示，根因是美术记录 `p5r_art.rec` 里仍有 225 条 `EN/` 路径，改到亚洲版路径后恢复。
- **日历高亮错位（cn6 修）**：日期「18」与高亮重叠，根因是高亮偏移没随 1240×1080→1280×960 缩放，修正后基本无问题。
- 动态地点/日期/状态文本、加载语（放大字号）均已汉化，术语按官方简中；自带中文字体图集，单 zip 自包含。


## 完整源码（2026-12-24）

此前仓库只有成品包和部分源码记录，克隆下来编不了。现已补齐完整源码：
`source/` 下含 `native/`、`tools/`、`packages/Persona5Royal/`、`docs/`
（上游 igawa6/eden-duo-companions 基线 `d46ce94` 加本汉化/适配改动），
只收源码、不收编译过程文件。构建命令见 `source/BUILD.md`，
克隆后按命令可直接编译出 `01005CA01580E000.so`（已实测）。
Ubuntu 本地源码文件夹与本仓库 main 一致。
