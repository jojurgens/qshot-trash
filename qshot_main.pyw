import os, sys

if os.name=='nt' and not os.path.exists(
	r'\\storage.qvisten.no\pipeline\pipeline\qscripts\studio\database_settings.py'
	):
	message = (
		"Cannot acces the database settings file, so QShot may not work\n"
		"Please make sure you're connected to the Qvisten network,"
		" and contact support if the problem persists."
	)
	print(message)
	if sys.version_info.major==3:
		from PySide2.QtWidgets import QApplication, QMessageBox  # type: ignore
	else:
		import sip  # type: ignore
		for thing in ('QDate', 'QDateTime', 'QString', 'QTextStream', 'QTime', 'QUrl', 'QVariant'):
			sip.setapi(thing, 2)
	from PyQt4.QtGui import QApplication, QMessageBox  # type: ignore

	qapp = QApplication([])
	msg = QMessageBox.critical(None, 'Fail', message)

# Hack: Logging is inited automatically when _qshot_bootstrap is imported, so
# force some options by injecting args into sys.argv
sys.argv.extend(['-log_prints', '-loglevel', 'DEBUG'])

sys.FORCE_ERRORLOGGER = True
##import time
##tm = time.time()
import _qshot_bootstrap
import _init_qt
##print('Imported _init_qt, _qshot_bootstrap in {:.2f} seconds'.format(time.time()-tm))
##
##tm = time.time()
##import qshot
##print('Imported qshot in {:.2f} seconds'.format(time.time()-tm))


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
