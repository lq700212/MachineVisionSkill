# Skills 仓库变更记录

> 用于 git 提交时快速确认**本次改动了哪些 skill、各改了什么**。
> 记录按时间倒序排列（新版本在上）。各 skill 的详细历史见其目录下 `CHANGELOG.md`。

## 2026-12-27（本次·winforms-ui-debug 血泪60 Sunny DPIScale 字体缩放后手工测宽口径）

### 改动范围

1. **winforms-ui-debug**（文档补充）：SKILL.md 新增血泪第 60 条（AgingTestSystem 2.3.0 实锤）——
   - **现象**：主窗顶栏在 125% DPI 下"当前操作权限: 操作员"被挤成"操作/员"两行叠字，"烧屏测试"变窄；
   - **根因**：`Program.Main` 的 `Sunny.UI.UIStyles.DPIScale = true` 让 UIForm 显示阶段把控件字体
     按 DPI 缩小（顶栏 9pt→7.2pt @120DPI）；`LayoutHeaderColumns()` 按缩小后字体 `GetPreferredSize`
     重算列宽（145/157/103/58），但构造期 `lblProjectPrefix.Width` / `lblPermissionPrefix.Width`
     写死的是缩小前 9pt 口径（82/113px），Dock=Left 前缀占掉大半列，Fill 的"操作员"只剩
     32px（需 44px）→ 换行；
   - **修法**：删掉构造期 `PreferredWidth` 定宽；前缀宽与列宽在同一个 `LayoutHeaderColumns()` 里
     用同一次 `GetPreferredSize` 一起落，`OnShown` 幂等兜底再调一次；
   - **验证要点**：harness 必须同时设 `Sunny.UI.UIStyles.DPIScale = true` + PerMonitorV2 manifest
     （否则字体不缩、复现不出来）；量 `Fill 宽 ≥ GetPreferredSize.Width` 并 PrintWindow 截图目检
     （修复后 125% 下前缀 65/89、项目名区 65≥57、角色区 56≥44）。

### 验证结论

- 本次为文档补充（无脚本改动），数据来自 AgingTestSystem 2.3.0 实测修复与 harness 复测。
- **README 更新判断**：无需更新（README 对 winforms-ui-debug 的描述未提血泪条数，本次仅增补坑位案例，能力边界无变化）。
- **README 卫生核验**：`check_readme.py .` 见提交前结果。

### 建议 commit message

```
docs(winforms-ui-debug): 血泪60 Sunny DPIScale 字体缩放后手工测宽布局口径（AgingTestSystem 2.3.0 顶栏权限段两行叠字）
```

## 2026-12-05（本次·视觉硬件选型 v1.19.2 2D 硬件页示意图改由 skill 重绘）

### 改动范围

1. **视觉硬件选型**（v1.19.1 → v1.19.2）：
   - **根因**：2D 第 6 页「硬件选型」从工作区母版 `视觉检测方案.pptx` 复制，
     黄块相机/黑块镜头/灰块环光/蓝块物料全是母版内嵌形状；代码只替换文字/图片/
     表格，所以改 `ppt_scene.py` 不影响它，换工作区又跟着模板走。
   - **修复**：`two_d_ppt._fill_hardware_page()` 先清空母版左侧示意图区，再用
     `Scene` 重绘相机/矢量镜头/环形光/光锥/物料/平台 + 两条 WD 标注 + 引线；
     右栏产品图/说明/参数表仍按母版契约替换。
   - **`ppt_diagram.add_dim_v()` 新增 `text_cy`**：同侧两条平行 WD 标注文字可
     上下错开，320mm/220mm 不再压字。
2. **视觉选型测试**（v1.1.7 → v1.1.8）：新增 2 条契约（硬件页必须 Scene 重绘 /
   add_dim_v 保留 text_cy），全量 281 → 283。
3. **根 README**：视觉选型一览补「硬件选型页示意图也由代码重绘」，测试数量
   277 → 283。

### 验证结论

- 2D 正式项目：12 页，机检 **FAIL=0 / WARN=0**，P6 目检通过。
- `视觉选型测试` 全量：**283 项全部通过**（0 失败 0 错误 0 跳过，37.0s）。
- **README 更新判断**：需要并已更新（能力边界变化 + 测试数量过期）。
- **README 卫生核验**：`check_readme.py .` 见提交前结果。

### 建议 commit message

```
fix(视觉硬件选型): v1.19.2 2D 硬件选型页示意图改由 skill 重绘（不再依赖工作区母版，新增 text_cy 错开双 WD 标注，补 2 条防回退测试）
```

## 2026-12-05（本次·视觉硬件选型 v1.19.1 镜头反装修复 + 3D 硬件页画风统一）

### 改动范围

1. **视觉硬件选型**（v1.19.0 → v1.19.1）：
   - **删除产品图镜头 `lens_pic()`**：定焦镜头图前端朝右、远心朝左，代码按"朝左"
     统一旋转 270°，导致定焦镜头倒立（客户退回）。图片朝向无法自动判断，登记表
     换图即失效，故生成器一律改矢量绘制，物理上不可能画反。
   - **`lens_vec()` 重画**：卡口/镜筒高光/对焦环滚花/前端压圈/镀膜镜片，返回
     `front` 端面供 WD 标注引用；2D P4 已切换。
   - **新增 `camera_window()`**：3D 相机光窗统一入口，P4 两分支 + P6 硬件页共用。
   - **`three_d_ppt.py` P6 硬件选型页重画**：纯黑方块 → `Scene`（3D 相机 + 光窗 +
     半透明光锥 + 传送带 + 产品 + 1200mm WD 标注），与 P4 画风一致。
   - **`AGENTS.md`**：架构地图改"矢量镜头"，历史事故表补"镜头产品图反装"。
2. **视觉选型测试**（v1.1.6 → v1.1.7）：新增 `test_ppt_scene_contract.py` 4 条契约
   （front 在下端 / bottom 一致 / 禁止回退 lens_pic / 光窗几何），全量 277 → 281。
3. **根文档**：`README.md` 视觉选型一览"镜头产品图"改为"矢量镜头"。

### 验证结论

- 2D 正式项目：12 页，机检 **FAIL=0 / WARN=0**，P4 镜头镜片端朝下，目检通过。
- 3D 正式项目：12 页，机检 **FAIL=0 / WARN=0**，P6 硬件页与 P4 同画风。
- `视觉选型测试` 全量：**281 项全部通过**（0 失败 0 错误 0 跳过，23.4s）。
- **README 更新判断**：需要并已更新（README 明确写了"镜头产品图"，与改后实现不符）。
- **README 卫生核验**：`check_readme.py .` 见提交前结果。

### 建议 commit message

```
fix(视觉硬件选型): v1.19.1 镜头改矢量绘制修反装 + 3D 硬件选型页统一画风（新增 camera_window，删除产品图 lens_pic，补 4 条防回退测试）
```

## 2026-12-04（本次·视觉硬件选型 v1.19.0 系统方案页示意图重做）

### 改动范围

1. **视觉硬件选型**（v1.18.1 → v1.19.0）：
   - **新增 `tools/ppt_scene.py` 共用元件库**：`Scene` 统一画框与相机/镜头产品图/
     环形光剖面/穹顶光/同轴光/支架/传送带/机器人/光锥/引线，配色与字体集中一处；
     2D/3D 生成器只排位置，不再各自用色块拼图（旧版纯黑方块拼积木被客户说"太丑"）。
   - **镜头产品图统一入口 `lens_pic()`**：按库内镜头型号自动选远心/定焦图，旋转 270°
     前端朝下；因旋转后包围盒仍是未旋转尺寸，视觉前端补原生"前压圈"，尺寸标注只准
     引用该端面，C8 才能对齐。
   - **`two_d_ppt.py` P4 系统方案重写**：相机 → 镜头产品图 → 环形光 → 光锥 →
     工件（圆孔）→ XY 伺服平台；删除机器人/贴片头（右侧系统组成已交代）；镜头 WD 与
     光源 WD 两条标注左右分开，不再叠字。
   - **`three_d_ppt.py` P4 系统方案重写**：ETH（支架固定：相机+光窗+传送带+机器人）与
     EIH（相机挂机器人腕部：光锥从相机底部到产品面、FOV/点距文字左侧引线）两分支
     统一到 `Scene`。
   - **`ppt_layout.py` 收尾链路修 Windows 编码崩溃**：子进程注入 `PYTHONIOENCODING/
     PYTHONUTF8`，父进程打印加编码降级——避免机检已通过却因 GBK 控制台
     `UnicodeEncodeError` 让生成器 exit 1。
   - **`AGENTS.md` 架构地图**补 `ppt_diagram.py` / `ppt_scene.py` 两个唯一入口。
2. **根文档**：`README.md` 视觉硬件选型一览补"系统方案页由 `ppt_scene` 统一画风"。

### 验证结论

- 2D 正式项目（`project_config.json`）：12 页，机检 **FAIL=0 / WARN=0**，exit 0，预览目检通过。
- 3D 正式项目（`project_config_3d.json`，ETH）：12 页，机检 **FAIL=0 / WARN=0**，exit 0。
- 强制 `installation=EIH` 临时 selection：12 页、机检 **FAIL=0**，相机/光锥/标注层级正确。
- `视觉选型测试/tests/run_all.py` 全量：**277 项全部通过**（0 失败 0 错误 0 跳过，23.0s）。
- **README 更新判断**：需要并已更新（视觉选型一览点名的示意图模块新增 `ppt_scene`，
  读者对"系统方案页画风统一"的认知发生变化）。
- **README 卫生核验**：`check_readme.py .` → NG=0 / WARN=0 / RESULT=OK；
  `img_inventory.py .` 为历史遗留 NG（pixel2motion 文档死引用、技术评估模板示例、
  ppt-master 素材孤儿图），本次未新增/修改任何图片引用。

### 建议 commit message

```
feat(视觉硬件选型): v1.19.0 系统方案页示意图重做——新增共用 ppt_scene 元件库（镜头产品图/环光剖面/机器人/光锥），2D/3D P4 统一画风，修复 Windows 编码致机检误 exit 1
```

## 2026-11-28（本次·技术评估 v1.1.0 新 skill + 视觉硬件选型 2D/3D 客户版整册 + 弱模型加固）

### 改动范围

1. **技术评估**（新增，v1.1.0）：
   - 新增内部技术评估全流程 skill `tech-assessment`，沉淀自 RFID 过账项目（泰国工厂）内部评估。
   - 脚本 6 个：`init_project.py`（目录 + project.json）、`extract_images.py`（opencode 会话图片提取）、
     `crop_annotate.py`（裁剪 + 右侧标签标注 + 未裁剪警告）、`make_charts.py`（架构 / 工作量 / 甘特 / 风险矩阵 / 场景）、
     `new_report.py`（按模板生成文档骨架）、`verify_report.py`（17 项核验，含内容级检查）。
   - 模板 3 个：`project.example.json`、`report_template.md`（12 节通用结构）、`example_report.md`（合格样例，15 PASS）。
   - 覆盖项目类型：工业上位机、机器视觉、嵌入式、数据采集、网络改造、旧系统迁移、软件集成。
   - 三条铁律：必须标内部、每个数字有出处、每个未知项有验证动作。
   - **弱模型加固**：核验从“结构完整”升级到“内容不空洞”——结论禁空话、未知项要责任人和截止、
     风险对策禁“加强管理”、行动要有负责人/截止/产出；SKILL.md 增加执行卡与模型分工。
2. **视觉硬件选型**（v1.17.0 → v1.18.1）：
   - **v1.18.0 新增 2D 客户版 12 页生成器** `tools/two_d_ppt.py`（与 3D 共用
     `ppt_layout.py` 的页序/章节/目录构件；母版硬件页值替换；数据只读 `selection_result.json`；
     `scene`/`precision_chain`/`output_dir` 可配置；机检 FAIL 时退出码 1）。
   - **`ppt_layout.py` 上移共享能力**：`discover_template()` / `run_quality_check(pptx, selection=...)` /
     `export_preview()`；3D 改为复用，页序文档同步为 12 页。
   - **弱模型链路加固 11 项**：主入口改「按交付物三选一」+ 30 秒执行卡；机检透传 `--selection`
     修复追光者光源误判；2D/3D 生成器 selection 缺失自动补选型；`--text` 解析成功即落
     `project_config.json`；2D/3D config 互传双向拦截；`scene`/`precision_chain` 字段校验；
     无参数运行与 selection 缺失补完整命令示例；AGENTS.md 新增铁律 8/9 与 11 条事故档案。
   - **v1.18.1 新增 3D 点云缺省素材**：`assets/pointcloud_default/`（`pc_top`/`pc_slant_a`/`pc_slant_b`）；
     `three_d_ppt.py` 图位三级回退（实拍 → 缺省 → 占位），逐张独立判断；用缺省图标
     “同型号典型成像”且右侧要点改通用表述（不冒充本工件实测）；`--no-default-pointcloud` 可禁用。
3. **根文档**：README Skill 一览 14→15、目录树、仓库范围白名单同步；视觉硬件选型一览补
   2D 客户版整册与点云缺省素材；`.gitignore` 放行 `技术评估/`；`AGENTS.md` 放行清单同步。

### 验证结论

- **技术评估**：脚本全链路烟测通过：init → extract（从真实会话取回 373262B 原图）→ crop（1882×1054）→
  charts（5/5）→ new_report → verify。正样本：RFID 评估文档 `verify_report.py --strict`
  **15 PASS / 0 WARN / 0 FAIL**；合格样例 `example_report.md` **15 PASS / 0 WARN / 0 FAIL**。
  负样本：弱模型空洞文档 **14 PASS / 21 FAIL**（结论空话、责任方待定、对策空泛、行动未落实）；
  空骨架 **11 PASS / 1 WARN / 25 FAIL**；缺风险章节正确报 FAIL。
- **视觉硬件选型**：2D 正式项目 12 页、机检 FAIL=0 WARN=0、exit 0；3D 正式项目 12 页、
  机检 FAIL=0 WARN=0、exit 0；弱模型模拟（干净目录 + 一句话需求 → 12 页客户版）通过；
  换项目回归（0.3mm / 2s / 30×24 视野 + 尺寸测量 scene）文案随 config 切换；
  注入测试（3D config 误传、2D/3D config 互传、`scene` 键错、`precision_chain` 格式错）均按预期拦截。
  v1.18.1 三条：无实拍+缺省图 12 页 PASS（P7 三图齐全、页眉“同型号典型成像”）；
  `--no-default-pointcloud` 12 页 PASS（P7 占位框）；有实拍图 12 页 PASS（页眉仍为“实采”）。
- **README 更新判断**：需要并已更新（新增 skill、视觉选型能力边界与交付物变化）。
- **README 卫生核验**：`check_readme.py .` 见提交前结果。

### 建议 commit message

```
feat(技术评估,视觉硬件选型): 新增 tech-assessment v1.1.0（6 脚本+3 模板+内容级核验）；视觉选型 v1.18.0~v1.18.1 新增 2D/3D 客户版 12 页整册 + 点云缺省素材三级回退 + 弱模型链路 11 项加固
```

## 2026-11-27（本次·视觉硬件选型 3D 引导分支 + 输出目录同名；视觉选型测试 277 用例）

### 改动范围

1. **视觉硬件选型**（v1.15.3 → v1.17.0）：
   - **v1.16.0 新增 3D 视觉引导选型分支**：`tools/three_d_selector.py`（FOV 校核/点距/
     引导误差/RSS 误差预算/候选排序/Markdown 方案）、`config_template_3d.json` 需求模板；
     `three_d_cameras` 表 11 台（梅卡曼德 PRO S/M/NANO、Zivid 2+ M60、Photoneo PhoXi M Gen3、
     迁移 Epic Eye/Laser M V3、Cognex 3D-A5060、图漾 PS800-E1/VMD03-1230(C)），
     全部带官网来源与 `data_confidence`。误差预算设计目标 = 要求×80%；厂商
     `guidance_accuracy_mm` 优先于自算（自算标"估算，待样件实测"）；low 置信度不得作首选；
     `--part-may-rotate` 按外接圆校核；精度口径未声明直接 exit 2；`--customer` 生成客户交付版。
   - **v1.16.1 PPT 机检两处误判修复**：目录页因描述含"工作距离/视野"被当硬件页（标题须在
     页面顶部 1.5in 内）；C4 长正文（≥20 字）框高足够时豁免，短标注与矮框仍拦截。
   - **v1.17.0 输出目录改为与 PPT 同名**：默认 `<config 所在目录>/<PPT名>/`，PPT 去掉
     时间戳（重复运行覆盖），`_safe_name()` 清洗 Windows 非法字符；`--output` 仍可显式指定；
     SKILL.md/AGENTS.md/README.md 路径约定同步。
   - 数据库/工具：新增 3D 表；`database_updater.py` 兼容 3D 表写入。
