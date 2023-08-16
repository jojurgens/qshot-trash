from __future__ import print_function
import os, sys, socket, time, datetime, argparse as _argparse

__version__ = '3.12.0-beta1'


try:
	__major_version__ = __version__[:5]
except:
	__major_version__ = __major_version__

__doc_version__ = '3.6.3'

__author__ = 'Jo Jurgens'
__email__ = 'jo@qvisten.no'
__copyright__ = 'Jo Jurgens 2012-23'
__started__ = None

_STARTED = datetime.datetime.now()

MAC = sys.platform=='darwin'
FAKE_MAC = MAC or os.getenv('USERNAME') == 'jo.jurgens BALLE'

if MAC:
	auth_file = os.getenv("HOME") + "/qnameset.txt"
	if os.path.exists(auth_file):
		with open(auth_file, "r") as f:
			USERNAME = f.read().strip()
	else:
		USERNAME = ''
elif FAKE_MAC:
	auth_file = r"c:\qvisten_pipeline\qnameset.txt"
	if os.path.exists(auth_file):
		with open(auth_file, "r") as f:
			USERNAME = f.read().strip()
	else:
		USERNAME = ''
else:
	USERNAME = os.getenv('USERNAME', '').lower() # huh - no username some times when called from Deadline
"""
if 'dev' in __file__.lower():
	# Geir Testbruker, gugge, gaga@qvisten.no
	USERNAME = 'gaga'
"""
HOSTNAME = socket.gethostname().lower()

# The DEV property enables some experimental functionality, and avoids
# error catching is some areas, so that bugs are easier to discover. It
# has been disabled or a very long while, so we are keeping it off, to
# avoid unintended side effects due to changes that have been made since.
# All occurences of qshot.DEV will be replaced with the stuff below
DEV = False # USERNAME in ('jo.jurgens', 'jo') and ('dev' in __file__ or 'beta' in __file__)

# Enable stuff that may fail
DEV2022 = False #USERNAME in ('jo.jurgens', 'jo') and ('dev' in __file__ or 'beta' in __file__)

# Friendly debug stuff and gui helpers without side effects
DEBUGMODE = USERNAME == 'jo.jurgens' and 'master' not in __file__

# =============================================================================

