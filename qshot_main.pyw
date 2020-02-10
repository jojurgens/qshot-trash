import os, sys, time

import _qshot_bootstrap
import _init_qt

if __name__=='__main__':
	qapp, splashscreen = _init_qt.show_qshot_splashscreen(qshot_version=_qshot_bootstrap.__version__)

	import qshot.gui.manage
	app, gui = qshot.gui.manage.launch(parent=None,
	                                   splashscreen=splashscreen,
	                                   errorlogger=_qshot_bootstrap.ERRORLOGGER)
	sys.exit(qapp.exec_()).qpath