2. **视觉选型测试**（v1.1.3 → v1.1.6）：
   - v1.1.4 新增 `test_3d_selection.py` 38 条（数据库 schema/可查证、FOV 两点插值、
     误差预算、厂商口径优先、参数校验 exit 2、旋转包络、推荐规则、客户版、注入），
     `run_all.py` core 层纳入，全量 233 → 271；
   - v1.1.5 新增 C4 多行正文豁免契约 3 条（274）；
   - v1.1.6 新增输出目录契约 3 条（2D 默认同名目录 / 3D 默认目录 / `_safe_name`），277。
3. **根文档**：`README.md` 测试基线 233 → 277（三处）、视觉硬件选型一览补 3D 分支、
   目录树同步；视觉选型测试一览补 3D 与目录契约。

### 验证结论

- **视觉选型测试**：全量 `run_all.py` **277/277 通过**，失败 0、错误 0、跳过 0（38.4s），
  退出码 0。
- 3D 实测结论（v1.16.0 记录）：梅卡曼德 PRO M 官方引导精度 ±1.5mm 不满足 0.5mm；
  PRO S 系列 FOV/精度至少一项不满足，全线在本项目约束下无可行型号；Photoneo PhoXi M Gen3
  与 Zivid 2+ M60 并列首选。
- **README 更新判断**：需要并已更新——能力边界（新增 3D 引导分支）与测试规模
  （233 → 277）均变化。
- **README 卫生核验**：`check_readme.py .` 见提交前结果。

### 建议 commit message

```
feat(视觉硬件选型,视觉选型测试): v1.16.0~v1.17.0 新增 3D 视觉引导选型分支（FOV/误差预算/置信度/客户版）+ 输出目录与PPT同名 + PPT机检两处误判修复；test: 277用例(+44 3D与目录契约)；docs(README) 基线277
```

## 2026-11-25（本次·readme v1.3.0 多端项目支持）

### 改动范围

1. **readme**（v1.2.0 → v1.3.0，来自 Sinan 双端项目"手机端一张图都没有"的实战缺陷）：
   - **SKILL.md 新增 1.1「先数清有几个端」**：顶层目录 / 各端工程文件 / AGENTS 路由表 /
     CI job 四个判定信号；产出端清单矩阵；1 端走单端骨架，≥2 端走多端骨架；
     **有界面的端必须有界面图**，无界面的端用架构图/接口示例代图。
   - **新增 4.2「多端骨架」**：系统全景端清单 → 按端分节（定位 + 独有能力 + 该端
     快速开始）→ 共享能力单节；端名全文统一、功能按端归属；手机竖图用
     `<p align="center">` + `<img width="220~280">`，不与桌面横图同表。
   - **新增 3.2「移动端截图」与 5.2「移动端截图纪律」**：AVD 无头模拟器 +
     `adb install` / `exec-out screencap` / `input tap|text`；真机状态栏脱敏；
     无模拟器时用 Flutter golden test 真实渲染兜底；设计稿截图只能标"界面设计稿"；
     iOS 仅 macOS 可截，不许用 Android 图冒充。
   - **新增多端图片目录规范**：`docs/images/<end>/`（desktop / mobile / web / shared）。
   - **check_readme.py 八项→十项**：新增 `--ends desktop,mobile,...`（每个端必须有对应
     H2/H3 小节 + 至少 1 张图，缺一项 NG；不传时自动探测 ≥2 端降为 WARN）；
     图片归属三口径（`docs/images/<end>/` 目录 / `<end>_`、`m_`、`d_` 文件名前缀 /
     该端小节内图片）；**修复只认 Markdown 图片语法**（`<img src>` 现也参与落盘检查
     与分端统计）；修复 ERR 级未计入 NG 的结论统计。
   - **img_inventory.py**：排除移动端宿主壳资源目录 `res/`（Android mipmap）与
     `Assets.xcassets/`（iOS AppIcon/LaunchImage），大小写不敏感。
2. **根文档**：`README.md` Skill 一览的 readme 行同步新能力（数端 → 分端截图 →
   十项核验 `--ends`）。

### 验证结论

- 本仓库自检：`check_readme.py .` → **NG=0 WARN=0 / RESULT: OK**；
  `img_inventory.py .`（跳过 19 个本地安装不入库目录）→ **RESULT: OK**。
- 实战基线：Sinan 双端项目按新流程重写 README（两端一览 + 桌面/手机分节 + 手机端
  7 张 AVD 实拍），`check_readme.py . --ends desktop,mobile` → NG=0 WARN=0，
  桌面 15 图 / 手机 7 图；`img_inventory.py`（`--skip-dir _build --skip-dir branding`）→ OK。
- **README 更新判断**：需要并已更新——readme skill 的能力边界变化（八项→十项、
  `--ends` 入口、多端支持），已同步根 README「Skill 一览」。

### 建议 commit message

```
feat(readme): v1.3.0 多端项目支持（先数端→分端骨架→移动端截图路径→check --ends 分端核验）；check_readme 八项→十项并认 <img src>；img_inventory 排除移动端资源目录；README 同步 readme 一览
```

## 2026-11-23（本次·视觉硬件选型 v1.15.1~v1.15.3 示意图标注修复 + 视觉选型测试 233 用例）

### 改动范围

1. **视觉硬件选型**（v1.15.0 → v1.15.3，连续三次客户退回修复）：
   - **v1.15.1 标注与实体对齐**：示意图 320mm/220mm 标注端点原写死 1.72/4.67，
     与相机顶 1.40、工件面 4.55 脱节（上端悬空、下端扎进工件、220mm 无刻度）；
     实体坐标全部变量化，新增 `add_dim_v()` 统一画法（竖线 + 两端刻度 + 尺寸界线 +
     文字居中）；`check_ppt_quality` 新增 **C8 尺寸标注对齐**机检（纯数字 mm 文本 +
     竖线时校验两端刻度与实体边界对齐，容差 0.08in）。
   - **v1.15.2 画法模块化**：新增 skill 内置 `tools/ppt_diagram.py`——`add_dim_v()`
     可直接收实体 shape 自动读 `top/height`，`None`/端点传反立即 `ValueError`；
     项目 `build_ppt.py` 改为 import 并在构建期 `self_check()`，不合格直接 `SystemExit`；
     SKILL.md 定为硬规则（禁止项目内自写标注函数/手写坐标）；顺带修复 C8 报错把
     `Length` 当英寸格式化（`y≈1280160.00in`）的问题。
   - **v1.15.3 WD 物理语义**：客户指出 320mm 起点在相机顶面——WD 应为镜头前端面→
     检测面；新增专用入口 `add_wd_dim()` 强制 `optic.bottom → target.top`，传
     `top_edge=` 直接 `TypeError`；光源下移 0.12in 避免标注界线贴光源顶；SKILL.md
     增加"物理语义"小节（正确/错误对照表 + 相机/镜头必须独立成块）。
   - `AGENTS.md` 事故档案补 2 条（标注脱节 / WD 起点取错）。
2. **视觉选型测试**（v1.1.2 → v1.1.3）：`test_ppt_quality_contract.py` 新增 **15 条**
   （C8 判定 4 条 + ppt_diagram 模块契约 7 条 + add_wd_dim 语义 4 条），全量 **218 → 233**。
3. **根文件**：`README.md` 测试基线 **218 → 233**（运行说明、Skill 一览、质量防线三处），
   视觉硬件选型一览补"示意图标注走内置 ppt_diagram + C8 机检（WD 从镜头前端面起算）"。

### 验证结论

- **视觉选型测试**：全量 `run_all.py` **233/233 通过**，失败 0、错误 0、跳过 0（18.4s）。
- 成品 PPT 实测：320mm 顶端 2.57in（镜头底）、220mm 顶端 3.02in（光源底），
  QC FAIL=0 / WARN=0（v1.15.3 记录）。
- **README 更新判断**：需要并已更新——触发条件为"skill 能力边界与测试规模变化"
  （新增 ppt_diagram 模块、C8 机检、用例 218 → 233）。
- **README 卫生核验**：`check_readme.py` 见提交前结果。

### 建议 commit message

```
fix(视觉硬件选型): v1.15.1~v1.15.3 示意图标注三次修复（端点对齐实体+C8机检 / 画法收敛到ppt_diagram模块+构建期self_check / WD固定镜头前端面起算禁止相机顶）；test: 233用例(+15 C8与模块契约)；docs(README) 基线233
```

## 2026-11-22（本次·视觉硬件选型 v1.15.0 精度口径语义修正；视觉选型测试 218 用例）

### 改动范围

1. **视觉硬件选型**（v1.14.0 → v1.15.0）：
   - **"测量精度 X"不再当整机公差分摊**：新增 `precision_basis=measurement_accuracy`，
     像素当量 = X ÷ 3；旧实现按 1/10 再 ÷3，0.5mm 被算成 16.7μm/px，比客户本意严 10 倍；
   - **"±X"带宽翻倍**：文本入口命中 `±` 自动写 `tolerance_type=bilateral`（带宽 2X），
     修复只填 `tolerance` 导致默认 unilateral 少算一半；
   - **precision_requirement 绝对优先**：即使 config 声明 `precision_model`，只要给了
     `precision_requirement` 就不再走 tolerance 分配，修复双链口径分裂；
   - **防呆放行/拦截**：明确"测量精度/检测精度"放行；只说"精度 0.5mm"仍 exit 2 要用户确认；
   - **默认分配 1/10 → 3/10**：视觉占整机 1/3 再 ÷3 ≈ 公差÷9，与基恩士/HSM 的 ÷10 同量级；
     `--check-config`、核验报告、config 模板、wizard 文案同步改 30%；
   - 版本号 `--version` → v1.15.0；`AGENTS.md` 故障模式表补 3 条本次教训。
2. **视觉选型测试**（v1.1.1 → v1.1.2）：新增 7 条精度口径语义用例（测量精度不分配、
   ±公差带宽翻倍、precision_requirement 优先于已声明 model、防呆放行/拦截、默认 30%
   口径、workflow exit code 放行），全量 **211 → 218**。
3. **根文件**：
   - `README.md`：测试基线 **211 → 218**（运行说明、Skill 一览、质量防线三处同步），
     Skill 一览补"测量精度与公差口径语义"。

### 验证结论

- **视觉选型测试**：全量 `run_all.py` **218/218 通过**，失败 0、错误 0、跳过 0（29.9s，退出码 0）。
- 本项目复跑：MV-CS050-10GM + MVL-MF7538M-ML + FL-R-7060-W 结论不变，核验 28 PASS +
  2 INFO，0 WARN / 0 FAIL（精度口径按项目配置不变）。
- **README 更新判断**：需要并已更新——触发条件为"skill 能力边界、入口命令、测试规模变化"
  （新增 `precision_basis` 字段语义、默认分配比例 30%、用例 211 → 218）。
- **README 卫生核验**：`check_readme.py` 见提交前结果。

### 建议 commit message

```
fix(视觉硬件选型): v1.15.0 精度口径按用户语义修正（测量精度直接÷3不再分摊 / ±公差带宽翻倍 / precision_requirement绝对优先 / 默认分配1/10→3/10对齐行业）；test: 218用例（+7口径语义）；docs(README) 基线218
```

## 2026-11-22（本次·ui-mockup-studio v1.4.0 新增品牌图标生成 + svg2res.py 一键转资源）

### 改动范围

1. **ui-mockup-studio**（v1.3.0 → v1.4.0）：
   - **新增步骤 7.5 品牌图标生成**：设计稿交付时顺带询问要不要出图标；4-6 款 SVG
     （128 viewBox 手算几何，底板渐变取选中方案 Token 色、白色符号、evenodd 挖洞透底）
     → `preview` 预览选款（浅/深底 × 48/32/20 阶梯截图目检）→ `convert` 一键转项目资源；
     触发词加入 description（"设计软件图标 / 出 logo / 设计 app icon"）。
   - **新增 `scripts/svg2res.py`**：`preview` 扫 SVG 目录生成选款预览页（语义自动取
     SVG 头注释，不重复维护文案）；`convert`/`convert-dir` 出 PNG 阶梯
     512/256/128/64/48/32/24/20/16 + 7 帧 ICO（16~256）。渲染链路：Edge headless 只渲
     一张 512 高清（`--force-device-scale-factor=4` + 必带 `--user-data-dir` +
     `--default-background-color=00000000` 保透明底），其余尺寸 PIL LANCZOS 缩。
   - **新增 `references/logo-playbook.md`**：图标设计手册（三步流程 / 同源口径 /
     几何红线 / 小尺寸纪律 stroke≥6·中心孔≥13·20px 可辨识 / 转资源接入）。
   - **换图标 = 换全三面清单**（AIris 实战回刷）：exe 内嵌 ApplicationIcon ≠ 运行窗口
     Window.Icon（需 `<Resource Include>` 否则运行时加载失败）≠ 界面品牌位，各面验证
     方法（ExtractAssociatedIcon 断言 / 启动截图任务栏帧 / 品牌位目检）写进 playbook；
     首刷翻车教训（直线弦光圈雪花感、瘦花瓣风车感）沉淀为几何红线。
2. **根文件**：
   - `README.md`：Skill 一览表中 ui-mockup-studio 能力描述补"品牌图标生成 + svg2res.py
     一键转资源"。

### 验证结论

- `svg2res.py`：`py_compile` 通过，`--help` 三子命令正常输出。
- SKILL.md frontmatter `name` 未动（仍是 ASCII slug），无热更新风险。
- **README 更新判断**：需要并已更新——触发条件为"skill 能力边界、入口命令变化"
  （新增图标生成环节与 svg2res.py 命令组，Skill 一览描述同步）。
- **README 卫生核验**：`check_readme.py` 见提交前结果。
- ui-mockup-studio 无独立测试套件（`check_mockup.py` 针对产出 mockup，本次未生成新稿）。

### 建议 commit message

```
feat(ui-mockup-studio): v1.4.0 新增品牌图标生成环节（步骤7.5 + logo-playbook + svg2res.py 一键转 PNG阶梯+ICO）；换图标=换全三面清单；README 同步能力描述
```

## 2026-11-21（本次·视觉硬件选型 v1.14.0 对照行业规范补齐硬约束；视觉选型测试 211 用例）

### 改动范围

1. **视觉硬件选型**（v1.12.1 → v1.14.0，三个版本合并提交）：
   - **v1.12.2 工作距离成硬约束**：`working_distance` 进配置模板；选型器按
     `mod`/`wd_range` 硬过滤并输出 `[镜头无匹配·WD约束]` 根因；核验器复查同一口径；
     新增 `magnification_at_wd()`（按厂家 `wd_mag_table` 拟合 `1/β=(WD-h)/f`，
     表内插值/表外标注外推），视野必须基于需求 WD 处倍率；新增 `tools/lens_audit.py`
     库外型号核查工具（缺官网字段拒绝判定）；数据库补 `mod`/`wd_range`/`resolution_mp`/
     `wd_mag_table`，新增 M7528-MP，`external_candidates` 留档库外型号结论。
   - **v1.13.0 精度口径去叠加**：新增 `resolve_precision_budget()` +
     `precision_model.mode` 显式区分 `system_budget`（整机公差×分配比例÷3）与
     `direct_measurement`（公差带÷10/4/6），修正旧实现"公差÷10÷3"比行业常规严 3 倍；
     核验新增"精度口径"检查；PPT 精度页改数据驱动，不再写死 ÷10÷3。
   - **v1.14.0 对照工控选型规范补 P0/P1/P2 缺口**：
     - 飞拍光源恒为空修复：`strobe` 三态（true 已核验 / false 硬排除 / null 未核验保留+WARN）；
     - 接口带宽校核：`camera_interface_status()` 按需求帧率算数据率，>80% WARN、>100% FAIL；
     - 快门类型参与选型：运动/飞拍硬排除卷帘，核验层卷帘+运动=FAIL；
     - 光学质量三件套：`_check_optics_quality()` 查景深（厂家值优先、公式估算标注）、
       镜头 MTF30 vs 相机奈奎斯特、艾里斑衍射；新增 `CheckResult.INFO` 诚实披露
       厂家未给数据的待确认项（不阻断交付、不假绿）；
     - 选型/核验口径统一：相机/镜头选型接收 `pixel_precision_max_mm`，光源 WD 按
       `max(20, 镜头WD-15)` 封顶，`tolerance_to_precision()` 标记废弃；
     - 弱模型可用性：新增 `--check-config`（只校验参数，exit 0/2）与 `--dry-run`
       （只选型+核验，不生成 PPT），`--help`/`--version` 重写；
       `config_template.json` 补 `is_fly_shooting`/`conveyor_speed`/`part_height_variation_mm`；
     - `SKILL.md` 补带宽/快门/光学质量/频闪三态判据，核验表扩到 15 行。
