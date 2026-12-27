# 更新日志

`winforms-ui-debug` skill 的所有版本变动统一记录在此。格式参考 Keep a Changelog。

## [Unreleased]

- 新增 SKILL.md 血泪第 60 条（AgingTestSystem 2.3.0 实锤）：Sunny `UIStyles.DPIScale = true` 会在显示阶段把控件字体按 DPI 缩小（顶栏 9pt→7.2pt @120DPI），构造期按缩小前字体 `PreferredWidth` 写死前缀标签宽，与 `LayoutHeaderColumns()` 按缩小后字体重算列宽的口径打架——主窗顶栏"当前操作权限: 操作员"的 Fill 角色只剩 32px（需 44px）挤成两行叠字；修法＝删构造期定宽，前缀宽与列宽在同一个 `LayoutHeaderColumns()` 里用同一次 `GetPreferredSize` 一起落，`OnShown` 幂等兜底再调一次；验证 harness 必须同时开 `DPIScale=true` + PerMonitorV2 manifest 才复现得出，量 `Fill 宽 ≥ GetPreferredSize.Width` 并截图目检（修复后前缀 65/89、项目名区 65≥57、角色区 56≥44）；教训：凡是"按字宽动态定宽"的布局，测量口径必须与最终字体同一时点，构造期/显示前算的宽度在 Sunny DPIScale 缩字体后全部作废。
- 新增 SKILL.md 血泪第 59 条（HuaJiVision V4.4.383 实锤，坑 49/57 圆角线续篇）：弹窗圆角"时好时坏变直角"根治＝WndProc 消息尾 GetWindowRgn 四角校验自愈（第三道防线）——不枚举覆盖点白名单（Sunny 在移动/激活类消息里用原生 SetWindowRgn 盖窗区，新版本随时新增覆盖点，白名单追不完），六种高危消息（SIZE/WINDOWPOSCHANGED/ACTIVATE/NCACTIVATE/THEMECHANGED/DPICHANGED）先 base 后透传校验，读 Win32 **实际生效区**（不信 .NET Region 缓存），四角全可见=直角=被覆盖即按主题半径（深10/浅14）重建，rc=0 同判须修，圆角活着零动手；句柄重建重绑+Disposed 双出口摘钩。另沉淀弹窗 harness 时序坑三条：Shown 在 ThemeDialogForm.OnShown base 链**内部早段**触发（先于 ApplyTo，"显示终态"断言必须 BeginInvoke 延后到链完成之后）、覆盖后立即反读已是圆角（同帧自愈直证，断言要写"覆盖→同帧自愈回圆角"）、Region.GetBounds 要传 Graphics 且 SetWindowRgn 后 region 所有权归系统。完整版见项目 skill `ui-conventions` §二十八之一。
- 新增 SKILL.md 血泪第 58 条（HuaJiVision V4.4.339 两轮返工实锤）：自绘圆角控件四角残留 1px `#7C7B80` 深灰直角边＝`ControlStyles.Opaque`（WM_ERASEBKGND 不走 OnPaintBackground、WM_PAINT 脏区不含最外 1px，OnPaint 裁剪补不到边，系统 1px 边框永久残留），与 Region/Pen 全都无关；修法五步（构造不加 Opaque→OnPaintBackground 铺父链第一个不透明底→OnPaint 只画 AA 圆角路径→容器 BackColor=卡面色防伪透明四角戳色块→描边路径内缩 0.5px）；定位三连（隐藏控件/Region 内缩/反射关 Opaque）5 分钟收口，验收含四角像素断言＋NearestNeighbor 放大目检＋PrintWindow/CopyFromScreen 双保险；完整配方见 HuaJiVision 项目 skill `ui-conventions` §二十五。
- 新增 SKILL.md 血泪第 57 条（HuaJiVision V4.4.331 实锤，坑 56 预热契约窗的圆角连环坑）：Sunny UIForm 显示链/Move 消息会用原生 SetWindowRgn 覆盖窗区，.NET `Region` 缓存与 Win32 实际生效区脱节（判窗区生效别信 .NET 侧，用 `GetWindowRgn+四角 RGN_AND`）；另 UIForm 系构造期就把句柄建好，自愈挂接条件写 `!IsHandleCreated` 会漏；正解＝唯一后手原则，照"天生无此病的 mFormLogin"抄时序——预热模式窗体在 OnShown 链尾（Recenter 等 Move 全部之后）补一脚 `ApplyDialogChrome`；验证铁律：分时探针全绿不够，必须临时注释补脚行反向验证精准回退。
- 新增 SKILL.md 血泪第 56 条（HuaJiVision V4.4.306 实锤）：模态弹窗"先小窗→顿→跳大再挪正"两段式卡顿＝重活全压 OnShown；正解显示前预热契约 `PrepareForShow()`（幂等守卫加在预热层不加底层 EnsureLoaded）、静态事件订阅提前后退订改挂 `Disposed`（Form 无 OnDisposed 虚方法，预热后 Show 前抛异常 using 直接 Dispose 不走 Closed 链）；PrepareForShow 实测 55ms 总耗时没省多少——优化的是"首帧即终态一次成型无跳动"，不是总毫秒数。
- 新增 SKILL.md 血泪第 55 条（HuaJiVision V4.4.305 实锤，坑 52 后半场）：AutoSize 布局公式 `Bounds.Width = 文本宽 + Padding.Horizontal`（Margin 只作 item 间隙）导致"胶囊内缩 Padding"公式两相抵消、文字恒贴弧线；正解胶囊铺满 item 宽（垂直内缩另算），文字天然居中，mockup 的 `padding:2px 10px` 直接映射 Designer 一行 Padding。
- 新增 SKILL.md 血泪第 54 条（HuaJiVision V4.4.298 实锤）：StatusLabel/灯的 BackColor 会被基类绘制链平涂矩形，渲染器画的胶囊盖不住（ToolStripItem 无 OnPaintBackground 虚方法可拦）；正解派生 `CapsuleStatusLabel` 底色分家（`PillColor` 装灯色＋`BackColor=Transparent` 四角透宿主底）； ToolStripItem 不是 Control，压根没有 Region 属性（CS1061）。
- 新增 SKILL.md 血泪第 53 条（HuaJiVision V4.4.298 实锤）：d==高时四段 90° AddArc 路径自重叠，`FillPath(Alternate)` 退化成实心矩形（d<高 的控件同函数正常，最易误判成坐标系/裁剪问题）；正解全胶囊分支用左右两个 180° 半圆弧、d<高才走四段式；定位铁律：同款 Path 构造抄进独立 csc 小程序对纯 Bitmap FillPath 输出 PNG，一轮实验替代 N 轮猜。
- 新增 SKILL.md 血泪第 52 条（HuaJiVision V4.4.298 实锤）：`ToolStripItem.ContentRectangle` 是"向外膨胀"语义（Padding 与 Control 内边距相反，实测 90 宽 vs Bounds 74），画胶囊/圆角必裁弧、视觉只剩矩形；正解 `new Rectangle(it.Padding.Left, 0, it.Bounds.Width - it.Padding.Horizontal, it.Bounds.Height)` 手动内缩；探针打 ContentRectangle/Bounds/Padding 三值一对比即现形。
- 新增 SKILL.md 血泪第 51 条（HuaJiVision V4.4.297 实锤）：Sunny 样式对象按钮色是 protected set（`UIStyles.ActiveStyleColor.ButtonFillColor` 报 CS0272）——反射 `p.SetValue` 妥协；全局样式切换只对之后新建窗体生效、构造期显式 `Style = UIStyle.Blue` 会覆盖全局（登录窗漏网案例）；真渐变走控件级 FillColor/FillColor2＋FillColorGradient。
- 新增 SKILL.md 血泪第 50 条（HuaJiVision V4.4.297 实锤）：dotNetBar Office2003 的 dock tab/收起竖条配色硬编码，ColorScheme 设了部分不吃——换 `bar1.Style = eDotNetBarStyle.Office2007` ＋ ColorScheme 补 BarCaption/BarDockedBorder 全套；dotNetBar 自绘不吃 WinForms 换肤递归（DevComponents 前缀被 ShouldSkipSelf 跳）。
- 新增 SKILL.md 血泪第 49 条（HuaJiVision V4.4.297 实锤）：Form Region 圆角对"白对白"边界目检不出来——用 `GetWindowRgn` API 探针实证（2=SIMPLE/3=COMPLEX 即生效，Region 对象用 `gdi32.CreateRectRgn` 造）；嵌入容器（WS_CHILD 子窗）要 `EnumChildWindows` 才列得到，不进 EnumWindows。
- 新增 SKILL.md 血泪第 48 条（HuaJiVision V4.4.297 实锤）：ToolStripButton 的语义底（渐变胶囊/描边胶囊按 item.Tag 分支）只写进 `OnRenderItemBackground` 涂不出——按钮类直奔 `OnRenderButtonBackground` 等类型分发的 override；正解 Tag 分支在按钮类 override 与 OnRenderItemBackground 双路径都挂（PaintItemBack 幂等）；另 `Properties.Resources.xxx` getter 每次反序列化新 Bitmap 实例，拿它当缓存 key 永不命中。
- 新增 SKILL.md 血泪第 47 条（AgingTestSystem V2.0.5 harness 实锤）：折叠面板"边排边藏"必漏——纯高级组被 continue 跳过，隐藏行停在 (0,0) 叠在常用项上（overlaps=236，只测展开发现不了）；正解先统一隐藏再只打开本层。配套：组标题可见性按"当前可见层集合"一次判定（每层各改一次会被后一层覆盖）、组标题定位带 anyThisTier 条件（否则被搬到折叠开关下）、AutoScroll 变矮后钳滚动位置与缓动目标（否则 16ms 空转）；探针四件套与折叠/展开/再折叠三步验证。
- 新增 SKILL.md 血泪第 11 条（HuaJiVision V4.4.124 实测）：ListView（Details）深色适配三连坑与彻底方案——原生列头深色恒银白（SetWindowTheme 列头时灵时不灵不可靠勿用）、列宽合计<列表宽时列头右端留原生银白缺口、失焦选中行浅白条扎眼＋项级显式色被系统选中渲染覆盖；彻底方案 `HeaderStyle=None`＋自制 Label 列头行（Tag="NoTheme" 手动刷深浅底）＋`OwnerDraw=true` 自绘行（DrawItem 画行底选中=主题 SelectBg、DrawSubItem 画字 TextRenderer+EndEllipsis）；坑中坑：`DrawListViewItemEventArgs` 无 `Selected` 属性（用 `e.Item.Selected`）、选中变化须 `SelectedIndexChanged` 里补 `Invalidate()`。
- 新增 SKILL.md 血泪第 44 条（AgingTestSystem V1.88.15 harness 五轮实锤）：AutoScroll 内容剧变后滚动范围卡旧（Splitter 改宽后纵向滑块卡 80% 拉不到底）；根因布局时序三连（DisplayRectangle/Maximum 不更新＋Resize 里 PerformLayout 被挂起忽略＋Layout 里压横向条被覆盖）；修法三件套只动自家容器（Size 同步设 AutoScrollMinSize＋旧滚动比例恢复钳制＋BeginInvoke 布局完成后校正）；面板缝隙点选误翻选同案修（TryHitPanel 加内容 bounds 检查）。
- 新增 SKILL.md 血泪第 45 条（AgingTestSystem V1.88.17 harness 实锤）：像素扫描量文字宽度须排除边框/分隔线（1px 黑边框虚增墨迹宽，52px vs 槽位 47px 虚惊）；修法扫描 x 范围收在边框内侧＋先拿 TextRenderer.MeasureText 理论值对照。
- 新增 SKILL.md 血泪第 46 条（AgingTestSystem V1.89 主窗落地、可跨项目照抄）：Sunny UIForm 去标题栏标准套路（基类保持 UIForm＋ShowTitle=false＋Resizable=false 维持；原生 Button 进顶栏＋GDI 线条自绘字形；WndProc 先 base 再改 WM_NCHITTEST＋WM_NCLBUTTONDBLCLK 拦 base 前返回；任务栏标题走运行时常量；CreateControl 不跑布局几何断言须真 Show 后读）。
- 新增 SKILL.md §十一布局排查三条（AgingTestSystem V1.88.25）：无边框小弹窗宽度被钳 136（min-track＋MinimumSize(1,1) 接管＋纯代码弹窗 AutoScaleMode=None）；小字糊先证伪再动手（DoubleBuffered 灰度 AA 证伪＋加粗黑像素+34% 落改）；Sunny UILabel 缺省 AutoSize=false（Fill 项目名报 0 首选宽，填充子须显式开）。
- 同步 SKILL.md 附录 A：AgingTestSystem 主 exe 自 V1.106 起改中文名（烧屏测试控制中心.exe，命名空间仍 AgingTestSystem）。
- 同步项目更名 CommandCenter→IrisVision：SKILL.md 适用项目行/血泪 13〜15/§六〜§八/附录 A 表格对照行、AGENTS.md 分工红线（irisvision-test）、本文件 v1.0.0 来源与合并旧坑两节中的旧名统一更名；案例归属（CameraDisplayControl/dgvPrograms）与文档名（docs/IrisVision.md）同步。

