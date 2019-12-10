from __future__ import print_function
import os, sys, socket, time, datetime

__version__ = '3.0-beta53-beta1'
__detailed_version__ = __version__ # backwards compatibility hack
__doc_version__ = '3.0-beta49b'
__previous_version__ = '3.0-beta42c'
if 'qshot-dev' in __file__: # ok
	__version__ += '-dev'
__author__ = 'Jo Jurgens'
__email__ = 'jo@qvisten.no'
__copyright__ = 'Jo Jurgens 2019'
_STARTED = datetime.datetime.now()

# Used when saving qt settings. Only update this when the settings need to be cleared.
# Not entirely sure if this is used, or if we just use __version__
__id__ = ['qshot', '3.0']
__id2__ = 'qshot-3.0'

_hostapp = os.path.splitext(os.path.basename(sys.executable.lower()))[0]
if not any([x in _hostapp for x in ('python','wing')]):
	__id__ = ['qshot-'+_hostapp, '3.0']
	__id2__ += '-'+_hostapp
del _hostapp

if 'qshot_deploy' in __file__:
	deploy_dir = os.path.dirname(os.path.dirname(__file__))
	sys.path.append(deploy_dir)
	import qshot_deploy
	for k in qshot_deploy._QSHOT_3_DEPLOYS:
		if getattr(qshot_deploy, k) in __file__:
			__deploy__ = k
			break
else:
	if 'qshot-dev' in __file__:
		__deploy__ = 'dev'
	elif 'qshot_testing' in __file__:
		__deploy__ = 'qshot_testing'
	else:
		__deploy__ = 'unknown'

# =============================================================================

# If running from a pyw file, disable stdout, as this can sometimes cause
# 'Bad File Descriptor' errors.
# June 2018 - suddenly started getting crashes with this. Turned it off for a while
STDUT_TO_NULLHANDLER = 'pythonw' in sys.executable.lower()

if STDUT_TO_NULLHANDLER:
	class _SwallowStdX:
		def write(self, string):
			string #breakpoint
		def close(self):
			pass
		def flush(self):
			pass

	def swallow_stdout():
		"""Disable sys.stdout"""
		if not hasattr(sys, '_original_sys_stdout'):
			sys._original_sys_stdx = [sys.stdout, sys.stderr]
			sys.stdout = _SwallowStdX()
			sys.stderr = _SwallowStdX()

			import warnings
			warnings.filterwarnings("ignore")
	swallow_stdout()

# =============================================================================
# Various vars
_executable = sys.executable.lower()
_IS_MAYA = 'maya' in _executable
_IS_NUKE = 'nuke' in _executable
_IS_RV = 'rv' in _executable
SCHEME = 'dark'
_PLASTIQUE = True
ERRORLOGGER = 'rollbar'


del(_executable)
# =============================================================================

QT_VERSION = os.getenv('QSHOT_QT_VERSION', 'PyQt4')
import _init_qt
(QT_VERSION, _PYQT, _PYQT4, _PYQT5, _PYSIDE1, _PYSIDE2, _PYSIDE,
 _QT5, _AVOID_QT5_ERRORS) = _init_qt.set_qt_globals(QT_VERSION)

_BACKGROUND_IMPORTS = False
def background_import():
	"""
	Connect to the database and import Qshot and Qload in a QThread,
	for slightly faster loading in Maya"""
	from qshot.qt import QtGui,Qt,QtCore
	class BackgroundImportThread(QtCore.QThread):
		def run(self):
			self.tm_total = time.time()
			self.tm = time.time()
			import qshot
			self._print_time(qshot)
			import qshot.api
			self._print_time(qshot.api)
			import qshot.application
			self._print_time(qshot.application)
			import qshot.gui.main
			self._print_time(qshot.gui.main)
			import qshot.apps.published.published_window as pub
			self._print_time(pub)

			qshot.api.execute_query('SHOW PROCESSLIST')
			print('Qshot background import - API CONNECT: {0:<5} {1:<5}'
			       .format(str(round(time.time()-self.tm,3)).rjust(5),
			               '(%s)'%round(time.time()-self.tm_total,3)))

			print('Qshot background import - TOTAL TIME: {1:<5}'
			       .format(str(round(time.time()-self.tm,3)).rjust(5),
			               '(%s)'%round(time.time()-self.tm_total,3)))

		def _print_time(self, x):
			print('Qshot background import: {0:<5} {1:<5} {2}'.format(str(round(time.time()-self.tm,3)).rjust(5),
			                                         '(%s)'%round(time.time()-self.tm_total,3),
			                                         x))
			#time.sleep(5)
			self.tm = time.time()

	global _BACKGROUND_IMPORTS
	if not _BACKGROUND_IMPORTS:
		thread = BackgroundImportThread()
		thread.start()
		_BACKGROUND_IMPORTS = True
		return thread