2. **视觉选型测试**（v1.1.0 内补充，144 → 211 用例）：
   - 新增 `test_industry_compliance.py`（8 条）：光学估算函数、带宽、快门、频闪三态、
     选型链口径一致；
   - `test_data_integrity.py` 补 WD/倍率表/库外候选完整性；
   - `test_selection_core.py` 补精度预算模型与核验口径用例；
   - `run_all.py`：`core` 层纳入新模块；**修复 Windows cp936 下子进程输出 GBK
     导致 12 条中文断言假失败**（`PYTHONIOENCODING=utf-8` 注入，任何 shell 下结果一致）。
3. **根文件**：
   - `README.md`：测试基线 **144/144 → 211/211**（运行说明、Skill 一览、质量防线三处同步）；
     视觉硬件选型/视觉选型测试能力描述补行业规范核验与自检入口。

### 验证结论

- **视觉选型测试**：全量 `run_all.py` **211/211 通过、0 失败、0 错误、0 跳过**
  （本次实跑，17.7s，退出码 0）。
- **本项目复跑**：MV-CS050-10GM + MVL-MF7538M-ML + FL-R-7060-W 选型结论不变；
  核验 28 PASS + 2 INFO（景深估算、MF7538 无 MTF30），0 WARN / 0 FAIL。
- **README**：`check_readme.py` 核验（见提交前结果）。
- **README 更新判断**：需要并已更新——触发条件为"skill 能力边界、支持格式、
  入口命令、测试规模变化"（新增 `--check-config`/`--dry-run`、行业规范核验、
  用例 144→211）。

### 建议 commit message

```
feat(视觉硬件选型,视觉选型测试): v1.14.0 对照行业规范补齐硬约束（频闪三态/接口带宽/快门/景深MTF衍射）+ 精度口径去叠加(v1.13.0) + WD硬约束与倍率表(v1.12.2)；test: 211用例（+行业规范8条，修复cp936假失败）；docs(README) 基线211
```

## 2026-11-20（本次·视觉硬件选型 v1.12.1 硬件页识别 + 公差崩溃修复；视觉选型测试 144 用例）

### 改动范围

1. **视觉硬件选型**（v1.12.0 → v1.12.1）：
   - `check_ppt_quality.py`：`is_hardware_slide` 改分级判定——标题精确命中
     **且**（≥2 个硬件标注框 **或** 含分辨率/像素/工作距离/视野等参数词）；
     新增 `has_hw_labels`，光源类型一致（C2）、两页参数一致（C3）、相机图（C7）
     只对带标注框的展示页执行，计算页仅参与 C1 旧型号残留与 C4 溢出。
     修复 11 页交付版把目录页 p2、计算页 p7 误判为硬件展示页、
     误报"未识别到光源类型标注/未发现产品图片"的问题（真实交付识别为 `[6,7]`、FAIL=0）。
   - `validate_selection.py`：新增 `resolve_precision_mm()` 统一口径解析
     （优先 `precision_requirement`，否则 `tolerance/10`），
     `_check_precision_chain`、`_check_magnification_window`、飞拍精度、远心必要性
     四处共用；修复 `precision_requirement` 显式 `null`（只填 `tolerance`）时
     `TypeError: '<=' not supported between NoneType and int` 崩溃；
     `--params` 模式用 `selection_result.project_info` 补齐视野等缺失字段，
     避免 CLI 单独核验时视野检查被静默跳过（贴片方案由崩溃变为 22 PASS/0 FAIL）。
   - `AGENTS.md`：历史事故档案补两条（目录/计算页误判、公差口径 TypeError）。
2. **视觉选型测试**（v1.1.0 内补充）：
   - `test_ppt_quality_contract.py`：新增目录页/计算页不误判、带标注框展示页
     仍执行 C2/C3/C7 等边界用例；
   - `test_selection_core.py`：新增 `TestValidateToleranceOnly`
     （只给公差口径不崩且 PASS、两个口径都缺必须明确 FAIL 而非崩溃）；
   - `SKILL.md`：`test_ppt_quality_contract.py` 能力描述补硬件页识别分级。
3. **根文档**：
   - `README.md`：测试基线 **139/139 → 144/144**（运行说明、Skill 一览、质量防线
     三处同步）。

### 验证结论

- **视觉选型测试**：全量 `run_all.py` **144/144 通过、0 失败、0 错误、0 跳过**
  （本次实跑，约 28s），退出码 0。
- **README**：`check_readme.py` 核验通过（见下方结果）。

### 建议 commit message

```
fix(视觉硬件选型): v1.12.1 硬件页分级识别（目录/计算页不再误判）+ validate_selection 只填 tolerance 崩溃修复；test(视觉选型测试): 补 5 条边界用例至 144/144；docs(README) 测试基线 139→144
```

## 2026-11-20（视觉硬件选型 v1.12.0 光源防幻觉 + 视觉选型测试 v1.1.0 六层体系）

### 改动范围

1. **视觉硬件选型**（v1.11.2 → v1.12.0）：光源防幻觉与交付可信度专项。
   - `light_selector.py`：删除代码内硬编码的 6 条光源，改读
     `config/hardware_database.json.light_sources`（唯一数据源）；库空/无匹配返回
     空型号 + `needs_expansion`，**禁止拼造型号兜底**；新增品牌优先级
     `追光者 > 孚根 > OPT > CCS`（逐层降级，`light_brand_priority` 可覆盖）与
     角度档位（定位/测量 60~90°、划痕/纹理 10~30°、通用 45°，`light_angle` 可强制）。
   - `validate_selection.py`：新增"光源可查证性"（verified + verification_url）与
     "光源内径覆盖"（内径 ≥ 视野对角线×1.1）两项核验；`--selection` 补传 light_source。
   - `vision_proposal_generator.py`：`precision_requirement ≥ 0.2mm` 且定位/贴装类
     时**硬阻断 exit 2**，给出"图纸公差还是设备精度"原话问法，
     `precision_basis_confirmed: true` 才放行；验收 FAIL/异常时 PPT 自动移入
     `output/_rejected/` 并 exit 1；`--hardware_page` 越界打印真实页码并中止；
     SKILL 补"WD/镜头被机械结构锁死时先反推最小靶面"分支。
   - `check_ppt_quality.py`：选中型号白名单，修复追光者 `FL-R-` 与旧型号触发词
     重叠导致的正确交付误杀；旧型号/历史假型号（`RL-150-120-W` 等）仍拦截。
   - `hardware_database.json`：入库追光者 FL-R 高角度 6 款 + 低角度 4 款（官网参数
     逐项抄录，verified=true + 官网链接）；孚根 FG-DR 2 款仅有型号页信息
     （内径/功率/WD 缺失），verified=false 待厂商确认。
   - `SKILL.md` / `AGENTS.md` / `README.md` / `config_template.json`：光源规则、
     口径判别三问、靶面反推、事故档案与配置项同步。
2. **视觉选型测试**（v1.0.0 → v1.1.0）：六层分区测试体系。
   - `run_all.py`：新增 `--layer smoke|data|doc|core|ppt|workflow`（支持逗号多层）、
     `--list`、`--failfast`；`--fast` 兼容旧用法（跳过端到端重层）。
   - 新增 `test_smoke.py`、`test_data_integrity.py`、`test_doc_contract.py`、
     `test_ppt_quality_contract.py`、`test_workflow_contract.py`；扩充
     `test_selection_core.py` 与 `test_ppt_pipeline.py`。
   - 新增用例覆盖：硬件库 schema/官网链接/假型号黑名单、文档引用与代码一致、
     当前型号白名单放行与旧型号拦截、退出码三态/产物 schema/幂等/口径硬阻断。
3. **根文件**：
   - `README.md`：按 readme skill 重新核对事实——徽章加 tests；新增"先验证，再使用"
     与"质量防线"章节；更新视觉硬件选型/视觉选型测试两行能力描述；**本地安装
     不入库清单 7 → 18 个**（删掉已不存在的 `dashi-ppt`，补 `ppt-master`、mem0 生态、
     `mes-station-master`、`multi-agent-batch-refactor`、`cli-hub-meta-skill` 等）；
     目录树与版本管理约定同步。
   - `AGENTS.md`：新增铁律"每次提交前必须判断 README 是否需要更新"（含触发条件、
     判断留痕、`check_readme.py` / `img_inventory.py` 核验命令），收尾清单加两项；
     新增"行尾纪律"小节。
   - `.gitattributes`（新增）+ `.gitignore` 放行：统一行尾 `text=auto eol=lf`、
     二进制 `binary`、`.bat/.cmd` 保留 CRLF；一次性把 `.gitignore` / `CHANGELOG.md` /
     盖章专员 3 个 md + 1 个 py + 视觉硬件选型 3 个 draft json 共 9 个 CRLF 文件
     归一化为 LF，根治"保存一次就整文件假 diff"（`CHANGELOG.md` 曾一次重写 1482 行）。

### 验证结论

- **视觉选型测试**：全量 `run_all.py` **139/139 通过、0 失败、0 跳过、27.4s（本次实跑）**；
  分层入口 `--layer smoke|data|doc|core|ppt|workflow` 均实跑通过。
- **README**：`check_readme.py` **NG=0 / WARN=0 / RESULT: OK**；
  `img_inventory.py`（跳过 18 个本地不入库目录）**RESULT: OK**，无死引用。
- **新增文件可见性**：5 个新测试文件在 `git status` 中均可见（白名单未拦）。

### 建议 commit message

```
feat(视觉硬件选型,视觉选型测试): 光源防幻觉+口径硬阻断+验收隔离(v1.12.0)；六层测试体系139用例(v1.1.0)；docs(README) 重写门户含质量防线+本地skill清单7→18；chore(AGENTS) 提交前必须判断README同步
```

## 2026-11-18（安装第三方 skill ppt-master 6.9.0；卸载 dashi-ppt；软件卸载清理快捷方式误删修复）

### 改动范围

1. **ppt-master**（第三方 skill，本地安装不入库 v6.9.0）：从
   https://github.com/hugohe3/ppt-master 的 `skills/ppt-master` 子目录（sparse
   checkout）安装到 `skills/ppt-master/`，含 SKILL.md、scripts/、references/、
   templates/、workflows/、requirements.txt；frontmatter `name: ppt-master` 已是
   kebab-case ASCII，无需改名，opencode 已加载。依赖按 requirements.txt 安装到
   本机 Python 3.11。`.gitignore` 未放行（保持不入库，git status 不显示该目录属
   预期）。
2. **dashi-ppt**（卸载，用户要求删干净）：删除 `skills/dashi-ppt/`（2877 files /
   118.0 MB，含 project/node_modules 与空的 output/exports，无用户产物），
   opencode 加载器已同步移除该 skill；README "本地安装、不入库" 8→7 并删登记行，
   目录树与文末引用同步。
3. **软件卸载清理**（`scripts/uninstall.ps1`，阶段 8）：快捷方式清理扫描加 `-File`，
   且仅匹配 `.lnk` / `.url`，避免把与软件关键词同名的目录或普通文件误当快捷方式删除。

### 验证

- `python scripts/attribution_guard.py` 退出码 0（skill 自带完整性校验通过）。
- 文件完整性：13094 files / 38.5 MB（与 sparse checkout 源一致）。
- opencode 系统加载器实证：`ppt-master` 已出现在可用 skill 列表（用户级
  `~/.config/opencode/skills`，无需重启）。
- Python 依赖全装（阿里云镜像，`PIP_EXIT=0`）：yaml/pptx/xlsxwriter/pathops/
  uharfbuzz/edge_tts/pymupdf/mammoth/markdownify/ebooklib/nbconvert/openpyxl/
  Pillow/numpy/requests/bs4/curl_cffi/flask/google-genai 全部 import 通过。
- 端到端冒烟：`project_manager.py init` → 单页 SVG → `finalize_svg.py` →
  `svg_quality_checker.py`（0 errors）→ `svg_to_pptx.py --quick-generate`
  产出 1 页 16:9 PPTX（12.9 KB，3 个原生形状：1 矩形 + 2 文本框，python-pptx
  可正常打开），postflight `quality_gate=passed`。
- 备注：Windows 上 `python3` 是 WindowsApps stub（退出码 9009），按 SKILL.md
  规则改用 `python` 执行即可，未改系统 PATH。
- dashi-ppt 卸载：`skills/dashi-ppt/` 已删除且路径不存在；`.config/opencode`
  与当前工作目录全文检索无 `dashi-ppt` 残留引用（CHANGELOG 历史条目除外）；
  opencode 系统通知该 skill ID 已不可用。无 junction/符号链接需要清理。
- `uninstall.ps1` PowerShell 语法解析通过（`Parser::ParseFile` 0 error）。

### 建议 commit message

```
docs(skills): 安装 ppt-master 6.9.0、卸载 dashi-ppt（均不入库，README 一览 8→7）；fix(软件卸载清理): 阶段8 快捷方式只清理 .lnk/.url
```


## 2026-11-18（本次·ui-mockup-studio v1.3.0 方案差异度大改）

### 改动范围

1. **ui-mockup-studio**（v1.2.0 → v1.3.0）：反同质化大改——用户反馈 A-E 方案
   "配色、控件设计风格差异不大"，本次把差异轴从"密度/圆角/主色/留白"四维扩为
   **9 基因**（色相/明暗/圆角/密度/质感/字体/强调/壳构图/动效性格）。

### 各文件改动

- `templates/mockup_base.html`：内置 5 方案 Token 重校准（跨 5 个色相家族，修复
  b 与 d 主色 hex 相同事故）；新增 `--font`/`--shell`/`--dur-*`/`--ease-*` Token；
  5 种壳层构图 variant CSS（sidebar/tabs/dock/cmdbar/iconrail，同一 DOM 重排）；
  门面页 `data-layout` 布局分叉机制；深色 `--grid` 写死青色修复；VAR_NAME/CARD_MOOD/
  规范视图文案同步。
- `scripts/check_mockup.py`：核验 29 → **33 项**，新增 C23 主色色相家族差异（FAIL）、
  C24 基因对差计数 ≥5/10（FAIL）、C25 字体差异（WARN）、C26 壳层构图差异（FAIL）。
- `SKILL.md`：铁律 1/2 修订（基因池可追溯、data-layout 例外）；步骤 2 重构
  （2a 从 14 原型基因池抽 5 个 + 2b 每原型独立 galaxy 检索产出基因卡）；步骤 3 重写
  （9 基因红线 + 出厂 Token 禁止原样交付、每次重校准）；核验口径 29 → 33 项。
- `references/design-playbook.md`：第五节重写（5.1 基因池 14 原型 / 5.2 出厂方案表 /
  5.3 九基因红线 / 5.4 壳形态库）；第六节动效改"结构照抄、性格随方案"；破相清单 +3 行。
- `references/mockup-spec.md`：Token 说明补 9 基因分组；新增 2.4 data-layout 小节；
  7.3 checklist 更新。
- `references/galaxy-map.md`：新增"按风格原型检索"词组表（14 原型）；选型产出
  6 → 8 决策（补字体气质、壳层构图）；两栈映射表补 `--font` 行。

### 验证结论

- 生成验证稿 → `check_mockup.py` **33 项全 PASS / 0 WARN**；
- 注入测试（b 主色=d → C23 FAIL；删 `--shell` → C26 FAIL）拦截有效；
- Edge headless 截图 5 方案目检：A 深蓝侧栏 / B 浅白顶栏Tab / C 暖橙底部Dock /
  D 翠绿命令条 / E 暗紫图标窄栏，配色·构图·质感·密度全部拉开。

### 建议 commit message

```
feat(ui-mockup-studio): v1.3.0 方案差异度大改（9基因+5壳构图+data-layout分叉+check C23~C26；内置5方案重校准跨5色相家族修b=d事故；基因池14原型每次抽5个；核验29→33项全绿）
```

