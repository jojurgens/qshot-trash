from __future__ import print_function as _print_function
import os, sys, socket, time, datetime
import socket as _socket

# deploy 3.3.0--3.3.1-b1--3.5.27c
__version__ = '3.3.0' 
__detailed_version__ = __version__ # backwards compatibility hack
__doc_version__ = '3.0-beta52a'

__author__ = 'Jo Jurgens'
__email__ = 'jo@qvisten.no'
__copyright__ = 'Jo Jurgens 2012-20'
__started__ = None

_STARTED = datetime.datetime.now()
USERNAME = os.getenv('USER', os.getenv('USERNAME')).lower()
if USERNAME=='jo':
	USERNAME = 'jo.jurgens'
HOSTNAME = _socket.gethostname().lower()

DEV = False # USERNAME=='jo.jurgens' and 'dev' in __file__
DEBUGMODE = USERNAME=='jo.jurgens' and 'dev' in __file__
KARDEMOMME_FIXES = HOSTNAME=='stasjon109' or HOSTNAME.startswith('kr')

# Used when saving qt settings. Only update this when the settings need to be cleared.
# Not entirely sure if this is used, or if we just use __version__
__id__ = ['qshot', '3.0']
__id2__ = 'qshot-3.0'

_hostapp = os.path.splitext(os.path.basename(sys.executable.lower()))[0]
if not any([x in _hostapp for x in ('python','wing')]):
	__id__ = ['qshot-'+_hostapp, '3.0']
	__id2__ += '-'+_hostapp
del _hostapp

# =============================================================================

# QSHOT DEPLOY FUNKINESS 2020
# This is quite a mess while we move to the new deploy system...
PACKAGE_ROOT = os.path.dirname(__file__)

__deploy__ = 'unknown'
try:
	sys.path.insert(0, os.path.dirname(PACKAGE_ROOT))
	import qshot_deploy as deploy_config
	sys.path.pop(0)
	for _k in deploy_config._QSHOT_3_DEPLOYS:
		if (getattr(deploy_config, _k) or 'xxxxx') in PACKAGE_ROOT:
			__deploy__ = _k
			break
	_EXTERNAL_PACKAGES = os.path.join(deploy_config.ROOT, 'packages')
	del _k
except ImportError:
	deploy_config = None
	if 'qshot-dev' in PACKAGE_ROOT:
		__deploy__ = 'dev'
	elif 'qshot_testing' in PACKAGE_ROOT:
		__deploy__ = 'qshot_testing'
	_EXTERNAL_PACKAGES = None

ROOT = os.path.join(PACKAGE_ROOT, 'qshot') #
if deploy_config:
	ICONS_DIR    = deploy_config.ICONS_DIR
	DOCS_DIR     = deploy_config.DOCS_DIR
	DOCS_API_DIR = deploy_config.DOCS_API_DIR
else:
	ICONS_DIR    = os.path.join(PACKAGE_ROOT, 'icons').replace('\\', '/')   # ...qshot_deploy/qshot3-x/icons
	DOCS_DIR     = os.path.join(PACKAGE_ROOT, 'docs/').replace('\\', '/')   # ...qshot_deploy/qshot3-x/docs/
	DOCS_API_DIR = os.path.join(DOCS_DIR, 'docs_api').replace('\\', '/')    # ...qshot_deploy/qshot3-x/docs/docs_api

VENDOR_DIR   = os.path.normpath(os.path.join(PACKAGE_ROOT, 'external')) # ...qshot_deploy\qshot3-x\external
_PACKAGES_DIR = os.path.normpath(os.path.join(PACKAGE_ROOT, 'packages')) # qload, qpath, qsnap -  qshot_deploy\qshot3-x\packages
##PACKAGES = {
##    'logview': os.path.normpath(os.path.join(_EXTERNAL_PACKAGES, 'logview'))
##}
EXTERNAL_C   = r'C:\qvisten_pipeline\python\py27-x64'
EXTERNAL_S   = r'S:\pipeline\external\python\site-packages'
# =============================================================================

