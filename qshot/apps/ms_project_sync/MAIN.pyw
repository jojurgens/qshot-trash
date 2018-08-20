if __name__=='__main__':
	import os, sys, imp
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

	import qshot
	import qshot.loggers2 as _loggers
	LOG = _loggers.getLogger('qshot.apps.ms_project_sync')
	_loggers.setLevel(_loggers.NAG2)
	_loggers.getLogger('qshot.programs.msproject').setLevel(_loggers.DEBUG)

	if not LOG.handlers:
		_loggers.addSocketHandler(LOG)
		#_loggers.addStdoutHandler(LOG)


	from _qshot_bootstrap import _show_splashscreen
	from _qshot_bootstrap import _show_splashscreen
	_SPLASHSCREEN = qshot.ROOT_PACKAGE+'/splashscreens/georg/georgs_happy_helper.jpg'
	_QAPP, _SPLASHSCREEN = _show_splashscreen(_SPLASHSCREEN)


import app

if __name__=='__main__':
	app, gui = app.launch(None, _SPLASHSCREEN)
	##import qshot.lib.debug
	##qshot.lib.debug.show_logwindow()
	app.gui._GUI_exec_()