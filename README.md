# 生存创想 · SurvivalCreativity 简体中文汉化

**非官方汉化项目** | 原模组 1.3.0 | Minecraft Java 26.4 / 26.4.1 | Fabric / NeoForge | MIT

你可以在生存模式下临时进入独立的创造模式创想世界，先自由设计建筑，再回到现实世界，按照全息投影一步步收集材料、搭建建筑。还可以将建筑保存成跨世界使用的预制结构。

原作者：[Ortero](https://github.com/StefanStefanov741) · [原项目](https://github.com/StefanStefanov741/SurvivalCreativityMod) · [原模组 Modrinth](https://modrinth.com/mod/survivalcreativity)

## 下载与安装

进入 [Releases](https://github.com/mcxianyujun/SurvivalCreativity-zh_cn/releases) 选择其一：

| 文件 | 适用范围 |
| --- | --- |
| `SurvivalCreativity-fabric-1.3.0+26.4-zh_cn-r1.jar` | **完整汉化版**，Fabric；保留原模组 ID、版本及依赖 |
| `SurvivalCreativity-neoforge-1.3.0+26.4-zh_cn-r1.jar` | **完整汉化版**，NeoForge；保留原模组 ID、版本及依赖 |
| `SurvivalCreativity-1.3.0+26.4-zh_cn-r1-resourcepack.zip` | 单独使用原版模组时的轻量汉化资源包；无法覆盖原版代码中硬编码的文字 |

完整汉化版：按原模组要求安装对应加载器及 Fabric API（Fabric 版），将所选 JAR 放进游戏的 `mods` 目录。**不要与原版 SurvivalCreativity JAR 同时安装，也不要混装两种加载器版本。** 在游戏的“选项 → 语言”选择简体中文。无需另装资源包。

资源包：先安装原版 SurvivalCreativity 1.3.0，再将 ZIP 原封不动放入 `resourcepacks`，在“资源包”菜单启用，选择简体中文。它覆盖原版所有 274 条语言键，但硬编码英文仍可能出现；想获得完整汉化应使用上面的对应 JAR。

* Minecraft Java 26.4 / 26.4.1（Java 25）；Fabric Loader ≥0.19.5（推荐按原版要求使用 0.20.1+）及 Fabric API，或 NeoForge ≥26.4.0.0-beta。不要在其他 Minecraft 大版本强行混用。
* 汉化版保持原模组保存格式及网络标识，未主动迁移或重命名旧存档。更换任何模组前建议备份存档。
* 服务器玩法遵循原版规则，服务器端无需因客户端语言文件而替换；大型分享仍需要服务端安装原模组。

## 汉化范围

- 274/274 原版语言键：按键、界面、按钮、配置提示、HUD、聊天、错误和教程式操作提示。
- 10 个 Java 源文件中玩家可见的硬编码英语被改为可本地化文字，新增 13 条语言键，共 287 条；包括分层视图最小/最大坐标和朗读标签、剪贴板与聊天的材料清单、默认建筑及断线恢复名称、预制结构自动保存名称、独立世界显示名和分享的缺省名称。
- 完整 JAR 的模组列表名称与描述已本地化。原英文语言仍可用；文件名、技术日志、NBT 键、网络协议、坐标轴、按键符号和玩家自定义名称不强制翻译。
- 审查了上游 144 个 Java 源文件及资源目录，未发现内置教程书、Patchouli 指南或其他教程资源。提供[完整中文使用指南](docs/使用教程.md)，包括建造、预制结构、多人及共享说明。

## 验证与构建

见 [验证与构建说明](docs/验证与构建.md)。此发行版经过代码级、真实 Minecraft 语言格式化和包内容检查；并未宣称通过真实客户端多人存档的完整实玩测试。

如发现翻译错字、界面溢出或遗漏，请在本仓库 Issues 提交游戏版本、加载器、对应界面及截图。原模组玩法或崩溃问题请参照上游项目。

## 许可与致谢

原模组及原始语言文件为 **MIT License**，Copyright (c) 2026 Ortero。保留完整 [LICENSE](LICENSE) 和 [NOTICE](NOTICE.txt)。本仓库只托管汉化文件、可审阅的源补丁、构建验证工具及汉化发布资产，不冒充官方原作者。汉化由 mcxianyujun 发起，使用 OpenAI Dot 辅助完成并经用户授权发布；同样采用 MIT 许可。

### English summary

Unofficial Simplified Chinese localization for SurvivalCreativityMod 1.3.0. The resource pack works with the original mod; the separate localized Fabric and NeoForge JARs additionally externalize hard-coded player-facing strings and preserve the original mod ID/version, runtime behavior, network protocol and save schema. See the pinned upstream and MIT license. This is not an official upstream release.