def global_argparse(groups='all', name='', experimental=False):
	"""
	A standardized arg parser with default Qshot arguments that can be reused
	and expanded on by other scripts.::

	   >>> parser = _qshot_bootstrap.global_argparse()
	   >>> parser.add_argument('foo')
	   >>> parser.add_argument('bar')
	   >>> parser.add_argument('foobarf')

	::

	    QShot Gui:
	      -style {dark, light}   Gui only. What Qt style to use.
	      -qt {pyqt4, pyqt5, pyside, pyside2}
	                            Gui only, Choose which Qt wrapper to use. Qshot will
	                            select PySide2 automatically when running in Maya,
	                            Nuke, Rv, etc. If PyQt4 can't be found, it will fall
	                            back to PySide2, then PyQt5

	    Database:
	      -database DATABASE    Specify database url - eg
	                            mysql://user:password@server:3306/databasename
	      -testdb               Use the standard test database - currently qshot4_dev
	      -sqlite               Run Qshot with Sqlite. By default, this uses an in-
	                            memory database, unless -sqlite_file is passed as
	                            well.
	      -sqlite_file SQLITE_FILE
	                            Path to an Sqlite file to use when -sqlite is passed
	                            as well.' If '.', use default db file in Qshot root
	                            folder.'' If file not not exist, it will be created
	                            and the schema will be initialized.
	      -create_demo_project

	    Logging:
	      -log_broadcast
	      -log_print
	      -logwindow
	      -loglevel {NAG,DEBUG,INFO,WARN}
	      -coverage             Run with Coverage. Output is saved to main Qshot
	                            folder unless -coverage_path is given. Note that this
	                            must be implemented manually in each script that wants
	                            to use Coverage.

	"""
	from qshot.qsix import basestring
	if groups!='all' and isinstance(groups, basestring):
		if ',' in groups:
			groups = [x.strip() for x in groups.split(',')]
		else:
			groups = [groups]

	parser = _argparse.ArgumentParser()

	if groups=='all' or 'gui' in groups:
		parser.add_argument('-project', type = str.lower) # not in use yet
		parser.add_argument('-page', type = str) # not in use yet
		parser.add_argument('-entity', type = str) # not in use yet
		parser.add_argument('-gui_options', type = str, help=_argparse.SUPPRESS) # not in use yet
		parser.add_argument('-qclock_year', type = int, help=_argparse.SUPPRESS, default=2023) # not in use yet

		gr = parser.add_argument_group('QShot Gui')
		gr.add_argument('-style',
						default = 'dark',
						choices = ['dark', 'light'],
						type = str.lower,
						help = 'Gui only. What Qt style to use.')

		gr.add_argument('-motif',
						action = 'store_true',
						help = _argparse.SUPPRESS) # Ugly Qshot!

		gr.add_argument('-qt',
						default='pyqt4',
						choices=['pyqt4', 'pyqt5', 'pyside', 'pyside2'],
						type = str.lower,
						help=('Gui only, Choose which Qt wrapper to use. Qshot will'
							  ' select PySide2 automatically when running in Maya,'
							  ' Nuke, Rv, etc. If PyQt4 can\'t be found, it will fall'
							  '  back to PySide2, then PyQt5'))

	if groups=='all' or 'database' in groups:
		gr = parser.add_argument_group('Database')
		gr.add_argument('-database',
						default = '',
						help = ("Specify database url - eg mysql://user:password@server:3306/databasename"))

		gr.add_argument('-testdb', action='store_true',
						help = "Use the standard test database - currently qshot4_dev")

		gr.add_argument('-sqlite',
						action = 'store_true',
						help = ("Run Qshot with Sqlite. By default, this uses an "
								"in-memory database, unless -sqlite_file is passed as well."))

		gr.add_argument('-sqlite_file',
					default = '',
					help = ("Path to an Sqlite file to use when -sqlite is passed as well.'"
							" If '.', use default db file in Qshot root folder.'"
							"' If file does not exist, it will be created and the schema will be initialized."))

	if groups=='all' or 'project' in groups:
		gr = parser.add_argument_group('Project Setup')
		gr.add_argument('-create_demo_project',
						default = '',
						action = 'store_true')

		gr.add_argument('-create_project', type=str, default='',
						help='Create an empty project with given name')

	if groups=='all' or 'logging' in groups:
		gr = parser.add_argument_group('Logging')
		gr.add_argument('-log_broadcast', action = 'store_true')
		gr.add_argument('-log_print', action = 'store_true')
		gr.add_argument('-logwindow', action = 'store_true')
		gr.add_argument('-loglevel',
			            default = 'WARN',
			            choices=['NAG2', 'NAG', 'DEBUG', 'INFO', 'WARN'])
		if _IS_MAYA:
			# Maya's `-log` flag may interfere with our log flags, so add an empty
			# placeholder to be on the safe side.
			# maya.exe: error: ambiguous option: -log could match -log_print, -logwindow, etc...
			gr.add_argument('-log', action = 'store_true', help = 'Maya placeholder')
		if experimental:
			gr.add_argument('-coverage',
							help=('Run with Coverage. Output is saved to main Qshot'
							  ' folder unless -coverage_path is given. Note that this'
							  ' must be implemented manually in each script that wants'
							  ' to use Coverage.'),
							action = 'store_true')

	if groups=='debug' or 'logging' in groups:
		gr.add_argument('-print_imports', action = 'store_true')

			##parser.add_argument('-coverage_path', default='', doc='Not implemented')

	return parser

