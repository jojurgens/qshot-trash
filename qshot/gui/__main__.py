# This is almost the same as gui/manage.py, which is about to be deprecated

import os, sys

def _showSplashScreen():
	import _qshot_bootstrap
	from _init_qt import show_qshot_splashscreen
	_qapp, _SPLASHSCREEN = show_qshot_splashscreen(applyStyle=_qshot_bootstrap.GUI_STYLE)
	return _qapp, _SPLASHSCREEN

if __name__=='__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	x = os.path.dirname(__file__)
	while not os.path.exists(x + '/_qshot_bootstrap.py'):
		x = os.path.dirname(x)
	sys.path.insert(1, x)

	_QAPP, _SPLASHSCREEN = _showSplashScreen()

	from qshot.gui.manage import launch
	launch(None, _SPLASHSCREEN)
	sys.exit(_QAPP.exec_())