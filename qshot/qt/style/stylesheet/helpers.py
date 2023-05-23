from __future__ import absolute_import
from qshot.qsix import long, reload

import qshot.qt
import qshot.loggers2 as loggers
LOG = loggers.getLogger('qshot.STYLE.dark')

def css_color(color):
	if isinstance(color, (int,long)):
		return 'rgb(%s,%s,%s)' % (color,color,color)
	elif isinstance(color, (tuple, list)):
		return 'rgb(%s,%s,%s)' % (color[0],color[1],color[2])
	else:
		return color

def _cleanup_rgb_values(data):
	for k,v in data.items():
		if isinstance(v,bool):
			continue
		elif isinstance(v,int):
			data[k] = (v,v,v)
		elif isinstance(v,dict):
			data[k] = _cleanup_rgb_values(v)
	return data

def get_stylesheet(scheme, reload_css=False, plastique=True):
	if qshot._GUI_STYLE=='dark':
		from . import dark_stylesheet as css
	else:
		from . import light_stylesheet as css
	##LOG.debug('Get default_stylesheet (dark=%s)' % scheme)
	if reload_css:
		reload(css) # ok

	# Bizarre bug: This particular log statement sometimes takes a lot of time
	##LOG.debug('Loaded css from %s' % css)
	from qshot.qt.style import Colors as clr

	try:
		if qshot.qt._PYSIDE2:
			from .QDarkStyleSheet import pyside_style_rc
		elif qshot.qt._QT5:
			from .QDarkStyleSheet import pyqt5_style_rc
		else:
			from .QDarkStyleSheet import pyqt_style_rc
	except ImportError:
		stylesheet = css.APPLICATION_STYLESHEET + (css.CHECKBOX + css.QHEADER)

	styles = [
		css.APPLICATION_STYLESHEET,
		getattr(css, 'DARK_COMBO'),
		getattr(css, 'DARK_TABS'),
		getattr(css, 'TREEVIEW'),
		getattr(css, 'CHECKBOX'),
		getattr(css, 'QHEADER'),
		#getattr(css, 'PUSHBUTTON'),
		getattr(css, 'RADIOBUTTON'),
		getattr(css, 'DARK_SCROLLBAR')]
	stylesheet = '\n'.join(styles)

	stylesheet = stylesheet.replace('[BASE]',                   css_color(clr.base))\
                           .replace('[SCROLLBAR_HANDLE]',       css_color(clr.button))\
                           .replace('[SCROLLBAR_HANDLE_HOVER]', css_color(clr.button[0]+10))\
                           .replace('[WINDOW]',                 css_color(clr.window))\
                           .replace('[QHEADER_BGCOLOR]',        css_color(clr.button))\
                           .replace('[QHEADER_SECTION_HOVER]',  css_color(clr.button[0]+10))\
                           .replace('[QHEADER_COLOR]',          css_color(clr.button))\
                           .replace('[QHEADER_TEXTCOLOR]',      css_color(clr.text))\
                           .replace('[DARK_TAB_LINE]',          css_color(clr.base))\
                           .replace('[QHEADER_SECTION_BORDER]',   '#282828')

	if not plastique:
		# Temp fix, to be moved elsewhere. When using the dark scheme and
		# *not* applying the Plastique or Fusion styles, a lot of stuff looks
		# amazingly ugly on Windows.
		stylesheet += _NONE_PLASTIQUE
	return stylesheet

_NONE_PLASTIQUE = """
QLineEdit QSpinBox{
    background-color: #232629;
    /*padding: 5px;*/
    border-style: solid;
    border: 1px solid #76797C;
    border-radius: 2px;
    color: #eff0f1;
}

QToolBar {
    border: 1px transparent;
    /*
	background: 1px solid rgb(40,40,40);
    background: 1px solid rgb(45,45,45);
	padding: 4px;
	*/
}

QComboBox,QAbstractSpinBox,QLineEdit,
QTextEdit,QPlainTextEdit,QAbstractView,QTreeView
{
    border: 1px solid rgb(20,20,20);
}

QComboBox:hover,QAbstractSpinBox:hover,QLineEdit:hover,
QTextEdit:hover,QPlainTextEdit:hover,QAbstractView:hover,QTreeView:hover
{
    border: 1px solid rgb(80,80,80);
}
/*
QPushButton{
    border: 1px solid red;
    background-color: #232629;
}
QPushButton:flat{
    border: 1px solid transparent;
}
*/
"""