def simple_argparse(echo=False):
	"""
	Returns ``sys.argv`` as a dict, and optionally pretty prints args. We
	use this in a few places to avoid problems when calling a script with
	``-h``, which may lead to help being printed too early if argparse
	arguments are defined in multiple places.

	FixMe: Don't think we need this any longer.
	"""""
	text = []
	args = sys.argv[1:]
	dct = {}
	#if len(args)>1:
	if echo:
		print('python %s' % sys.argv[0])
	if 1:
		y = -1
		for i in args:
			if y>len(args)-1:
				break
			if y!=len(args)-1 and args[y+1].startswith('-'):# and  args[y]!='-audio_offset':
				if echo:
					print('   ' + args[y])
				dct[args[y][1:]] = True
				y += 1
				text.append(args[y])
			elif y==len(args)-1:
				dct[args[y][1:]] = True
				if echo:
					print('   %s' % args[y])
				text.append(args[y])
				break
			else:
				key, value = args[y], args[y+1].strip()
				dct[key[1:]] = value
				if ' ' in value:
					value = '"%s"' % value
				if echo:
					print('   %s %s' % ((key, value)))
				text.append('%s %s' % ((key, value)))
				y = y+2
	if echo:
		print('python %s %s' % (sys.argv[0], ' '.join(text)))
	return dct

def simple_argstring():
	argstring = ''
	args = simple_argparse()
	for flag in 'database testdb logging log_broadcast log_print loglevel'.split(' '):
		if flag in args:
			argstring += ' -%s %s' % (flag, args[flag])
	return argstring

GUI_STYLE = 'light' if 'light' in sys.argv else 'dark'

# =============================================================================



KARDEMOMME_FIXES = False
CACHE_THUMBNAILS = False # kardemommehack because of Aaneruds idiotic 5g crap

# Used when saving qt settings. Only update this when the settings need to be cleared.
# Not entirely sure if this is used, or if we just use __version__
__id__ = ['qshot', '3.0']
__id2__ = 'qshot-3.0'

_hostapp = os.path.splitext(os.path.basename(sys.executable.lower()))[0]
if not any([x in _hostapp for x in ('python', 'wing')]):
	__id__ = ['qshot-'+_hostapp, '3.0']
	__id2__ += '-'+_hostapp
del _hostapp

# =============================================================================

# QSHOT DEPLOY DRUNKENNESS 2020
# This is quite a mess while we move to the new deploy system...
PACKAGE_ROOT = os.path.dirname(__file__)

__deploy__ = 'unknown'
try:
	sys.path.insert(0, os.path.dirname(PACKAGE_ROOT))
	import qshot_deploy as deploy_config # type: ignore
	sys.path.pop(0)
	for _k in deploy_config._QSHOT_3_DEPLOYS:
		if (getattr(deploy_config, _k) or 'xxxxx') in PACKAGE_ROOT:
			__deploy__ = _k
			break
	del _k
except:
	deploy_config = None


ROOT = os.path.join(PACKAGE_ROOT, 'qshot') #
if deploy_config:
	ICONS_DIR    = deploy_config.ICONS_DIR
	DOCS_DIR     = deploy_config.DOCS_DIR
	DOCS_API_DIR = deploy_config.DOCS_API_DIR
	VENDOR_2022  = getattr(deploy_config, 'VENDOR', r'C:\qvisten_pipeline\qshot\vendor')
else:
	ICONS_DIR    = os.path.join(PACKAGE_ROOT, 'resources/icons').replace('\\', '/')
	DOCS_DIR     = os.path.join(PACKAGE_ROOT, 'docs/').replace('\\', '/')
	DOCS_API_DIR = os.path.join(DOCS_DIR, 'docs_api').replace('\\', '/')
	VENDOR_2022  = r'C:\qvisten_pipeline\qshot\vendor'

VENDOR_DIR   = os.path.normpath(os.path.join(PACKAGE_ROOT, 'external'))
NEW_VENDOR_DIR= os.path.normpath(os.path.join(PACKAGE_ROOT, 'external'))
_PACKAGES_DIR = os.path.normpath(os.path.join(PACKAGE_ROOT, 'packages'))
EXTERNAL_S   = r'S:\pipeline\external\python\site-packages'

# =============================================================================

