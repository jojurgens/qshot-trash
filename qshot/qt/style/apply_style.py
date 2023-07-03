from __future__ import print_function
from __future__ import absolute_import
__all__ = ['applyQshotStyle', 'applyQDarkStyleSheet', 'applyStyle']
import os, sys, time

import _qshot_bootstrap
import qshot
from qshot.qt import QtGui, QtCore, Qt, QT_VERSION, _QT5
from qshot import loggers
_LOG = loggers.getLogger('qshot.STYLE')

_APPLIED_STYLE = False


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
    Apply Qshot's stylesheet and palette to a given widget.

    It is important to apply this as early as possible in the application's life cycle.
    If applied after GUI construction, it may significantly increase runtime.

    :param widget: The target widget to apply the style to. Default is None.
    :param scheme: The style scheme to apply. Default is `_qshot_bootstrap.GUI_STYLE`.
    :param applyPalette: Apply custom QPalette from `qshot.qt.darkscheme`. Default is True.
    :param applyCss: Apply custom qss. Default is True.
    :param plastique: Apply Plastique (Qt 4) or Fusion (Qt 5) style. Default is True.
    :param force: Force apply styling. Default is False.
    :param appendCss: Additional CSS to append.
    :return: A dict containing timing statistics.
    """
	global _APPLIED_STYLE
	if _APPLIED_STYLE:
		return

	widget = widget or QtGui.QApplication.instance()  # Use QApplication instance if no widget is provided

	start_time = time.time()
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
	timing['text'].append(
		'GUI SCHEME Import style:   %s' % round(timing['import_style'], 3))

	if scheme == 'light':
		_LOG.info('Apply light scheme')
		plastique = False
		widget.setStyleSheet(css)
	else:
		_LOG.debug('Apply dark scheme')
		tm = time.time()
		if applyPalette:
			import qshot.qt.darkscheme as darkscheme
			darkscheme.applyScheme(
				widget, style=None, applyNewStyleSheet_yesReally=False
			)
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

	timing['total'] = time.time() - start_time
	timing['total_nostyle'] = (
		timing.get('apply_palette', 0) + timing.get('apply_css', 0))
	timing['text'].append(
		'GUI SCHEME Apply Total:     :   %s' % round(timing['total'], 3)
	)
	total_time = time.time() - start_time

	if time.time()-total_time   > 0.1:
		_LOG.debug(', '.join(timing['text']))
	elif time.time()-start_time > 0.5:
		_LOG.info(', '.join(timing['text']))
	elif time.time()-start_time >   1:
		print('WARNING: Applying style is taking way too long')
		print('\n'.join(timing['text']))
		_LOG.warn(', '.join(timing['text']))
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
	"""
	Apply stylesheet and palette. Note that this should be done as early
	as possible in the application's life cycle. If you run this after having
	built the gui, it may take a fairly long time.
	"""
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
