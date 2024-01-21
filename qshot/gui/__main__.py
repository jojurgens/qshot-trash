# pyright: reportGeneralTypeIssues=false

from __future__ import absolute_import
import os, sys
import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)

LOG_TO_FILE = '' #r"C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\logs\qshot-dev.log"


if __name__=='__main__':
	def _showSplashScreen():
		from _init_qt import show_qshot_splashscreen
		_qapp, _SPLASHSCREEN = show_qshot_splashscreen(
			'qclock.jpg' if os.name=='nt' else 'qclock.png',
			applyStyle = None, #_qshot_bootstrap.GUI_STYLE,
			max_dimensions = [500, 600]
		)
		if sys.platform=='darwin':
			import qshot.icons2 as qicons
			_qapp.setWindowIcon(qicons.launcher.clock.QIcon)
		return _qapp, _SPLASHSCREEN

	# Add this version of Qshot to top of sys.path when running this file directly
	import os, sys
	x = os.path.dirname(__file__)
	while not os.path.exists(x + '/_qshot_bootstrap.py'):
		x = os.path.dirname(x)
	sys.path.insert(1, x)

	# Various args that should be passed on commandline to decide logging setup etc.
	sys.argv.extend([
		#'-log_broadcast',
		# '-testdb',
		#'-log_prints',
		'-log_to_stdout',
		'-loglevel', 'INFO',
		'-logwindow'
	])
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

from qshot import loggers
qslog = loggers.getLogger('qshot')
qslog.setLevel(loggers.DEBUG)

LOG_FORMAT_TEMPLATE = '%(levelname)7s %(asctime)s %(name)50s - %(funcName)40s %(lineno)4s: %(message)s'


if __name__=='__main__':
	if LOG_TO_FILE:
		from _qshot_bootstrap import setup_logging_output
		setup_logging_output(logfile=LOG_TO_FILE)

	from qshot.gui.manage import launch
	launch(None, _SPLASHSCREEN)