_SYS_PATH_ORIG = None
def set_sys_path():
	if __started__:
		return
	global _SYS_PATH_ORIG
	_SYS_PATH_ORIG = sys.path[:]

	syspath2 = [sys.path[0], PACKAGE_ROOT]

	syspath2.append(VENDOR_DIR)   # ...qshot_deploy\qshot3-x\external
	syspath2.append(EXTERNAL_C)   # C:\qvisten_pipeline\python\py27-x64
	syspath2.append(_PACKAGES_DIR) # ...qshot_deploy\qshot3-x\packages

	if _EXTERNAL_PACKAGES:
		# Heavy duty hacking - one of them refactors, you know
		# Add the Qshot specific versions of a few packages.
		# For the release version, we'll use the default ones
		if not any(['qtemplates' in f for f in sys.path]):
			syspath2.append(os.path.normpath(_EXTERNAL_PACKAGES + '/qtemplates'))
		if not any(['qpath' in f for f in sys.path]):
			syspath2.append(os.path.normpath(_EXTERNAL_PACKAGES + '/qpath'))
	else:
		# Brutal hacking - figure out how to do this w studio.env later
		syspath2.append(r'S:\pipeline\qscripts\qtemplates\qtemplates-dev')
		syspath2.append(r'S:\pipeline\qscripts\qpath\qpath-dev')

	if (KARDEMOMME_FIXES
		and HOSTNAME!='stasjon109'
		and _EXTERNAL_PACKAGES + '\\studio' not in sys.path):
		print('Add local studio-master to sys.path')
		syspath2.insert(1, _EXTERNAL_PACKAGES + '\\studio')
	elif not any(['/studio/studio' in p.replace('\\', '/') for p in sys.path]):
			print('Add studio-master to sys.path')
			syspath2.append(r'S:\pipeline\qscripts\studio\studio-master')

	if deploy_config:
		qs35 = os.path.normpath(deploy_config.ROOT + '/' + deploy_config.QSHOT_API_4_EXPORT)
		syspath2.append(qs35)

	syspath3 = []
	for p in syspath2 + sys.path:
		if p:
			p = os.path.normpath(p)
			if p not in syspath3:
				syspath3.append(p)
	sys.path = syspath3

def _get_executable():
	EXECUTABLE = 'python'
	if '2.7' in sys.version:
		if '64-bit' in sys.version or '64 bit' in sys.version:
			EXECUTABLE = 'python27-64'
		else:
			EXECUTABLE = 'python27-32'

	if 'mayapy' in sys.executable.lower():
		EXECUTABLE = 'mayapy'
	else:
		for _k in ('maya','hiero','nuke','rv'):
			if _k in sys.executable.lower():
				EXECUTABLE = _k
	return EXECUTABLE
EXECUTABLE = _get_executable()

if HOSTNAME.startswith('kr-'):
	LOCATION = 'kristiansand'
else:
	LOCATION = 'oslo'

# =============================================================================

class PargArse(object):
	"""ArgParse can go to Hell"""
	logging     = 'logging'
	style       = 'style'
	studio      = 'studio'
	studio_args = 'studio_args'

	@classmethod
	def get(cls, name, default=None, datatype=None):
		if name.startswith('-'):
			name = name[1:]
		if name not in dir(cls):
			raise KeyError('Unknown arg: %s' % name)
		elif '-'+name in sys.argv:
			value = sys.argv[sys.argv.index('-'+name)+1]
			if datatype is not None:
				value = datatype(value)
			return value
		return default

GUI_STYLE = PargArse.get(PargArse.style, 'dark')
_PLASTIQUE = True

