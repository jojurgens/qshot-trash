from __future__ import print_function
import os, sys, socket, time

__version__ = '3.0-beta41a'
__detailed_version__ = '3.0-beta41'
__doc_version__ = '3.0-beta40h'
__previous_version__ = '3.0-beta37'
__release_date__ = '2063-04-05'

__author__ = 'Jo Jurgens'
__email__ = 'jo@qvisten.no'
__packagename__ = 'Qshot'
__version_string__ = __version__

# Used when saving qt settings. Only update this when the settings need to be cleared.
# Not entirely sure if this is used, or if we just use __version__
__id__ = ['qshot', '3.0']
__id2__ = 'qshot-3.0'

_hostapp = os.path.splitext(os.path.basename(sys.executable.lower()))[0]
if not any([x in _hostapp for x in ('python','wing')]):
	__id__ = ['qshot-'+_hostapp, '3.0']
	__id2__ += '-'+_hostapp
del _hostapp

__qscripts_version__ = 'release'
if 'qshot-dev' in __file__.lower():
	__qscripts_version__ = 'dev'

WINDOW_APP_GUI_REFACTOR = True
# =============================================================================

STDOUT_TO_LOGGING = False

# If running from a pyw file, disable stdout, as this can sometimes cause
# 'Bad File Descriptor' errors.
# June 2018 - suddenly started getting crashes with this. Turned it off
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

_SQLITE = os.getenv('QSHOT_SQLITE') in ('True','1')
_SQLITE_IN_MEMORY = os.getenv('QSHOT_SQLITE_IN_MEMORY') not in ('False','0')
_SQLITE_FILE = os.getenv('QSHOT_SQLITE_FILE', '')

# Database details are in one central file, so that all version of Qshot
# can switch db simultaneously
try:
	configpath = os.getenv('QSHOT_GLOBAL_CONFIG',
                           __file__.split('qvisten_pipeline')[0]+'/qvisten_pipeline')
	sys.path.insert(0, configpath)
	from _qshot_global_config import DATABASE as DATABASE_SETTINGS
	sys.path.pop(0)
except Exception as err:
	print(repr(err))
	DATABASE_SETTINGS = {}

