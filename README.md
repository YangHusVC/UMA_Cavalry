# UMA Cavalry

《Crusader Kings III》马娘与马娘骑兵机制 MOD。

## 仓库结构

- `mod/UMA/`：游戏实际加载、Steam Workshop 实际上传的 MOD 本体。
- `docs/`：构想、设计、研究、实现说明和路线图，不随 MOD 本体上传。
- `launcher/`：本地启动器描述文件模板。
- `tools/`：新设备部署和项目维护脚本。

整个目录由同一个 Git 仓库管理，但 CK3 只通过目录联接读取 `mod/UMA/`。

## 本地化

简体中文是当前开发基准语言。所有玩家可见的新对象、事件、决议、交互、修正和死亡原因都必须同步维护在 `mod/UMA/localization/simp_chinese/`。

## 当前实现

第一批垂直切片已经开始实现，具体状态与暂定数值见 `docs/implementation/implementation-status.md`。