- 新增 SKILL.md 血泪第 43 条（AgingTestSystem V1.81.2 两轮实锤）：自绘画布开 DoubleBuffered 逼文字走离屏慢路径（25行×2处≈110ms/帧、滚快拖影）＋ PrintWindow 在滚动后丢 GDI 文字；修法关双缓冲直画屏幕 DC＋OnPaint 按裁剪区自填底＋长文本预截断；取证改离屏 OnPaint 重放计数＋置顶真屏 CopyFromScreen。
- 新增 SKILL.md §十连线判交一条（V1.81.4 跨项目通用）：连线类图元判交用控制点包围盒不用两端点（贝塞尔中段穿屏、两端屏外时两端点判交会整条裁掉），箭头仍只在端点可见时画，配"两端出屏＋中段穿屏"正反断言。
- 新增 SKILL.md 血泪第 39〜42 条（AgingTestSystem V1.63.2/V1.71 实测）：UITabControl 必须走 AddPage（手写 TabPage 包裹漏 Show 致空白页）/ Designer 声明/实例化配对扫描（多行替换吞 new 致 NRE）/ Sunny 自绘控件类型判定三兄弟（UIButton/UITextBox/UIComboBox 非原生子类）/ UIForm 标题禁区两种姿势（绝对布局下移 35px、Dock 布局加 Padding）。
- 新增 SKILL.md 血泪第 35b 条（DarkGlyph 扩展到 ToolStripItem + 老资源先像素普查再定策略，HuaJiVision V4.4.17）：菜单项独立原图本；Designer 的 ImageTransparentColor 声明可能是残留，实测为准；§十清单第 5 条同步。
- 新增 SKILL.md 血泪第 35c 条（下拉菜单换肤走 ToolStripManager 全局接管，HuaJiVision V4.4.17）：逐个设下拉 Renderer 粘不住读回默认；浅色还接管前原值+ForeColor=Empty；Empty 读回的是继承默认值，断言用读回值；§十清单第 6 条同步。

