from __future__ import print_function
__all__ = ['applyQshotStyle', 'applyQDarkStyleSheet', 'applyStyle']
import os, sys, time

import _qshot_bootstrap
from qshot.qt import QtGui, QtCore, Qt
import qshot.loggers2 as loggers
LOG = loggers.getLogger('qshot.STYLE')

if _qshot_bootstrap.GUI_STYLE=='light':
	import stylesheet.light
else:
	import stylesheet.dark as darkcss

# Set path to an alternative stylesheet here to test it out
_OTHER_STYLE = ''# r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\qt\style\BreezeDark.qss'

def applyQshotStyle(widget = None,
                    scheme = _qshot_bootstrap.GUI_STYLE,
                    applyPalette = True,
                    applyCss = True,
                    plastique = True,
					force = False,
                    appendCss = ''):
	"""
	Apply Qshot's stylesheet and palette. Note that this must be done as early
	as possible in the application's life cycle. If you run this after having
	built the gui, it may take a very long time.
	"""
	from _qshot_bootstrap import EXECUTABLE
	if not ('python' in _qshot_bootstrap.EXECUTABLE
			or _qshot_bootstrap.EXECUTABLE=='rv'
			or force):
		return
	from qshot.qt import QtGui
	qapp = QtGui.QApplication.instance()
	if widget is None:
		widget = QtGui.QApplication


	TM = time.time()
	timing = {
	    'text':[],
	    'apply_style': 0,
	    'apply_palette': 0,
	    'apply_css': 0,
	    'total_nostyle': 0,
	    'total': 0
	}
	if _OTHER_STYLE:
		with open(_OTHER_STYLE, 'r') as f:
			qss = f.read()
			qapp.setStyleSheet(qss)
			qapp.setStyle('Plastique')
			return

	if scheme=='light':
		LOG.info('Apply light scheme')
		plastique = False
		import qshot.qt.style.stylesheet.light
		stylesheet = qshot.qt.style.stylesheet.light.default_stylesheet()
		qapp.setStyleSheet(stylesheet)
	else:
		LOG.debug('Apply dark scheme')
		tm = time.time()
		if applyPalette:
			import qshot.qt.darkscheme as darkscheme
			darkscheme.applyScheme(widget, style=None,
                                   applyNewStyleSheet_yesReally=False)
			timing['apply_palette'] = time.time()-tm
			timing['text'].append('GUI SCHEME Apply Palette:   %s'
                                  % round(timing['apply_palette'], 3))

		if applyCss:
			tm = time.time()
			# Shotgun stylesheet. Looks terrible with Qshot
			#from qshot import ROOT, Path
			#css = Path(ROOT+r"\qt\tank\toolkit_std_dark.css").read()
			css = darkcss.default_stylesheet(plastique=plastique)
			if not applyPalette:
				css += 'QWidget{background-color: rgb(155,55,55); color:rgb(240,240,240)}'
			css += appendCss
			qapp.setStyleSheet(css)
			timing['apply_css'] = time.time()-tm
			timing['text'].append('GUI SCHEME Apply css:   %s' % round(timing['apply_css'], 3))

	if plastique:
		tm = time.time()
		if _qshot_bootstrap._QT5:
			qapp.setStyle('Fusion')
		else:
			qapp.setStyle('Plastique')
		timing['apply_style'] = time.time()-tm
		timing['text'].append('GUI SCHEME Apply Plastique: %s'
                              % round(timing['apply_style']))

	timing['total'] = time.time()-TM
	timing['total_nostyle'] = (timing.get('apply_palette', 0)
                               + timing.get('apply_css', 0))

	timing['text'].append('GUI SCHEME Apply Total:     :   %s'
                          % round(timing['apply_palette'], 3))

	if time.time()-TM   > 0.1:
		LOG.debug(', '.join(timing))
	elif time.time()-TM > 0.5:
		LOG.info(', '.join(timing))
	elif time.time()-TM >   1:
		LOG.warn(', '.join(timing))

	#print('\n'.join(timing['text']))

def applyQDarkStyleSheet(qt_version=_qshot_bootstrap.QT_VERSION):
	"""
	Apply QDarkStyleSheet (https://github.com/ColinDuquesnoy/QDarkStyleSheet).
	This is completely incompatible with Qshot, so seriously, don't bother!
	"""
	import qdarkstyle
	from qdarkstyle import QT_BINDING, QT_ABSTRACTION

	if qt_version == 'PyQt4':
		# using PyQt4 wrapper
		from PyQt4.QtGui import QApplication
		style = qdarkstyle.load_stylesheet_pyqt()

	elif qt_version == 'PySide2':
		from PySide2.QtWidgets import QApplication
		style = qdarkstyle.load_stylesheet_pyside2()

	tm = time.time()
	app = QApplication.instance()
	app.setStyleSheet(style)
	print('Made Qshot look like crap in {0:.2f} seconds'.format(time.time()-tm))


def applyStyle(name='dark', qt_version='', **kwargs):
	name = (name or '').lower()
	if name=='none':
		return
	elif name.startswith('qdark'):
		applyQDarkStyleSheet(qt_version)
	else:
		applyQshotStyle(widget=None, **kwargs)
