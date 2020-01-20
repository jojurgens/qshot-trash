from __future__ import print_function
__version__ = 1.2
import os, sys, imp, socket
import datetime as dt
import subprocess

if os.name!='nt':
	sys.exit(0)

sys.path.insert(0, r'C:\qvisten_pipeline\qshot_testing\qshot-3')
from qshot.api import execute_query

HOSTNAME = socket.gethostname()
USERNAME = os.getenv('USER', os.getenv('USERNAME', ''))
IS_VALID_USER = (not any([USERNAME.startswith(x) for x in ('RWS', 'STASJON', 'SM')])
                 and '$' not in USERNAME)

def get_rv_version():
	os.environ['HOME'] = 'C:/' # rv needs this?
	process = subprocess.Popen(r'C:\qvisten_pipeline\programfiles\rv\bin\rv.exe -version',
	                           stdin=subprocess.PIPE,
	                           stdout=subprocess.PIPE,
	                           stderr=subprocess.STDOUT,
	                           creationflags=0x08000000)
	version = process.communicate()[0]
	version = version.split()[-1]
	print('Rv version: %s' % version)
	set_value('rv', version)
	return True


def get_python_deploy():
	for f in os.listdir('C:\Python27'):
		if f.startswith('qvisten_python_'):
			set_value('python_deploy', f.replace('qvisten_python_', '').replace('.txt', ''))
			return
	set_value('python_deploy', 'x')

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
			print('****'+p)
			paths.append(p)
		else:
			print(p)

	set_value('env_paths', whole_path.replace('\\', '\\\\'))
	set_value('env_paths_main', ';'.join(paths).replace('\\', '\\\\'))

def get_pythonpath():
	if not IS_VALID_USER:
		return
	pythonpath = os.getenv('PYTHONPATH', '<None>')
	print('PYTHONPATH=%s' % pythonpath)
	set_value('pythonpath', pythonpath.replace('\\', '\\\\'))

def get_qshot_version():
	versions = dict((k, '') for k in ('qshot','qshot_3','qshot_maya'))
	with open(r'C:\qvisten_pipeline\qshot\VERSION.txt', 'r') as f:
		text = f.read().split('\n')[0]
		print("Qshot: %s" % text)
		set_value('qshot', text)

	with open(r'c:\qvisten_pipeline\qshot_testing\qshot_3_0_pyside2\version.txt', 'r') as f:
		text = f.read().split('\n')[0]
		print("Qshot Maya: %s" % text)
		set_value('qshot_maya', text)

	with open(r'c:\qvisten_pipeline\qshot_testing\qshot-3\_qshot_bootstrap.py', 'r') as f:
		text = f.read().split("__version__ = '")[1].split("'")[0]
		print("Qshot 3: %s" % text)
		set_value('qshot_3', text)

def get_logged_in_user():
	if not IS_VALID_USER or USERNAME=='admin':
		return
	set_value('last_login', USERNAME)

def get_maya_version():
	set_value('maya2018', 'yes' if os.path.exists(r"C:\Program Files\Autodesk\Maya2018\bin\maya.exe") else 'no')
	set_value('maya2019', 'yes' if os.path.exists(r"C:\Program Files\Autodesk\Maya2019\bin\maya.exe") else 'no')


def set_value(column, value):
	now = dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
	puter = execute_query("SELECT * FROM Computer WHERE code='%s'" % HOSTNAME)
	statement = ("UPDATE Computer set %s='%s',"
	             " updated_by_str='qshot_computerlist_add_info.py (%s)',"
	             " updated_at='%s'"
	             " WHERE id=%i") % (column, value, __version__, now, puter[0]['id'])
	print(statement+'\n')
	#try:
	execute_query(statement)
	#except Exception as err:
	#	print(repr(err))

if __name__=='__main__':
	# get_envvar_paths Must run as logged in user for this to make sense. Better to use Qtray maybe
	failed = False
	for func in (get_envvar_paths, get_rv_version, get_python_deploy,
	             get_qshot_version, get_pythonpath, get_logged_in_user,
				 get_maya_version):
		try:
			func()
		except Exception as err:
			print('%s() failed:\n%s' % (func.__name__, repr(err)))
			failed = True

	try:
		set_value('python', sys.version)
	except Exception as err:
		print('set_value(sys.version) failed:\n%s' % err)
		failed = True

	if failed:
		raise RuntimeError('That all went wrong')

"""
UPDATE Computer SET `last_login`='';
UPDATE Computer SET `pythonpath`='';
UPDATE Computer SET `env_paths`='';
UPDATE Computer SET `env_paths_main`='';
"""