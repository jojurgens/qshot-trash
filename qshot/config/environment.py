import os
import sys
import uuid
import datetime as dt
import _qshot_bootstrap
from . import debug2 as debug

# Do NOT import qshot here. Circular import!

MAC = sys.platform=='darwin'

if not debug.DEPRECATION.old_qenv_environment:
	LOCAL_CHECKOUT = ['RV', 'IMAGEMAGICK', 'FFMPEG']
	PROGRAM_DEFAULTS = [
		{'key': 'RV',               'value': 'S:/pipeline/programfiles/rv/rv-win64-x86-3.12.20',                   'help': ''},
		{'key': 'RV_LOCAL',         'value': 'c:/qvisten_pipeline/programfiles/rv',                                'help': ''},
		{'key': 'IMAGEMAGICK',      'value': 'S:/pipeline/programfiles/graphics/ImageMagick-6.7.6-OpenEXR-1.6.1',  'help': ''},
		{'key': 'IMAGEMAGICK_LOCAL','value': 'C:/qvisten_pipeline/programfiles/graphics/ImageMagick-6.7.6-OpenEXR-1.6.1',   'help': ''},
		{'key': 'FFMPEG',           'value': 'S:/pipeline/programfiles/video/ffmpeg/ffmpeg_2012-02-23_git-b6ff81d-64bit',  'help': ''},
		{'key': 'FFMPEG_LOCAL',     'value': 'C:/qvisten_pipeline/programfiles/video/ffmpeg/ffmpeg_2012-02-23_git-b6ff81d-64bit',   'help': ''},
		{'key': 'NUKE',             'value': 'C:/qvisten_pipeline/programfiles/nuke/Nuke7.0.exe',   'help': ''},
	]
	"""
	import sys, init, apps.nuke, qrender, qshot
	print init
	print qnuke
	print qrender
	print qshot
	print sys.executable

	import qshot.config.environment as qenv
	qenv.getenv('FOUNDRY_LICENSE_FILE')
	"""

	PATH_DEFAULTS = [
		{'key': 'FEATURE',         'value': 'N:',                 'help': 'Drive letter for feature films'},
		{'key': 'FEATURE_UNC',     'value': r'\\qfile01\feature',  'help': 'UNC path for feature films'},
		None,
		{'key': 'COMMERCIAL',      'value': 'P:',                 'help': 'Drive letter for commercials'},
		{'key': 'COMMERCIAL_UNC',  'value': r'\\qfile01\commercial',  'help': 'UNC path for commercials'},
		None,
		{'key': 'RENDERTEMP',      'value': r'\\qtemp\rEnDeRtEmP', 'help': 'Save location for ass files'},
		None,
	##    {'key': 'ROOT_PELLE2',     'value': 'N:/pelle2',          'help': 'Pelle2 project location'},
	##    {'key': 'ROOT_SOLAN',      'value': 'N:/solan',           'help': 'Solan project location'},
	##    None,
		{'key': 'PIPELINE',        'value': 'S:/pipeline',        'help': 'Pipeline root directory'},
		{'key': 'PIPELINE_LOCAL',  'value': 'C:/qvisten_pipeline','help': 'Local pipeline root directory'},
		{'key': 'CACHE',           'value': 'S:/cache',           'help': 'qScripts cache directory (thumbnails etc)'},
		{'key': 'CACHE_LOCAL',     'value': '',                   'help': 'qScripts cache directory (thumbnails etc)'},
		#{'key': 'PROGRAMFILES',    'value': 'S:/pipeline/programfiles', 'help': 'qScripts cache directory (thumbnails etc)'},
		{'key': 'QSCRIPTS',        'value': '',                   'help': 'qScripts root directory'},
		None,
		{'key': 'FOUNDRY_LICENSE_FILE', 'value': r"\\QLICENSE\license\foundry_client.lic",                  'required': True, 'help': 'Where to read the Nuke license from'},
		{'key': 'NUKE_PATH',            'value': 'S:/pipeline/qscripts/qscripts_current/qscripts/apps/nuke', 'required': True, 'help': "Nuke's custom Python scripts location (qMenu etc)"},
	]

	SCRIPT_DEFAULTS = [
		{'key': 'QSCRIPTS_PIPELINE',     'value': 'S:/pipeline',              'help': 'Drive letter for pipeline'},
		{'key': 'QSCRIPTS_EXTERNAL',     'value': r'S:/pipeline/external',    'help': 'Location for third party scripts'},
		{'key': 'QSCRIPTS_VERSION',      'value': r'current',                 'help': ''},
		{'key': 'QSCRIPTS_MAYA_VERSION', 'value': r'current',                 'help': ''},
		{'key': 'QSCRIPTS_NUKE_VERSION', 'value': r'current',                 'help': ''},
		None,
		{'key': 'QSHOT_VERSION',         'value': r'2.0',                     'help': ''},
		{'key': 'QSHOT_MAYA_VERSION',    'value': r'1.6.0',                   'help': ''},
		{'key': 'QRENDER_VERSION',       'value': r'2.2',                     'help': ''}
	]
	"""
	RENDER = [
		{'key': 'MTOA_VERSION',     'value': 'S:/pipeline',              'help': 'Drive letter for pipeline'},
		{'key': 'MTOA_VERSION',     'value': 'S:/pipeline',              'help': 'Drive letter for pipeline'},
		{'key': 'MTOA_VERSION',     'value': 'S:/pipeline',              'help': 'Drive letter for pipeline'},
		{'key': 'MTOA_VERSION',     'value': 'S:/pipeline',              'help': 'Drive letter for pipeline'}]
	"""
	for group in (PATH_DEFAULTS, PROGRAM_DEFAULTS, SCRIPT_DEFAULTS):
		for entry in group:
			if entry is not None:
				entry['current_value'] = os.getenv(entry['key'], None)


	DEFAULTS = PATH_DEFAULTS + PROGRAM_DEFAULTS + SCRIPT_DEFAULTS

	DRIVEMAPPING = {
		'n': r'\\qfile01\feature',
	}

	def doc():
		print('-'*80)
		for entry in DEFAULTS:
			if not entry:
				continue
			print('%s%s%s' % (entry['key'].ljust(25),
							  entry['value'].ljust(42),
							  entry['help']))
		print('-'*80)
		print('''Examples:
	>>> import qshot.config.environment as qenv
	>>> qenv.getenv('PIPELINE')
	'S:/pipeline'

	>>> qenv.get_rv()
	'c:/qvisten_pipeline/programfiles/rv/rv-win64-x86-3.12.20/bin/rv.exe'

	''')


	def set_required(set_variable=True):
		sat = []
		for entry in [e for e in DEFAULTS if e]:
			if entry.get('required'):
				if not os.getenv(entry['key']):
					if set_variable:
						os.system('setx %s "%s"' % (entry['key'], entry['value']))
					sat.append(entry['key'])
		return sat


	def getenv(key, default=-666, check_exists=False, errors='warn'):
		defaults = dict((x['key'], x) for x in DEFAULTS if x)

		key = key.upper()
		value = os.getenv(key, defaults[key]['value'])#, defaults[key]['value'])
		if not value:
			if default!=-666:
				value = default
				default = -666
			else:
				value = defaults[key.upper()]['value']

		if check_exists:
			if not os.path.exists(value):
				if default != -666 and os.path.exists(default):
					value = default
				value = defaults[key.upper()]['value']

		if not value.startswith('\\') and key not in ('ROOT_FEATURE_LINUX',):
			value = value.replace('\\', '/')
		elif value.endswith('/'):
			value = value[:-1]

		##if check_exists and errors=='warn' and not os.path.exists(value):
		##	print 'error %s: does not exist, man: %s' % (key, value)

		return value



	def get_project_roots():
		"""returns list of possiblelocations for projects"""
		return [getenv('FEATURE'), getenv('COMMERCIAL')]


	def _get_programdir(key, local_first, errors):
		server_path = getenv(key.upper())
		local_path = getenv(key.upper()+'_LOCAL')
		if local_first and os.path.exists(local_path):
			return local_path
		return server_path


	def get_imagemagick(local_first=True, errors='warn'):
		return _get_programdir('IMAGEMAGICK', local_first, errors)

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

def rv_session():
	now = dt.datetime.now()
	tempdirpathOld = STORAGE + '/rv/rv_%s/%s/%s' % (
		os.getenv('USER', os.getenv('USERNAME')),
		now.strftime('%Y-%m-%d'),
		now.strftime('%H'),
	)
	tempdirpath = '{storage}/rv/rv_{user}/{now}/{hour}'.format(
		storage = STORAGE,
		user = _qshot_bootstrap.USERNAME,
		now = now.strftime('%Y-%m-%d'),
		hour = now.strftime('%H')
	)
	assert tempdirpathOld == tempdirpath

	filename = str(uuid.uuid1()) + '.rv'
	path = '%s/%s' % (tempdirpath, filename)
	return path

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