import os, sys, time


if 'qshot_deploy' in __file__:
	deploy_dir = os.path.dirname(os.path.dirname(__file__))
	sys.path.append(deploy_dir)
	import qshot_deploy

import _init_qt
import _qshot_bootstrap

if __name__=='__main__':
	qapp, splashscreen = _init_qt.show_qshot_splashscreen(qshot_version=_qshot_bootstrap.__version__)

	import qshot.gui.manage
	app, gui = qshot.gui.manage.launch(parent=None,
	                                   splashscreen=splashscreen,
	                                   errorlogger=_qshot_bootstrap.ERRORLOGGER)
	sys.exit(qapp.exec_())