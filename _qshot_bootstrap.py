from __future__ import print_function
import os, sys, socket, time, datetime, argparse as _argparse, logging
import logging
_LOG = logging.getLogger('qshot.bootstrap')


__version__ = '3.13.3-beta3'


def __THIS_RUNS_WHEN_SCRIPT_IS_IMPORTED():
	# pretty important stuff and evil hacks
	# This function is called at the end of this file when it is imported
	global __started__, _STARTED
	set_sys_path()
	if 'python' in sys.executable:
		sys.path = VerboseSysPath(sys.path)
	_evil_yaml_hack()
	setup_logging()
	__started__ = _STARTED = datetime.datetime.now()

try:
	# FiXme: Get rid of this
	__major_version__ = __version__[:5]
except:
	__major_version__ = __version__

__doc_version__ = '3.6.3'

__author__ = 'Jo Jurgens'
__email__ = 'jo@qvisten.no'
__copyright__ = 'Jo Jurgens 2012-23'
__started__ = _STARTED = None

# ......................................................................................

# __id__ and __id2__ are used when saving qt settings.
# Only change these when the settings need to be cleared and reset.
# We need to store QSettings separately for py2 and py3, due to different pickle protocols.
# It's a mess, of course
__id__ = ['qshot', '3.0']
__id2__ = 'qshot-3.0'

_version_suffix = ''
_hostapp = os.path.splitext(os.path.basename(sys.executable.lower()))[0]
if not any([x in _hostapp for x in ('python', 'wing')]):
	_version_suffix = '-' + _hostapp
	#if sys.version_info.major==2:
	#	_version_suffix += '-py2'

__id__ = ['qshot', '3.0' + _version_suffix]
__id2__ = 'qshot-3.0' + _version_suffix

del _hostapp, _version_suffix


# =============================================================================

# Unique identifier for each Qshot session. This is added to log files, RollBar reports
# and EventLog entries to make it easier to find corresponding entries for each
SESSION_NAME = '%s_%s_%s' % (
	socket.gethostname().lower().replace('stasjon', 'st'),
	datetime.datetime.now().strftime('%y%m%d-%H%M%S'),
	__version__.replace('beta', 'b'),
)

# ======================================================================================

HOSTNAME   = socket.gethostname().lower()
MAC        = sys.platform=='darwin'
LINUX      = sys.platform=='linux'
FAKE_MAC   = MAC or 'mac' in __file__ or ' -mac ' in sys.argv
FAKE_LINUX = LINUX or ' -linux ' in sys.argv

# ======================================================================================

def get_username():
	# Security through stupidity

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

	##if 'dev' in __file__.lower():
	##	# Geir Testbruker, gugge, gaga@qvisten.no
	return  USERNAME

USERNAME = get_username()


def _get_executable():
	executable = 'python'

	if 'mayapy' in sys.executable.lower():
		executable = 'mayapy'
	else:
		for _k in ('maya', 'hiero', 'nuke', 'rv', 'houdini'):
			if _k in sys.executable.lower():
				executable = _k

	return (
		executable,
		'C:/python27/python.exe'  if os.name=='nt' else sys.executable, #  PYTHON
		'C:/python27/pythonw.exe' if os.name=='nt' else sys.executable, # PYTHONW
		executable == 'maya'   ,   # _IS_MAYA
		executable == 'nuke'   ,   # _IS_NUKE
		executable == 'houdini',   # _IS_HOUDINI
		executable == 'rv'         # _IS_RV
	)
EXECUTABLE, PYTHON, PYTHONW, _IS_MAYA, _IS_NUKE, _IS_HOUDINI, _IS_RV =  _get_executable()

# ======================================================================================

def __global_paths():
	pass

# Global paths
PACKAGE_ROOT = os.path.dirname(__file__)
ROOT = os.path.join(PACKAGE_ROOT, 'qshot')
_DEPLOY_ROOT = os.path.dirname(PACKAGE_ROOT)

# Nornmally, the Qshot source checkout will exist inside a deploy folder,
# but it MAY be located somewhere else
if not os.path.exists(_DEPLOY_ROOT + '/qshot_deploy.py'):
	_DEPLOY_ROOT = ''