## 2026-11-17（本次·ui-mockup-studio v1.2.0 卡片体系）

### 改动范围

1. **ui-mockup-studio**（v1.1.0 → v1.2.0）：卡片体系重构（AgingTestSystem 真实设计稿回刷）。
   - `templates/mockup_base.html`：`.card` 升级三段结构（`.card-h` / 卡身 / `.card-f`，
     卡头卡脚 `flex:0 0 auto` 不被压缩）+ `.card-h.band` 通栏卡头（避开项目 `.bar`
     进度条同名塌陷）+ 卡片 Token 族（`--card-r/-pad/-gap/-line/-hi/-lift/-hover-border/-well`，
     五方案只覆盖质感 Token）+ 9 种职责变体（容器/指标/列表/告警/顶线/内嵌/瓦片/折叠/玻璃，
     `.card.focus`/`.card.alert` 旧名兼容）+ 规范视图新增「卡片规范」整章（解剖 + 参数表 +
     六态矩阵 + 语言库）+ `.rows .r` 行高 30px、水平内边距 = `--card-pad` 对齐卡头卡脚 +
     `.page`/`.sp-grid`/`.dlg` 显式 `color:var(--fg)` 修浅色白字白底。
   - `scripts/check_mockup.py`：25 → **29 项**（C19 三段结构 / C20 卡片规范章节 /
     C21 职责变体数默认 6，仅卡片 ≥6 张触发 / C22 内容区文字色），新增
     `--min-card-variants` 与 `--allow-placeholders`（模板自身核验用）。
   - `references/design-playbook.md`：新增第三节「卡片设计原则」（三段结构、按职责选变体、
     一卡一个语义色、层次靠底色差与 1px 描边、状态六态、规范独立成章），后续章节顺延。
   - `SKILL.md`：新增铁律 4「卡片式页面必须交付卡片规范整章」（原 4~13 顺延）、
     步骤 7.5「真实渲染五坑」、步骤 7.6「卡片体系」，版本 V1.2.0。

### 验证

- `new_mockup.py` 生成到临时目录 → `check_mockup.py` **PASS 29 / FAIL 0**；
  模板自身 `--allow-placeholders` 核验通过。
- AgingTestSystem 真实交付稿按新规则回刷（卡片三段、浅色文字色、跳转图弹窗紧跟父页）
  并截图目检通过。
- 提交前 `precommit_check.py` 全项通过（无凭据/无禁入文件/UTF-8 正常）。

### 建议 commit message

```
feat(ui-mockup-studio): v1.2.0 卡片体系（三段结构+卡片Token+9职责变体+规范整章；check扩至29项含C19~C22；design-playbook新增卡片设计原则；SKILL补真实渲染五坑）
```

## 2026-11-16（本次·ui-mockup-studio 入库并删除 ui-simplify；盖章专员 v1.3.2 落款日期位）

### 改动范围

1. **ui-mockup-studio**（新入库 v1.0.0 → v1.1.0，2026-11-16 当天两版）：
   UI 设计稿工作台 + 界面简化标准（WinForms / WPF 双栈）。核心是"想清楚 → 出几版稿 →
   落成代码"一条链，模式 A 出稿（4-5 套方案 × 明暗 × 全部页面/弹窗/状态，单文件 HTML
   可离线打开，按钮可点、弹窗可开、页面可跳转，自动生成跳转关系图与动效）/ 模式 B
   简化现有界面 / 模式 C 先减法再出稿。
   - `SKILL.md`：模式 A/B/C 判定表、8 条铁律、步骤 2.5 信息架构减法、步骤 3.5 定目标栈、
     信息预算硬指标（一屏主操作 1 个、按钮 ≤10 硬限 12、开关 ≤3 硬限 5…）、炫点配额。
   - `references/`：`design-playbook.md`（干净整洁 8 硬指标）、`galaxy-map.md`（11 分类 +
     CSS → WPF/WinForms 两套属性对照与可复制 XAML/自绘控件）、`mockup-spec.md`（data-*
     全表 17 个 + 可直接粘片段）、`simplify-playbook.md`（原 ui-simplify 完整并入 + 信息
     预算/合并五判定/易上手 3 秒测试/WinForms 坑位 10 条）。
   - `scripts/`：`resolve_galaxy.py`（定位/克隆 galaxy 并写缓存）、`galaxy_search.py`
     （分类/检索/看源码）、`new_mockup.py`（生成到项目 Docs/，`--stack` 定栈）、
     `check_mockup.py`（25 项核验，C17/C18 双栈映射卡、W5~W8 预算类）。
   - `templates/mockup_base.html`：工作台模板——5 套方案 × 明暗（DOM 只写一次）、
     4 视图（舞台/总览/跳转图/规范）、3 示例页 + 3 弹窗、URL 直达。
   - `config.json`（galaxy 本机路径缓存）不入库，`.gitignore` 单独忽略。
2. **ui-simplify 目录整体删除**（2 文件）：简化标准内容已并入
   `ui-mockup-studio/references/simplify-playbook.md`，调用统一走 `ui-mockup-studio`
   （避免"简化"与"出稿"两套口径各自漂移）；`.gitignore` 中原 `!ui-simplify/`
   放行改为 `!ui-mockup-studio/`。
3. **盖章专员**（v1.3.2）：策略3 新增"落款日期位"——字段行（"卖方开户行：…账号…
   行号…"）下方 5% 页高内紧邻"日期："行、且日期行以下本页无其他文本行时，章中心 =
   (字段行左缘 + 0.6 章宽, 日期行中心)，即盖在落款日期行左侧空白，不再骑压账号/行号
   字段文字（苏州恒楷盛增补合同用户红框实测校准，连指三次）；日期行以下仍有正文则
   诚实降级回"字段行尾段骑压"。同步 SKILL.md 决策表（新策略名 + 原策略说明收紧）、
   AGENTS.md 架构图/策略3 语义表/事故档案；新增 T7 固件 `tests/fixtures/
   fieldrow_contract.pdf`（make_fixture 可重建）与 6 项断言，run_test4 基线 24→30。
4. **根文件**：`.gitignore` 白名单族谱与放行行同步（`!ui-mockup-studio/`，移除
   `!ui-simplify/`；新增 `ui-mockup-studio/config.json` 忽略）；README 徽章 skills-12→14、
   "Skill 一览"ui-simplify 行换 ui-mockup-studio、mermaid 与仓库范围节同步 14 个、
   目录树补 `ui-mockup-studio/` 与 `scanner-config/`；AGENTS.md 白名单清单补
   readme / scanner-config / ui-mockup-studio 与运行时缓存忽略说明。

### 验证

- **盖章专员**：`tests/run_test4_scan.py` 本机重跑 **30/30 PASS**（T7 六项全绿：
  策略命中、目标中心 (131, 557) 在日期行左侧、右缘 194 不越账号段、压平单张整页位图、
  文字仍可搜）。
- **ui-mockup-studio**：`new_mockup.py` 生成到临时目录 → `check_mockup.py`
  **PASS 25 / FAIL 0 / WARN 0**（v1.1.0 的 C17/C18 双栈映射卡与 W5~W8 预算项均通过）；
  直接对模板文件跑 check 会因模板占位符 `{{DATE}}` 等报 C15 FAIL，属预期（模板须经
  new_mockup.py 替换后再核验）。
- **白名单**：`git status` 已能看到 `ui-mockup-studio/` 全部内容，`config.json`
  仍未出现在待提交清单（忽略生效）。
- 提交前 `precommit_check.py` 全项通过（无凭据/无禁入文件/UTF-8 正常）。

### 建议 commit message

```
feat(ui-mockup-studio): v1.1.0 UI设计稿工作台入库（galaxy出稿+WinForms/WPF双栈映射+信息预算；并入ui-simplify并删其目录）；feat(盖章专员): v1.3.2 策略3落款日期位（字段行下日期空白盖章，T7夹具锁死30项回归）；chore: 白名单/README/AGENTS同步14个入库skill
```

## 2026-11-10（本次·新 skill 入库：scanner-config + ui-simplify；winforms-ui-debug 血泪59）

### 改动范围

1. **scanner-config**（新入库 v1.0.0）：扫码枪 SH-5000-GHD（底座集成 Eport E10 串口联网
   服务器，TCP-SERVER 8899）网络配置与排障——SKILL.md（设备模型必读：工控机静态
   192.168.1.230 不动、目标 192.168.1.220:8899、恢复出厂回 10.10.100.10、DHCP 断网回
   APIPA 169.254.173.207 由 MAC 决定不变；配置 API 速查 + 场景 SOP）、scripts/ScannerTool.ps1
   （probe/get/backup/set/verify/full 六动作、改 IP 后 ping+TCP+回读三重验证）。入库时
   frontmatter `name` 由 `Scanner Config` 更正为 `scanner-config`（kebab-case ASCII 硬校验），
   改完当场热加载生效。admin/admin 为设备出厂默认值非公司凭据。
2. **ui-simplify**（新入库 v1.0.0）：上位机界面简化与目检标准（同日五个配置/表单窗拍板
   "太复杂"后沉淀）——界面只放"要用户做的决定"：决策字段上界面/语境进 ToolTip/结果进
   提示条，口诀"删掉后用户第一次用会不会做错"。入库时修复 frontmatter 位置（原 `---` 块
   写在正文 H1 之后被加载器静默丢弃、未出现在可用 skill 列表），移到文件顶部后热加载生效。
3. **winforms-ui-debug**（文档增量）：SKILL.md 血泪表新增 **第 59 条**（HuaJiVision
   V4.4.383 实锤，坑 49/57 圆角线续篇）：弹窗圆角"时好时坏变直角"根治＝WndProc 消息尾
   GetWindowRgn 四角校验自愈（第三道防线，不枚举覆盖点白名单，六种高危消息先 base 后
   透传校验、读 Win32 实际生效区按主题半径重建）；另沉淀弹窗 harness 时序坑三条（Shown
   在 base 链内部早段触发须 BeginInvoke 延后断言、覆盖后同帧自愈直证、Region.GetBounds
   要传 Graphics 且 SetWindowRgn 后所有权归系统）。本目录 CHANGELOG [Unreleased]）
   已同步 59。
4. **根文件**：.gitignore 白名单放行 `!scanner-config/`、`!ui-simplify/`（注释族谱同步）；
   README "Skill 一览" 12→14 个，补两行登记。

### 验证

- scanner-config / ui-simplify：frontmatter 修复后均当场热加载进 opencode 可用 skill
  列表（系统加载器实证），调用名 `scanner-config` / `ui-simplify`。
- ScannerTool.ps1：`[Parser]::ParseFile` 语法解析零报错（PowerShell 5.1 兼容）。
- 新目录内容安全扫描：无公司凭据/密钥（仅设备出厂默认 admin/admin 与现场拓扑 IP）。
- `git status` 确认两个新 skill 目录可见（白名单放行生效），提交不含 accounts.json
  等凭据（viewturbo 真实账号文件持续被忽略）。

### 建议 commit message

```
feat(scanner-config): v1.0.0 扫码枪E10网络配置skill入库（SKILL+ScannerTool.ps1+API速查，name修正kebab）；feat(ui-simplify): v1.0.0 界面简化目检标准入库（修frontmatter位置防静默丢弃）；docs(winforms-ui-debug): 血泪59 GetWindowRgn四角自愈（坑49/57续篇）；chore: 白名单放行+README一览12→14
```

## 2026-11-06（本次·收尾提交：viewturbo 签到切 HTTP 管理面板 IP + 界面血泪 57~58）

### 改动范围

1. **viewturbo-checkin**（checkin.py 一行换 BASE）：`https://api.viewturbo.info`
   从本机访问全断——直连 TLS 握手挂起（SNI 阻断特征）＋走系统/内置代理路径均
   `ERR_TUNNEL_CONNECTION_FAILED`；官方站 SPA 的唯一 API base 就是该域名、无备用
   （扒 bundle 确认）。解法：ViewTurbo 桌面客户端自身的管理面板走同一套
   `/appuser/*` 接口，地址取 `%APPDATA%/VIEWTURBO PTE. LTD/ViewTurboLite/
   shared_preferences.json` 的 `flutter.api`（明文 HTTP 国内 IP，本次为
   `http://120.233.70.97:8099`）——`BASE` 一行更换，其余逻辑不动。排查 technique
   与"日后 IP 失效怎么办"（以最新客户端 `flutter.api` 为准，勿回退断域名）记入
   本 skill `CHANGELOG.md` 2026-11-01 条目。
2. **winforms-ui-debug**（文档增量）：SKILL.md 血泪表新增 **57、58 两条**——
   57（HuaJiVision V4.4.331，坑 56 预热契约窗的圆角连环坑）：Sunny UIForm 显示链/
   Move 消息用原生 SetWindowRgn 覆盖窗区、.NET Region 缓存与 Win32 实际生效区脱节
   （判生效用 GetWindowRgn+四角 RGN_AND，别信 .NET 侧）；正解唯一后手原则，OnShown
   链尾补一脚 ApplyDialogChrome，反向验证铁律同坑 38；
   58（HuaJiVision V4.4.339 两轮返工实锤）：自绘圆角控件四角残留 1px `#7C7B80`
   直角边＝`ControlStyles.Opaque`（WM_ERASEBKGND 跳背景擦除＋WM_PAINT 脏区不含最外
   1px，与 Region/Pen 全都无关）；修法五步（不加 Opaque → OnPaintBackground 铺父链
   首个不透明底 → OnPaint 只画 AA 路径 → 容器 BackColor=卡面色 → 描边内缩 0.5px），
   定位三连＋四角像素断言验收；完整配方见 HuaJiVision 项目 skill `ui-conventions`
   §二十五。本目录 CHANGELOG [Unreleased] 同步 57/58。

### 验证

- viewturbo-checkin：改动当天实际运行，**5 个账号签到全部成功**（退流 35.26/7.08/
  4.40/4.66/1.71 GB）、退出码 0；reglogin/checkin_status/checkin/userinfo 全正常。
- winforms-ui-debug：纯文档增量，无脚本改动；两处 CHANGELOG（skill 内 + 根）已同步。
- 提交前 `precommit_check.py` 通过； accounts.json 等凭据仍被 .gitignore 忽略未跟踪。

### 建议 commit message

```
fix(viewturbo-checkin): 签到BASE迁移HTTP管理面板IP（HTTPS域SNI阻断全断）；docs(winforms-ui-debug): 血泪57~58（Sunny显示链SetWindowRgn覆盖+Opaque四角残留1px直角边）
```

## 2026-10-31（本次·根 README 重写 + readme skill v1.2.0 盘点脚本升级）

### 改动范围

1. **根 `README.md` 重写**（走 readme skill 全流程，图文并茂形态）：
   一句话定位从"机器视觉方向"扩为"工业上位机 + 办公自动化全带"；hero 居中
   ＋ 4 枚徽章（skills-12 ／ platform-Windows ／ Python|PowerShell ／
   OpenCode/DSH 兼容，值全部抄自 git ls-files 与本机实测）；一览表补
   **readme 行**（12 个入库 skill 齐整）；"本地安装、不入库"独立成节并补
   **pixel2motion**（7 个）；仓库范围节同步白名单 12 项；新增 mermaid
   架构图（loader→路径根→本仓库 junction 归一）与目录树；快速开始保留
   clone / mklink /J 单挂 / DSH 整仓零拷贝 + rank 表 + 接入要点四条。
2. **readme skill v1.1.1→v1.2.0**（`scripts/img_inventory.py` 两处升级）：
   ① 收集口径只认**渲染真身**——fence 状态机整块跳过代码块 +
   `strip_inline_code` 剔行内反引号片段（修：本仓 `readme/CHANGELOG.md`
   介绍脚本功能的 `` `![](…)` ``、`readme/SKILL.md` 模板占位图两处被误判
   DEAD-REF）；② 新增 `--skip-dir 目录名`（可重复，任意层级命中整枝跳过，
   打 `[INFO]` 留痕）——用于本地安装不入库的第三方 skill（pixel2motion
   自带 15 处上游死链，不属本仓体检范围）；SKILL.md 第 2 步同步用法，
   目录内 CHANGELOG 记 V1.2.0。

### 验证

- `py_compile` img_inventory.py 通过。
- `check_readme.py` 对新 README：**NG=0 WARN=0**（H1/徽章/图片/相对链接/
  mermaid 头/围栏配对全过）。