class DatabaseConfig:
	__borg = {}
	_hostname = socket.gethostname().lower()
	_username = os.getenv('USER', os.getenv('USERNAME')).lower()

	def __init__(self):
		self.__dict__ = DatabaseConfig.__borg

	def init(self, caller='',
	         refresh = False,
	         sqlite = _SQLITE,
	         sqlite_events = None,
	         sqlite_in_memory = _SQLITE_IN_MEMORY,
	         sqlite_file = _SQLITE_FILE
	         ):
		if DatabaseConfig.__borg and not refresh:
			if sqlite and not self._DATABASE=='sqlite':
				raise RuntimeError("This class has already been inited.")
			return self

		# DAAAANGEEEEROUS OH MY GOD WE ALL GONNA DIIIIIEEEEE
		self._TEST_DB = self._use_test_db()

		if DATABASE_SETTINGS:
			self.qube_hostname = DATABASE_SETTINGS['qube_hostname']
			self.qube_user     = DATABASE_SETTINGS['qube_user']
			self.qube_password = DATABASE_SETTINGS['qube_password']
			self.qube_port     = DATABASE_SETTINGS['qube_port']
		else:
			self.qube_hostname = 'qb.qvisten.no'
			self.qube_user = 'qube_readonly'
			self.qube_password = ''
			self.qube_port = 3306

		self.qube_test_database = False

		if sqlite:
			os.environ['QSHOT_SQLITE'] = 'True'
		elif sqlite is None:
			sqlite = os.getenv('QSHOT_SQLITE') in ('True','1')

		if sqlite:
			# Use SqLite instead of MySql. This is only used by unit tests
			self._DATABASE = 'sqlite'

			if os.getenv('QSHOT_SQLITE_IN_MEMORY') in ('False','0'):
				self._sqlite_path = os.getenv('QSHOT_SQLITE_FILE',
					                    os.path.normpath(os.path.dirname(__file__)+'/qshot.sqlite'))
			else:
				self._sqlite_path = os.getenv('QSHOT_SQLITE_FILE')

			self._in_memory = not self._sqlite_path
			self._TEST_DB = True
			self._db_name = 'sqlite'
			self._sqlite_events = sqlite_events or os.getenv('QSHOT_SQLITE_EVENTS') in ('True','1')
			self._mysql_url = 'sqlite:///:memory:'
			self._mysql_hostname, self._mysql_user, self._mysql_password, = '','',''
			self._mysql_test_database, self._mysql_port = True, -1
			print( self._mysql_url)
		else:
			self._DATABASE = 'mysql'
			self._sqlite_path = ''
			self._in_memory = None
			self._sqlite_events = None

			# Select MySQL server
			self._db_name = DATABASE_SETTINGS.get('db_name', 'qshot4')

			mysql_test_database = False
			# Jo's home machine
			if os.getenv('USERDOMAIN', '') == 'JOJU': # joju at home
				# apache: 81/a
				self._mysql_hostname = 'localhost'
				self._mysql_user = 'root'
				self._mysql_password = 'a'
				self._mysql_port = 3306
				self._mysql_test_database = True
				self._TEST_DB = True

			elif self._TEST_DB:
				# Qvisten test machine
				self._mysql_hostname = 'localhost'
				self._mysql_user = 'root'
				self._mysql_password = 'a'
				self._mysql_port = 3306
				self._mysql_test_database = True
				if self._hostname == 'stasjon85':
					self._mysql_password = 'Nvb7E416FgG4'

			else:
				# DEFAULT (qman on network)
				if DATABASE_SETTINGS:
					self._mysql_hostname = DATABASE_SETTINGS['mysql_hostname']
					self._mysql_user     = DATABASE_SETTINGS['mysql_user']
					self._mysql_password = DATABASE_SETTINGS['mysql_password']
					self._mysql_port     = DATABASE_SETTINGS['mysql_port']
				else:
					self._mysql_hostname = 'qman.qvisten.no'
					self._mysql_user = 'Qshot_root'
					self._mysql_password = ''
					self._mysql_port = 3306

			self._mysql_url = ('mysql://{_mysql_user}:{_mysql_password}'
			                  '@{_mysql_hostname}:{_mysql_port}/{_db_name}'
			                  ).format(**self.__dict__)
			print(('mysql://{_mysql_user}:<password>'
			       '{_mysql_hostname}:{_mysql_port}/{_db_name}'
			       ).format(**self.__dict__))

			if self._mysql_hostname in ('stasjon70','localhost'):
				import warnings
				warnings.warn('Using test database')

		# I have no idea why I named the mysql attrs with underscore, should
		# change that everywhere, but for now, allow both
		for k in ('mysql_hostname', 'mysql_user', 'mysql_password',
		          'mysql_port', 'mysql_url'):
			setattr(self, k, getattr(self, '_'+k))
		return self

	def _get(self, key):
		if not self.__dict__:
			self.init()
		return getattr(self, key)

	@property
	def database(self):
		return self._get('_DATABASE')

	@property
	def hostname(self):
		return self._get('_mysql_hostname')

	@property
	def test_db(self):
		return self._get('_TEST_DB') or self._DATABASE == 'sqlite'

	@property
	def sqlite(self):
		return self._get('_DATABASE')=='sqlite'

	def _use_test_db(self):
		# DAAAANGEEEEROUS OH MY GOD WE ALL GONNA DIIIIIEEEEE
		TESTDB = False
		if os.path.exists(os.path.dirname(__file__)+'/_test_database.py'):
			import _test_database
			TESTDB = _test_database.USE_TEST_DB

			if TESTDB:
				# Make absolutely sure that we're actually supposed to run with test db,
				# in case we deployed this while drunk
				if not ((self._username in ('jo', 'carl')
				         and self._hostname in ['stasjon70','stasjon85','stasjon109'])\
				    or '/qshot/' in __file__.replace('\\','/')):
					TESTDB = False
		return TESTDB

	@classmethod
	def get_config(cls):
		return {
	        'DATABASE':            cls.DATABASE,
	        'IN_MEMORY':           cls.IN_MEMORY,
	        'self._sqlite_path':   cls.self._sqlite_path,
	        'self._TEST_DB':       cls.self._TEST_DB,
	        'db_name':             cls.db_name,
	        'self.mysql_hostname': cls.self.mysql_hostname,
	        'mysql_password':      cls.mysql_password,
	        'mysql_port':          cls.mysql_port,
	        'self._mysql_url':     cls.self._mysql_url,
	        'mysql_user':          cls.mysql_user,
	        'mysql_test_database': cls.mysql_test_database}

# =============================================================================
# Various vars
_executable = sys.executable.lower()
_IS_MAYA = 'maya' in _executable
_IS_NUKE = 'nuke' in _executable
_IS_RV = 'rv' in _executable
del(_executable)
# =============================================================================


from _init_qt import  (QT_VERSION, ROOTDIR, _PYQT, _PYQT4, _PYQT5, _PYSIDE1,
                       _PYSIDE2, _PYSIDE, _QT5, _AVOID_QT5_ERRORS, _QWEBVIEW)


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

			qshot.api.execute('SHOW PROCESSLIST')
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

def parse_args():
	import argparse
	parser = argparse.ArgumentParser()
	parser.add_argument("-logging", nargs='?', default='0')
	return {
	    'logging': parser.parse_args().logging != '0',
	    'loglevel': int(parser.parse_args().logging) or 20
	}

def setup_logging(level=0):
	# Start logging as early as possible
	if not level:
		args = parse_args()
		level = parse_args()['loglevel'] or 0
	import qshot.loggers2 as loggers2
	if level:
		loggers2.getLogger('').setLevel(level)
		loggers2.QSHOT_LOGGER.setLevel(level)
		loggers2.addSocketHandler()
		if STDOUT_TO_LOGGING:
			# Redirect printing to logger
			PRINTLOGGER = loggers2.getLogger('qshot.PRINT')
			sys._original_sys_stdout = sys.stdout
			sys.stdout = PRINTLOGGER
	loggers2.QSHOT_LOGGER.critical('CLEAR_LOG')
	return level


def setup_test_environment():
	os.environ['QSHOT_SQLITE'] = 'True'
	os.environ['RUNNING_UNITTEST'] = 'True'
	DatabaseConfig().init(sqlite=True)

	import qshot.sql.events as e
	e.NO_EVENTS2 = True
	create_unittest_user()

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
	if not m.User.find(m.User.login=='unittest-user', precommit=False):
		user = m.User(code='unittest-user',
			          shortname='unittest-user',
			          email='unittest-user@qvisten.no',
			          login='unittest-user')
		user.add_to_session()
	del os.environ['DONT_SET_USER']
	return user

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