import os, sys
import logging

##if sys.version_info.major==3 and os.name=='nt':
##	print('Py3 disabled!')
##	sys.exit(1)

# Hack: Logging is inited automatically when _qshot_bootstrap is imported, so
# force some options by injecting args into sys.argv
sys.argv.extend(['-log_prints', '-loglevel', 'DEBUG'])

sys.FORCE_ERRORLOGGER = True

import _qshot_bootstrap
import _init_qt

if __name__=='__main__':
	if _init_qt.QT_VERSION:
		qapp, splashscreen = _init_qt.show_qshot_splashscreen(qshot_version=_qshot_bootstrap.__version__)
		if splashscreen:
			splashscreen._showSplashMessage('Starting...')

	if _qshot_bootstrap.MAC:
		# I hate Macs
		import qshot.icons2 as qicons
		qapp.setWindowIcon(qicons.qshot_logo.QIcon)
		qapp.setApplicationDisplayName('QShat')
		qapp.setApplicationName('QShit!!')

	# Write loggers to file. We used to also write stdout, but we're getting
	# 'Bad File Descriptors' errors with pythonw, so it's currently disabled
	_qshot_bootstrap.setup_logging_output('qshot')
	#_qshot_bootstrap.attach_reporter('qshot')

##	logging.getLogger('qshot').setLevel(logging.DEBUG)
##	logging.getLogger('qshot.gui').setLevel(logging.INFO)

	# Checks if the most important packages required
	# by Qshot are available, and prints various Python path info.
	# FixMe: Move this to setup_logging_output()
	_qshot_bootstrap.validate_install()

	# Liftoff
	import qshot.gui.manage
	app, gui = qshot.gui.manage.launch(
		parent=None, splashscreen=splashscreen,
		errorlogger=_qshot_bootstrap.ERRORLOGGER
	)
	qapp.exec_()

	gui.deleteLater()
	for c in qapp.children():
		c.deleteLater()
	sys.exit(0)