# 马耳与马尾模型制作说明

## 当前产物

- 原版来源：CK3 1.20.1.2 `gfx/models/pets/horses/ep2_horse_01.mesh`。
- 马耳：按 `bn_l_ear`、`bn_r_ear` 蒙皮权重提取，重绑至女性头部骨骼 `bn_h_head`。
- 马尾：按 `bn_joint25` 至 `bn_joint29` 蒙皮权重提取，重绑至女性躯干骨骼 `body_root`。
- 游戏资源：`mod/UMA/gfx/models/portraits/uma_horse_girl/`。
- Blender 源文件：`tools/blender/uma_horse_girl_accessories.blend`。
- 生成脚本：`tools/blender/build_horse_girl_accessories.py`。
- 检查脚本：`tools/blender/inspect_pdx_mesh.py`。
- 无界面预览脚本：`tools/blender/render_horse_girl_preview.py`。

## 工具链

- Blender 4.1.0。
- IO PDX Mesh 0.91.0。
- 插件在 Blender 4.1 的材质合并导入路径会调用已经移除的旧式上下文字典；脚本使用 `join_materials=False` 保留原始材质分件，导入和导出均可正常完成。

## 接入方式

- 马耳使用自有配饰基因 `uma_horse_ears`，共享 `head` 姿势。
- 马尾使用自有配饰基因 `uma_horse_tail`，共享 `torso` 姿势。
- `uma_horse_girl_visuals` 在角色具有 `uma_horse_girl` 特质时同时添加两项配饰。
- 普通角色的两个自有基因默认为空，因此不会显示耳尾，也不会占用或覆盖原版头饰、发型、衣服和披风基因。

## 已验证与待验证

- 已完成 Blender 导入、提取、重绑、导出和预览渲染。
- 已完成导出网格回读检查。
- 已在 CK3 隐藏后台模式中验证资源加载，日志没有 UMA 相关模型、贴图、基因或肖像修改器错误。
- 工作电脑不打开可见游戏或 Blender 窗口；因此常用肖像场景中的最终位置、动画穿模和实际材质表现仍需以后在允许显示的环境中目视验收，不得视为已完成。