- `img_inventory.py --skip-dir pixel2motion`：**RESULT: OK**，DEAD-REF
  18→3→0；剩余 55 张 ORPHAN 均为代码/运行时资产（dashi-ppt 工程资源、
  Tauri 图标、公章夹具、选型零件图），非文档配图，不动。

### 建议 commit message

```
docs(README): 根README按readme skill重写（补readme/pixel2motion行+徽章+mermaid架构+目录树）；fix(readme): img_inventory v1.2.0只认渲染真身+--skip-dir
```

## 2026-10-31（本次·收尾提交：git推送 v1.3.0 + 签到联网容错 + 界面血泪47~56 + 截图防抢屏）

### 改动范围

1. **git自动提交推送 v1.3.0**（脚本体修复）：`scripts/git_commit_push.py` 的
   `extract_latest_sections` 兼容**纯 `-` 清单型 CHANGELOG**（CureLine 等无
   `###` 小节、条目直接挂版本头）——首个条目行自动开"改动要点"兜底小节收条目，
   正文不再只剩"对应 CHANGELOG…"空话一句；SKILL.md 3.2 节同步形态覆盖说明，
   函数 docstring 补根因（2026-10-29 CureLine V0.0.25 教训）。
2. **viewturbo-checkin**（checkin.py 两处防御）：`socket.getaddrinfo` 重定向
   AF_INET **强制 IPv4**（本机 IPv6 出口不通、域名有 AAAA 记录，双栈优先 IPv6
   致全部请求超时）；签到 `code==7`"今日已签到"视作成功（状态查询滞后服务器
   时区 MR；误报失败不再出现）。首建本 skill `CHANGELOG.md` 记录之。
3. **winforms-ui-debug**（文档增量）：SKILL.md 血泪表新增 **47~56 共 10 条**——
   第 47 条（AgingTestSystem V2.0.5：折叠面板"边排边藏"必漏、隐藏行叠 0,0）＋
   48~51（HuaJiVision V4.4.297：ToolStripButton 渲染口径双路径、GetWindowRgn 探针、
   dotNetBar Office2007 换色、Sunny protected set 反射赋值）＋52~54（V4.4.298：
   ContentRectangle 向外膨胀、AddArc 自重叠 FillPath 退化、CapsuleStatusLabel
   底色分家）＋55（V4.4.305：AutoSize 下 Padding 两相抵消）＋56（V4.4.306：
   OnShown 两段式卡顿与 PrepareForShow 预热契约）。本目录 CHANGELOG [Unreleased]
   同步 48~56；SKILL.md 首行意外引入的 UTF-8 BOM 已还原。
4. **培训文档生成**（文档增量）：SKILL.md 新增**防抢屏截图方案**（DocShot 三层：
   相交窗定向最小化单张即还＋PrintWindow 挪屏外/焦点借用即还/NOACTIVATE 置顶＋
   真屏压缩最少）与**自动找框组框窗失效**血泪（UIGroupBox 边框被配成输入框边框，
   打码落标题上、值区明文不动，保守手工坐标＋4倍放大复核）。本目录 CHANGELOG
   [Unreleased] 同步。

### 验证

- git自动提交推送：`py_compile` 通过；四形态 CHANGELOG 样本仓库 `--dry-run`
  回归全过（标题与正文按预期产出，原有三形态行为不变）——详见其 CHANGELOG
  v1.3.0 条目。
- 其余三 skill 为防御性小改与文档沉淀：提交前 `precommit_check.py` 全过；
  viewturbo-checkin 改动以当日实际签到运行为准（IPv4 强制＋code==7 容错）。
- `git status` 复核：改动后新增/修改文件全部落在已放行白名单内；凭据文件
  `viewturbo-checkin/accounts.json` 仍被 `.gitignore` 忽略未跟踪。

### 建议 commit message

```
skill收尾：git推送 v1.3.0 兼容纯-清单型CHANGELOG；签到强制IPv4+code7容错；界面血泪47~56；截图防抢屏+组框找框失效
```

## 2026-10-26（本次·盖章专员 v1.3.1 策略3重写 + DSH 元数据整改收尾）

### 改动范围

本次提交含两块，一并入库：

1. **盖章专员 v1.3.0→v1.3.1**（功能改动）：`pdf_seal_stamper.py` 新增
   `_find_role_line_blocks()` 行级候选搜索（+113 行），策略3 改为结构性判断；
   `SKILL.md` 策略3 决策表文案、`AGENTS.md` 策略说明与踩坑表、`CHANGELOG.md`
   版本条目同步；`tests/fixtures/` 两份 PDF 重新保存（仅 `/ID` 变化，内容零改动）。
2. **DSH 元数据整改收尾**（元数据，未升版）：10 个 SKILL.md frontmatter `name`
   改 kebab-case ASCII；根 `README.md` 增 DSH 调用名列与接入说明、`AGENTS.md`
   增铁律与白名单同步；各 skill `CHANGELOG.md` 补 Unreleased 条目；
   `视觉选型测试/CHANGELOG.md` 新建（此前缺失）。详细对照见下一条 2026-10-22 记录。

### 盖章专员 v1.3.1：策略3"抬头不盖章"（用户口述规则固化）

真实报价单实测用户指出章盖到抬头/合同编号上，根因三条：probe 只搜公司名、
搜不到"卖方开户行："这类不含公司名的字段行；抬头与表格首行 dy<100pts 被聚成
一块，骑压中心落抬头；纯 y 阈值分不开两者（10% 放过多行抬头 12.8%，12% 误杀
表格首行 11.4%）。

结构性重写：行级聚合（不用 100pts 聚类）＋按"行是否含角色字样"分流——字段行
（行首角色字样或行内"角色+名称"）无论 y 高低合法，同行含对侧角色按行内分侧；
光秃公司名行中心在页高 15%（`_HEADER_LINE_RATIO`）之上判抬头丢弃，落款区保留；
候选取最靠下；字段行/宽行骑压取行尾段（宽≤一章宽），避开行首标签与下一行
"日期："。策略名文案不变（seal_workflow.py 正则硬绑定）。

### 验证

- 盖章专员 `run_test4` 24/24 全绿、`run_test5` 6/6 全绿；真实报价单零 offset
  自动命中"卖方开户行"行尾段（压平版渲染目检）
- DSH 会话目录热更新：17 个全局 skill 全部可见，`hmi-quotation` 等 ASCII 名可调用
- `git diff --stat`：22 个文件（含 2 个二进制 fixture），无运行时/机密文件

### 建议 commit message

```
feat(盖章专员): v1.3.1 策略3结构性重写"抬头不盖章"+字段行尾段骑压；DSH 元数据整改收尾

策略3 弃用绝对 y 阈值，改行级聚合+按"是否含角色字样"分流：字段行不论 y 高低合法
（同行含对侧角色按行内分侧），光秃公司名行顶部 15% 判抬头丢弃，候选取最靠下，
骑压取行尾段；真实报价单零 offset 自动盖准"卖方开户行"行尾。同步 SKILL/AGENTS/
CHANGELOG 与 fixture；一并提交 DSH name 改 ASCII slug、README/AGENTS 接入说明、
各 skill Unreleased 条目与视觉选型测试 CHANGELOG 新建。
```

## 2026-10-22（本次·DSH 接入整改：frontmatter name 改 kebab-case ASCII + 唯一副本归一）

### 改动范围

本次改动 **10 个 skill 的 SKILL.md frontmatter `name` 字段**（各 1 行，正文/脚本/资产零改动），
外加根 `README.md`、`AGENTS.md`、`.gitignore` 口径同步。**未升版**（纯元数据整改，不影响 skill 行为）。

### 为什么改

DSH（DeepSeek Harness）的 skill 加载器硬校验 `SKILL_NAME = /^[a-z0-9]+(?:-[a-z0-9]+)*$/`
（`@deepseek-ai/dsh-skill` 包内）。中文 `name` 的 skill **被静默丢弃**——不进会话目录、
不可调用，报 `Error: invalid skill name "上位机报价"`。也就是说此前本仓库 10 个中文名 skill
在 DSH 里等于不存在。

### 改名对照（目录名不变，只改 frontmatter `name`）

| 目录 | 旧 name | 新 name |
|---|---|---|
| 上位机报价 | `上位机报价` | `hmi-quotation` |
| 上位机通讯封装 | `上位机通讯封装` | `hmi-comm-wrapper` |
| 培训文档生成 | `培训文档生成` | `training-doc-generator` |
| 盖章专员 | `盖章专员` | `seal-stamp-agent` |
| 视觉硬件选型 | `视觉硬件选型` | `vision-hardware-selection` |
| 视觉选型测试 | `视觉选型测试` | `vision-selection-test` |
| 软件卸载清理 | `软件卸载清理` | `software-uninstall-cleaner` |
| git自动提交推送 | `git自动提交推送` | `git-auto-commit-push` |
| PPT智能合并 | `PPT智能合并` | `ppt-merge` |
| docx中文转英文 | `docx中文转英文` | `docx-cn-to-en` |

### 唯一副本归一（磁盘层）

- 真身定为 `C:\Users\Administrator\.config\opencode\skills\`（本仓库）
- `~/.agents/skills` 是指向本仓库的 **junction**（`mklink /J`），DSH 扫描 user-agents 根即引用到此，零拷贝
- `dashi-ppt` / `git自动提交推送` / `PPT智能合并` 原为指向 `.cc-switch\skills` 的符号链接，
  已把实体迁回本仓库，`.cc-switch` 侧改指回本仓库
- `image-to-editable-ppt` / `solidworks-automation` / `上位机通讯封装` / `盖章专员v2.1.1` 在
  `.cc-switch\skills` 的重复副本已收编为链接指回本仓库（内容经比对确认本仓库为新版）
- `.claude\skills` 按约定不动

### 验证

- DSH 会话目录**热更新**（未重启）：改完 frontmatter 当轮即出现全部 17 个全局 skill
- `skill` 工具调用 `上位机报价` → 改名前报 `invalid skill name`；改名后按 `hmi-quotation` 可调用
- git 追踪范围内 8 个 SKILL.md 各 1 行改动，`git diff --stat` = 8 files changed, 8 insertions(+), 8 deletions(-)

### 建议 commit message

```
fix(skills): frontmatter name 改 kebab-case ASCII，DSH 接入可用 + 唯一副本归一

