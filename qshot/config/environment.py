import os
import sys
import uuid
import datetime as dt
import _qshot_bootstrap
##from . import debug2 as debug

# Do NOT import qshot here. Circular import!

if sys.platform=='win32':
	PYTHON2  = r'C:\Python27\python.exe'
	PYTHONW2 = r'C:\Python27\pythonw.exe'
	if '3.12' in sys.executable:
		PYTHON3  = r'C:\Python312\python.exe'
		PYTHONW3 = r'C:\Python312\pythonw.exe'
	else:
		PYTHON3  = r'C:\Python37\python.exe'
		PYTHONW3 = r'C:\Python37\pythonw.exe'

	PYTHON_DEFAULT  = PYTHON2  if sys.version_info.major==2 else PYTHON3
	PYTHONW_DEFAULT = PYTHONW2 if sys.version_info.major==2 else PYTHONW3
else:
	# oh, i dont know...
	PYTHON2 = PYTHON3 = PYTHON_DEFAULT    = '/usr/local/opt/python@3.10/bin/python3.10'
	PYTHONW2 = PYTHONW3 = PYTHOWN_DEFAULT = '/usr/local/opt/python@3.10/bin/python3.10'

# ......................................................................................

_RV_PATHS = {
	'local':  "C:/qvisten_pipeline/programfiles/rv",
	'server': "S:/pipeline/programfiles/rv/rv-win64-x86-64-7.8.0"
}
def get_rv(executable_name='rv', local_first=True, windows=None, mac=None):
	if executable_name=='rvio':
		executable_name = 'rvio_hw'

	if (mac or _qshot_bootstrap.MAC or _qshot_bootstrap.FAKE_MAC) and not windows:
		return '/Applications/RV.app/Contents/MacOS/RV'

	if local_first and os.path.exists(_RV_PATHS['local']):
		appdir = _RV_PATHS['local']
	else:
		appdir = _RV_PATHS['server']

	return appdir + '/bin/%s.exe' % executable_name

def rv_session():
	now = dt.datetime.now()
	tempdirpath = '{storage}/rv/rv_{user}/{now}/{hour}'.format(
		storage = STORAGE,
		user = _qshot_bootstrap.USERNAME,
		now = now.strftime('%Y-%m-%d'),
		hour = now.strftime('%H')
	)
	filename = str(uuid.uuid1()) + '.rv'
	path = '%s/%s' % (tempdirpath, filename)
	return path

# ......................................................................................

if _qshot_bootstrap.MAC or _qshot_bootstrap.FAKE_MAC:
	STORAGE = '/Volumes/pipeline/pipeline/qshot_storage2'
else:
	STORAGE = 'S:/pipeline/qshot_storage2'

def storage(what=''):
	from qshot import Path as Qpath, database_config
	what = what or ''
	if database_config().test_db:
		storage = 'c:/qvisten_pipeline/qshot_storage'
	elif 'elias' in what:
		storage = STORAGE+'/animando'
	else:
		storage = STORAGE

	if what in ('placeholders', 'project_banners', 'filetypes'):
		return Qpath(STORAGE + '/misc/' + what)
	return Qpath(storage)

def macpath(path):
	path = path.replace('\\', '/')

	if path.startswith('//storage01.qvisten.no'):
		return path.replace('//storage01.qvisten.no', '/Volumes')

	if path.startswith('//storage01'):
		return path.replace('//storage01', '/Volumes')

	if path.startswith('storage01'):
		return path.replace('storage01', '/Volumes')

	elif path.startswith('//storage.qvisten.no'):
		return path.replace('//storage.qvisten.no', '/Volumes')

	elif path.startswith('//storage'):
		return path.replace('//storage', '/Volumes')

	elif path.lower().startswith('p:'):
		return path.__class__('/Volumes/commercial' + path[2:])

	elif path.lower().startswith('commercial/'):
		return path.__class__('/Volumes/commercial' + path[10:])

	elif path.lower().startswith('q:'):
		return path.__class__('/Volumes/reklamefilm' + path[2:])

	elif path.lower().startswith('r:'):
		return path.__class__('/Volumes/archive' + path[2:])

	elif path.lower().startswith('t:'):
		return path.__class__('/Volumes/common' + path[2:])

	elif path.lower().startswith('k:'):
		return path.__class__('/Volumes/contractors' + path[2:])
	else:
		path
	return path