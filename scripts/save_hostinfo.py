__version__ = '1.4.3'

import os, sys, socket
from os.path import dirname
import datetime as dt
import re
from six import reraise

import subprocess
if sys.version_info.major==2:
	get_output = subprocess.check_output
else:
	get_output = subprocess.getoutput
	from importlib import reload


MAC = sys.platform == 'darwin'
HOSTNAME = socket.gethostname()
if MAC:
	auth_file = os.getenv("HOME") + "/qnameset.txt"
	if os.path.exists(auth_file):
		with open(auth_file, "r") as f:
			USERNAME = f.read().strip()
	else:
		USERNAME = 'UNKNOWN'
else:
	USERNAME = os.getenv('USER', os.getenv('USERNAME', ''))



VERBOSITY = 1# if socket.gethostname()=='STASJON109' else 0
PRINT_SQL = False
PRINT_ERRORS = True
RAISE_ERRORS = True

def PRINT(level, text):
	if level <= VERBOSITY:
		print(('-' * level) + ' ' + text)

IS_VALID_USER = (
	'$' not in USERNAME and USERNAME not in (
		'qvistenadmin', 'admin', r'qvisten\admin', 'pdq.deploy', r'qvisten\qshotdeploy'
	)
)
if VERBOSITY:
	print(
		'\nRunning {fille}\n'
		'as {USERNAME} on {HOSTNAME} \n'
		'Using Python {python} ({exe})\n'
		.format(
			python = sys.version.split(' ')[0],
			fille = __file__,
			exe = sys.executable,
			**locals())
	)

deploy_root = dirname(dirname(os.path.abspath(__file__)))
PRINT(2, 'deploy_root: ' + deploy_root)

if os.path.exists(deploy_root + '/qshot_deploy.py'):
	if deploy_root=='':
		deploy_root = dirname(dirname(os.getcwd()))
	sys.path.insert(0, deploy_root)
	sys.path.insert(1, deploy_root + '/qshot-master')
else:
	package_root = dirname(dirname(__file__))
	if package_root=='':
		package_root = dirname(os.getcwd())
	deploy_root = dirname(package_root)
	if MAC and not os.path.exists(deploy_root + '/qshot_deploy.py'):
		sys.path.insert(0, '/Users/hell/Library/Application Support/qvisten/qshot')
		import qshot_deploy
	else:
		sys.path.insert(0, deploy_root)
	sys.path.insert(1, package_root)

import qshot_deploy

try:
	import qshot
except:
	sys.path.insert(1, qshot_deploy.SYS_PATH['qshot'])


DEV = 'dev' in __file__.lower()
REST = MAC or 'qshot-mac' in __file__
if REST:
	from qshot.lib.daniels_funky_wrapper import _api_request
else:
	from qshot.sql.helpers import execute_query
	from qshot.sql.model import Computer


def get_rv_version():
	if not MAC:
		versionfile = [
			f for f in os.listdir(r'C:\qvisten_pipeline\programfiles\rv')
			if f.startswith('version')
		]
		if versionfile:
			version = versionfile[0][8:].replace('.rv', '')
		else:
			version = ''
		PRINT(2, 'Rv version: %s' % version or 'unknown')
		set_value('rv', version)
		return True


def get_python_deploy():
	if not MAC:
		for f in os.listdir('C:\Python27'):
			if f.startswith('qvisten_python_'):
				PRINT(4, 'Read Python deploy info from %s' % f)
				set_value('python_deploy', f.replace('qvisten_python_', '').replace('.txt', ''))
				return
		set_value('python_deploy', 'x')


def get_qshot_version():
	import qshot_deploy
	try:
		reload(qshot_deploy)
	except:
		pass # fails on mac

	PRINT(3, "Qshot Deploy: %s" % qshot_deploy.__version__)
	set_value('qshot', qshot_deploy.__version__)

	master_bootstrap = os.path.normpath(qshot_deploy.SYS_PATH["qshot"] + '/_qshot_bootstrap.py')
	with open(master_bootstrap, 'r') as f:
		text = f.read().split("__version__ = '")[1].split("'")[0]
		PRINT(4, 'Read qshot-master version from %s' % master_bootstrap)
		PRINT(3, "Qshot Master: %s" % text)
		set_value('qshot_master', text)

	beta_bootstrap = qshot_deploy.SYS_PATH["qshot_beta"] + '/_qshot_bootstrap.py'
	with open(beta_bootstrap, 'r') as f:
		text = f.readline()
		import re
		_PATTERN = r'''
		(                 #Start of the match we want to look for
		([\d+]\.          #Match one or more digits, followed by a dot,
		[0-9A-Za-z\.\-]+) #then numbers/letters/dots/dashes in any order
		)                 #End of the match we want to look for
		'''
		_VERSION_NUMBER_REGEXP = re.compile(_PATTERN, flags=re.VERBOSE)
		match = _VERSION_NUMBER_REGEXP.search(text.split('\n')[0])
		version = match.groups()[0]

		PRINT(4, 'Read qshot-beta version from %s' % beta_bootstrap)
		PRINT(2, "Qshot beta: %s" % version)
		set_value('qshot_35', version)

	os.chdir(qshot_deploy.ROOT)

	try:
		PRINT(4, 'curdir: %s' % os.curdir)
		branch = get_output('git branch --show-current').strip()
	except:
		branch = '?'
	set_value('qshot_branch', branch)
	PRINT(2, 'Qshot Branch: '+branch)


