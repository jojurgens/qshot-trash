from __future__ import print_function
import os,sys,time
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

	# Show the splashscreen as early as possible, before importing all of Qshot
	from _init_qt import _show_splashscreen
	qapp, _splashscreen = _show_splashscreen('qconfig.jpg')
# ------------------------------------------------------------------------------
import qshot.core as core

_APP = None

def launch():
	TM = time.time()
	global _APP
	if not _APP:
		import qshot
		import qshot.qt.style
		import qshot.entities.config.page.config_page as config_page
		print( 'Import Qshot Config', round(time.time()-TM, 3))
		tm = time.time()

		_APP = config_page.ConfigEditorApp()
		qshot.qt.style.applyQshotStyle()
		_APP.build_gui()
		_APP.window.resize(1400, 1000)
		_APP.show()
		print( 'Load Gui', round(time.time()-tm, 3))
		print( 'Total:', round(time.time()-TM, 3))
		_splashscreen.hide()
		_splashscreen.deleteLater()
	else:
		_APP.window.show()

	if qshot.DEBUGMODE:
		from qshot.lib.qdebug.widgets import make_debug_hotkeys
		make_debug_hotkeys(_APP.window)

	return _APP
qshot_config = launch

if __name__=='__main__':
	launch()
	sys.exit(qapp.exec_())