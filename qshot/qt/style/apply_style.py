__all__ = ['applyStyle']
import time
import _qshot_bootstrap
from qshot.core.application import SCHEME, _PLASTIQUE
from qshot.qt import QtGui, QtCore, Qt
import qshot.loggers2 as loggers
LOG = loggers.getLogger('qshot.STYLE')

if SCHEME=='light':
	import qshot.configg.colors.light
else:
	import qshot.configg.colors.dark as darkcss

def applyStyle(widget, scheme=SCHEME, applyPalette=True, plastique=_PLASTIQUE, appendCss=''):
	from qshot.qt import QtGui
	qapp = QtGui.QApplication.instance()
	timing = {'text':[], 'apply_style':0, 'apply_palette': 0,
	          'apply_css': 0, 'total_nostyle': 0, 'total': 0}
	TM = time.time()
	if scheme=='light':
		LOG.info('Apply light scheme')
		plastique = False
		stylesheet = qshot.configg.colors.light.default_stylesheet()
		qapp.setStyleSheet(stylesheet)
		#import qshot.qt.darkscheme as darkscheme
		#darkscheme.applyScheme(self.window.centralWidget(), style=None)
		qapp.dark = False
	else:
		LOG.info('Apply dark scheme')
		tm = time.time()
		if applyPalette:
			import qshot.qt.darkscheme as darkscheme
			darkscheme.applyScheme(widget, style=None,
		                           applyNewStyleSheet_yesReally=False)
			timing['apply_palette'] = time.time()-tm
			timing['text'].append('GUI SCHEME Apply Palette:   %s' % round(timing['apply_palette'], 3))

		tm = time.time()
		# Shotgun stylesheet. Looks terrible with Qshot
		#from qshot import ROOT, Path
		#css = Path(ROOT+r"\qt\tank\toolkit_std_dark.css").read()
		css = darkcss.default_stylesheet(plastique=plastique)
		if not applyPalette:
			css += 'QWidget{background-color: rgb(55,55,55); color:rgb(240,240,240)}'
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
		timing['text'].append('GUI SCHEME Apply Plastique: %s' % round(timing['apply_style']))

	timing['total'] = time.time()-TM
	timing['total_nostyle'] = timing['apply_palette'] + timing['apply_css']

	timing['text'].append('GUI SCHEME Apply Total:     :   %s' % round(timing['apply_palette'], 3))

	if time.time()-TM   > 0.1: LOG.debug(', '.join(timing))
	elif time.time()-TM > 0.5: LOG.info(', '.join(timing))
	elif time.time()-TM >   1: LOG.warn(', '.join(timing))
	return timing