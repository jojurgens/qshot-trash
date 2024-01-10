from __future__ import print_function
__version__ = '1.3.0'

import os, sys, socket
from os.path import dirname
import datetime as dt

import subprocess
if sys.version_info.major==2:
	get_output = subprocess.check_output
else:
	get_output = subprocess.getoutput
	from importlib import reload

VERBOSITY = 1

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


IS_VALID_USER = (
	'$' not in USERNAME
	and USERNAME not in ('qvistenadmin', 'admin', r'qvisten\admin', 'pdq.deploy')
)
if VERBOSITY:
	print(
		'\nRunning as {USERNAME} on {HOSTNAME} \n'
		'Using Python {python}\n'
		.format(python = sys.version, **locals())
	)

DEV = 'dev' in __file__.lower()
REST = True


DEV = sys.platform == "darwin" or 'dev' in __file__.lower()

if sys.platform == "darwin":
	sys.path.insert(0, "/Users/hell/Library/Application Support/qvisten/qshot/qshot-beta")
elif 'dev' in __file__.lower():
	sys.path.insert(0, r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV')
else:
	deploy_root = dirname(dirname(__file__))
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
		sys.path.insert(0, deploy_root)
		sys.path.insert(1, package_root)

from qshot.api import execute_query
from  qshot import database_config
import qshot.core.credentials
qshot.core.credentials.rest_credentials  ()
db = database_config()

if REST:
	from qshot.lib.daniels_funky_wrapper import request

def _get_traceback():
	import traceback
	ex_type, ex, tb = sys.exc_info()
	return(traceback.format_exc(tb))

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
		if VERBOSITY:
			print('Rv version: %s' % version or 'unknown')
		set_value('rv', version)
		return True

def get_python_deploy():
	if not MAC:
		for f in os.listdir('C:\Python27'):
			if f.startswith('qvisten_python_'):
				set_value('python_deploy', f.replace('qvisten_python_', '').replace('.txt', ''))
				return
		set_value('python_deploy', 'x')

def get_qshot_version():
	import qshot_deploy
	try:
		reload(qshot_deploy)
	except:
		pass # fails on mac

	if VERBOSITY:
		print("Qshot Deploy: %s" % qshot_deploy.__version__)
		set_value('qshot', qshot_deploy.__version__)

	with open(qshot_deploy.SYS_PATH["qshot"] + '/_qshot_bootstrap.py', 'r') as f:
		text = f.read().split("__version__ = '")[1].split("'")[0]
		if VERBOSITY:
			print("Qshot Master: %s" % text)
		set_value('qshot_master', text)

	with open(qshot_deploy.SYS_PATH["qshot_beta"] + '/_qshot_bootstrap.py', 'r') as f:
		text = f.read().split("__version__ = '")[1].split("'")[0]
		if VERBOSITY:
			print("Qshot 3.9: %s" % text)
		set_value('qshot_35', text)
	os.chdir(qshot_deploy.ROOT)

	branch = get_output('git branch --show-current').strip()
	set_value('qshot_branch', branch)

	if VERBOSITY:
		print('Qshot Branch: '+branch)

def get_logged_in_user():
	if not IS_VALID_USER:
		return
	set_value('last_login', USERNAME)
	set_value('last_login_registered', dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S'))

def get_maya_version():
	if not MAC:
		set_value('maya2018', 'yes' if os.path.exists(r"C:\Program Files\Autodesk\Maya2018\bin\maya.exe") else 'no')
		set_value('maya2019', 'yes' if os.path.exists(r"C:\Program Files\Autodesk\Maya2019\bin\maya.exe") else 'no')
		set_value('maya2020', 'yes' if os.path.exists(r"C:\Program Files\Autodesk\Maya2020\bin\maya.exe") else 'no')
		set_value('maya2022', 'yes' if os.path.exists(r"C:\Program Files\Autodesk\Maya2022\bin\maya.exe") else 'no')

def set_value(column, value, sql=False):
	if REST and not sql:
		request(
			'qclock/qshot/save_hostinfo',
			hostname=HOSTNAME,
			column=column,
			value=value,
			echo=VERBOSITY > 1
		)
	else:
		now = dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
		puter = execute_query("SELECT * FROM Computer WHERE code='%s'" % HOSTNAME)
		statement = (
			"UPDATE Computer set %s='%s',"
			" updated_by_str='qshot_computerlist_add_info.py (%s)',"
			" updated_at='%s'"
			" WHERE id=%i"
			) % (column, value, __version__, now, puter[0]['id'])
		if VERBOSITY > 1:
			print(statement+'\n')

		execute_query(statement)

def set_last_used_qshot(force=False):
	print(';set_last_used_qshot', sys.argv)
	if '-qshot_gui' in sys.argv or force:
		set_value(
			'qshot_last_launchtime',
			dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
		)
		set_value('qshot_last_launch', qshot.__version__)
	elif '-executable' in sys.argv:
		print('SET MAYA PUSS')
		set_value(
			'qshot_last_launchtime_maya',
			dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
			sql = True
		)
		set_value('qshot_last_launch_maya', qshot.__version__, sql=True)

ERRORS = []
def run():
	if VERBOSITY:
		print('')

	failed = False
	for func in (
		get_qshot_version,
		get_rv_version,
		get_python_deploy,
		get_maya_version,
		get_logged_in_user,
		set_last_used_qshot
		):
		if DEV or MAC:
			func()
		else:
			try:
				func()
			except Exception as err:
				ERRORS.append(_get_traceback())
				print(u'%s() failed:\n%s' % (func.__name__, repr(err)))
				failed = True

	try:
		set_value('python', sys.version)
	except Exception as err:
		ERRORS.append(_get_traceback())
		# Hide error, it just stresses people out
		##print('set_value(sys.version) failed:\n%s' % err)
		##failed = True


	# Hide error, it just stresses people out
	##if failed:
	##	print(
	##		'Could not save Qshot deploy info to database.'
	##		' Not important, but tell Jo if you keep seeing this error'
	##	)


if __name__=='__main__':
	run()

"""
UPDATE Computer SET `last_login`='';
UPDATE Computer SET `pythonpath`='';
UPDATE Computer SET `env_paths`='';
UPDATE Computer SET `env_paths_main`='';
"""

"""
def get_envvar_paths():
	if not IS_VALID_USER:
		return
	whole_path = os.getenv('PATH')
	while whole_path.endswith('\\'):
		whole_path = whole_path[-1]

	paths = []
	for p in whole_path.split(';'):
		pp = p.lower()
		if 'python' in pp or 'qshot' in pp or 'qube' in pp:
			if VERBOSITY>2:
				print('****'+p)
			paths.append(p)
		elif VERBOSITY>2:
			print(p)

	set_value('env_paths', whole_path.replace('\\', '\\\\'))
	set_value('env_paths_main', ';'.join(paths).replace('\\', '\\\\'))

def get_pythonpath():
	if not IS_VALID_USER:
		return
	pythonpath = os.getenv('PYTHONPATH', '<None>')
	if VERBOSITY>1:
		print('PYTHONPATH=%s' % pythonpath)
	set_value('pythonpath', pythonpath.replace('\\', '\\\\'))
"""