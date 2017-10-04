import os, sys

if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

	from _qshot_bootstrap import _show_splashscreen
	_qapp, _splashscreen = _show_splashscreen()
else:
	_splashscreen = None

import qshot
import qshot.application
import qshot.qt
import main
import misc


def launch(parent=None, splashscreen=None):
	if not misc.test_database_connection('noparent'):
		return None, None

	if parent is None:
		parent = qshot.qt.getWindowParent()

	# First initialize the application
	appi = qshot.application.QshotApp(parent, name='qshot')

	# Initialize the gui
	gui = main.QshotWindow(parent=None)

	# Connect appi and gui
	gui.bootstrap(appi)

	# Build the gui
	gui._build()
	appi.gui.apply_dark_scheme()

	# Show it
	if splashscreen is not None:
		splashscreen.hide()
		splashscreen.deleteLater()

	gui.show()
	return appi, gui

if __name__=='__main__':
	launch(None, _splashscreen)
	sys.exit(_qapp.exec_())
