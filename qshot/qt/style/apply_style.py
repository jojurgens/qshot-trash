from __future__ import print_function
from __future__ import absolute_import
__all__ = ['applyQshotStyle', 'applyQDarkStyleSheet', 'applyStyle']
import os, sys, time

import _qshot_bootstrap
import qshot
from qshot.qt import QtGui, QtCore, Qt, QT_VERSION, _QT5
from qshot import loggers
_LOG = loggers.getLogger('qshot.STYLE')



# Set path to an alternative stylesheet here to test it out
_OTHER_STYLE = ''#r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\qt\style\_work\BreezeDark.qss'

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
	if widget is None and not (
		'python' in _qshot_bootstrap.EXECUTABLE
		or _qshot_bootstrap.EXECUTABLE == 'rv'
		or force
		):
		# Normally, we apply style directly to QApllication, since that is
		# faster than applying to a window with lots of children. But when
		# running inside Maya, we need to apply directly to the window
		return

	from qshot.qt import QtGui
	#qapp = QtGui.QApplication.instance()
	if widget is None:
		widget = QtGui.QApplication.instance()

	TM = time.time()
	timing = {
	    'text': [],
	    'import_style': 0,
	    'apply_style': 0,
	    'apply_palette': 0,
	    'apply_css': 0,
	    'total_nostyle': 0,
	    'total': 0
	}
	if _OTHER_STYLE:
		# Trying out alternative stylesheets
		with open(_OTHER_STYLE, 'r') as f:
			qss = f.read()
			qapp = QtGui.QApplication.instance()
			qapp.setStyleSheet(qss)
			setPlastiqueFusion(qapp)
			return

	tm = time.time()
	from .stylesheet import helpers
	css = helpers.get_stylesheet(scheme, plastique=plastique)
	timing['import_style'] = time.time()-tm
	timing['text'].append('GUI SCHEME Import style:   %s' % round(timing['import_style'], 3))

	if scheme=='light':
		_LOG.info('Apply light scheme')
		plastique = False
		widget.setStyleSheet(css)
	else:
		_LOG.debug('Apply dark scheme')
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
			if not applyPalette:
				css += 'QWidget{background-color: rgb(155,55,55); color:rgb(240,240,240)}'
				css += appendCss
			widget.setStyleSheet(css)
			timing['apply_css'] = time.time()-tm
			timing['text'].append('GUI SCHEME Apply css:   %s' % round(timing['apply_css'], 3))

	if plastique and 'python' in _qshot_bootstrap.EXECUTABLE:
		tm = time.time()
		setPlastiqueFusion(QtGui.QApplication.instance())
		timing['apply_style'] = time.time()-tm
		timing['text'].append('GUI SCHEME Apply Plastique: %s'
                              % round(timing['apply_style']))

	timing['total'] = time.time()-TM
	timing['total_nostyle'] = (timing.get('apply_palette', 0)
                               + timing.get('apply_css', 0))

	timing['text'].append('GUI SCHEME Apply Total:     :   %s'
                          % round(timing['total'], 3))

	if time.time()-TM   > 0.1:
		_LOG.debug(', '.join(timing['text']))
	elif time.time()-TM > 0.5:
		_LOG.info(', '.join(timing['text']))
	elif time.time()-TM >   1:
		print('WARNING: Applying style is taking way too long')
		print('\n'.join(timing['text']))
		_LOG.warn(', '.join(timing['text']))
	#print('\n'.join(timing['text']))
	return timing


	#print('\n'.join(timing['text']))

def applyQDarkStyleSheet(qt_version=QT_VERSION):
	"""
	Apply QDarkStyleSheet (https://github.com/ColinDuquesnoy/QDarkStyleSheet).
	This is completely incompatible with Qshot, so seriously, don't bother!
	"""
	import qdarkstyle # type: ignore

	if qt_version == 'PyQt4':
		# using PyQt4 wrapper
		from PyQt4.QtGui import QApplication
		style = qdarkstyle.load_stylesheet_pyqt()

	elif qt_version == 'PySide2':
		from PySide2.QtWidgets import QApplication # type: ignore
		style = qdarkstyle.load_stylesheet_pyside2()

	tm = time.time()
	app = QApplication.instance()
	app.setStyleSheet(style)
	print('Made Qshot look like crap in {0:.2f} seconds'.format(time.time()-tm))

def setPlastiqueFusion(qapp):
	if _QT5:
		qapp.setStyle('Fusion')
	elif '-motif' in sys.argv:
		qapp.setStyle('Motif') # Qt4 only!
	else:
		qapp.setStyle('Plastique')

def applyStyle(name='dark', qt_version='', widget=None, **kwargs):
	if not isinstance(name, str):
		qshot.RAISE_HELL('applyStyle')
		name = 'dark'
	name = (name or '').lower()
	if name=='none':
		return
	elif name.startswith('qdark'):
		applyQDarkStyleSheet(qt_version)
	else:
		applyQshotStyle(widget=widget, **kwargs)
