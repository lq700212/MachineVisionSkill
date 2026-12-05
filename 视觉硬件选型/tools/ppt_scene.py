# -*- coding: utf-8 -*-
"""视觉方案 PPT「系统方案」设备示意图元件库（2D / 3D 共用）。

为什么要有这个模块
------------------
2026-12 客户对比反馈：方案第 4 页的系统示意图像"纯色块积木"——相机一坨
纯黑方块、支架两根灰条、机器人三个黑矩形拼的 L 形，与母版的工程感不匹配；
参考客户认可的样张（雅森电子 2D 方案第 6 页）发现差距不在布局，而在
**元件质感**：相机/镜头/光源用了产品图，结构件有描边和层次，标注细而克制。

所以把"怎么画一个像设备的设备"沉淀成构件，build 脚本只排位置、不再拼方块：

  frame()        画框（圆角、淡灰边）
  camera()       相机（机身 + 散热槽 + 镜头卡口 + 接口 / 3D 光窗）
  camera_window() 3D 相机底部光窗（投影 + 成像窗口）
  lens_vec()     镜头（矢量：卡口 + 镜筒 + 对焦环 + 前端压圈 + 镜片）
  ring_light()   环形光（侧视剖面：左右灯体 + 中间通孔 + 发光面）
  dome_light()   碗光（梯形罩 + 内壁 + 底部开口）
  coaxial_light()同轴光（方壳 + 分光镜斜线）
  post()/beam()  铝型材立柱（foot=True 带脚座）/ 横梁（型材槽线，不再是无描边灰条）
  gusset()       角件（三角形加强筋）
  conveyor()     传送带（皮带 + 滚筒 + 机架 + 支腿）
  robot()        机器人（底座 + 转台 + 大臂 + 小臂 + 关节 + 夹爪）
  fov_cone()     视场光锥（半透明填充 + 虚线边）
  leader()       引线标注（细线 + 箭头 + 统一字号）

坐标一律英寸；所有函数返回 shape 或 dict，尺寸标注直接引用实体 shape，
交给 ppt_diagram.add_wd_dim 自动取边界——禁止再手写标注端点坐标
（2026-11-23 客户退回事故的根因就是手写端点）。

用法::

    from ppt_scene import Scene
    sc = Scene(deck, s, 0.55, 0.98, 6.55, 5.60)
    sc.frame()
    cam = sc.camera(3.30, 1.44, w=1.16, h=0.57, kind="3d")
    win = sc.box(3.00, cam["bottom"] - 0.02, 0.60, 0.16, ...)  # 光窗
    ...
"""
from __future__ import annotations

import math

from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

# ---------- 统一配色（改画风只改这里，build 脚本禁止另写色值） ----------
C = {
    "frame":       RGBColor(0xFF, 0xFF, 0xFF),
    "frame_line":  RGBColor(0xD9, 0xD9, 0xD9),
    # 设备机身：深灰三阶，靠描边和槽线体现金属感
    "body":        RGBColor(0x2F, 0x35, 0x42),
    "body_hi":     RGBColor(0x4B, 0x55, 0x63),
    "body_lo":     RGBColor(0x1A, 0x1F, 0x28),
    # 铝型材：亮灰 + 深灰槽线
    "metal":       RGBColor(0xA8, 0xB0, 0xBA),
    "metal_hi":    RGBColor(0xC4, 0xCB, 0xD3),
    "metal_dark":  RGBColor(0x78, 0x82, 0x8F),
    "metal_edge":  RGBColor(0x5A, 0x64, 0x70),
    # 传送带
    "belt":        RGBColor(0x3F, 0x47, 0x53),
    "roller":      RGBColor(0xC9, 0xD1, 0xD9),
    # 工件（与母版主蓝一致）
    "part":        RGBColor(0x2E, 0x75, 0xB6),
    "part_edge":   RGBColor(0x1F, 0x4E, 0x79),
    "part_top":    RGBColor(0x4A, 0x8C, 0xC8),
    # 光锥 / 标注
    "cone":        RGBColor(0x2E, 0x75, 0xB6),
    "label":       RGBColor(0x59, 0x59, 0x59),
    "text":        RGBColor(0x00, 0x00, 0x00),
    "glow":        RGBColor(0x9E, 0xC8, 0xF0),
    "white":       RGBColor(0xFF, 0xFF, 0xFF),
}