_VENDOR_2022 = r'C:\qvisten_pipeline\qshot\vendor'
SHARED_DIR   = r'C:\qvisten_pipeline\qshot\shared'
ICONS_DIR    = os.path.normpath(PACKAGE_ROOT + '/resources/icons')
DOCS_DIR     = os.path.normpath(PACKAGE_ROOT + '/docs/')
DOCS_API_DIR = os.path.normpath(DOCS_DIR + '/docs_api')
PACKAGES_DIR = os.path.normpath(PACKAGE_ROOT + '/packages')
VENDOR_DIR   = os.path.normpath(_DEPLOY_ROOT + '/external')
EXTERNAL_S   = r'S:\pipeline\external\python\site-packages'


# =============================================================================
def __dev():
	pass

# The DEV property enables some experimental functionality, and avoids
# error catching is some areas, so that bugs are easier to discover. It
# has been disabled or a very long while, so we are keeping it off, to
# avoid unintended side effects due to changes that have been made since.
# All occurences of qshot.DEV will be replaced with the stuff below
DEV = False # USERNAME in ('jo.jurgens', 'jo') and ('dev' in __file__ or 'beta' in __file__)

# Enable stuff that may fail
DEV2022 = 'dev' in __file__.lower() and 'master' not in __file__

# Friendly debug stuff and gui helpers without side effects
DEBUGMODE = USERNAME == 'jo.jurgens' and 'master' not in __file__

GUI_STYLE = 'light' if 'light' in sys.argv else 'dark'

ERRORLOGGER = (USERNAME != 'jo.jurgens' or 'master' in __file__) or hasattr(sys, 'FORCE_ERRORLOGGER')

# =============================================================================

