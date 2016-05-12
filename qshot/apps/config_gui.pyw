import os,sys,time
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------
import _qshot_core as core

_APP = None

def qshot_config():
	TM = time.time()
	global _APP
	if not _APP:
		#splash_pix = QtGui.QPixmap(r"C:\qvisten_pipeline\qshot_beta\splashscreens\qconfig.jpg")
		splashcreen  = core._show_splashscreen('qconfig.jpg')
		import qshot
		qshot.NO_SPLASHSCREEN = True

		import qshot.entities.config.page.config_page as config_page
		print 'Import Qshot Config', round(time.time()-TM, 3)
		tm = time.time()

		_APP = config_page.ConfigEditorApp()
		_APP.show()
		print 'Load Gui', round(time.time()-tm, 3)
		print 'Total:', round(time.time()-TM, 3)
		splashcreen.hide()
		splashcreen.deleteLater()
	else:
		_APP.window.show()
	return _APP

if __name__=='__main__':
	QtCore, QtGui, Qt, qapp = core._init_qt()
	qshot_config()
	sys.exit(qapp.exec_())