# SYS.ARGV DISABLED! @93483027u
# Need to figure out way of dealing with unknown args. Using parser.parse_known_args()
# fails when flag starts with -h. Using dirty sys.argv parsing hack for now
# (qshot.lib.helpers.extract_sys_argv() doesn't work)
"""
def parse_args():
	'''
	Exctract args from sys.argv. Note that this will NOT fail if unknown args
	are passed - they will simply be added to a separate dict. ::

	  $ python qshot/gui/main.py -studio /my_custom_studio_location -studio_args "-qcache dev" -style light -hateful_arg hello hello
	'''
	import argparse
	parser = argparse.ArgumentParser()
	parser.add_argument("-logging", nargs='?', default='0',
	                    help='Log level pass 1 for all, 10 for debug, etc')
	parser.add_argument("-style", nargs='?', default='qshot',
	                    help="Gui scheme")
	parser.add_argument("-studio", nargs='?', default='',
	                    help="Path to alternative version of studio-env. The default one is set system wide in PYTHONPATH")
	parser.add_argument("-studio_args", nargs='?', default='',
	                    help="Args that are passed on to studioenv")

	parsed, unknown = parser.parse_known_args()

	args = parsed.__dict__
	args['logging'] = args['logging'] != '0'
	args['loglevel'] = int(args['logging']) or 20
	args['unknown_args'] = unknown

	if args['studio_args']:
		from itertools import izip
		def pairwise(iterable):
			a = iter(iterable)
			return izip(a, a)
		studio_args = {}
		for flag, value in pairwise(args['studio_args'].split(' ')):
			#print('%s = %s' % (flag.replace('-', ''), value))
			studio_args[flag.replace('-', '')] = value
		args['studio_args'] = studio_args
	else:
		args['studio_args'] = {}
 	return args
"""
# DEV VERSION:
"""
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
"""
# =============================================================================


# If running from a pyw file, disable stdout, as this can sometimes cause
# 'Bad File Descriptor' errors.
# June 2018 - suddenly started getting crashes with this. Turned it off for a while
_STDUT_TO_NULLHANDLER = 'pythonw' in sys.executable.lower()

if _STDUT_TO_NULLHANDLER:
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
_IS_HOUDINI = 'houdini' in _executable
_IS_RV = 'rv' in _executable
ERRORLOGGER = 'rollbar'

del(_executable)
# =============================================================================

import _init_qt
(QT_VERSION, _PYQT, _PYQT4, _PYQT5, _PYSIDE1, _PYSIDE2, _PYSIDE, _QT5) \
    = _init_qt.set_qt_globals()

# =============================================================================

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
			import qload.gui.window as pub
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
	if not level and '-logging' in sys.argv:
		# SYS.ARGV DISABLED! @93483027u
		try:
			level = PargArse.get('logging', int, 0)
		except:
			import qshot
			qshot.RAISE_HELL('Failed to extract level from sys.argv (%s)' % sys.argv)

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

def create_unittest_user(name='unittest-user'):
	"""
	Create current user (qshot.LoggedInUser) so that tests running with an
	empty SqLite db won't fail.
	"""
	global USERNAME
	os.environ['DONT_SET_USER'] = '1'
	if os.name=='nt':
		os.environ['USER'] = 'unittest-user'
	else:
		os.environ['USERNAME'] = 'unittest-user'

	import qshot
	import qshot.startup as startup
	import qshot.sql.model as m

	USERNAME = 'unittest-user'
	qshot.USERNAME = 'unittest-user'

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

def bootstrap_sqalchemy():
	try:
		import MySQLdb
	except ImportError:
		sys.path.append(EXTERNAL_C)
		import MySQLdb

	if any([_IS_MAYA, _IS_HOUDINI, _IS_NUKE]):
		# SqlAlchemy 1.x crashes in Maya and Nuke, unless it has been built against it.
		# So for now, we'll use 0.9.8
		sys.path.insert(1, r'C:\qvisten_pipeline\qs'+'hot\qshot_2.7.9\external\sqlalchemy')

	import sqlalchemy

	# Swallow annoying SqlAlchemy unicode warning
	import warnings
	annoying_warning = 'Unicode type received non-unicode bind param value'
	if not ('SRE_Pattern' in str(warnings.filters[0][1])
		        and warnings.filters[0][1].pattern == annoying_warning):
		warnings.filterwarnings("ignore", message=annoying_warning)
	return sqlalchemy

if __name__=='__main__':
	from qshot.qt import QtGui,Qt,QtCore
	qapp = QtGui.QApplication([])
	print(123)
	thread = background_import()
	thread2 = background_import()
	print(234)
	qapp.exec_()