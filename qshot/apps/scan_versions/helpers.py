import time
import qshot
from qshot import Path
from qshot.qsix import unicode
if qshot.TYPE_CHECKING:
	from typing import Callable, Literal

PRINT = False
EMPTY_DIRS = []
FILETYPES = ('exr', 'dpx', 'jpg', 'jpeg', 'png',
             'tga',  'cr2', 'nef', 'arw', 'tif', 'tiff') #  todo: move to config

def CODE(projectname, step, shotname, path):
	"""	Big and messy function that figures out the name, code and layer for given
	version. This contains a lot of obsolete code from Knutsen, and needs a
	big cleanup as soon as possible"""
	if step in ('cache_anim', 'assetsim', 'hairsim', 'clothsim', 'slap', 'crowdsim'):
		path = Path(path)
		version, name, layer = path.split('/')[-3], path.stem.split('.%0')[0], 'main'
		if step=='cache_anim' and 'spline' in path:
			name = name.replace('cache_anim',  'cache_anim-step_vs_spline')
			layer = 'step_vs_spline'
		return version, name, layer

	path = unicode(path.replace('\\','/'))
	if step=='[step]':
		path = path.split('.%')[0].split('_%')[0].split('%')[0]
		code = Path(path).name
		return code, code, ''

	path = Path(path)
	versiondir = path.fslash.split('/')[-2]

	layer = extract_layer_name(projectname, step, shotname, path, versiondir)

	if versiondir.startswith(step+'-v'):
		code = '%s_%s' % (shotname, versiondir)
	else:
		code = '%s_%s_%s' % (shotname, step, versiondir)
	return versiondir, code, layer


def extract_layer_name(projectname, step, shotname, path, versiondir):
	if step not in ('render','color2d') and versiondir.startswith('v') and len(versiondir)==4:
		# comp only has v00x as folder name
		# playblasts do too, but apperently that's set elsewhere as well
		return 'main'

	if versiondir.startswith('custom'):
		layer = versiondir.split('-v')[0] # breakpoint 2016-10-25
		# pretty sure we have a bug here - should be elif below
	if 'test' in versiondir.lower():
		layer = 'test'
	elif '-v'in versiondir:
		layer = versiondir[:versiondir.find('-v')]
	elif '_v'in versiondir:
		layer = versiondir[:versiondir.find('_v')]
	else:
		layer = versiondir

	for x,y in (('v001','main'),):
		if layer == x:
			layer = y

	for end in ('-layer', '-Layer', '-layer', '_v001'):
		if layer.endswith(end):
			layer = layer[:layer.find(end)]

	return layer


TIMING = {}
def _timing(func):
	def wrapper(*args, **kwargs):
		funcname = str(func).split(' ')[1]
		tm = time.time()
		result = func(*args, **kwargs)
		TIMING.setdefault(funcname, {'calls': 0, 'time': 0})
		TIMING[funcname]['calls'] += 1
		TIMING[funcname]['time'] += time.time()-tm
		return result
	return wrapper



class ExtractAovError(Exception):
	pass

EXTRACT_AOV_ERRORS = []
def handle_error(message, args):
	message = '%s: %s' % (message, args['imseqs'][0]['path'])
	if 'qscripts' in __file__:
		raise ExtractAovError('[SCAN_VERSIONS] ' + message)
	else:
		try:
			raise ExtractAovError('[SCAN_VERSIONS] ' + message)
		except Exception as err:
			qshot.report_exception()
		print(message)
		EXTRACT_AOV_ERRORS.append(args)
		return 'ExtractAovError', message

def handle_error2(message):
	message = '%s: %s' % (message, args['imseqs'][0]['path'])
	if 'qscripts' in __file__:
		raise ExtractAovError('[SCAN_VERSIONS] ' + message)
	else:
		try:
			raise ExtractAovError('[SCAN_VERSIONS] ' + message)
		except:
			qshot.report_exception()
		print(message)
		return 'ExtractAovError', message

from qshot.lib.qtemplates.resolve import version_2023
def get_version_names_2023(path):
	# type: (str) -> tuple[str, str, str]
	versiondata = version_2023.resolve_versiondata(path)
	name = '{shot}-{step}-{layer}'.format(**versiondata.__dict__)
	return versiondata.code, name, versiondata.layer


"""
def _make_path_relative(projectdir, path_full):
	path_root = projectdir
	path_full = path_full.replace('\\','/')

	if path_full.startswith('//storage.qvisten.no/'):
		path_full = path_full.replace('//storage.qvisten.no/', 'N:/')

	if path_root not in path_full:
		path_root = ''
		path_base = path_full
	else:
		path_base = path_full.replace(projectdir, '')
		if path_root.endswith('/'):
			path_root = path_root[:-1]
		if path_base.startswith('/'):
			path_base = path_base[1:]

	# oh but what the HNGGH, man. Fix this bug. Using path_full above, and that HAS extension
	for ext in FILETYPES:
		path_base = path_base.replace('.'+ext, '.%s')
	return path_root, path_base
"""

def _make_path_relative_HACK(path):
	# just screw it
	if 'output' in path and not path.startswith('output'):
		return  Path('output' + path.split('output')[-1])
	else:
		return Path(path)