- 新增 SKILL.md §十"深色模式换肤专项"（HuaJiVision V4.4.13→V4.4.16 四轮沉淀）：新界面一步到位 10 条 + 落点对照表（色板/三 Tag/探针 I14〜I17·SG22〜SG25）；frontmatter 触发词补"深色模式/换肤/主题"。
- 新增 SKILL.md 血泪第 32〜38 条（换肤快照先整树后刷色 / 禁用组标题系统灰字 / ToolStripItem 不在 Controls / 字形按钮暗底白字三件套 / 预乘 Alpha 断言容差 250 / Sunny 组框认 FillColor / 探针必配反向验证）；章节重排（新§十深色，原§十〜十三顺延为§十一〜十四；§四注记的§十一引用现有所指正确）。
- 新增 SKILL.md 血泪第 29 条（Sunny UIForm 客户区顶部 35px 自绘标题禁区，HuaJiVision V4.4.8 实测）：Y<35 控件 Add 时被强制搬到 Y=35；修法首行从 Y≥40 起排；验证 new 完即打印 Bounds + 截图确认组框标题。
- 新增 SKILL.md 血泪第 28 条（TableLayoutPanel 固定列高 DPI 余量 + 单行输入框余量 + 假绿探针三连坑，HuaJiVision V4.4.7 实测）：固定列各加 12px + AutoEllipsis 保险；授权码输入框窗加宽 40；反射模拟改 1.5x 字体实测 + 余量阈值 + 反向验证。
- 删除 SKILL.md §十三附录 B（来源与版本）：与本文件 v1.0.0 节重复，改为一句指向
  CHANGELOG；附录 A 项目档案完整保留（开工查表用）。

