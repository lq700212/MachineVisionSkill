# -*- coding: utf-8 -*-
"""L1 系统方案示意图元件契约：镜头方向必须由几何保证，禁止回退产品图。

背景（2026-12-04 客户退回）
--------------------------
2D 系统方案页的镜头用了产品图，代码统一按"原图前端朝左"旋转 270°。
远心镜头图确实朝左，但定焦镜头图前端朝右——旋转后整支镜头倒立，
客户一眼看出"镜头反了"。图片朝向无法从文件名/宽高比判断，维护朝向
登记表也会随换图失效，所以生成器改为一律 `lens_vec()` 矢量绘制：
镜片端由几何写死朝下，物理上不可能画反。

本文件锁三条边界：
1. `lens_vec()` 的前端压圈 `front` 必须落在视觉下端（标注端面）；
2. `ppt_scene.py` / `two_d_ppt.py` 不得再出现产品图镜头路径；
3. `camera_window()` 的光窗必须从传入 top 起算、高度不漂移。

运行：python run_all.py --layer ppt
"""
import os
import unittest

import vt_common  # noqa: F401 - 注入被测 skill 的 tools/ 到 sys.path

from ppt_layout import Deck
from ppt_scene import Scene


class LensDirectionContract(unittest.TestCase):
    """镜头方向契约：矢量绘制，镜片端永远朝下。"""

    def _scene(self):
        deck = Deck(None)  # python-pptx 默认模板，仅用于造形状
        slide = deck.prs.slides.add_slide(deck.layout)
        return Scene(deck, slide, 0.55, 0.98, 5.0, 5.0)

    def test_lens_vec_front_is_bottom(self):
        """前端压圈必须在镜头下端，标注才不会指到卡口。"""
        sc = self._scene()
        top, height = 2.0, 0.62
        lens = sc.lens_vec(3.0, top, dia=0.44, height=height)
        self.assertIn('front', lens, 'lens_vec 必须返回 front 端面供 add_wd_dim 引用')
        front = lens['front']
        front_bottom = front.top.inches + front.height.inches
        self.assertAlmostEqual(
            front_bottom, top + height, places=4,
            msg=f'front 底面 {front_bottom:.3f} 应等于镜头视觉底端 {top + height:.3f}')
        self.assertGreater(
            front.top.inches, top + height * 0.85,
            'front 压圈跑到镜筒中上部了——镜片端不在下端，标注会指到卡口')

    def test_lens_vec_matches_reported_bottom(self):
        """返回的 bottom 必须与前端压圈底面一致（两个坐标系不能各说各话）。"""
        sc = self._scene()
        lens = sc.lens_vec(3.0, 1.5, dia=0.46, height=0.58)
        self.assertAlmostEqual(
            lens['bottom'], lens['front'].top.inches + lens['front'].height.inches,
            places=4, msg='lens_vec 的 bottom 与 front 底面不一致')

    def test_no_picture_lens_path(self):
        """禁止回退产品图镜头：朝向无法自动判断，必然再次反装。"""
        scene_src = open(os.path.join(vt_common.TOOLS_DIR, 'ppt_scene.py'),
                         encoding='utf-8').read()
        two_d_src = open(os.path.join(vt_common.TOOLS_DIR, 'two_d_ppt.py'),
                         encoding='utf-8').read()
        self.assertNotIn('lens_pic', scene_src,
                         'ppt_scene.py 又出现产品图镜头路径（lens_pic）')
        self.assertNotIn('lens_pic', two_d_src,
                         '2D 生成器又调用产品图镜头（lens_pic），方向会再次失控')
        self.assertNotIn('from PIL import', scene_src,
                         'ppt_scene.py 不应再依赖 PIL 读产品图尺寸')
        self.assertIn('lens_vec', two_d_src,
                      '2D 系统方案页必须使用矢量镜头 lens_vec')

    def test_camera_window_geometry(self):
        """3D 光窗：top/height 按传入值，供 WD 标注取底边。"""
        sc = self._scene()
        win = sc.camera_window(3.0, 2.1, w=0.68, h=0.17)
        self.assertAlmostEqual(win.top.inches, 2.1, places=4)
        self.assertAlmostEqual(win.height.inches, 0.17, places=4)
        self.assertAlmostEqual(win.left.inches, 3.0 - 0.34, places=4)

    def test_hardware_page_redrawn_by_scene(self):
        """2D 硬件选型页示意图必须由 skill 重绘，不能依赖母版内嵌图形。

        2026-12 事故：该页从母版 pptx 第 4 页复制，黄块相机/黑块镜头/灰块
        环光/蓝块物料全是母版形状；改 skill 代码不影响它，换工作区又跟着
        模板走，同一 skill 在不同项目画风不一致。修复：`_fill_hardware_page`
        先删除左侧示意图区，再用 Scene 重绘。
        """
        src = open(os.path.join(vt_common.TOOLS_DIR, 'two_d_ppt.py'),
                   encoding='utf-8').read()
        start = src.index('def _fill_hardware_page')
        end = src.index('\ndef ', start + 1)
        body = src[start:end]
        self.assertIn('Scene(', body, '硬件页没有用 Scene 重绘示意图')
        for call in ('sc.camera(', 'sc.lens_vec(', 'sc.ring_light(',
                     'sc.fov_cone('):
            self.assertIn(call, body,
                          f'硬件页缺少 {call}，示意图信息不完整')
        self.assertIn('remove(sh._element)', body,
                      '没有清空母版示意图形状，旧黄块/黑块会盖住新图')
        self.assertNotIn('lens_pic', body,
                         '硬件页又回退产品图镜头，方向会再次失控')

    def test_wd_dim_text_cy_supported(self):
        """两条平行 WD 标注靠 text_cy 错开文字，参数不能被重构删掉。"""
        import inspect
        from ppt_diagram import add_dim_v
        self.assertIn('text_cy', inspect.signature(add_dim_v).parameters,
                      'add_dim_v 缺少 text_cy，两条 WD 文字会在相近高度压字')


if __name__ == '__main__':
    unittest.main()
