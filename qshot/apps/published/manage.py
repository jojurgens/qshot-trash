import os, sys

if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

	import qshot.core._qt as _qt
	_qapp, _splashscreen = _qt._show_splashscreen('qshot_loader.jpg')

import qshot.core.application
import qshot.qt
import qshot.gui.misc
import published_window
import application

def launch(parent=None):
	if not qshot.gui.misc.test_database_connection('noparent'):
		return None, None

	if parent is None:
		parent = qshot.qt.getWindowParent()

	# First initialize the application
	appi = application.PublishApp()

	# Start
	# Initialize the gui
	gui = published_window.PublishedWindow(parent=None)

	# Connect app and gui
	gui.bootstrap(appi)

	# actions.CommandManager needs window (crap)
	appi._install_commands()

	# Build the gui
	gui._build()

	# Show it
	gui.show()
	return appi, gui

if __name__=='__main__':
	appi, gui = launch()
	_splashscreen.hide()
	_splashscreen.deleteLater()
	sys.exit(_qapp.exec_())