DSH 加载器硬校验 SKILL_NAME=/^[a-z0-9]+(-[a-z0-9]+)*$/，中文名 skill 被静默丢弃，
10 个中文名 skill 改 ASCII slug（目录名不变）；唯一副本归一到本仓库，
~/.agents/skills 以 junction 零拷贝引用；根 README/AGENTS 同步 name 规则。
```

## 2026-10-11（本次·上位机报价v1.2.0→v1.3.0多报价点＋一机多线＋图片目检）

### 改动范围

本次改动 **1 个 skill**：`上位机报价`（v1.2.0→v1.3.0：SKILL 第2b步改布局目检＋图片D分支＋
反向用法＋开工五问补程控例外/CIM单列/部署拓扑＋第5步多报价点对齐＋卡点#10补002实例；
新增 cases/002-guhua-v2.md 二案；脚本零改动；根 CHANGELOG 追加本条）。

### 上位机报价（v1.3.0：多报价点＋一机多线＋图片目检）

- 第 2b 步改"布局参考目检"（PDF/图片都收）：D 分支图片直给（屏与文件名一一对应）＋
  参考界面反向用法（框架全有对应=零新增证据）；开工五问第1问补上位机侧程控例外、
  第2问补含CIM单独立项、第3问补部署拓扑单问（一机多线加多线管理）；第5步加多报价点对齐
  （P1/P2分项＋单点拆分价＋前提＋让步顺序）；卡点 #10 补 cases/002 实例
- 新增 cases/002-guhua-v2.md（二案：三线程控＋整线过账，对内17~23天/对外21.0万框架，
  脱敏无实名；001单站口径作废参考）；内 CHANGELOG 补回 v1.2.0 标题头（修丢标题）

### 验证结论

- 脚本零改动；quote_check 重跑本次内部报价文档（V2＋§11附录）7 PASS
- SKILL.md 与内/根两处 CHANGELOG 已同步

### 建议 commit message

feat(上位机报价): v1.3.0多报价点+一机多线+图片目检+二案对标

---

## 2026-10-11（本次·上位机报价v1.1.0→v1.2.0输入三路＋对标库）

### 改动范围

本次改动 **1 个 skill**：`上位机报价`（v1.1.0→v1.2.0：SKILL 作业线三分＋PDF 目检＋实时调研＋
cases 首案＋模板 6.1/§8；脚本零改动；根 CHANGELOG 追加本条）。

### 上位机报价（v1.2.0：无参考作业线＋PDF 三形态＋匿名对标库）

- 第 1 步三分作业线（有参考/无参考走复用说明/口头需求不裸报）；第 2b 步 PDF 目检
  （HMI 截图/电气图纸/手绘：画面清单＋复杂度映射＋页码回查）；第 4 步实时铁律＋
  中标成交第 4 组词＋案例库对标（偏差 30% 写理由）；红线 9 条
- cases/001-guhua.md 首案匿名基准＋templates/case_record.md 回填模板；
  模板 §6.1 加价点登记表、§8 重构/复用二选一

### 验证结论

- quote_check 重跑本文档 7 PASS；脚本零改动，v1.1.0 冒烟结论继续有效
- SKILL.md 与内/根两处 CHANGELOG 已同步

### 建议 commit message

feat(上位机报价): v1.2.0输入三路+PDF目检+实时调研+匿名对标库

---


### 改动范围

本次改动 **1 个 skill**：`上位机报价`（v1.0.0→v1.1.0：3 脚本泛化＋模板＋SKILL 同步；
`.gitignore`/README/根 CHANGELOG 上次已同步，本次只追加本条）。

### 上位机报价（v1.1.0 通用化：换上位机项目直接用）

- io_parse 布局无关重写（数据起始行自发现＋信号列 CJK 密度自浮＋`--code-pattern`）；
  vb_audit 语言自适应（auto/vb/csharp/python＋分语言模式表）；
  quote_check `--scope`＋§8 二选一＋报价节求和
- 模板 §8 改重构/复用说明、§6 加 6.1 加价点登记表；SKILL 开工五问＋卡点加价目录 10 条
- 冒烟：异形 IO 表＋C# 夹具＋真输入回归全过（细节见内 CHANGELOG）

### 验证结论

- 新参数冒烟（异形表 42 信号/C# 全命中/回归 PASS）通过；旧基线（真 IO/VB/文档）重跑全过
- SKILL.md 与内/根两处 CHANGELOG 已同步

### 建议 commit message

feat(上位机报价): v1.1.0通用化（布局无关IO解析+语言自适应体检+scope核验+加价目录）

---

## 2026-10-11（上位机报价v1.0.0→v1.1.0通用化）

### 改动范围

本次新增 **1 个 skill**：`上位机报价`（SKILL.md＋4 脚本＋模板＋内 CHANGELOG），
`.gitignore` 白名单放行 `!上位机报价/`，README 一览加行，根 CHANGELOG.md 顶部追加本条。

### 上位机报价（v1.0.0 基线入库：弱模型照抄即得强模型同款报价）

- SKILL.md：六步作业法（IO 摸底→程序体检→市场调研→两本账人力→阶梯计算→文档核验）
  ＋报价阶梯唯一公式＋七条红线（工价禁编/工具链禁外泄/无证据不指控/纯上位机排他/
  两本账/UTF-8/脚本 SOP）＋话术库（转换七条/封还价/排他/压价应对）
- 4 脚本全冒烟（真 IO 表＋真 VB 项目＋本次数字＋本文报价文档）：io_parse（模板页/
  有表头无数据判定）、vb_audit（SQL 与版本号降噪、0 命中禁指控）、quote_calc
  （锚 12.8/甜 11.8/底 10.5 万）、quote_check（7 项全 PASS，数字一致性误报已修）
- 方法论来源：苏州毅嘉 Audi cover module 固化上位机真实报价（对内 11~15 天/
  对外 1 个月/12.8 万框架）

### 验证结论

- 4 脚本逐个真跑通过（见内 CHANGELOG 冒烟记录）；quote_check 跑本文内部报价文档全 PASS
- SKILL.md 与内/根两处 CHANGELOG 已同步；`.gitignore`＋README 已同步

### 建议 commit message

feat(上位机报价): 新增报价全流程skill（IO摸底+程序体检+调研+两本账+阶梯+核验）

---

## 2026-10-10（本次·培训文档生成权限/品牌/打码门禁+winforms-ui-debug ListView深色）

### 改动范围

本次改动 **2 个 skill**：`培训文档生成`（SKILL.md＋内 CHANGELOG 同步，Unreleased 追补，未升版）、`winforms-ui-debug`（SKILL.md 血泪第 11 条＋内 CHANGELOG 同步，Unreleased 追补，未升版），根 CHANGELOG.md 顶部追加本条。

### 培训文档生成（Unreleased 追补，未升版）

- §一权限可达铁律升级为三档分流：目标读者可达展开写 / 客户内更高角色可达一句话认档 / 仅最高权限账号可达的 dev 专属页在客户两版零出现（不点名不讲用途不给步骤不给图）；§二①B 盘点分流、§二⓪边界豁免分级、§四红线5 grep 自查、§五权限对账、§六大纲、§十一禁词组、§十四 DEV_ONLY_PAGES 名单同步
- §二⓪新增"硬件实配"规则：全貌章节只写真机实配品牌；check_config.py BRANDS_ALL/BRANDS_PRESENT＋PLC_BRAND_MAP，禁词＝全集−实配自动算出
- §二⓪章节级门禁＋全局化：OFF 则客户版整节删；check_config.py 新增 CHAPTER_GATES 标题级章节门禁，图片门禁＋章节门禁双交叉
- §三R4 截图涉密打码规范（三份一律打码＋涉密清单＋定位框体手法＋4倍放大验证＋PDF重转）；§R2 截图方式三选一（PrintWindow 黑条判据切真屏抓）；§二①A2 菜单逐项盘点（子窗自有菜单＋下拉内嵌控件绑定＋弹窗必截图）

### winforms-ui-debug（Unreleased 追补，未升版）

- 新增 SKILL.md 血泪第 11 条（HuaJiVision V4.4.124 实测）：ListView（Details）深色适配三连坑与彻底方案（HeaderStyle=None＋自制 Label 列头行＋OwnerDraw=true 自绘行；DrawListViewItemEventArgs 无 Selected 属性、选中变化补 Invalidate）

### 验证结论

- `precommit_check.py` 以 RESULT: OK 为准；纯文档改动，不跑回归（未改脚本）
- SKILL.md 与内/根三处 CHANGELOG 已同步，提交前回检做过：培训文档生成 CHANGELOG 遗漏 3 条（R4 打码/R2 三选一/A2 盘点）已追补

### 建议 commit message

docs(培训文档生成,winforms-ui-debug): 权限三档分流+品牌实配+打码规范+ListView深色自绘

---

## 2026-09-24（本次·盖章专员v1.3.0一键编排+方法固化）

### 改动范围

本次改动 **1 个 skill**：`盖章专员`（v1.2.1→v1.3.0：新增 2 脚本 1 测试＋SKILL/AGENTS/内CHANGELOG 同步；`pdf_seal_stamper.py` 定位逻辑零改动仅 help 版号），根 CHANGELOG.md 顶部追加本条。

### 盖章专员（v1.3.0 一键编排 + 方法固化：弱模型照抄即得强模型同款结果）

- 新增 `seal_workflow.py`（标准入口）：Word→PDF→首轮全自动→双方无章默认乙方重试→锚点校验→累计偏移重试（上限共 3 轮）→预览+【结论】话术
- 新增 `doc2pdf.py`（Word→PDF 前置）：本机 Word COM 另存为 PDF，撞名自动 `_转PDF` 后缀永不覆盖
- 固化三条用户明令：双方无章默认盖乙方/卖方、锚点校验（目标=行中心x,行中心y+20，阈值 40/70pts）、预览强制目检
- 修编排层实测 2 bug：锚点落页眉抬头（改全别名收集+加权+偏下偏右择优）、章骑甲乙中缝（改行内分侧）
- 新增 `tests/run_test5_workflow.py`（W1~W6 smoke）；SKILL 标准流程改以编排层为入口；AGENTS 架构地图/语义表/事故档案同步
- `tests/fixtures/` 两固件系 `make_fixture.py` 重建（时间戳差异，内容同基线）

### 验证结论

- `tests/run_test4_scan.py` 24/24 PASS（主脚本零改动，回归未动）
- `tests/run_test5_workflow.py` 6/6 PASS
- `precommit_check.py` 以 RESULT: OK 为准
- 真实 Word 合同全流程实测：首轮默认位→第 2 轮默认乙方→锚点偏离→第 3 轮累计偏移→章落卖方公司名行✅目检确认

### 建议 commit message

feat(盖章专员): v1.3.0一键编排seal_workflow+Word转PDF+锚点校验

---

## 2026-09-21（本次·上位机通讯封装补重连活锁铁律）

### 改动范围

本次改动 **1 个 skill**：`上位机通讯封装`（SKILL.md＋内 CHANGELOG 同步），根 CHANGELOG.md 顶部追加本条。

### 上位机通讯封装（Unreleased 追补，未升版）

- 新增 §4.1 重连活锁铁律（HuaJiVision V4.4.70 开机血泪）：固定周期触发＋按完成时间算的时间退避＋离线单次执行耗时超周期三条凑齐即活锁；解法二选一：固定周期触发走旁路（去重保留）或触发周期 ≥ 2×（退避＋最坏执行耗时）。
- 同步 §七自检清单：新增第 11 条重连无活锁，原第 11 条顺延为第 12 条。

### 验证结论

- `precommit_check.py` 以 RESULT: OK 为准；纯文档改动，不跑回归。
- SKILL.md 与内/根两处 CHANGELOG 已同步，无代码改动。

### 建议 commit message

fix(上位机通讯封装): 补§4.1重连活锁铁律+自检第11条

---

## 2026-09-19（本次·新增软件卸载清理skill）

### 改动范围

本次新增 **1 个 skill**：`软件卸载清理`（新建目录 + SKILL.md + 通用卸载脚本 + CHANGELOG），
根 `.gitignore` 白名单追加、根 `CHANGELOG.md` 顶部追加本条。

### 软件卸载清理（v1.1.0 新增，未发布即审计重构）

- 新建 skill：通用软件彻底卸载与残留清理工具
- 脚本 `scripts/uninstall.ps1`：八阶段（查杀进程→注册表卸载→独立卸载程序→清服务→清计划任务→清理文件→清理注册表→清理快捷方式）
- 审计修 3 致命 bug：PS5.1 三元语法错误 / 去重属性名写错致重复运行 / MSI 分支死代码；另修 -Force 悬空、setup.exe 误装风险、窗口标题误杀、硬编码用户路径等 10 余项
- 支持 `-DryRun` 预览 / `-Force` 跳过确认（AI 必加） / `-KeepConfig` / `-InstallPath` `-ExtraPaths` / 120s 超时熔断 / 短关键词拦截
- 来源场景：ViewTurboLite 断电后白屏，手动卸载残留导致重装无效

### 验证结论

- PS 5.1 真机验证：PSParser 0 错误；卸载命令解析函数 4/4 用例通过
- DryRun 冒烟：不存在关键词全 SKIP（exit 0）；已安装 Git 全阶段发现正确（QuietUninstallString/MSI 双分支、服务/任务/文件/注册表/快捷方式）
- 补 BOM（PS5.1 无 BOM 的 UTF-8 中文乱码），路径去重与先子后父排序已验证
- SKILL.md 与脚本一致；根 `.gitignore` 白名单已追加 `!软件卸载清理/`

### 建议 commit message

feat(软件卸载清理): 新增通用软件彻底卸载skill v1.1.0（8阶段+审计修3致命bug+真机验证）

---

## 2026-09-17（本次·CommandCenter更名IrisVision＋培训文档R2实拍4条）

### 改动范围

本次改动 **2 个 skill**：`winforms-ui-debug`（SKILL.md＋AGENTS.md＋内 CHANGELOG 同步）、
`培训文档生成`（SKILL.md＋内 CHANGELOG 同步），根 CHANGELOG.md 顶部追加本条。

### winforms-ui-debug（Unreleased 追补，未升版）

- 项目更名 CommandCenter→IrisVision 全量同步：SKILL.md 适用项目行/血泪 13〜15/
  §六〜§八/附录 A 表格对照行、AGENTS.md 分工红线（irisvision-test）、内 CHANGELOG
  v1.0.0 来源与合并旧坑两节；案例归属（CameraDisplayControl/dgvPrograms）与
  文档名（docs/IrisVision.md）同步。

### 培训文档生成（Unreleased 追补，未升版）

- §R2 新增 harness 视觉样式前置：`EnableVisualStyles()＋SetCompatibleTextRenderingDefault(false)`
  与产品一致，附逐像素 diff 判据（标题栏区 mean>15 即中招）。
- §R2 新增拍前 `f.Activate()`＋主窗口按真实行为铺满（防灰蓝标题栏/挤掉按钮）。
- §R2 新增静态对话框优先真进程实拍（最高优先级，harness 直 new 恒为 classic 边框的经验结论）。
- §R2 新增驱动真进程严禁 `SendMessage(BM_CLICK)`（同步卡死事故），一律
  `PostMessage(BM_CLICK)＋WaitTitle`＋配套 7 项（坐标排序/看门狗/FAIL 截全屏/单实例/英文日志/验退/密码哈希确认）。

### 验证结论

- `precommit_check.py` 以 RESULT: OK 为准；纯文档改动，不跑回归。
- SKILL.md 与内/根两处 CHANGELOG 已同步，无代码改动。

### 建议 commit message

fix(winforms-ui-debug): CommandCenter更名IrisVision全量同步；fix(培训文档生成): R2实拍4条视觉样式/真进程/PostMessage

---

## 2026-09-17（本次·winforms-ui-debug补44〜46条＋布局三坑＋附录A中文exe）

### 改动范围

本次改动 **1 个 skill**：`winforms-ui-debug`（SKILL.md＋内 CHANGELOG 同步），根 CHANGELOG.md 顶部追加本条。

### winforms-ui-debug（Unreleased 追补，未升版）

- 新增血泪第 44 条（AgingTestSystem V1.88.15）：AutoScroll 内容剧变后滚动范围卡旧，修法三件套（AutoScrollMinSize 同步＋旧比例恢复钳制＋BeginInvoke 校正）；缝隙点选误翻选同案修。
- 新增血泪第 45 条（V1.88.17）：像素扫描量文字宽度须排除边框（边框虚增墨迹宽），扫描范围收边框内侧＋MeasureText 对照。
- 新增血泪第 46 条（V1.89）：Sunny UIForm 去标题栏标准套路（ShowTitle=false＋原生 Button＋GDI 自绘＋NCHITTEST/NCLBUTTONDBLCLK＋运行时标题常量）。
- §十一新增布局三坑（V1.88.25）：无边框小弹窗 136 钳制（MinimumSize(1,1)＋AutoScaleMode=None）；小字糊先证伪（加粗+34% 落改）；UILabel 缺省 AutoSize=false。
- 附录 A 同步：AgingTestSystem 主 exe 自 V1.106 起中文名（烧屏测试控制中心.exe）。

### 验证结论

- `precommit_check.py` 以 RESULT: OK 为准；纯文档改动，不跑回归。
- SKILL.md 与内/根两处 CHANGELOG 已同步，无代码改动。

### 建议 commit message

fix(winforms-ui-debug): 补44-46条滚动/像素量宽/去标题栏+布局三坑+附录A中文exe

---

## 2026-09-14（本次·培训文档生成MES自助闭环＋禁词误杀修复）

### 改动范围

本次改动 **1 个 skill**：`培训文档生成`（SKILL.md＋内 CHANGELOG 同步），根 CHANGELOG.md 顶部追加本条。

### 培训文档生成（Unreleased 追补，未升版）

- 新增 §四 MES 分层写法（自助闭环）：操作员版只写"不用管＋保证批号/SN 扫对"；客户版给完整自助链（要厂方拿 5 样 → Mock 对格式 → 开真发 → 配置字典 → 字段词汇表 → 排障三步 → 何时找我方）；内部版才写代码边界；协议参数字典与客户版自助章双向对账。
- 同步 §五核验清单（MES 自助闭环检查项）与 §六两版大纲（客户版自助闭环章、内部版 MES 节边界＋附件名）。
- 修复 §十一核验脚本禁词误杀：`dev` 子串匹配误杀本站字段 `device`，`发码/后门` 保留子串匹配，`dev` 改走词边界正则 `\bdev\b`（忽略大小写）。

### 验证结论

- `precommit_check.py` 以 RESULT: OK 为准；纯文档改动，不跑回归。
- SKILL.md 与内/根两处 CHANGELOG 已同步，无代码改动。

### 建议 commit message

fix(培训文档生成): MES自助闭环分层写法+dev禁词词边界修复误杀

---

## 2026-09-14（本次·培训文档生成首次入库＋winforms补43条）

### 改动范围

本次改动 **2 个 skill＋仓库白名单**：`培训文档生成`首次入库（SKILL.md）、
`winforms-ui-debug` 追补（SKILL.md＋内 CHANGELOG 同步），`.gitignore`
白名单放行新目录＋根 `AGENTS.md` 放行清单同步，根 CHANGELOG.md 顶部追加本条。

### 培训文档生成（首次入库）

- 三份制全流程：操作员版/客户技术工艺版/内部版定位差异矩阵＋五步工作流
  （盘点→实拍→分段写→核验→同步周边）。
- 截图核心：R1 生产路径定值源＋R2 按窗体二选一（PrintWindow/真屏）＋R3 非空
  校验探针＋防卡住三层（Dispose 不 Close/看门狗/续拍）＋tools/DocShot 固定路径。
- 弱模型照抄执行：§七脚本化总览 9 步＋§八探针/§九看门狗/§十定值源/
  §十一 check_docs.py/§十三 md_to_pdf.py 模板＋分段写作≤4KB 红线＋新项目适配清单。

### winforms-ui-debug（Unreleased 追补，未升版）

- SKILL.md 新增血泪第 43 条（AgingTestSystem V1.81.2 两轮实锤）：自绘画布开
  DoubleBuffered 逼文字走离屏慢路径（25 行×2 处≈110ms/帧、滚快拖影）＋
  PrintWindow 滚动后丢 GDI 文字；修法关双缓冲＋裁剪区自填底＋取证改真屏。
- SKILL.md §十新增连线判交一条（V1.81.4 跨项目通用）：贝塞尔用控制点包围盒
  判交不用两端点，防滚屏断线，配"两端出屏＋中段穿屏"正反断言。

### 验证结论

- 新目录 `.gitignore` 放行后 `git status` 可见；`precommit_check.py` 以 RESULT: OK 为准；
  纯文档改动，不跑回归。
- SKILL.md 与内/根两处 CHANGELOG 已同步，无代码改动。

### 建议 commit message

feat(培训文档生成): 三份制培训文档skill首次入库；fix(winforms-ui-debug): 补43条双缓冲取证+连线包围盒判交

---

## 2026-09-12（本次·新增viewturbo-checkin入库）

### 改动范围

本次新增 **1 个 skill：`viewturbo-checkin`**（SKILL.md + checkin.py +
accounts.json.example 模板首次入库），`.gitignore` 白名单放行该目录并
忽略真实 `accounts.json`，根 CHANGELOG.md 顶部追加本条记录。

### viewturbo-checkin（首次入库）

- 每日签到领流量：`accounts.json` 多账号逐个登录（密码 MD5）→ 查签到状态 →
  未签则签到 → 回显剩余流量，单账号异常不影响其他，网络抖动重试 3 次。
- 安全隔离：真实 `accounts.json`（含明文密码）永不入库，只提交
  `accounts.json.example` 模板；SKILL.md 已注明复制模板后填真实账号。

### 验证结论

- 新目录首次入库，`precommit_check.py` 已跑 RESULT: OK；
  真实 `accounts.json` 已被忽略（`git status` 不可见）。

### 建议 commit message

feat(viewturbo-checkin): 每日签到skill首次入库，仅代码+模板，隔离真实账号

---

## 2026-09-12（本次·winforms-ui-debug补血泪39〜42条）

### 改动范围

本次仅改动 **1 个 skill：`winforms-ui-debug`**（SKILL.md + skill 内 CHANGELOG.md
`[Unreleased]` 同步），根 CHANGELOG.md 顶部追加本条记录。无新增文件，
`.gitignore` 白名单无需动。

### winforms-ui-debug（Unreleased 追补，未升版）

- SKILL.md 新增血泪第 39〜42 条（AgingTestSystem V1.63.2/V1.71 实测）：
  39 条 UITabControl 必须走 AddPage（手写 TabPage 包裹漏 Show 致空白页）；
  40 条 Designer 声明/实例化配对扫描（多行替换吞 new 致 NRE）；
  41 条 Sunny 自绘控件类型判定三兄弟（UIButton/UITextBox/UIComboBox 非原生子类）；
  42 条 UIForm 标题禁区两种姿势（绝对布局下移 35px、Dock 布局加 Padding）。

### 验证结论

- 仅文档追补（SKILL.md 血泪条目 + CHANGELOG 同步），未改 `scripts/`，
  无需重跑 py_compile / BOM 断言 / 三态校验；`precommit_check.py` 已跑 RESULT: OK。

### 建议 commit message

fix(winforms-ui-debug): 补血泪39〜42条AddPage/配对扫描/类型判定/标题禁区，同步两处CHANGELOG

---

## 2026-09-07（本次·winforms-ui-debug补35b/35c + git提交前回检）

### 改动范围

本次改动 **2 个 skill：`winforms-ui-debug`、`git自动提交推送`**（各 SKILL.md +
skill 内 CHANGELOG.md `[Unreleased]` 同步），根 CHANGELOG.md 顶部追加本条记录。
无新增文件，`.gitignore` 白名单无需动。

### winforms-ui-debug（Unreleased 追补，未升版）

- SKILL.md 新增血泪第 35b 条（DarkGlyph 扩展到 ToolStripItem + 老资源先像素普查
  再定策略，HuaJiVision V4.4.17）：菜单项独立原图本；Designer 的
  ImageTransparentColor 声明可能是残留，实测为准；§十清单第 5 条同步。
- SKILL.md 新增血泪第 35c 条（下拉菜单换肤走 ToolStripManager 全局接管，
  HuaJiVision V4.4.17）：逐个设下拉 Renderer 粘不住读回默认；浅色还接管前原值+
  ForeColor=Empty；Empty 读回的是继承默认值，断言用读回值；§十清单第 6 条同步。

### git自动提交推送（Unreleased 追补，未升版）

- SKILL.md 四节新增第 5 条（V4.4.17 教训）：提交前回检 CHANGELOG——`--dry-run`
  打出的标题正文当审稿单，逐项核对最新源码/diff，过期措辞先改 CHANGELOG、
  重跑 dry-run 确认后再提交；旧 5〜7 条顺延为 6〜8 条，八节引用同步。
- 仅文档补强，`scripts/` 零改动。

### 验证结论

- 仅文档追补（SKILL.md 血泪/步骤条目 + CHANGELOG 同步），未改 `scripts/`，
  无需重跑 py_compile / BOM 断言 / 三态校验；`precommit_check.py` 已跑 RESULT: OK。

### 建议 commit message

fix(skills): winforms补35b/35c换肤血泪+git补提交前回检，同步三处CHANGELOG

---

## 2026-09-07（本次·winforms-ui-debug深色模式换肤专项）

### 改动范围

本次仅改动 **1 个 skill：`winforms-ui-debug`**（SKILL.md + skill 内 CHANGELOG.md
`[Unreleased]` 同步），根 CHANGELOG.md 顶部追加本条记录。无新增文件，
`.gitignore` 白名单无需动。

### winforms-ui-debug（Unreleased 追补，未升版）

- SKILL.md 新增 §十"深色模式换肤专项"（HuaJiVision V4.4.13→V4.4.16 四轮沉淀）：
  新界面一步到位 10 条 + 落点对照表（色板/三 Tag/探针 I14〜I17·SG22〜SG25）；
  frontmatter 触发词补"深色模式/换肤/主题"。
- SKILL.md 新增血泪第 30〜38 条（表头 EnableHeadersVisualStyles / PrintWindow
  渲染完整 / 换肤快照先整树后刷色 / 禁用组标题系统灰字 / ToolStripItem 不在
  Controls / 字形按钮暗底白字三件套 / 预乘 Alpha 断言容差 250 / Sunny 组框认
  FillColor / 探针必配反向验证）；章节重排（新§十深色，原§十〜十三顺延为
  §十一〜十四）。
- 删除 SKILL.md §十三附录 B（来源与版本）：与 skill 内 CHANGELOG v1.0.0 节重复，
  改为一句指向；附录 A 项目档案完整保留。

### 验证结论

- 仅文档追补（SKILL.md 新章节 + 血泪条目 + CHANGELOG 同步），未改 `scripts/`，
  无需重跑 py_compile / BOM 断言 / 三态校验；`precommit_check.py` 已跑 RESULT: OK。

### 建议 commit message

fix(winforms-ui-debug): 新增§十深色换肤专项+血泪30〜38，同步两处CHANGELOG

---

## 2026-09-07（本次·winforms-ui-debug补血泪第29条）

### 改动范围

本次仅改动 **1 个 skill：`winforms-ui-debug`**（SKILL.md + skill 内 CHANGELOG.md
`[Unreleased]` 同步），根 CHANGELOG.md 顶部追加本条记录。无新增文件，
`.gitignore` 白名单无需动。

### winforms-ui-debug（Unreleased 追补，未升版）

- SKILL.md 新增血泪第 29 条（HuaJiVision V4.4.8 实测）：Sunny UIForm 客户区顶部
  35px 自绘标题禁区，Y<35 控件 Add 时被强制搬到 Y=35；修法首行从 Y≥40 起排
  （本案模式行→50/52、组框→84、窗高同步+36）；验证 new 完即打印 Bounds +
  截图确认组框标题。

### 验证结论

- 仅文档追补（SKILL.md 血泪条目 + CHANGELOG 同步），未改 `scripts/`，
  无需重跑 py_compile / BOM 断言 / 三态校验；`git status` 仅见上述 3 个文件改动。

### 建议 commit message

fix(winforms-ui-debug): 追补血泪第29条UIForm顶部35px标题禁区，同步两处CHANGELOG

---

## 2026-09-06（本次·git自动提交推送补分支识别前置铁律）

### 改动范围

本次仅改动 **1 个 skill：`git自动提交推送`**（SKILL.md + skill 内 CHANGELOG.md
`[Unreleased]` 同步），根 CHANGELOG.md 顶部追加本条记录。无新增文件，
`.gitignore` 白名单无需动。

### git自动提交推送（Unreleased 追补，未升版）

- SKILL.md 四节新增第 0 条（V4.4.8 血泪铁律）：提交/推送/撤回判断前必先
  `git branch --show-current` + `git status -sb` 确认当前分支与上游，参照系
  只能用当前分支的远程（`git log @{u}..HEAD`），禁止拿 main 等其它分支当参照；
  推送目标=当前分支 upstream，覆盖只允许 `--force-with-lease`（先 fetch 确认）。
- 仅文档补强，`scripts/` 零改动。

### 验证结论

- 仅文档改动，无需跑脚本回归；改动范围经 `git diff` 复核为 SKILL.md 单文件
  9 行新增，与本次记录一致。

### 建议 commit message

fix(git自动提交推送): SKILL.md补第0条分支识别前置铁律（参照系只用当前分支upstream，禁裸--force）

---

## 2026-09-05（本次·winforms-ui-debug补血泪第28条）

### 改动范围

本次仅改动 **1 个 skill：`winforms-ui-debug`**（SKILL.md + skill 内 CHANGELOG.md
`[Unreleased]` 同步），根 CHANGELOG.md 顶部追加本条记录。无新增文件，
`.gitignore` 白名单无需动。

### winforms-ui-debug（Unreleased 追补，未升版）

- SKILL.md 新增血泪第 28 条（HuaJiVision V4.4.7 实测）：TableLayoutPanel 固定列
  高 DPI 余量（各加 12px + AutoEllipsis 保险）+ 单行输入框余量（窗加宽 40，
  输入框 296→336）+ `PerformAutoScale(SizeF,SizeF)` 假绿探针修法（1.5x 字体实测
  + 余量阈值 + 反向验证）。

### 验证结论

- 仅文档追补（SKILL.md 血泪条目 + CHANGELOG 同步），未改 `scripts/`，
  无需重跑 py_compile / BOM 断言 / 三态校验；`git status` 仅见上述 3 个文件改动。

### 建议 commit message

fix(winforms-ui-debug): 追补血泪第28条高DPI余量与假绿探针修法，同步两处CHANGELOG

---

## 2026-09-05（本次·上位机通讯封装+opencode-cache-cleaner纳入追踪）

### 改动范围

本次新增追踪 **2 个 skill：`上位机通讯封装`（SKILL.md + 新建 CHANGELOG.md）+**
**`opencode-cache-cleaner`（SKILL.md + clean.py + 新建 CHANGELOG.md）**，
既有内容零改动。另同步 `.gitignore` 白名单、README 一览表与仓库范围、根 AGENTS 放行列表。

### 上位机通讯封装（v1.0.0，基线入库）

- 范式：PLC/相机/仪表/Modbus 通讯层（手动超时连接、锁串行化、心跳重连、UI 解耦），
  沉淀自 CommandCenter、AgingTestSystem 两个现场项目。

### opencode-cache-cleaner（v1.0.0，基线入库）

- 功能：清理 opencode 残留项目记录与孤儿快照（列出→选择→备份→删除→验证→提示重启），
  `global` 项目不可删。

### 验证结论

- 放行后两目录 `git status` 均可见（`?? 上位机通讯封装/`、`?? opencode-cache-cleaner/`），
  `git check-ignore` 不再命中；既有未提交改动（winforms-ui-debug 相关）不受影响，未做提交。

### 建议 commit message

chore(skills): 纳入追踪上位机通讯封装 v1.0.0 + opencode-cache-cleaner v1.0.0，白名单与文档同步

---

## 2026-09-05（本次·新建winforms-ui-debug全局skill，四项目合并）

### 改动范围

本次新增 **1 个 skill：`winforms-ui-debug`（SKILL.md + AGENTS.md + CHANGELOG.md + scripts/ 四脚本）**，
并删除 4 处项目内源 skill（见下）。另同步 `.gitignore` 白名单、README 一览表、根 AGENTS 放行列表。

### winforms-ui-debug（v1.0.0，新建）

- 合并来源：AgingTestSystem（方法论底稿：总流程/harness/三大工具/血泪1-12/高DPI/收尾）、
  CommandCenter（Maximized禁缩放专项/点击双击判定/ComboBox选中高亮）、
  HJVision（CheckBox膨胀/ElementHost/无边框标准/V4.7.3系列12条）、
  kaleidoscope 的 ui-layout-debug（矩形枚举与真实截图§十 + 四脚本原型）。
- 合并修坑：三份旧 SKILL 的构建/bin/窗体引用全写 AgingTestSystem（两份从未适配）→
  通用模板 + 附录A项目档案；ShowDialog 双法合并一条；脚本业务默认值全参数化；
  ControlTree.py 的 taskkill 全同名清理改为精确清理；PrintWindow/CopyFromScreen 收敛为条件选用表。
- PS 双脚本 UTF-8 带 BOM，Python 双脚本 `py_compile` 通过，三态参数校验正确。
- （同日追补：SKILL.md §十三附录 B 已删除——与 skill 内 CHANGELOG v1.0.0 重复，
  改为一句指向；附录 A 项目档案完整保留。）

### 验证结论

- `py_compile` 双 py 通过；PS 双脚本 `[Parser]::ParseFile` 0 报错 + BOM 头断言通过；
  `--exe` 缺失/`--attach` 缺 `--process`/`--help` 三态行为正确；
  新目录 `git status` 可见（白名单已放行）。

### 建议 commit message

feat(winforms-ui-debug): v1.0.0 四项目UI调试skill合并为全局唯一版本，附取证脚本与项目档案

---

## 2026-09-05（本次·git提交推送合并+卫生联动）

### 改动范围

本次改动 **1 个 skill：`git自动提交推送`（脚本 + SKILL 文档 + 新建 CHANGELOG/AGENTS）**。

### git自动提交推送（v1.0.0 → v1.2.0）

**v1.1.0**：合并 HuaJiVision 项目 skill `git-auto-commit-push`（该项目版已删除）
- `git_commit_push.py` 新增 `extract_latest_sections`：`###` 小节下 `-` 条目 +
  `①②③` 枚举 + 缩进续行合并，纯标题头丢弃，140字/节8条/总量32条截断，
  正文按 `· 小节` + `  - 要点` 组装；新增 `--explicit` 显式暂存模式