def global_argparse(groups='all', name='', experimental=True):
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

		gr.add_argument('-postgres', action='store_true',
						help = "Testing schmesting")

		gr.add_argument('-sqlite', action='store_true',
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
		gr.add_argument(
			'-log_broadcast', action='store_true', 
			help='Emit log statements over TCP/IP'
		)
		gr.add_argument(
			'-log_print', action='store_true',
			help = 'Print log statements'
		)
		gr.add_argument(
			'-log_stdout', action='store_true',
			help = 'Redirect prints to logging'
		)
		gr.add_argument('-logwindow', action='store_true')
		gr.add_argument('-loglevel',
			            default = 'WARN',
			            choices=['NAG2', 'NAG', 'DEBUG', 'INFO', 'WARN'])

		if _IS_MAYA:
			# Maya's `-log` flag may interfere with our log flags, so add an empty
			# placeholder to be on the safe side.
			# maya.exe: error: ambiguous option: -log could match -log_print, -logwindow, etc...
			gr.add_argument('-log', action='store_true', help='Maya placeholder')

	if groups=='all' or 'debug' in groups or 'logging' in groups:
		gr.add_argument('-print_imports', action = 'store_true')
		gr.add_argument(
			'-coverage', action='store_true', help = (
			'Run with Coverage. Output is saved to main Qshot folder unless'
			' -coverage_path is given. Note that this must be implemented manually'
			' in each script that wants  to use Coverage.'
			)
		)
		gr.add_argument(
			'-coverage_path', default='', help='Where to save coverage.'
		)

	if groups=='all' or 'debug' in groups:
		gr.add_argument(
			'-instances', type=int, default=1, help='Launch n number of Qshot windows simultaneously'
		)
		gr.add_argument(
			'-mac', action='store_true',
			help=("Pretend that Qshot is running on Mac, even when it's not")
		)
		gr.add_argument(
			'-linux', action='store_true',
			help=("Pretend that Qshot is running on Linux, even when it's not")
		)
	gr.add_argument(
		'-api2', action='store_true',
		help = "Use Qshot 4 api"
	)

	##parser.add_argument('-coverage_path', default='', doc='Not implemented')
	# https://github.com/jiffyclub/snakeviz/blob/master/snakeviz/main.py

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

	y = -1
	for i in args:
		if y > len(args)-1:
			break
		if y != len(args)-1 and args[y+1].startswith('-'):# and  args[y]!='-audio_offset':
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
	for flag in 'database testdb logging log_broadcast log_print api2'.split(' '):
		if flag in args:
			argstring += ' -%s' % flag
	for flag in ('loglevel',):
		if flag in args:
			argstring += ' -%s %s' % (flag, args[flag])
	return argstring

# =============================================================================

_SYS_PATH_ORIG = None
def set_sys_path():
	# Absolutely evil pile of badger poop in a bucket.
	# This is being phased out as we switch to QShot 4
	if __started__:
		from qshot import RAISE_HELL
		raise('How did this get called?')
		return

	#if 'qshot' + '-4' in __file__ and (
	#    os.getenv('QSHOT_DEV') == '1' or os.getenv('QSHOT_BETA') == '1'
	#    ):
	#	# Don't do anything here. All paths should have been set by main QShot already
	#	import _qshot_bootstrap
	#	if not _qshot_bootstrap._STARTED:
	#		import qshot.startup
	#		qshot.startup()
	#		return

	if (os.getenv('QSHOT_DEV')=='1'
		or os.getenv('QSHOT_BETA')=='1'
		or EXECUTABLE=='houdini'):
		EVIL_SYSPATH_HACKFUCK_PARTY_2022()
		return

	global _SYS_PATH_ORIG
	_SYS_PATH_ORIG = sys.path[:]

	syspath2 = [sys.path[0], PACKAGE_ROOT]

	syspath2.append(_VENDOR_2022)  # C:\qvisten_pipeline\qshot\vendor
	syspath2.append(VENDOR_DIR)    # C:\qvisten_pipeline\qshot\external
	syspath2.append(PACKAGES_DIR)  # C:\qvisten_pipeline\qshot\packages

	#if 'qshot-3.5-' in __file__ or not _IS_MAYA:
	#	# DO NOT add qload/qsnap to path unless using the Maya beta release!
	#	# This will be removed once 3.5 beta becomes the main branch
	#	syspath2.append(PACKAGES_DIR)

	if not any(['/studio/studio' in p.replace('\\', '/') for p in sys.path if p]):
		if HOSTNAME!='stasjon109':
			print('Add studio-master to sys.path')
		syspath2.append(r'S:\pipeline\qscripts\studio\studio-master')


	# ..................................................................................

	# These are normally added by studio, but Qshot doesn't use that...
	global_vendor_dirs = [(
		r'S:\pipeline\qscripts\vendor\python',
		r'\\storage.qvisten.no\pipeline\pipeline\qscripts\vendor\python',
	)]
	if sys.version_info.major==3:
		global_vendor_dirs.append((
			r'S:\pipeline\qscripts\vendor\python3',
			r'\\storage.qvisten.no\pipeline\pipeline\qscripts\vendor\python3',
		))
	for windowspath, uncpath in global_vendor_dirs:
		if os.path.exists(windowspath):
			if windowspath not in sys.path:
				syspath2.append(windowspath)
		else:
			if uncpath not in sys.path:
				syspath2.append(uncpath)
	# ..................................................................................

	syspath3 = []
	for p in syspath2 + sys.path:
		if p:
			p = os.path.normpath(p)
			if p not in syspath3:
				syspath3.append(p)
	sys.path = syspath3


	_LOG.info('_qshot_boostrap.py added stuff to sys.path: %s' % ', '.join(syspath3))

def _evil_yaml_hack():
	try:
		import yaml # type: ignore
	except:
		if MAC or FAKE_MAC:
			sys.path.append('/Users/hell/Library/Application Support/qvisten/qshot/vendor') # fuckit
			import yaml
		if sys.version_info.major==3:
			# Evil hacking - having problems with loading correct version of yaml
			# in py3 vs py2. Will deal with this later
			sys.path.insert(0, r'C:\qvisten_pipeline\qshot\vendor\py3')
			import yaml # type: ignore
			sys.path.pop(0)
		else:
			try:
				sys.path.insert(0, r'C:\qvisten_pipeline\qshot\vendor\py2')
				import yaml # type: ignore
				sys.path.pop(0)
			except Exception as err:
				_LOG.error('CATASTROPHIC ERROR: Unable to import yaml: %s' % repr(err))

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
		if 'dev' in __file__.lower():
			poopers = [
				PACKAGE_ROOT,
				PACKAGE_ROOT + r'\external',
				PACKAGE_ROOT + r'\packages',
				_DEPLOY_ROOT + r'\vendor',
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

# =============================================================================



def _disable_stdout():
	"""
	If running from a pyw file, stdout can quite often cause
	'Bad File Descriptor' errors, so disable it.
	"""
	class _SwallowStdX(object):
		def write(self, string):
			pass
		def close(self):
			pass
		def flush(self):
			pass

	def swallow_stdout():
		if not hasattr(sys, '_original_sys_stdout'):
			sys._original_sys_stdx = [sys.stdout, sys.stderr]
			sys.stdout = _SwallowStdX()
			sys.stderr = _SwallowStdX()

			import warnings
			warnings.filterwarnings("ignore")
	swallow_stdout()

if 'pythonw' in sys.executable.lower() and not hasattr(sys, '_DONT_REROUTE_STDOUT'):
	_disable_stdout()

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

def setup_logging(loglevel = 0,
				  log_broadcast = False,
				  log_print = False,
				  logwindow = False,
				  log_stdout = None,
				  format_template = '',
				  **swallow
				  ):

	from qshot import loggers

	sysargv = simple_argparse()
	loglevel      = sysargv.get('loglevel') or loglevel
	log_broadcast = sysargv.get('log_broadcast') or log_broadcast
	log_print     = sysargv.get('log_print') or log_print
	log_stdout    = sysargv.get('log_stdout') or log_stdout
	logwindow     = sysargv.get('logwindow') or logwindow

	qshot_logger = loggers.getLogger('qshot')
	qload_logger = loggers.getLogger('qload')
	if loglevel:
		qshot_logger.setLevel(loglevel.upper())
		qload_logger.setLevel(loglevel.upper())

	if log_broadcast:
		loggers.addSocketHandler(qshot_logger)
		loggers.addSocketHandler(qload_logger)

	if log_print:
		loggers.addStdoutHandler(
			logger = 'qshot',
			format_template = format_template or loggers._FORMATTING_TEMPLATE,
		)

	if log_stdout:
		# Redirect printing to logger - this is mainly to help us locate
		# annoying print statements that we can't find the source of
		if hasattr(sys, '_original_sys_stdout'):
			raise RuntimeError('sys.sytdout has already been replaced with STDOUT_LOGGER')
		sys._original_sys_stdout = sys.stdout
		sys.stdout = loggers.STDOUT_LOGGER

	if logwindow:
		# Hard coded hack - deal with this later
		pyw = 'C:\qvisten_pipeline\qshot\packages\logview\__main__.pyw'
		if os.name=="nt" and os.path.exists(pyw):
			os.startfile(pyw)

_LOGFILE = ''
def setup_logging_output(name = '',
						 echo = True,
						 log_format_template = '',
						 attach_error_reporter = ERRORLOGGER,
						 logdir = '',
						 stdout = False,
						 stderr = False,
						 env = False
						 ):
	"""
    Configure log output for a script or app - usually Qshot or QClock.

    This sets up logging to various outputs, including the console,
    separate log files for stderr, stdout and Python logging. The logging directory and
    filenames are dynamically determined based on the current date and qshot session name. session details.

    If `broadcast` is True (default is False), log statements are broadcast
    on the network, usually for display in the Qt LogView gui.

	If `attach_error_reporter` is True (default), `sys.excepthook` is connected to RollBar
    """
	global _LOGFILE
	import datetime
	import _qshot_bootstrap
	from qshot import loggers
	now = datetime.datetime.now()

	log_format_template = (
		log_format_template or (
			'%(levelname)8s %(asctime)s - "%(funcName)35s" %(message)-120s - %(name)-45s - %(pathname)s:%(lineno)s'
		)
		#'%(levelname)7s %(asctime)s - %(name)s - %(filename)s:%(lineno)s - %(funcName)s - %(message)s'
	)
	# Add logging handlers to write log messages to the console, and to broadcast
	# them on the network (for use in LogWindow)

	if not logdir:
		if _qshot_bootstrap.MAC:
			logdir = os.path.join(
				os.getenv("HOME"), 'logs', name,
				now.strftime('%Y-%m-%d'), now.strftime('%H-%M-%S'),
			)
		else:
			logdir = os.path.join(
				_qshot_bootstrap.PACKAGE_ROOT,
				'logs', name, now.strftime('%Y-%m-%d')#_%H.%M.%S')
			)
	if not os.path.exists(logdir):
		os.makedirs(logdir)

	# Log filenames are made up of date and Qshot session name - which
	# contains hostname, start time and qshot version. The session names are
	# added to EventLog records and RollBar reports, to make it easier to
	# locate the corresponding log file
	logname = '{session}_%s.%s'.format(
		session = _qshot_bootstrap.SESSION_NAME
	)

	_LOGFILE = os.path.join(logdir, logname % ('log', 'log'))

	if echo:
		print('Writing logs to %s' % _LOGFILE)
		print('-'*100)

	if stdout:
		sys.stdout = open(os.path.join(logdir, logname % ('output', 'ts')), 'w')
	if stderr and not attach_error_reporter:
		sys.stderr = open(os.path.join(logdir, logname % ('errors', 'ts')), 'w')

	loggers.addFileHandler(
		logger = None,
		logfile = os.path.join(logdir, logname % ('log', 'log')),
		format_template = log_format_template
	)
	#loggers.addStdoutHandler(logger='qshot')

	if env:
		from qshot.startup import get_environment
		env = get_environment()
		try:
			with open(os.path.join(logdir, logname % ('env', 'md')), 'w') as f:
				f.write(env['text'].encode('utf-8'))
		except:
			with open(os.path.join(logdir, logname % ('env', 'md')), 'w') as f:
				f.write('Python 2 can go fuck itself')

	if not _qshot_bootstrap.MAC and attach_error_reporter:
		# Connect to RollBar so all exceptions are automatically logged there.
		# ToDo: We have our own qclock reporter, but it gets mixed up with QShot reporter a lot, needs fixing
		# FixMe: Is this disabled on Mac? If so, why?
		from qshot.lib.qdebug import Reporter
		rollbar = Reporter(name)
		rollbar.attach_rollbar()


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


_BOOTSTRAPPED_SQL = False
def bootstrap_sqalchemy(echo=False):
	def _prnt(msg):
		if echo:
			print('bootstrap sql: ' + msg)
		else:
			_LOG.debug('bootstrap sql: ' + msg)
	global _BOOTSTRAPPED_SQL
	if _BOOTSTRAPPED_SQL:
		return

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



class VerboseSysPath(list):
	"""
	A subclass of the list type that provides verbose logging for any modifications
	to the sys.path list. It logs the action performed (insert, append, etc.) along
	with the arguments passed and the location in the code where the modification
	was made.

	Attributes:
		_changes (list): A list that keeps track of all the modifications made to
			the sys.path list, including the action, arguments, and location.
	"""
	_changes = []
	def syspath_changed(self, action, args):
		"""
		Logs all changes made to ``sys.path``.

		Parameters:
			action (str): The name of the action (e.g., 'append', 'insert').
			args (tuple): The arguments passed to the action method.

		This method determines the calling frame and records the filename and line
		number of the code that initiated the modification to sys.path.
		"""
		def count_frames():
			frame = sys._getframe()  # Get the current frame
			count = 0
			while frame:
				count += 1
				frame = frame.f_back  # Move to the previous frame
			return count
		count = count_frames()
		if count > 3:
			frame = sys._getframe(2)
		else:
			frame = sys._getframe(1)

		#try:
		#	frame = sys._getframe(2)
		#except:
		#	# Sometimes getting ValueError: call stack is not deep enough in Maya
		#	try:
		#		frame = sys._getframe(1)
		#	except:
		#		self._changes.append(
		#			'sys.path.{}{} from {}:{}'.format(action, args, '?', '?')
		#		)
		#		print(self._changes[-1])
		#		return
		if frame:
			self._changes.append(
				'sys.path.{}{} from {}:{}'.format(
					action, args, frame.f_code.co_filename, frame.f_lineno)
			)
		else:
			self._changes.append(
				'sys.path.{}{} from {}:{}'.format(action, args, '?', '?')
			)
		_LOG.debug(self._changes[-1])

	def insert(self, *args):
		self.syspath_changed('insert', args)
		return super(VerboseSysPath, self).insert(*args)

	def append(self, *args):
		self.syspath_changed('append', args)
		return super(VerboseSysPath, self).append(*args)

	def extend(self, *args):
		self.syspath_changed('extend', args)
		return super(VerboseSysPath, self).extend(*args)

	def pop(self, *args):
		self.syspath_changed('pop', args)
		return super(VerboseSysPath, self).pop(*args)

	def remove(self, *args):
		self.syspath_changed('remove', args)
		return super(VerboseSysPath, self).remove(*args)

	def __delitem__(self, *args):
		self.syspath_changed('__delitem__', args)
		return super(VerboseSysPath, self).__delitem__(*args)

	def __setitem__(self, *args):
		self.syspath_changed('__setitem__', args)
		return super(VerboseSysPath, self).__setitem__(*args)


# !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!

__THIS_RUNS_WHEN_SCRIPT_IS_IMPORTED()

# !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!


if __name__ == '__main__':
	validate_install()
	background_import()
	from qshot.qt.QtGui import QApplication
	qapp = QApplication([])
	qapp.exec_()