FONT = "微软雅黑"


def _alpha(shape, pct, rgb=None):
    """给纯色填充加透明度（pct=10 表示 10% 不透明）。

    freeform 默认没有显式填充，必须先 solid + 设色，再挂 a:alpha；
    只挂 alpha 会沿用主题色，渲染出深蓝实心块（2026-12 实测踩过）。
    """
    shape.fill.solid()
    if rgb is not None:
        shape.fill.fore_color.rgb = rgb
    spPr = shape._element.spPr
    solid = spPr.find(qn("a:solidFill"))
    if solid is None:
        return
    srgb = solid.find(qn("a:srgbClr"))
    if srgb is None:
        return
    for old in srgb.findall(qn("a:alpha")):
        srgb.remove(old)
    a = srgb.makeelement(qn("a:alpha"), {"val": str(int(pct * 1000))})
    srgb.append(a)


class Scene:
    """一张系统示意图 = 一个 Scene；构件共享配色与画框坐标。"""

    def __init__(self, deck, slide, x, y, w, h):
        self.deck = deck
        self.s = slide
        self.x, self.y, self.w, self.h = x, y, w, h

    # ================= 底层 =================
    def box(self, x, y, w, h, fill=None, line=None, line_w=0.75,
            shape=MSO_SHAPE.RECTANGLE, radius=None):
        return self.deck.box(self.s, x, y, w, h, fill=fill, line=line,
                             line_w=line_w, shape=shape, radius=radius)

    def line(self, x1, y1, x2, y2, color=None, width=0.75, dash=None,
             arrow=False):
        return self.deck.line(self.s, x1, y1, x2, y2,
                              color=color or C["label"], width=width,
                              dash=dash, arrow=arrow)

    def text(self, x, y, w, h, txt, size=10.5, bold=False, color=None,
             align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
        return self.deck.text(self.s, x, y, w, h,
                              [{"text": txt, "size": size, "bold": bold,
                                "color": color or C["text"]}],
                              align=align, anchor=anchor,
                              line_spacing=1.0)

    def _rot_rect(self, cx, cy, length, thick, angle, fill, line,
                  radius=None):
        """以中心定位、按角度旋转的圆角矩形（画机械臂用）。

        注意 rotation 是绕中心旋转，left/top 仍按**未旋转**包围盒给，
        所以先居中再转；角度用屏幕坐标（y 向下，正角=顺时针）。
        """
        sp = self.box(cx - length / 2.0, cy - thick / 2.0, length, thick,
                      fill=fill, line=line,
                      shape=MSO_SHAPE.ROUNDED_RECTANGLE,
                      radius=0.5 if radius is None else radius)
        sp.rotation = angle
        return sp

    # ================= 画框 =================
    def frame(self, radius=0.035):
        """示意图画框：白底 + 淡灰细边 + 圆角，和母版其它页面同气质。"""
        return self.box(self.x, self.y, self.w, self.h, fill=C["frame"],
                        line=C["frame_line"], line_w=0.75,
                        shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=radius)

    # ================= 相机 =================
    def camera(self, cx, top, w=1.16, h=0.57, kind="3d"):
        """侧视相机：机身 + 顶盖高光 + 散热槽 + 镜头卡口 + 背板接口。

        kind='3d' 时在机身正面加一条蓝色发光条（结构光投影窗口），
        返回的 dict 里 `bottom` 是机身底面，供 camera_window/lens 续接。
        """
        left = cx - w / 2.0
        body = self.box(left, top, w, h, fill=C["body"],
                        line=C["body_lo"], line_w=0.75,
                        shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.10)
        # 顶盖高光（一条亮边，避免整块死黑）
        self.box(left + w * 0.06, top + h * 0.06, w * 0.88, h * 0.16,
                 fill=C["body_hi"], line=None,
                 shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.30)
        # 散热槽：三条细横线，宽相机时才有，小相机自动省略
        if w >= 0.85:
            for i in range(3):
                yy = top + h * 0.34 + i * h * 0.15
                self.line(left + w * 0.14, yy, left + w * 0.68, yy,
                          color=C["body_lo"], width=0.6)
        # 型号/品牌色条（示意，不写具体型号，避免与分配套型号冲突）
        self.box(left + w * 0.10, top + h * 0.78, w * 0.34, h * 0.10,
                 fill=C["part"], line=None,
                 shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.4)
        # 背板接口（网口/电源）
        self.box(left + w * 0.88, top + h * 0.30, w * 0.10, h * 0.22,
                 fill=C["body_lo"], line=None,
                 shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.2)
        if kind == "3d":
            # 3D 相机正面：投影+成像共用的发光窗口
            self.box(left + w * 0.18, top + h * 0.86, w * 0.64, h * 0.10,
                     fill=C["glow"], line=C["body_lo"], line_w=0.5,
                     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.2)
        else:
            # 2D 相机：镜头卡口
            self.box(cx - w * 0.17, top + h - 0.015, w * 0.34, h * 0.14,
                     fill=C["body_lo"], line=None,
                     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.15)
        return {"box": body, "left": left, "right": left + w,
                "bottom": top + h, "cx": cx}

    def camera_window(self, cx, top, w=0.60, h=0.16):
        """3D 相机底部光窗（投影 + 成像共用窗口），返回 shape。

        单独成方法是为了让 2D/3D 生成器不再各自手拼黑方块：
        光窗宽高、圆角、描边统一，换画风只改这里。
        """
        return self.box(cx - w / 2.0, top, w, h, fill=C["body_lo"],
                        line=C["metal_edge"], line_w=0.5,
                        shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.22)

    # ================= 镜头 =================
    def lens_vec(self, cx, top, dia=0.44, height=0.62):
        """矢量镜头（侧视），镜片端永远朝下。

        2026-12 事故：产品图镜头按"前端朝左"统一旋转 270°，但定焦镜头图
        实际前端朝右，旋转后整支镜头倒立，客户一眼看出。图片朝向无法从
        文件名/宽高比判断，维护一张朝向登记表也会随换图失效——所以生成器
        改为一律矢量绘制：镜片位置由几何写死，物理上不可能画反。

        层次（自上而下）：卡口 → 镜筒上段 → 对焦环（滚花）→ 镜筒下段 →
        前端压圈 → 镜片。`front` 是压圈 shape，尺寸标注只准引用它。
        """
        left = cx - dia / 2.0
        # 卡口（接相机）：略窄的深色颈 + 银色卡口环
        self.box(cx - dia * 0.30, top, dia * 0.60, height * 0.09,
                 fill=C["body_lo"], line=C["metal_edge"], line_w=0.5,
                 shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.30)
        self.box(cx - dia * 0.36, top + height * 0.065, dia * 0.72,
                 height * 0.035, fill=C["metal_hi"], line=C["metal_edge"],
                 line_w=0.4, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.45)
        # 镜筒上段
        self.box(left, top + height * 0.09, dia, height * 0.43,
                 fill=C["body"], line=C["body_lo"], line_w=0.6)
        # 圆柱高光：左侧一条窄亮带，右侧留暗，避免看成平板
        self.box(left + dia * 0.08, top + height * 0.12, dia * 0.07,
                 height * 0.37, fill=C["body_hi"], line=None)
        # 对焦环：略宽 + 竖向滚花
        ring_y = top + height * 0.50
        ring_h = height * 0.16
        self.box(left - dia * 0.02, ring_y, dia * 1.04, ring_h,
                 fill=C["metal_dark"], line=C["body_lo"], line_w=0.5,
                 shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.10)
        for i in range(5):
            fx = left + dia * (0.16 + i * 0.17)
            self.line(fx, ring_y + 0.025, fx, ring_y + ring_h - 0.025,
                      color=C["metal_hi"], width=0.45)
        # 镜筒下段
        self.box(left + dia * 0.02, top + height * 0.66, dia * 0.96,
                 height * 0.24, fill=C["body"], line=C["body_lo"],
                 line_w=0.6)
        # 前端压圈（全宽）：尺寸标注的唯一端面
        front = self.box(left, top + height * 0.90, dia, height * 0.10,
                         fill=C["body_lo"], line=C["metal_edge"],
                         line_w=0.6,
                         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.30)
        # 镜片：压圈内椭圆 + 镀膜高光
        self.box(cx - dia * 0.30, top + height * 0.925, dia * 0.60,
                 height * 0.055, fill=C["glow"], line=C["body_lo"],
                 line_w=0.4, shape=MSO_SHAPE.OVAL)
        self.box(cx - dia * 0.16, top + height * 0.935, dia * 0.20,
                 height * 0.022, fill=C["white"], line=None,
                 shape=MSO_SHAPE.OVAL)
        return {"top": top, "bottom": top + height, "front": front,
                "cx": cx, "w": dia, "h": height}

    # ================= 光源 =================
    def ring_light(self, cx, top, w=1.26, h=0.21, hole=0.44):
        """环形光侧视剖面：左右对称两块灯体，中间留镜头通孔。

        不能用"整块 + 白色内孔"：白块会盖住镜头前端，客户看到的是断头镜头
        （2026-12 实测）。剖面画法既符合机械制图习惯，也让镜头完整穿过。
        """
        left = cx - w / 2.0
        block_w = (w - hole) / 2.0
        lb = self.box(left, top, block_w, h, fill=C["metal"],
                      line=C["metal_edge"], line_w=0.75,
                      shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.25)
        rb = self.box(cx + hole / 2.0, top, block_w, h, fill=C["metal"],
                      line=C["metal_edge"], line_w=0.75,
                      shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.25)
        # 内侧发光面（朝下），左右各一条
        self.box(left + 0.03, top + h * 0.70, block_w - 0.06, h * 0.20,
                 fill=C["glow"], line=None,
                 shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
        self.box(cx + hole / 2.0 + 0.03, top + h * 0.70, block_w - 0.06,
                 h * 0.20, fill=C["glow"], line=None,
                 shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
        return {"box": lb, "left_box": lb, "right_box": rb,
                "bottom": top + h, "cx": cx, "w": w,
                "left": left, "right": left + w}

    def dome_light(self, cx, top, w=1.50, h=0.52):
        """碗光侧视：上窄下宽梯形罩 + 内壁高光 + 底部开口。"""
        left = cx - w / 2.0
        outer = self.box(left, top, w, h, fill=C["metal_hi"],
                         line=C["metal_edge"], line_w=0.75,
                         shape=MSO_SHAPE.TRAPEZOID)
        inner = self.box(left + w * 0.12, top + h * 0.14, w * 0.76, h * 0.72,
                         fill=C["white"], line=C["metal_edge"], line_w=0.4,
                         shape=MSO_SHAPE.TRAPEZOID)
        self.box(cx - w * 0.17, top + h * 0.86, w * 0.34, h * 0.10,
                 fill=C["glow"], line=None,
                 shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.4)
        return {"box": outer, "inner": inner, "bottom": top + h,
                "cx": cx, "w": w}

    def coaxial_light(self, cx, top, w=1.05, h=0.52):
        """同轴光侧视：方壳 + 45° 分光镜 + 底部出光口。"""
        left = cx - w / 2.0
        self.box(left, top, w, h, fill=C["metal"], line=C["metal_edge"],
                 line_w=0.75)
        self.line(left + w * 0.12, top + h * 0.80, left + w * 0.88,
                  top + h * 0.20, color=C["metal_hi"], width=1.4)
        self.box(cx - w * 0.18, top + h * 0.86, w * 0.36, h * 0.10,
                 fill=C["glow"], line=None,
                 shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.4)
        return {"bottom": top + h, "cx": cx, "w": w}

    # ================= 结构件 =================
    def post(self, x, top, bottom, w=0.16, foot=True):
        """铝型材立柱：亮灰主体 + 两条深灰槽线 + 脚座。"""
        h = bottom - top
        body = self.box(x, top, w, h, fill=C["metal"],
                        line=C["metal_edge"], line_w=0.75)
        for fx in (0.28, 0.72):
            self.line(x + w * fx, top + 0.06, x + w * fx, bottom - 0.06,
                      color=C["metal_dark"], width=0.6)
        if foot:
            self.box(x - w * 0.55, bottom - 0.10, w * 2.1, 0.10,
                     fill=C["metal_dark"], line=C["metal_edge"], line_w=0.6)
        return {"box": body, "left": x, "right": x + w,
                "top": top, "bottom": bottom}

    def beam(self, x1, x2, y, h=0.14):
        """铝型材横梁：两条深灰槽线。"""
        body = self.box(x1, y, x2 - x1, h, fill=C["metal"],
                        line=C["metal_edge"], line_w=0.75)
        for fy in (0.30, 0.70):
            self.line(x1 + 0.06, y + h * fy, x2 - 0.06, y + h * fy,
                      color=C["metal_dark"], width=0.6)
        return {"box": body, "top": y, "bottom": y + h,
                "left": x1, "right": x2}

    def gusset(self, x, y, size=0.30, corner="tl"):
        """角件：直角三角形加强筋（corner 指定直角在哪个角）。"""
        sp = self.box(x, y, size, size, fill=C["metal_dark"],
                      line=C["metal_edge"], line_w=0.6,
                      shape=MSO_SHAPE.RIGHT_TRIANGLE)
        sp.rotation = {"tl": 90, "tr": 0, "bl": 180, "br": 270}[corner]
        return sp

    # ================= 传送带 / 平台 =================
    def stage(self, x, y, w, top_h=0.14, body_h=0.24, leg_h=0.30):
        """XY 伺服平台侧视：台面 + 导轨槽 + 机身 + 两条支腿 + 地脚横梁。"""
        top = self.box(x, y, w, top_h, fill=C["metal_hi"],
                       line=C["metal_edge"], line_w=0.75,
                       shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.10)
        self.line(x + 0.16, y + top_h * 0.55, x + w - 0.16, y + top_h * 0.55,
                  color=C["metal_dark"], width=0.6)
        body = self.box(x + 0.08, y + top_h, w - 0.16, body_h,
                        fill=C["metal"], line=C["metal_edge"], line_w=0.5)
        leg_y = y + top_h + body_h
        for lx in (x + w * 0.16, x + w * 0.76):
            self.box(lx, leg_y, 0.10, leg_h, fill=C["metal_dark"],
                     line=C["metal_edge"], line_w=0.4)
        self.box(x + w * 0.10, leg_y + leg_h, w * 0.80, 0.05,
                 fill=C["metal"], line=C["metal_edge"], line_w=0.4)
        return {"top": top, "body": body, "tp": y, "bottom": leg_y + leg_h + 0.05,
                "left": x, "right": x + w}

    # ================= 传送带 =================
    def conveyor(self, x, y, w, belt_h=0.17, leg_h=0.30, rollers=True):
        """传送带侧视：皮带 + 两端滚筒 + 机架 + 支腿。"""
        belt = self.box(x, y, w, belt_h, fill=C["belt"],
                        line=C["body_lo"], line_w=0.75,
                        shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.35)
        if rollers:
            d = belt_h * 1.45
            for rx in (x + 0.02, x + w - d - 0.02):
                self.box(rx, y - (d - belt_h) / 2.0, d, d,
                         fill=C["roller"], line=C["metal_edge"], line_w=0.5,
                         shape=MSO_SHAPE.OVAL)
                self.box(rx + d * 0.32, y + belt_h / 2.0 - d * 0.17,
                         d * 0.34, d * 0.34, fill=C["metal_dark"], line=None,
                         shape=MSO_SHAPE.OVAL)
        frame_y = y + belt_h + 0.03
        self.box(x + w * 0.06, frame_y, w * 0.88, 0.09, fill=C["metal"],
                 line=C["metal_edge"], line_w=0.5)
        leg_bottom = frame_y + 0.09 + leg_h
        for lx in (x + w * 0.18, x + w * 0.76):
            self.box(lx, frame_y + 0.09, 0.09, leg_h, fill=C["metal_dark"],
                     line=C["metal_edge"], line_w=0.4)
        self.box(x + w * 0.10, leg_bottom, w * 0.80, 0.05,
                 fill=C["metal"], line=C["metal_edge"], line_w=0.4)
        return {"belt": belt, "top": y, "bottom": y + belt_h,
                "left": x, "right": x + w}

    # ================= 机器人 =================
    def robot(self, base_x, base_y, scale=1.0, gripper=True):
        """6 轴机器人侧视示意：底座 + 转台 + 大臂 + 小臂 + 腕 + 双指夹爪。

        关节位置显式给出（不用三角函数链），换比例只改 scale；
        base_x/base_y 是底座**左下角**，机器人整体朝左上伸向抓取点。
        gripper=False 用于 EIH：相机挂在腕部，不再画夹爪。
        """
        u = scale
        # 底座 + 转台
        self.box(base_x, base_y - 0.16 * u, 0.66 * u, 0.16 * u,
                 fill=C["metal_dark"], line=C["metal_edge"], line_w=0.7,
                 shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.25)
        self.box(base_x + 0.10 * u, base_y - 0.44 * u, 0.46 * u, 0.30 * u,
                 fill=C["body_hi"], line=C["body_lo"], line_w=0.6,
                 shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.18)
        shoulder = (base_x + 0.34 * u, base_y - 0.44 * u)
        elbow = (base_x + 0.40 * u, base_y - 1.95 * u)
        wrist = (base_x - 1.55 * u, base_y - 1.70 * u)
        # 大臂 / 小臂：按端点算长度和角度
        for (x1, y1), (x2, y2), thick in (
                (shoulder, elbow, 0.24 * u), (elbow, wrist, 0.19 * u)):
            dx, dy = x2 - x1, y2 - y1
            length = (dx * dx + dy * dy) ** 0.5
            ang = math.degrees(math.atan2(dy, dx))
            self._rot_rect((x1 + x2) / 2.0, (y1 + y2) / 2.0, length, thick,
                           ang, C["body_hi"], C["body_lo"], radius=0.16)
        # 关节圆
        for cx, cy, d in ((shoulder[0], shoulder[1], 0.26 * u),
                          (elbow[0], elbow[1], 0.22 * u),
                          (wrist[0], wrist[1], 0.18 * u)):
            self.box(cx - d / 2.0, cy - d / 2.0, d, d, fill=C["metal_dark"],
                     line=C["body_lo"], line_w=0.6, shape=MSO_SHAPE.OVAL)
            self.box(cx - d * 0.22, cy - d * 0.22, d * 0.44, d * 0.44,
                     fill=C["metal_hi"], line=None, shape=MSO_SHAPE.OVAL)
        # 腕部竖直短杆 + 夹爪横梁 + 双指（总长 ~0.51u，指尖落在工件上表面附近）
        gx = wrist[0]
        gy = wrist[1] + 0.08 * u
        if not gripper:
            return {"base": (base_x, base_y), "shoulder": shoulder,
                    "elbow": elbow, "wrist": wrist,
                    "gripper": (wrist[0], wrist[1]), "cx": wrist[0]}
        self.box(gx - 0.07 * u, gy, 0.14 * u, 0.16 * u,
                 fill=C["body_hi"], line=C["body_lo"], line_w=0.5)
        self.box(gx - 0.20 * u, gy + 0.16 * u, 0.40 * u, 0.09 * u,
                 fill=C["metal_dark"], line=C["body_lo"], line_w=0.5,
                 shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.25)
        for fx in (-0.18, 0.12):
            self.box(gx + fx * u, gy + 0.25 * u, 0.06 * u, 0.18 * u,
                     fill=C["metal_hi"], line=C["metal_edge"], line_w=0.4,
                     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.3)
        return {"base": (base_x, base_y), "shoulder": shoulder,
                "elbow": elbow, "wrist": wrist,
                "gripper": (gx, gy + 0.43 * u), "cx": gx}

    # ================= 光锥 / 标注 =================
    def fov_cone(self, apex_l, apex_r, base_l, base_r, y_apex, y_base,
                 alpha_pct=10, label=None, sub=None, text_cy=None,
                 text_w=1.30):
        """视场光锥：半透明梯形 + 蓝色虚线边，文字带白底避免压线。"""
        ff = self.s.shapes.build_freeform(Inches(apex_l), Inches(y_apex),
                                          scale=1.0)
        ff.add_line_segments([
            (Inches(apex_r), Inches(y_apex)),
            (Inches(base_r), Inches(y_base)),
            (Inches(base_l), Inches(y_base)),
        ], close=True)
        cone = ff.convert_to_shape()
        cone.line.color.rgb = C["cone"]
        cone.line.width = Pt(0.9)
        cone.line.dash_style = MSO_LINE_DASH_STYLE.DASH
        _alpha(cone, alpha_pct, C["cone"])
        if label:
            cy = text_cy if text_cy is not None else (y_apex + y_base) / 2.0
            cx = (apex_l + apex_r + base_l + base_r) / 4.0
            if sub:
                self.box(cx - text_w / 2.0, cy - 0.31, text_w, 0.62,
                         fill=C["white"], line=None)
                self.text(cx - text_w / 2.0, cy - 0.30, text_w, 0.28, label,
                          size=10.5, bold=True, color=C["part"],
                          align=PP_ALIGN.CENTER)
                self.text(cx - text_w / 2.0, cy + 0.01, text_w, 0.24, sub,
                          size=9, bold=False, color=C["part"],
                          align=PP_ALIGN.CENTER)
            else:
                self.box(cx - text_w / 2.0, cy - 0.15, text_w, 0.30,
                         fill=C["white"], line=None)
                self.text(cx - text_w / 2.0, cy - 0.14, text_w, 0.28, label,
                          size=10.5, bold=True, color=C["part"],
                          align=PP_ALIGN.CENTER)
        return cone

    def leader(self, text, tx, ty, px, py, tw=1.5, th=0.28,
               size=10.5, bold=True, color=None):
        """引线标注：文字框 + 指向实体的细线（末端小箭头）。

        起线点自动选文字框离目标最近的一侧，避免线穿过文字。
        """
        self.text(tx, ty, tw, th, text, size=size, bold=bold,
                  color=color or C["text"])
        cx, cy = tx + tw / 2.0, ty + th / 2.0
        dx, dy = px - cx, py - cy
        if abs(dx) * th >= abs(dy) * tw:
            sx = tx + tw if dx > 0 else tx
            sy = cy
        else:
            sx = cx
            sy = ty + th if dy > 0 else ty
        self.line(sx, sy, px, py, color=C["label"], width=0.75, arrow=True)
        return {"text": (tx, ty), "line": (sx, sy, px, py)}