def get_logged_in_user():
	if not IS_VALID_USER:
		PRINT(4, 'Not a real user: %s; skip setting user' % USERNAME)
		return
	set_value('last_login', USERNAME)
	set_value('last_login_registered', dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S'))


def get_maya_version():
	if MAC:
		return
	set_value('maya2020', 'yes' if os.path.exists(r"C:\Program Files\Autodesk\Maya2020\bin\maya.exe") else 'no')
	set_value('maya2022', 'yes' if os.path.exists(r"C:\Program Files\Autodesk\Maya2022\bin\maya.exe") else 'no')


def get_gpu():
	return
	try:
		# This needs fixing in py3
		text = get_output('wmic path win32_VideoController get name')
	except:
		PRINT(1, 'Failed to get GPU info')
		return
	text2 = re.sub(r'[\r\n]+', '', text)[5:].strip()
	if text2:
		set_value('gpu', text2)

REPORT = []
def set_value(column, value):#, sql=False):
	"""Sets the value of a specified column on the Computer record.

    Parameters:
    column (str): The name of the column in the Computer table.
    value (str/int/float): The value to be set for the specified column.
    sql (bool, optional): Whether to use REST or direct database connection.
                          If False (default), REST is attempted first,
                          and if it fails, falls back to direct database connection.

    Returns:
    None
    """
	http_fail = ''
	if REST:# and not sql:
		PRINT(4, 'REST: qclock/qshot/save_hostinfo %s %s' % (column, value))
		_api_request(
			'qclock/qshot/save_hostinfo',
			hostname=HOSTNAME,
			column=column,
			value=value,
			echo=VERBOSITY > 1
		)
		return
	elif REST:
		raise Exception('Da fuck why sql this is MAC')

	from qshot.sql.model import Computer # just to be on the safe side

	# NOT using rest. Use database connection...
	now = dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S')

	computer = Computer.find(Computer.code==HOSTNAME)
	if computer:
		computer = computer[0]
	else:
		import qshot
		qshot.report_message('Unregistered computer: %s' % computer, 'warn')
		return

	if PRINT_SQL:
		print(
			"UPDATE Computer set {column}='{value}' WHERE id={computer[id]}"
			.format(version=__version__, **locals())
		)
	else:
		PRINT(2, "%s='%s'" % (column, value))
	REPORT.append((column, value))

	# Set value on db record
	computer[column] = value
	computer.commit()

	#if http_fail:
	#	PRINT(1, http_fail)
	#	computer.http_error = True

_SAVED_TAGS = []
def set_tag(host, value):
	if (host, value) not in _SAVED_TAGS:
		tagstr = execute_query(
			"SELECT tagstr FROM Computer WHERE code='%s'" % HOSTNAME
			)[0]['tagstr']
		tagstr = tagstr.split('#')
		if value not in tagstr:
			tagstr.append(value)

		statement = (
			"UPDATE Computer set tagstr='%s' WHERE code='%s'"
			) % ('#'.join(tagstr), HOSTNAME)
		execute_query(statement)
		_SAVED_TAGS.append((host, value))

def _report_exception(message, local_values):
	# FixMe: Problems with importing RollBar
	from qshot import report_exception
	try:
		report_exception(force=True)
	except:
		if RAISE_ERRORS:
			reraise(*sys.exc_info())

	import traceback
	ex_type, ex, tb = sys.exc_info()
	barf = traceback.format_exc(tb)
	ERRORS.append(barf)

	if PRINT_ERRORS or VERBOSITY > 1:
		print(message)
	PRINT(2, barf)

ERRORS = []
def run(qshot_launch=False, qclock_launch=False):
	failed = False
	for func in (
			get_qshot_version,
			get_rv_version,
			get_python_deploy,
			get_maya_version,
			get_logged_in_user,
			get_gpu
		):
		if DEV or MAC:
			func()
		else:
			try:
				PRINT(2, 'Executing %s' % func.__name__)
				func()
			except Exception as err:
				_report_exception(u'%s() failed:\n%s' % (func.__name__, repr(err)), locals())
				failed = True

	try:
		set_value('python', sys.version)
	except Exception as err:
		_report_exception('set_value(sys.version) failed:\n%s' % err, locals())
		failed = True

	import qshot
	if qshot_launch or '-qshot_gui' in sys.argv:
		# Update info about which QShot version was last used.
		# Usually True when this is called from qshot.startup.save_hostinfo()
		try:
			set_value(
				'qshot_last_launchtime',
				dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
			)
			set_value('qshot_last_launch', '%s-py%s' % (qshot.__version__, sys.version_info.major))
		except Exception as err:
			_report_exception('set_value(qshot_last_launch) failed:\n%s' % err, locals())
			failed = True

	if qclock_launch or '-qclock_gui' in sys.argv:
		# Update info about which QShot version was last used.
		# Usually True when this is called from qshot.startup.save_hostinfo()
		try:
			set_value(
				'qclock_last_launchtime',
				dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
				#sql=True
			)
			set_value(
				'qclock_last_launch',
				'%s-py%s' % (qshot.__version__, sys.version_info.major),
				#sql=True,
			)
		except Exception as err:
			_report_exception('set_value(qshot_last_launch) failed:\n%s' % err, locals())
			failed = True

	if '-ssh' in sys.argv:
		set_value('ssh', 1)

	if failed:
		print(
			"Could not save all Qshot deploy info to the database."
			"\nThis does NOT affect the Qshot update itself, so don't worry about it!"
		)
	print('-'*80)
	for pif, paf in sorted(REPORT):
		print('{:>15} {}'.format(pif+':', paf))

if __name__=='__main__':
	run()

"""
UPDATE Computer SET `last_login`='';
UPDATE Computer SET `pythonpath`='';
UPDATE Computer SET `env_paths`='';
UPDATE Computer SET `env_paths_main`='';
"""
