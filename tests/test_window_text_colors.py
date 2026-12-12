"""米色底的窗口都得给没显式设色的控件兜底一个文字色。

QSS 的 ``color`` 不从窗口传给子控件：样式里只写底色的话，标题、按钮这些没设色
的控件就跟系统主题走，macOS 深色外观下是白字贴米底，什么都看不见。所以每个
只有底色的窗口样式里都带一条 ``QDialog QLabel, QDialog QPushButton`` 的兜底色
（原因的长注释在 ``ui/album.py``）。加新的米色底窗口时照着写，也在这份清单里
登一笔；画像页（portrait）的画布是深色的，规则长在它自己的样式里，单独验。
"""

import importlib
import inspect

import pytest

# 只有底色、靠兜底规则上文字色的窗口：模块里 SURFACE_CSS 常量的名字。
LIGHT_SURFACES = [
    ("deskling.ui.achievements", "SURFACE_CSS"),
    ("deskling.ui.album", "SURFACE_CSS"),
    ("deskling.ui.collection_book", "SURFACE_CSS"),
    ("deskling.ui.note_card", "SURFACE_CSS"),
    ("deskling.ui.portrait", "SURFACE_CSS"),
]

# 不放常量、直接 setStyleSheet 的两个卡片窗口：检查模块源码里写没写兜底规则。
INLINE_SURFACES = [
    "deskling.ui.companion_card",
    "deskling.ui.report",
]

BLESS = "QDialog QLabel, QDialog QPushButton { color:"


@pytest.mark.parametrize("module_name, attr", LIGHT_SURFACES)
def test_surface_css_blesses_default_text_color(module_name, attr):
    css = getattr(importlib.import_module(module_name), attr)
    assert BLESS in css, (
        f"{module_name}.{attr} 里没给没设色的控件兜底文字色，"
        "深色外观的 macOS 上会白字贴米底（照 ui/album.py 的写法补上）"
    )


@pytest.mark.parametrize("module_name", INLINE_SURFACES)
def test_inline_surface_blesses_default_text_color(module_name):
    module = importlib.import_module(module_name)
    source = inspect.getsource(module)
    assert BLESS in source, (
        f"{module_name} 的窗口样式没给没设色的控件兜底文字色，"
        "深色外观的 macOS 上会白字贴米底（照 ui/album.py 的写法补上）"
    )


def test_portrait_pins_dark_canvas_colors():
    """画像页的画布钉死深色（热力图的色阶是给深底配的），画布里的文字是浅的：
    不钉的话底色跟系统的深浅外观走，浅色系统里最浅一档格子贴白底就没了。"""
    css = importlib.import_module("deskling.ui.portrait").SURFACE_CSS
    assert "QScrollArea" in css and "#2b2622" in css, "画布的深底没了，热力图的色阶会看不清"
    assert "#f2ece4" in css, "画布里的文字得是浅色的，不然深底上看不见"