_SYS_PATH_ORIG = None
def set_sys_path():
	# Absolutely evil pile of badger poop in a bucket.
	# This is being phased out as we switch to QShot 4
	if __started__:
		return

	if 'qshot' + '-4' in __file__ and (
	    os.getenv('QSHOT_DEV') == '1' or os.getenv('QSHOT_BETA') == '1'
	    ):
		# Don't do anything here. All paths should have been set by main QShot already
		import _qshot_bootstrap
		if not _qshot_bootstrap._STARTED:
			import qshot.startup
			qshot.startup()
			return

	if (os.getenv('QSHOT_DEV')=='1'
		or os.getenv('QSHOT_BETA')=='1'
		or EXECUTABLE=='houdini'):
		EVIL_SYSPATH_HACKFUCK_PARTY_2022()
		return

	global _SYS_PATH_ORIG
	_SYS_PATH_ORIG = sys.path[:]

	syspath2 = [sys.path[0], PACKAGE_ROOT]

	syspath2.append(VENDOR_2022)   # ...qshot_deploy\qshot3-x\external
	syspath2.append(VENDOR_DIR)    # ...qshot_deploy\qshot3-x\external
	syspath2.append(_PACKAGES_DIR)    # ...qshot_deploy\qshot3-x\external
	if 'qshot-3.5-' in __file__ or not _IS_MAYA:
		# DO NOT add qload/qsnap to path unless using the Maya beta release!
		# This will be removed once 3.5 beta becomes the main branch
		syspath2.append(_PACKAGES_DIR) # ...qshot_deploy\qshot3-x\packages

	if not any(['/studio/studio' in p.replace('\\', '/') for p in sys.path if p]):
		if HOSTNAME!='stasjon109':
			print('Add studio-master to sys.path')
		syspath2.append(r'S:\pipeline\qscripts\studio\studio-master')

	syspath3 = []
	for p in syspath2 + sys.path:
		if p:
			p = os.path.normpath(p)
			if p not in syspath3:
				syspath3.append(p)
	sys.path = syspath3

def EVIL_SYSPATH_HACKFUCK_PARTY_2022():
	"""
	Mess around with sys.path BIGTIME to get rid of YEARS of stupid hacks
	as we're completely refactoring how QShot is loaded in Maya
	"""
	# daniel gonna loooove this when he sees it!
	if any([p is None for p in sys.path]):
		import warnings
		warnings.warn('sys.path contains None')
		sys.path = [p for p in sys.path if p] # fuckit, something goes wrong in houdini

	syspath = [p for p in sys.path if 'qshot' not in p.lower()]
	if os.getenv('QSHOT_DEV')=='1':
		poopers = [
			r'C:\qvisten_pipeline\SHITBALLS_ON_FIRE',
			r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshOt-dev',
			r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshOt-dev\external',
			r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshOt-dev\packages',
			r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\vendOr',
		]
	else:
		poopers = [
			r'C:\qvisten_pipeline\MEGA_SNOT_PARTY',
			r'C:\qvisten_pipeline\qshot\qsHot-beta',
			r'C:\qvisten_pipeline\qshot\qsHot-beta\external',
			r'C:\qvisten_pipeline\qshot\qsHot-beta\packages',
			r'C:\qvisten_pipeline\qshot\vendor',
		]
	poopers.extend([
		r'C:\qVisten_pipeline\qshot\qshoT-3.5-alpha',
		r'C:\qVisten_pipeline\qshot\qshoT-3.5-alpha\external',
		r'C:\qVisten_pipeline\qshot\qshoT-4',
		r'C:\qVisten_pipeline\qshot\qshoT-4\external'
	])
	sys.path = poopers + syspath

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
		for _k in ('maya', 'hiero', 'nuke', 'rv', 'houdini'):
			if _k in sys.executable.lower():
				EXECUTABLE = _k
	return EXECUTABLE
EXECUTABLE = _get_executable()

PYTHON  = 'C:/python27/python.exe'  if os.name=='nt' else sys.executable
PYTHONW = 'C:/python27/pythonw.exe' if os.name=='nt' else sys.executable

# Need a way to check if machine is on Qvisten VPN - but for now, just hack it
if HOSTNAME == 'desktop-28rhs0m':
	LOCATION = 'jo_at_home'
else:
	LOCATION = 'oslo'
# =============================================================================

# If running from a pyw file, disable stdout, as this can sometimes cause
# 'Bad File Descriptor' errors.
if 'pythonw' in sys.executable.lower():
	class _SwallowStdX(object):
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
ERRORLOGGER = USERNAME != 'jo.jurgens' or 'master' in __file__
del _executable

# =============================================================================

_BACKGROUND_IMPORTS = False

