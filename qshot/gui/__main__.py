# pyright: reportGeneralTypeIssues=false

from __future__ import absolute_import
import os, sys
import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)

LOG_TO_FILE = '' #r"C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\logs\qshot-dev.log"


if __name__=='__main__':
	def _showSplashScreen():
		import _qshot_bootstrap
		from _init_qt import show_qshot_splashscreen
		_qapp, _SPLASHSCREEN = show_qshot_splashscreen(applyStyle=_qshot_bootstrap.GUI_STYLE)
		return _qapp, _SPLASHSCREEN

	# Add this version of Qshot to top of sys.path when running this file directly
	import os, sys
	x = os.path.dirname(__file__)
	while not os.path.exists(x + '/_qshot_bootstrap.py'):
		x = os.path.dirname(x)
	sys.path.insert(1, x)
	import _qshot_bootstrap

	# Various args that should be passed on commandline to decide logging setup etc.
	sys.argv.extend([
		#'-log_broadcast',
		# '-testdb',
		#'-log_prints',
		'-log_to_stdout',
		'-loglevel', 'INFO',
		'-logwindow'
	])

	args = _qshot_bootstrap.global_argparse().parse_known_args()[0]
	if args.logfile:
		_LOGFILE = args.logfile
	if LOG_TO_FILE:
		sys.argv.append('-log_prints')

	# Init QApplication and show splashscreen
	_QAPP, _SPLASHSCREEN = _showSplashScreen()
else:
	_SPLASHSCREEN = None

import qshot
from _qshot_bootstrap import MAC, FAKE_MAC

if MAC or FAKE_MAC:
	qshot.REST = True
	qshot.REST_NO_SQLA = True

##from qshot import loggers
##qslog = loggers.getLogger('qshot')
##qslog.setLevel(loggers.DEBUG)

if __name__=='__main__':
	if LOG_TO_FILE:
		from _qshot_bootstrap import setup_logging_output
		setup_logging_output(logfile=LOG_TO_FILE)

	from qshot.gui.manage import launch
	app, gui = launch(None, _SPLASHSCREEN)
	sys.exit(_QAPP.exec_())
