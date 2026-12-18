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
