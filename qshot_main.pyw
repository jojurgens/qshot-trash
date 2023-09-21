import sys
import logging

sys._DONT_REROUTE_STDOUT = True
sys.FORCE_ERRORLOGGER = True

import _qshot_bootstrap
del sys._DONT_REROUTE_STDOUT
del sys.FORCE_ERRORLOGGER

import _init_qt

if __name__=='__main__':
	if _init_qt.QT_VERSION:
		qapp, splashscreen = _init_qt.show_qshot_splashscreen(qshot_version=_qshot_bootstrap.__version__)
		if splashscreen:
			splashscreen._showSplashMessage('Starting...')

	if _qshot_bootstrap.MAC:
		import qshot.icons2 as qicons
		qapp.setWindowIcon(qicons.qshot_logo.QIcon)
		qapp.setApplicationDisplayName('QShat')
		qapp.setApplicationName('QShit!!')

	_qshot_bootstrap.setup_logging_output(
		name='qshot', attach_error_reporter=True,
	)
	logging.getLogger('qshot').setLevel(logging.DEBUG)
	logging.getLogger('qshot.gui').setLevel(logging.INFO)

	_qshot_bootstrap.validate_install()
	import qshot.gui.manage

	app, gui = qshot.gui.manage.launch(
		parent=None, splashscreen=splashscreen, errorlogger=_qshot_bootstrap.ERRORLOGGER
	)
	qapp.exec_()
	gui.deleteLater()
	for c in qapp.children():
		c.deleteLater()
	sys.exit(0)