- SKILL.md 新增"正文组装"规则、四节步骤、验证项与合并说明（八节）

**v1.2.0**：提交前自动联动仓库自带 repo-hygiene 体检
- 新增 `run_repo_hygiene`：有 `<repo>/.opencode/skills/repo-hygiene/...ps1` 则非 Strict 跑一遍，
  H1-H5 的 FAIL 阻断提交（`--skip-check` 可逃生）；无脚本/非 Windows 降级跳过
- 必须非 Strict：Strict 下 H6 见脏即 FAIL，而待提交改动本身就是脏

### 验证结论

- `py_compile` 通过；合成仓库 `--dry-run` 正文结构化要点正确（续行合并、纯标题头过滤）、
  `--explicit` 空暂存中止提示正常；HuaJiVision 真仓库 `--dry-run --explicit` 实测
  hygiene 段 H1-H5 全 PASS、H6 仅 WARN 不阻断，结论 OK 后正常出 message 预览

### 建议 commit message

feat(git自动提交推送): v1.2.0 正文细节提炼+显式暂存+卫生联动，项目版skill已合并删除

---

## 2026-09-04（本次·视觉选型通道3修复+Selenium评估结论）

### 改动范围

本次改动 **2 个 skill：`视觉硬件选型`（工具代码）+ `视觉选型测试`（新增回归用例）**。

### 视觉硬件选型（v1.11.1 → v1.11.2）

- 背景：用户问是否接入 Selenium 改善"代理浏览器不完美"。评估结论：**不接入**
  （通道3已用 Playwright，同层重复；Selenium 有驱动版本耦合与反爬劣势）。
  实查发现通道3（浏览器接管自动执行）4处缺陷叠加导致从未成功过，修复对症：
  1. 子进程参数错位（url被当型号）→ `[型号, 品牌, --headless]`
  2. 输出协议不匹配（只认"页面已保存到:"）→ 双标记兼容
  3. timeout=60s 必超时 → 240s + utf-8 解码
  4. 调用不存在的 `_html_to_plain` → `html_to_plain`
- 改动文件：`tools/database_updater.py`（cmd_fetch 通道3块）、
  `tools/browser_fetch.py`（补兼容输出行）

### 视觉选型测试（新增 test_channel3.py，5用例）

- 全离线 mock（不碰真实库/网络）：参数顺序契约、timeout≥180s、
  双协议解析、提取草稿全链路无崩溃、子进程失败诚实降级 exit=2

### 验证结论

- 全量 80/80 通过（原75 + 新增5），0失败 0跳过（含PPT端到端重用例）

### 建议 commit message

fix(视觉硬件选型): v1.11.2修复fetch通道3浏览器接管4处链路断裂，新增5用例回归全绿80/80

---

## 2026-09-03（本次·盖章专员稳定性补丁v1.2.1）

### 改动范围

本次改动 **1 个 skill：`盖章专员`（脚本 + 测试 + SKILL/AGENTS/CHANGELOG 文档）**。
与工作区内其他并行改动（视觉选型等）无交集。

### 盖章专员（v1.2.0 → v1.2.1）

- 崩溃修复：GBK 控制台打印 emoji 全崩（模块顶部固定 stdout/stderr 为
  utf-8）；cv2 缺失降级；Excel COM 相对路径改 abspath；输出目录缺失/
  写入失败拦截；压平失败降级交付；损坏 PDF/公章友好报错；裸 `os.unlink`
  全换防锁清理
- 静默错盖修复：空 keywords 拒绝；默认兜底改按实际末页尺寸比例定位；
  禁忌区补他角色明确栏 + 命中语义收紧为只看章中心；避让失败警告；
  失败返回 None 一律 exit 1；非红章防隐形；RGBA 白底合成；策略 1 词宽
  400、策略 2 欧氏配对、合成块清空词明细、页号越界钳制
- 测试：T3 允差 ±2px；回归基线仍 24 项（阈值未放宽）

### 验证结论

- `tests/run_test4_scan.py` 24/24 PASS（修前基线 18/24，编码问题占 5 项、
  dry-run 崩溃占 1 项）
- 对抗探针 9/9 通过（空 keywords/--dpi 0/损坏 PDF/损坏公章/缺失输出目录/
  无关键词文档/蓝章/P 模式章/压平文字层同序）
- 中途引入的 1 处回归（禁忌区矩形相交把乙方栏章赶走 62pts，T6 失败）
  已修回并由 T6 锁定语义