def background_import(no_thread=False):
	"""
	Import Qshot and Qload in a QThread, for slightly faster loading in Maya. ::

       from qshot.qt import QtGui
       qapp = QtGui.QApplication([])
       import _qshot_bootstrap
       _qshot_bootstrap.background_import()
       import time
       i = 0
       while 1:
           print(i)
           i += 1
           if i > 5:
               break
           time.sleep(1)
       qapp.exec_()
	"""
	#if __name__ == '__main__':
	#	background_import(no_thread=False)
	#	while 1:
	#		tm = time.time()
	#		time.sleep(0.1)
	#		print(round(time.time()-tm, 2))

	from qshot.qt import QtGui, Qt, QtCore
	class BackgroundImportThread(QtCore.QThread):
		def run(self):
			self.tm_total = time.time()
			self.tm = time.time()
			import qshot.application
			self._print_time(qshot.application)
			import qshot.gui.main
			self._print_time(qshot.gui.main)
			import qshot.gui.pages.entity_page
			self._print_time(qshot.gui.pages.entity_page)
			import qshot.entities.shot.page.shot_page
			self._print_time(qshot.entities.shot.page.shot_page)
			import qshot.entities.asset.page.asset_page
			self._print_time(qshot.entities.asset.page.asset_page)
			import qshot.entities.task.page.task_page
			self._print_time(qshot.entities.asset.page.asset_page)
			import qshot.entities.version.page.version_page
			self._print_time(qshot.entities.version.page.version_page)
			import qshot.apps.qclock.app
			self._print_time(qshot.apps.qclock.app)
			import qload.launch
			self._print_time(qload.launch)

			#qshot.api.execute_query('SHOW PROCESSLIST')
			#print('Qshot background import - API CONNECT: {0:<5} {1:<5}'
			#       .format(str(round(time.time()-self.tm,3)).rjust(5),
			#               '(%s)'%round(time.time()-self.tm_total,3)))
			#
			print(
			    'Qshot background import - TOTAL TIME: {1:<5}'.format(
			        str(round(time.time() - self.tm, 3)).rjust(5),
			        '(%s)' % round(time.time() - self.tm_total, 3),
			    )
			)

		def _print_time(self, x):
			print(
			    'Qshot background import: {0:<5} {1:<5} {2}'.format(
			        str(round(time.time() - self.tm, 3)).rjust(5),
			        '(%s)' % round(time.time() - self.tm_total, 3),
			        x,
			    )
			)
			#time.sleep(5)
			self.tm = time.time()

	global _BACKGROUND_IMPORTS
	if not _BACKGROUND_IMPORTS:
		thread = BackgroundImportThread()

		if no_thread:
			thread.run()
		else:
			thread.run()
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
			level = simple_argparse().get('logging', int, 0)
		except:
			import qshot
			qshot.RAISE_HELL('Failed to extract level from sys.argv (%s)' % sys.argv)

	from qshot import loggers
	if level:
		loggers.getLogger('').setLevel(level)
		loggers.QSHOT_LOGGER.setLevel(level)

		if add_socket_handler:
			loggers.addSocketHandler()

		if stdout_to_logger:
			# Redirect printing to logger - this is mainly to help us locate
			# print statements we can't find the source of
			sys._original_sys_stdout = sys.stdout
			sys.stdout = loggers.getLogger('qshot.PRINT')

		if add_stdout_handler:
			loggers.addStdoutHandler(
			    logger = 'qshot',
			    format_template = format_template or loggers._FORMATTING_TEMPLATE,
			)
	return level

def setup_test_environment(username='', sqlite=True):
	from qshot.sql.database import DatabaseConfig
	if sqlite:
		os.environ['QSHOT_SQLITE'] = 'True'
	os.environ['RUNNING_UNITTEST'] = 'True'
	DatabaseConfig(sqlite=sqlite).init()

	import qshot.startup
	user = qshot.startup.create_default_user(name=username)

	import qshot.sql.events as e
	e.NO_EVENTS2 = True
	return user