## [v1.0.0] - 2026-09-05

### 新增：四项目 skill 合并为全局唯一版本

- **来源**：
  ① `AgingTestSystem/.opencode/skills/winforms-ui-debug`（§一〜§四、血泪 1〜12、
  高 DPI 专项、验证收尾方法论底稿）；
  ② `IrisVision/.opencode/skills/winforms-ui-debug`（Maximized 禁缩放专项、
  点击双击判定、ComboBox 选中高亮）；
  ③ `HJVision/.opencode/skills/winforms-ui-debug`（CheckBox 膨胀、ElementHost、
  无边框标准做法、V4.7.3 系列 12 条）；
  ④ `kaleidoscope/.opencode/skill/ui-layout-debug`（矩形枚举与真实截图 §十 +
  `scripts/` 四脚本原型）。
- **合并时修掉的旧坑**：
  三份 winforms-ui-debug 的构建命令/bin/窗体引用全写 AgingTestSystem
  （IrisVision/HJVision 两份从未适配，frontmatter 还写着"AgingTestSystem 专属"），
  已正名为通用模板 + 附录 A 项目档案；
  HJVision 两条"验证模态 ShowDialog"（keybd 物理按键法 + Timer 线程池法）合并为一条；
  Kaleidoscope 脚本业务默认值（进程名/exe 路径/示例坐标）全部参数化；
  `Get-ControlTree.py` 的 taskkill 全同名清理改为精确清理（与 `Get-WindowShot.py` 对齐）；
  PrintWindow 与 CopyFromScreen 的矛盾写法收敛为条件选用表（§十末尾）。
- **四处源 skill 已删除**，后续沉淀统一回写到本 skill。
- **验证**：Python 双脚本 `py_compile` 通过；PS 双脚本带 BOM 断言 + 解析无报错；
  三态参数校验（缺 `--exe`/缺 `--process`/`--help`）行为正确。
