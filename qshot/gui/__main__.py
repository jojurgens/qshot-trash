# This is almost the same as gui/manage.py, which is about to be deprecated

import os, sys

def _showSplashScreen():
	import _qshot_bootstrap
	from _init_qt import show_qshot_splashscreen
	_qapp, _SPLASHSCREEN = show_qshot_splashscreen(applyStyle=_qshot_bootstrap.GUI_STYLE)
	return _qapp, _SPLASHSCREEN

if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	_QAPP, _SPLASHSCREEN = _showSplashScreen()

	from qshot.gui.manage import launch
	launch(None, _SPLASHSCREEN)
	sys.exit(_QAPP.exec_())