### 建议 commit message

fix(盖章专员): v1.2.1稳定性补丁，GBK崩溃+退出码+禁忌区误伤等12项修复，24/24回归全绿

---

## 2026-09-03（本次·视觉选型逻辑bug全链修复）

### 改动范围

本次改动 **2 个 skill：`视觉硬件选型`（7 个脚本）+ `视觉选型测试`（2 个测试文件）**。

### 视觉硬件选型（v1.11.1）

- 崩溃修复 4 项：files 链无模板 `result_json` 未定义 NameError；
  核验 `cycle_time: null` 时 TypeError；字符串型视野误报【内部错误】；
  `check_ppt_quality` 在 gbk 控制台打印 ✓/✗ 崩溃且验收报告未落盘
  （先落盘再打印＋降级纯文本）
- 飞拍光源链修通：频闪被类型过滤误杀、曝光上限检查方向反了、
  主流程忽略飞拍＋丢 strobe 标记、飞拍关键词正则用子串匹配失效
- 数值修正 5 项：相机余量比只算宽轴虚高、两处伪向上取整、
  保守/放松区间写反、曝光计算 0 值不抛错、旧镜头接口口径宽松 3 倍、
  口径重试公式 `ppm/3` 越算越严
- 链路一致性：config 显式硬件分支补核验＋FAIL 中止；失败时 exit 1

### 视觉选型测试

- 新增 17 用例（飞拍解析/数值/相机轴/旧口径/核验防崩/飞拍光源链/
  files 无模板/显式硬件/字符串视野）；另将 workspace 门控的 2 个端到端
  用例改写为自包含（临时目录合成 config＋最小模板），全量 75 用例
  75 通过 0 跳过 0 失败

### 验证结论

- 全部缺陷修复前均已执行复现确认；修复后复现脚本全部通过
- 测试套件全绿（75 运行，75 通过，0 跳过）

### 建议 commit message

fix(视觉硬件选型): 全链逻辑bug修复v1.11.1，飞拍光源链修通+崩溃修复+口径对齐，补17回归用例

---

## 2026-09-03（本次·数据库修正+铁律固化+浏览器接管自动化+参数核实）

### 改动范围

本次改动 **3 个位置：`视觉硬件选型` 数据库+脚本 + 根目录 `AGENTS.md`**。

### 视觉硬件选型

**数据库参数修正**：
- MV-CS200-10GM：快门类型从"全局快门"更正为"卷帘快门"（官网确认）
- MV-CS120-10GM：快门类型从"全局快门"更正为"卷帘快门"（官网确认）
- MV-CA400-10GM：sensor_size从1.1"更正为1/2.3"，pixel_size从2.4μm更正为1.55μm，resolution从7200×5400更正为4056×3040（Sony IMX477官网规格）
- 来源URL已补充

**参数核实结果**（Sony官网/第三方数据源确认）：
- MV-CS050-10GM ✓（全局快门、Sony IMX264、2/3"、3.45μm）
- MV-CS050-10GM-PRO ✓（全局快门、Sony IMX264、2/3"、3.45μm）
- MV-CS050-10GC-PRO ✓（全局快门、Sony IMX264、2/3"、3.45μm）
- MV-CS016-10GM ✓（全局快门、Sony IMX296、1/2.9"、3.45μm）
- MV-CS120-10GM ✓（卷帘快门、Sony IMX226、1/1.7"、1.85μm）
- MV-CA400-10GM ✓（已修正）
- MV-CA500-10GM ✓（全局快门、Sony IMX542、1.1"、2.74μm）

**新增脚本**：`tools/browser_fetch.py` - 浏览器接管SOP自动执行脚本
- 使用playwright无头浏览器获取SPA动态渲染页面
- 自动保存HTML并调用database_updater.py入库
- 集成到database_updater.py的fetch命令，三级通道失败时自动尝试浏览器接管

**browser_fetch.py 重大改进**：
- ✅ 使用搜索引擎查找产品页面，不依赖官网固定URL结构（官网改版也能工作）
- ✅ 模拟人工浏览器行为（随机延迟、滚动、鼠标移动、逐字输入）
- ✅ 反爬虫对策（禁用自动化特征、修改navigator.webdriver、模拟真实用户指纹）
- ✅ 后台静默执行（headless模式），不影响用户工作
- ✅ 支持多品牌（海康威视、视清科技、华睿科技等）
- ✅ 清晰的SOP输出，弱模型也能按步骤执行
- ✅ 测试通过：海康威视相机MV-CS050-10GM、视清科技镜头DTCM110-64H-AL

### 根目录 AGENTS.md

**新增铁律1**：硬件参数禁止从型号名称推测，必须有官网数据来源（URL+截图/文本）
- 原因：MV-CS200-10GM 被错误标记为全局快门，实际为卷帘快门，导致飞拍选型错误
- 规则：任何硬件参数（分辨率、快门类型、帧率、倍率、工作距离等）必须从官网获取

**新增铁律2**：脚本输出的SOP必须严格执行，禁止自作主张跳过
- 原因：脚本输出浏览器接管SOP时，我跳过SOP用websearch，违反"脚本为主"原则
- 规则：脚本输出`[浏览器接管]`/`[无解诊断]`/`[镜头无匹配·根因]`时，必须按SOP/诊断/根因执行

### 验证结论

- 数据库校验通过
- 快门类型已与官网确认一致
- 浏览器接管脚本测试通过

### 建议 commit message

feat(视觉硬件选型): 新增浏览器接管自动化脚本，修正相机快门类型，固化铁律

---

## 2026-09-03（本次·视觉选型 飞拍支持）

### 改动范围

本次改动 **1 个 skill：`视觉硬件选型`**。

### 视觉硬件选型

**v1.11.0 新增**：飞拍场景自动识别与曝光时间计算。
- `parse_user_data.py`：新增飞拍关键词识别（“不停”、“流水线”、“飞拍”等），自动提取流水线速度
- `precision_calculator.py`：新增 `calculate_max_exposure_time` 方法，根据像素精度和流水线速度计算最大允许曝光时间
- `light_selector.py`：新增频闪光源数据库条目（CCS LFV系列），`select_light_source` 函数支持飞拍场景筛选频闪光源
- `validate_selection.py`：新增 `_check_fly_shooting` 核验项，检查曝光时间是否满足要求，光源是否支持频闪
- 改因：用户明确“零件在流水线上不停”，但脚本未识别飞拍场景，导致光源选型未考虑频闪，可能造成运动模糊

## 2026-09-03（本次·视觉选型 远心短路固化）

### 改动范围

本次改动 **2 个 skill：`视觉硬件选型`、`视觉选型测试`**。

### 视觉硬件选型

**v1.10.0 追加**：大视野远心短路判定固化进脚本（lens_selector.py）。
- 测量场景分层前预判：倍率窗口上限 < 库内远心最低倍率（数据驱动阈值，
  扩库小倍率远心自动让位）→ 远心物理上做不了大视野（前组口径须≥视野宽），
  跳过空搜索直接回退普通镜头，输出明确原因；fallback 标记与核验 WARNING 链不变
- 改因：85×15mm 零件项目（视野128mm、窗口上限0.103x < 远心最低0.259x）日志
  先空搜远心层再打"无匹配根因"才回退，用户看不懂远心为何不行

### 视觉选型测试

- test_selection_core.py 新增 2 用例：大视野短路（跳过远心层+带 fallback 标记）、
  小视野注入防误伤（短路不得架空远心优先策略）

### 验证结论

全量 **58/58 绿**；真实项目重跑确认短路文案生效、方案不变 FAIL=0
（MV-CS200-10GM + MVL-KF1624M-25MP + CCS ZF-150W）。

### 建议 commit message

视觉硬件选型：大视野远心短路判定（窗口上限<远心最低倍率直接回退）+ 测试2用例

## 2026-09-03（本次·视觉选型 FA镜头+指定相机口径）

### 改动范围

本次改动 **1 个 skill：`视觉硬件选型`**。

### 视觉硬件选型

**v1.10.0**：FA镜头入库范式 + "用户指定相机"反推口径用法（实际项目驱动）。
- 库内首颗 FA 镜头入库：海康 KF-P 系列 MVL-KF1624M-25MP（16mm F2.4、1.2" 像圆、
  2500万、C口，官网API查证已发布）；FA 镜头可调焦，入库约定存设计工作点
  （β=靶面宽/视野宽、WD=f/β），选型链零改动兼容——解决大视野低倍率（0.103x）
  场景库内只有远心镜头必然无解的缺口
- SKILL.md 口径决策补充第4种：客户无精度要求、用户拍板指定相机时，用
  pixel_precision 反推（基准=视野长边/相机水平像素，放宽至余量比>1.3），
  --auto 自然选中指定相机
- 改动文件：config/hardware_database.json、SKILL.md、CHANGELOG.md（无代码改动）

### 验证结论

视觉选型测试套件全量 **56/56 绿**；实际项目（85×15mm零件、视野128×22.5、
节拍3件/秒）端到端出方案 **FAIL=0**：MV-CS200-10GM + MVL-KF1624M-25MP
（0.1026x，WD156mm）+ CCS ZF-150W，精度链余量1.33x，帧率余量5.6x。

### 建议 commit message

视觉硬件选型 v1.10.0：FA镜头入库范式（首颗海康KF-P 16mm）+ 指定相机反推口径用法

## 2026-09-03（本次推送）

### 改动范围

本次推送包含 **视觉硬件选型** 和 **视觉选型测试** 的最新改动。

### 验证结论

提交前检查通过，推送成功。

### 建议 commit message

视觉硬件选型 v1.9.0：尺寸测量远心优先分层选型 + 库保鲜官网闭环

## 2026-09-03（本次·视觉选型）

### 改动范围

本次改动 **2 个 skill：`视觉硬件选型`、`视觉选型测试`**。

### 视觉硬件选型

**v1.9.0**：尺寸测量远心优先分层选型 + 库保鲜官网闭环（两项用户拍板策略）。
- 远心优先分层：测量场景（detection_type 含测量关键词或精度≤0.01mm）先只搜
  远心镜头，库内无匹配自动回退普通镜头并标记 telecentric_fallback，核验出
  WARNING 提示透视误差风险交用户确认——不再硬卡类型导致无解；判定条件单点化
  为 is_measurement_scene（选型与核验共用，防两链漂移）
- detection_type 解析：--text 自动提取"尺寸测量"等 17 个关键词（"检测区域"
  不误伤）；config_template 新增 detection_type 字段；选型结果落盘可追溯
- 库保鲜闭环：选中超龄（>180天）条目自动官网 refresh（三级通道，apply 模式）：
  无变化续期时间戳、有变化自动入库（verified 回退 false 待复核）并重跑选型、
  联网失败 WARN 降级不阻断——落实"官网为准、库=缓存"的数据策略
- 同步修复：旧接口 select_lenses"精度≤0.01 强制物方远心"会漏双远心/百万像素
  远心两类，已并入分层策略
- 验证：套件新增 10 用例（17/17 绿）；全量 56 用例 54 过 2 失败——失败为
  工作区 config 当日被用户改为 85x15+精度0.1（倍率窗口低于库内最低倍率且
  库内无普通镜头可回退），stash 基线复现一致与本次无关，属扩库待办场景

### 视觉选型测试

- test_selection_core.py 新增 4 个测试类 10 用例：测量场景单点判定（4）、
  detection_type 文本解析含防误伤注入（2）、远心分层行为（3：命中/回退/全层
  无匹配必须空手而归）、远心回退核验文案（2）；分层用例用临时库副本注入
  普通镜头，绝不触碰真实库

## 2026-09-02（视觉选型）

### 改动范围

本次改动 **2 个 skill：`视觉硬件选型`、`视觉选型测试`**。

### 视觉硬件选型

**v1.8.1**：修复"用户指定像素精度后弱模型思考死循环"bug。
- 根因：脚本无像素级口径入口——--text 正则把"像素精度：0.01mm/pixel"误抓成
  设备精度再÷3 → 无解；config 无 pixel_precision 字段；无解诊断只有"口径过松"
  单向提示，缺"口径过严"反向指引 → 弱模型无路可走只能调参死循环
- 修复：parse_user_data 新增像素精度专用提取（设备精度正则加负向后行断言防误抓）；
  _validate_params 支持 `pixel_precision` 字段（×亚像素因子换算等效设备精度，
  下游链零改动，口径冲突时像素级优先并警告）；无解诊断新增反向口径复核
  （<5μm/pixel 异常严格时明确指引改填 pixel_precision，禁止调参凑解）；
  config_template 决策表/SKILL.md 口径与铁律同步更新
- 验证：视觉选型测试套件新增 5 用例；另修复 2 处 CLI 用例的子进程编码问题
  （测试自身问题，详见视觉选型测试节），全量 **42/42 全绿**

### 视觉选型测试

- test_text_entry.py 新增 5 回归用例：像素精度文本解析（带/不带 /pixel 后缀）不被
  误抓成设备精度、设备精度不被像素通道劫持、config 像素级口径等效换算、
  口径冲突取舍
- 修复 test_image_fetch.py 两处 CLI 用例的环境性报错（测试用例自身问题）：
  `subprocess.run(text=True)` 未指定编码，子进程输出含 UTF-8 字符（±等）时被
  系统默认 GBK 解码，reader 线程抛 UnicodeDecodeError 致 `r.stdout=None`；
  补 `encoding='utf-8', errors='replace'`（与 test_ppt_pipeline 既有写法对齐）。
  修复后全量 **42/42 全绿**

### 建议 commit message

```
视觉硬件选型 v1.8.1：修复像素精度口径缺失导致的弱模型死循环

- 新增 pixel_precision 像素级口径入口（--text 解析 + config 字段）
- 设备精度正则加负向后行断言，防止误抓"像素精度"前缀
- 无解诊断新增反向口径复核（口径过严时指引改填 pixel_precision）
- 测试套件新增 5 回归用例 + 修复 2 处 CLI 用例子进程编码问题，全量 42/42 全绿
```

## 2026-09-02（盖章专员）

### 改动范围

本次仅改动 **1 个 skill：`盖章专员`**。

### 盖章专员

**v1.2.0**：新增 **Excel 工作簿输入支持**（xlsx/xls/xlsm/xlsb）

- 盖章前先调用本机 Office Excel COM 执行「另存为 PDF」（与人工另存为 PDF 等价，
  保留打印设置/分页），转换成文本版 PDF 后**走原有盖章管线**：定位 / 盖章 / 压平
  与 PDF 输入零差异，不新增任何定位逻辑
- 输出：`原Excel名_已盖章.pdf`（默认与 Excel 同目录）；转换失败时打印
  "手动用 Office 另存为 PDF 后重跑"兜底指引，不静默
- 依赖：`pywin32`（win32com）加入可选依赖（仅 Excel 输入需要，装不上不影响 PDF/图片/扫描件）
- 文档：SKILL.md 四类输入说明 + Excel 用法与决策表、AGENTS.md 架构/语义/事故档案、CHANGELOG v1.2.0
- 验证：`E:\Agent工作空间\盖章\` 两份报价单 xlsx 全流程盖章 PASS（章落点偏差 <3pts、
  压平防编辑、文字可搜）；回归 `tests/run_test4_scan.py` 24/24 PASS；`--dry-run`/`--role` 均正常

### 建议 commit message

```
盖章专员 v1.2.0：支持 Excel 工作簿输入（自动转 PDF 后走原盖章管线）

- Excel(xlsx/xls/xlsm/xlsb) 输入先在步骤0调本机 Excel COM 另存为 PDF，之后
  定位/盖章/压平与 PDF 输入完全共用，不新写定位逻辑；输出 原名_已盖章.pdf
- 转换失败给"手动另存为 PDF 后重跑"兜底指引；pywin32 登记可选依赖
- 验收：两份报价单 xlsx 全流程盖章，章落点偏差<3pts、压平防编辑、文字可搜；
  回归 tests/run_test4_scan.py 24/24 PASS
```

---

### 历史（本次之前）

- 2026-09-02 `盖章专员` v1.1.1：扫描件关键词定位三连修 + 骑压精对齐到命中关键词
- 2026-09-01 `盖章专员` v1.1.0：三类输入统一支持（文本版PDF/扫描件PDF/图片）
- 2026-08-31 `盖章专员` v1.0.0：首个正式版本（智能定位+防编辑压平）

> 提示：各 skill 的完整历史条目请直接看对应 skill 目录下的 `CHANGELOG.md`，
> 本文件只做「改动了哪个 skill、改了什么」的总览。