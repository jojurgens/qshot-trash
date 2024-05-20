import sys
##import warnings
##warnings.filterwarnings("ignore", category=DeprecationWarning)


if __name__=='__main__':
	def _showSplashScreen():
		from _init_qt import show_qshot_splashscreen
		qapp, splashscreen = show_qshot_splashscreen(
			'qclock.jpg' if os.name=='nt' else 'qclock.png',
			applyStyle = None, #_qshot_bootstrap.GUI_STYLE,
			max_dimensions = [500, 600]
		)
		if sys.platform=='darwin':
			import qshot.icons2 as qicons
			qapp.setWindowIcon(qicons.launcher.clock.QIcon)
		return qapp, splashscreen

	# Add this version of Qshot to top of sys.path when running this file directly
	import os, sys
	x = os.path.dirname(__file__)
	while not os.path.exists(x + '/_qshot_bootstrap.py'):
		x = os.path.dirname(x)
	sys.path.insert(1, x)

	# Hack: Logging is inited automatically when _qshot_bootstrap is imported, so
	# force some options by injecting args into sys.argv
	sys.argv.extend([
		#'-log_broadcast',
		# '-testdb',
		#'-log_prints',
		#'-log_to_stdout',
		#'-loglevel', 'INFO',
		#'-logwindow',
		'-log_all',
		'-log_format_template', "%(levelname)8s %(funcName)35s %(message)s"
	])

	# Init QApplication and show splashscreen
	_QAPP, _SPLASHSCREEN = _showSplashScreen()
else:
	_SPLASHSCREEN = None

import qshot
from _qshot_bootstrap import MAC, FAKE_MAC

if MAC or FAKE_MAC:
	qshot.REST = True
	qshot.REST_NO_SQLA = True

def run(splashscreen=_SPLASHSCREEN):
	import qshot
	from qshot.qt import QtGui, _patch_qt_logging, _patch_qsettings
	_patch_qt_logging()

	if MAC:
		# Just import these right away to ensure they actually work
		from qshot.lib.daniels_funky_wrapper import request, _api_request # type: ignore
		from qshot import _api_request # type: ignore

	qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
	print('qshot %s' % qshot.__version__)

	from qshot.apps.qclock import app
	qclock_app, window = app.show_qclock_window(
		parent = None,
		exec_ = False,
		show = False,
		#date = dt.date(2023, 10, 1),
		#user = {
		#	'code': 'julija_scura',
		#	'entity_type': 'User',
		#	'id': 938,
		#	'login': 'julija.scura',
		#	'shortname': 'Julija',
		#	},
		#attach_errorlogger = True,
		report_exceptions = False,
	)

	if qshot.DEV2024.qsettings_py2_dump_on_quit:
		from qshot.qt.QtGui import QApplication

		QApplication.instance().aboutToQuit.connect(
			lambda: qclock_app._take_a_big_dump()
		)
	elif qshot.DEV2024.qsettings_json:
		_patch_qsettings(
			autoSave=True, keys=(
				('qshot-3.0-py3', 'qclock'),
				('qshot-3.0-py3', 'ActivityDialog'))
		)

	if _SPLASHSCREEN:
		_SPLASHSCREEN.hide()
		_SPLASHSCREEN.deleteLater()
	window.show()
	qapp.exec_()

	# Crash on shutdown happening here on stupid Macs - need to delete window
	window.deleteLater()

	if '-coverage' not in sys.argv:
		sys.exit(0)


if __name__ == '__main__':
	from _qshot_bootstrap import global_argparse
	parser = global_argparse()
	args = parser.parse_args()

	if args.coverage:
		import qshot.lib.qdebug
		with qshot.lib.qdebug.Coverage(
			args.coverage_path or qshot.PACKAGE_ROOT +  '/coverage/qclock'
			):
			run()
		sys.exit(0)
	else:
		run()
		sys.stdout.close() # I can\t remember why...