from __future__ import absolute_import
import _init_qt
import _qshot_bootstrap


if _init_qt.QT_VERSION=='PySide2':
	import qshot.gui.ui.icons.qrc_pyside2 as _qrc_icons # type: ignore
	import qshot.gui.ui.icons_gui.gui_qrc_pyside2 as _qrc_gui # type: ignore
elif _init_qt.QT_VERSION=='PyQt5':
	print('Missing qrc for PyQt5')
else:
	import qshot.gui.ui.icons.qrc as _qrc_icons # type: ignore
	import qshot.gui.ui.icons_gui.gui_qrc as _qrc_gui # type: ignore

from .apply_style import *
if _qshot_bootstrap.GUI_STYLE=='light':
	from .colors import colors_light as colors
	from .stylesheet import light_stylesheet as STYLESHEET
else:
	from .colors import colors_dark as colors
	from .stylesheet import dark_stylesheet as STYLESHEET
Colors = colors.Colors







