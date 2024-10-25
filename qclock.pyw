import os, sys

def check_credentials():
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

if __name__=='__main__':
	check_credentials()

	# Hack: Logging is inited automatically when _qshot_bootstrap is imported, so
	# force some options by injecting args into sys.argv
	sys.argv.extend(['-log_prints', '-loglevel', 'DEBUG'])

sys.FORCE_ERRORLOGGER = True # FixMe: use sys.argv for this
import _qshot_bootstrap
import _init_qt
del sys.FORCE_ERRORLOGGER

if __name__=='__main__' and (_qshot_bootstrap.MAC or _qshot_bootstrap.FAKE_MAC):
	os.environ['QSHOT_REST'] = '1'
	os.environ['QSHOT_REST_NO_SQLA'] = '1'


if __name__=='__main__':
	import _init_qt
	_init_qt._AI = False
	qapp, splashscreen = _init_qt.show_qshot_splashscreen(
		'qclock', max_dimensions = [500, 600]
	)

	if sys.platform=='darwin':
		import qshot.icons2 as qicons
		qapp.setWindowIcon(qicons.launcher.clock.QIcon)
		qapp.setApplicationDisplayName('QClock')

	# Don't disable stdout, even when running with pythonw. Debug only
	# _qshot_bootstrap._DONT_REROUTE_STDOUT = True

	from qshot.apps.qclock.__main__ import run

	_qshot_bootstrap.setup_logging_output('qclock')
##	_qshot_bootstrap.attach_reporter('qclock')

	run(splashscreen)