"""import qshot4; print(qshot4)
import qshot; print(qshot)
import MySQLdb; print(MySQLdb)"""
_BOOTSTRAPPED_SQL = False
def bootstrap_sqalchemy(echo=True):
	def _prnt(msg):
		if echo:
			print('bootstrap sql: ' + msg)
	global _BOOTSTRAPPED_SQL
	if _BOOTSTRAPPED_SQL:
		return
	_prnt('starting...')

	# First make sure we import MySQLdb/pymysql correctly
	if sys.version_info.major==3:
		try:
			import pymysql
			_prnt('Imported pymysql #1: %s' % pymysql)
		except:
			sys.path.append(r'S:\pipeline\qscripts\vendor\python3')
			import pymysql
			_prnt('Imported pymysql #2: %s' % pymysql)

		pymysql.install_as_MySQLdb()
		import MySQLdb # type: ignore
		_prnt('Imported pymysql as MySQLdb: %s' % MySQLdb)
	else:
		try:
			import MySQLdb # type: ignore
			_prnt('Imported MySQLdb #1: %s' % MySQLdb)
		except ImportError:
			sys.path.append(r'S:\pipeline\qscripts\vendor\python')
			_prnt('Imported MySQLdb #2: %s' % MySQLdb)

	# then SqlAlchemy...
	if any([_IS_MAYA, _IS_HOUDINI, _IS_NUKE]):
		if sys.version_info.major==2:
			# SqlAlchemy 1.x crashes in Maya and Nuke, unless it has been built against it.
			# So for now, we'll use 0.9.8
			sqla_path = r'C:\qvisten_pipeline\qshot\qshot_2.7.9\EXTERNaL\sqlalchemy'
			if sqla_path not in sys.path:
				sys.path.insert(1, sqla_path)
		else:
			if r'S:\pipeline\qscripts\vendor\python3' not in sys.path:
				sys.path.append(r'S:\pipeline\qscripts\vendor\python3')


	import sqlalchemy
	import sqlalchemy.dialects.mysql
	import sqlalchemy.orm
	import sqlalchemy.sql

	if '-print_imports' in sys.argv:
		print(
		   "SQL:"
		   "\n   sqlalchemy {sqa_v}:\t{sqa}"
		   "\n   pymysql {pysql_v}:\t\t{pysql}"
		  .format(
			  sqa_v = sqlalchemy.__version__,
			  sqa = sqlalchemy.__file__,
			  pysql_v = pymysql.__version__,
			  pysql = pymysql.__file__
		  )
		)

	# Swallow annoying SqlAlchemy unicode warning
	import warnings
	annoying_warning = 'Unicode type received non-unicode bind param value'
	if not (
	    'SRE_Pattern' in str(warnings.filters[0][1])
	    and warnings.filters[0][1].pattern == annoying_warning
	    ):
		warnings.filterwarnings("ignore", message=annoying_warning)
	_BOOTSTRAPPED_SQL = True

def locate_imagemagick():
	local_dir = 'C:/qvisten_pipeline/programfiles/graphics/ImageMagick-6.7.6-OpenEXR-1.6.1'
	server_dir = 'S:/pipeline/programfiles/graphics/ImageMagick-6.7.6-OpenEXR-1.6.1'
	if os.path.exists(local_dir):
		return local_dir
	else:
		return server_dir

def validate_install():
	"""
	Helper functions that checks if the most important packages required
	by Qshot are available, and prints various Python path info.
	"""
	print('QShot version is {}'.format(__version__))
	print('\nRunning %s' % sys.executable)
	print(sys.version)
	print('-'*80)
	# test various imports
	errors = []
	try:
		import _init_qt
		if not _init_qt.QT_VERSION:
			errors.append('Failed to import any version of Qt')
	except:
		errors.append('Failed to import _init_qt.py')
	try:
		import pymysql
	except:
		errors.append('Failed to import any version of pymysql')
	try:
		import sqlalchemy
	except:
		errors.append('Failed to import any version of sqlalchemy')

	if errors:
		print('Disastrous errors were encountered:\n\t%s' % '\n\t'.join(errors))

	print("\nPYTHONPATH='%s'" % os.getenv('PYTHONPATH'))
	print('\nsys.path:\n\t%s' % '\n\t'.join(sys.path))
	print('-'*80)


if __name__ == '__main__':
	validate_install()
	background_import()
	from qshot.qt.QtGui import QApplication
	qapp = QApplication([])
	qapp.exec_()