def setup_logging(level=0,
                  add_socket_handler = False,
                  add_stdout_handler = False,
                  stdout_to_logger = False,
                  format_template = ''):
	# Start logging as early as possible
	if not level:
		args = parse_args()
		level = parse_args()['loglevel'] or 0
	import qshot.loggers2 as loggers2
	if level:
		loggers2.getLogger('').setLevel(level)
		loggers2.QSHOT_LOGGER.setLevel(level)

		if add_socket_handler:
			loggers2.addSocketHandler()

		if stdout_to_logger:
			# Redirect printing to logger - this is mainly to help us locate
			# print statements we can\t find the source of
			sys._original_sys_stdout = sys.stdout
			sys.stdout = loggers2.getLogger('qshot.PRINT')

		if add_stdout_handler:
			loggers2.addStdoutHandler(logger='qshot',
			                          format_template = format_template or loggers2._FORMATTING_TEMPLATE)

	loggers2.QSHOT_LOGGER.critical('CLEAR_LOG')
	return level

def setup_test_environment():
	from qshot.sql.database import DatabaseConfig
	os.environ['QSHOT_SQLITE'] = 'True'
	os.environ['RUNNING_UNITTEST'] = 'True'
	DatabaseConfig().init(sqlite=True)

	user = create_unittest_user()

	import qshot.sql.events as e
	e.NO_EVENTS2 = True
	return user

def create_unittest_user():
	"""
	Create current user (qshot.LoggedInUser) so that tests running with an
	empty SqLite db won't fail.
	"""
	os.environ['DONT_SET_USER'] = '1'
	if os.name=='nt':
		os.environ['USER'] = 'unittest-user'
	else:
		os.environ['USERNAME'] = 'unittest-user'

	import qshot
	import qshot.startup as startup
	import qshot.sql.model as m
	#if not startup.LoggedInUser._USER:
	qshot.USERNAME = 'unittest-user'
	startup.USERNAME = 'unittest-user'
	#startup.USERNAME = 'unittest-user'
	#USERNAME = os.getenv('USER', os.getenv('USERNAME'))
	user = m.User.find(m.User.login=='unittest-user', precommit=False)
	if not user:
		user = m.User(code='unittest-user',
			          shortname='unittest-user',
			          email='unittest-user@qvisten.no',
			          login='unittest-user')
		user.add_to_session()
	startup.LoggedInUser._USER = user
	del os.environ['DONT_SET_USER']
	return user

def _import_sqlalchemy():
	try:
		import MySQLdb
	except ImportError:
		sys.path.append(r'C:\qvisten_pipeline\python\py27-x64')
		import MySQLdb
	try:
		import sqlalchemy
	except ImportError:
		rootdir = os.path.dirname(__file__)
		importdir = os.path.normpath(rootdir+'/external/sqlalchemy')
		sys.path.append(importdir)
		import sqlalchemy
	return sqlalchemy

def parse_args():
	import argparse
	parser = argparse.ArgumentParser()
	parser.add_argument("-logging", nargs='?', default='0',
	                    help='Log level pass 1 for all, 10 for debug, etc')
	parser.add_argument("-style", nargs='?', default='qshot')

	return {
	    'logging': parser.parse_args().logging != '0',
	    'loglevel': int(parser.parse_args().logging) or 20,
	    'style': parser.parse_args().style
	}


if __name__=='__main__':
	from qshot.qt import QtGui,Qt,QtCore
	qapp = QtGui.QApplication([])
	#widget = QtGui.QWidget()
	#widget.show()
	print(123)
	thread = background_import()
	thread2 = background_import()
	print(234)
	qapp.exec_()