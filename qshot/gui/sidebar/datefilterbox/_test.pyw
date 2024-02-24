
if __name__ == '__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	import os, sys, imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()

	from qshot.qt import all as qt
	from qshot.gui.sidebar.datefilterbox.gui import DateFilterBox

	from qshot.qt import set_windows_app_id
	from qshot.lib.qdebug.widgets import make_debug_hotkeys
	from qshot.qt.style import applyStyle
	qapp = qt.QApplication([])
	applyStyle()
	w = DateFilterBox(None, 'MaBox', {})
	w.resize(300, 283)
	make_debug_hotkeys(w)
	set_windows_app_id('sklkjdksjdkjskdj')
	w.show()
	qapp.exec_()
