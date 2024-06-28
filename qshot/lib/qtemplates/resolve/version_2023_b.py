"""
version_2023_b is a refactor of version_2023_b with more magic.
We will update to this after the summer holidays, August 2024.
"""

from qshot.config import naming
from qshot.config.tasks import get_steps_all
from qshot.lib.qtemplates.util import normpath

_STEPS = get_steps_all()
_OUTPUT_DIRS = ('output', 'cache')
_PRINT = False
_DEBUG = False # 'master' not in __file__

def resolve_versiondata(path, error_callback=None, error_handling='lax', quiet=True):
	# type: (str, Callable[dict], Literal['ignore', 'lax', 'strict']) -> dict
	"""
	Exctracts various version data by parsing the path to a version and
	making some educaed guesses. This is a VERY hand crafted and hacky
	solution that works with most Qvisten version paths s of 2024, but will
	need to be kept up to date in the future.

	Updated to work with the 2023 path template - from Sabeltann 2 and onwards.
	Silently compensates for some common errors in Sabel version paths unless
	``error_handling`` is ``'strict'``.

	Note that this does NOT resolve what project the version belongs to.
	There are simply too many variations to what Qvisten project folders look like,
	so that needs to be handled elsewhere.

	Also, this currently expects a filepath, NOT a folderpath!
	"""


	# Some folders on Sabeltann2 have wrong or folder structure. For known
	# cases, we'll just modify that path here to conform to the correct
	# structure, so we get on with what we're really trying to achieve here.
	errors, warnings = [], []
	path_orig = path
	path = normpath(path, fslash=True)

	if '/shots/' in path:
		# Some older versions on Sabel2 include the shots folder that we used to have
		#   layout/q017.0/shots/q017.0_s001.0/v001/preview/q017.0_s001.0_layout_v001.%05d.%s
		# As oppoosed to this newer, correct path:
		#   layout/q001.0/q001.0_s001.0/main/v001/q001.0_s001.0-layout-main-v001-beauty.%05d.%s
		warnings.append("'shots' folder found in path")
		path = path.replace('/shots/', '/')

	# Also, some steps have the footage inside a 'preview' folder, while some don't
	# BUT we also have preview as a step, but of course
	if '/preview/' in path and 'output/preview' not in path:
		warnings.append("'preview' folder found in path")
		path = path.replace('/preview/', '/')

	# Split the path. If everything is correct - AND this is a file path, not a folder path -
	# all the different elements should fall gracefully into place
	# fixme: Try to guess if we were passed a file or a folder.
	#        We could of course check on disk, but that's highly inefficient IO wise
	splittety_splot = path.replace('\\', '/').split('/')
	outdir, stepdir, seqdir, shotdir, layerdir, versiondir, filename = splittety_splot[-7:]

	if _DEBUG:
		_loc = locals()
		_split_result = {k: _loc[k] for k in ('outdir', 'stepdir', 'seqdir', 'shotdir', 'layerdir', 'versiondir', 'filename')}
		print('out:{outdir}, step:{stepdir}, seq:{seqdir}, shot:{shotdir}, version:{versiondir}, file:{filename}'.format(**locals()))
		## outdir, stepdir, seqdir, shotdir, layerdir, versiondir, filename = splittety_splot[-8:-1]
	#
	if naming.is_shotname(layerdir) and naming.is_seqname(shotdir) and seqdir in _STEPS:
		# Split result appears to be off by one
		if naming.is_version_number(filename):
			warnings.append("Probably received a folder path, not a file path")
			# most likely, given path is a folder, not a file
			outdir, stepdir, seqdir, shotdir, layerdir, versiondir = splittety_splot[-6:]
			filename = ''
		else:
			# Sometimes the ``layer`` folder is missing...
			#     N:/sabeltann2/feature/output/layout/q017.0/q017.0_s001.0/v001
			#     N:/sabeltann2/feature/output/anim/q301.0/q301.0_s001.0/v001
			#     N:/sabeltann2/feature/output/block/q412.0/q412.0_s001.0/v001
			# We'll simply call those layers ``main`` and be done with it
			# Fixme: More assertions
			warnings.append("layer folder missing")
			splittety_splot.insert(-2, 'main')
			outdir, stepdir, seqdir, shotdir, layerdir, versiondir, filename = splittety_splot[-7:]

	if not naming.is_seqname(seqdir):
		warnings.append('Wrong seq folder name: ' + seqdir)

	if _PRINT:
		print('\n'.join((
			'\n outdir:  {outdir}', '   step:  {stepdir}', '    seq:  {seqdir}',
			'   shot:  {shotdir}', '  layer:  {layerdir}', 'version:  {versiondir}', 'filename: {filename}',
		)).format(**locals()))


	if stepdir not in _STEPS:
		errors.append('Step folder: %s' % stepdir)

	if not naming.is_seqname(seqdir):
		# As long as the seqname starts with a q, we'll just assume it is a
		# sequence - only spelled wrong - and move on. For  example
		# N:/sabeltann2/feature/output/anim/q0505.0/q505.0_s001.0/...
		#                                    ^^^^
		if seqdir[0] != 'q':
			errors.append('Sequence folder: %s' % seqdir)
			seqdir = ''

	if not naming.is_shotname(shotdir):
		errors.append('Shot folder: %s' % shotdir)
		shotdir = ''

	if not naming.is_version_number(versiondir):
		if versiondir=='latest':
			errors.append("'latest' versions are not tracked by QShot: %s" % versiondir)
		else:
			errors.append('Version folder: %s' % versiondir)
		versiondir = ''

	result = {
		'step': stepdir,
		'seq': seqdir,
		'shot': shotdir,
		'layer': layerdir,
		'version': versiondir,
		'filename': filename,
		'path': path
	}

	if outdir not in _OUTPUT_DIRS: # huh
		errors.append(
			'Could not locate output folder in path. There may be the'
			' wrong number of subfolders under it'
		)

	for outdir_name in _OUTPUT_DIRS:
		outdir_name = '/%s/' % outdir_name
		if outdir_name in path:
			result['path_root'] = path.split(outdir_name)[0]
			result['path_base'] =  outdir_name[1:] + path.split(outdir_name)[1]
			break
	else:
		errors.append('Found neither output or cache folder in path')

	# Decide the version code - this is what is usually set as ``code`` no the version
	# entity when it is first registered in Qshot
	result['code'] = _code2023(result)

	# Not really sure abiut this, but I guess this is the same as what Qshot does:
	# Modify layer names in some cases, but do it AFTER code has been set,
	# since we want the full layer name in code
	if layerdir.startswith('test_'):
		result['layer'] = 'test'
	if layerdir=='qudini_renderlayer1':
		# Stupid naming on Sabeltann2
		result['layer'] = 'main'

	if warnings:
		result['warnings'] = warnings
	if errors:
		result['errors'] = errors

	if error_handling=='strict':
		errors.extend(warnings)
	if errors:
		if error_handling=='lax':
			# Once more, with feeling...
			if all([
				filename.startswith('v'),
				filename[1:].isdigit(),
				len(filename)==4
			]):
				# It's possible that the resolve failed bcause we were given a folder path, not a file path
				result2 = resolve_versiondata(path + '/FOO.xxx', error_handling='lax', quiet=True)
				if not result2.errors and not result2.warnings:
					return result2

		if not quiet:
			print('\n'.join(errors))
		if error_callback:
			error_callback(result)
		elif error_callback != 'ignore':
			raise Exception('Could not resolve version data from path ' + path)

	return ResolvedVersionData(result)

def _code2023(versiondata):
	#if '_v00' in versiondata['filename']:
	#	# fuckit
	#	return versiondata['filename'].split('.%05d')[0]
	#return versiondata['filename'].split(versiondata['version'])[0] + versiondata['version']
	return '{shot}-{step}-{layer}-{version}'.format(**versiondata)


class ResolvedVersionData(object):
	def __init__(self, data):
		self.code      = data['code']  # type: str
		self.step      = data['step']   # type: str
		self.seq       = data['seq']     # type: str
		self.shot      = data['shot']     # type: str
		self.layer     = data['layer']     # type: str
		self.version   = data['version']    # type: str
		self.filename  = data['filename']    # type: str
		self.path_root = data['path_root']    # type: str
		self.path_base = data['path_base']     # type: str
		self.path      = data['path']           # type: str
		self.errors    = data.get('errors', [])  # type: list
		self.warnings  = data.get('warnings', []) # type: list

	def print_(self):
		data = [
			'   outdir: {path_root}',
			'     step: {step}',
			'      seq: {seq}',
			'     shot: {shot}',
			'    layer: {layer}',
			'  version: {version}',
			'path_root: {path_root}',
			'path_base: {path_base}',
			' filename: {filename}',
			'     path: {path}',
		]
		if self.warnings:
			data.append('warnings:  {warnings}')
		if self.errors:
			data.append('  errors:  {errors}')
		print('\n'.join(data).format(**self.__dict__))

	def __repr__(self):
		return (
			##"<ResolvedVersionData {code} - step:'{step}' shot:'{shot}' layer:'{layer}'"
			##" version:'{version}>'"
			'<ResolvedVersionData {code} - step:{step} shot:{shot} layer:{layer}'
			' version:{version}>'
			.format(**self.__dict__)
		)

	def __getitem__(self, key):
		return self.__dict__[key]

	def __setitem__(self, key, value):
		self.__dict__[key] = value

	def keys(self):
		return [
			'code', 'step', 'seq', 'shot', 'layer', 'version', 'filename',
			'path_root', 'path_base', 'path', 'errors', 'warnings'
		]


if __name__=='__main__':
	resolve_versiondata('//storage.qvisten.no/film/sabeltann2/feature/cache/animcache/q027.0/q027.0_s003.0/main/v017')
	resolve_versiondata('/storage.qvisten.no/film/sabeltann2/feature/output/animcache/q370.2/q370.2_s021.0/main/v001')
	resolve_versiondata(r'"\\storage.qvisten.no\film\sabeltann2\feature\cache\animcache\q005.0\q005.0_s015.0\main\v008')

# resolve_versiondata('//storage.qvisten.no/film/nils/feature/output/render/q500.0/q500.0_s011.0/main-v004')
# //storage.qvisten.no/reklamefilm/glava/2022_krake/output/render/crow_groom_2023/qudini_renderlayer_All-v006
# //storage01.qvisten.no/rendertemp/krake/output/temp_usd/crow_groom_2023_q200/qudini_renderlayer_All-v001

	def test(path, error_handling='lax', **expect):
		result = resolve_versiondata(
			'N:/sabeltann2/feature/output/' + path, error_handling=error_handling
		)
		errors = []
		if result.warnings and 'warnings' not in expect:
			errors.append('Got warnings: %s' % result.warnings)

		for k, v in expect.items():
			if v != getattr(result, k):
				errors.append('%s: %s != %s' % (k, v, getattr(result, k)))
		if errors:
			print('\n'.join(errors))
			raise Exception('Test failed')
		return result

	test(
		r'\\storage.qvisten.no\film\sabeltann2\feature\cache\animcache\q005.0\q005.0_s015.0\main\v008\camera.abc',
		 step='animcache', seq='q005.0', shot='q005.0_s015.0', layer='main', version='v008',
		 code='q005.0_s015.0-animcache-main-v008'
	)
	test(
		r'\\storage.qvisten.no\film\sabeltann2\feature\cache\animcache\q005.0\q005.0_s015.0\main\v008',
		 code='q005.0_s015.0-animcache-main-v008', filename='',
		 warnings=['Probably received a folder path, not a file path'],
	)

	test(
		'layout/q001.0/q001.0_s001.0/main/v001/q001.0_s001.0-layout-main-v001-beauty.%05d.%s',
		 step='layout', seq='q001.0', shot='q001.0_s001.0', layer='main', version='v001',
		 code='q001.0_s001.0-layout-main-v001'
		)
	test(
		'layout/q017.0/shots/q017.0_s001.0/v001/preview/q017.0_s001.0_layout_v001.%05d.%s',
		step='layout', seq='q017.0', shot='q017.0_s001.0', layer='main', version='v001',
		warnings=["'shots' folder found in path",
				  "'preview' folder found in path",
				  'layer folder missing'],
		code='q017.0_s001.0-layout-main-v001'
	) # extra shots folder, no 'beauty' in filename, underscore in front of version

	test(
		'block/q412.0/shots/q412.0_s001.0/v001/preview/q412.0_s001.0_block_v001.%05d.%s',
		step='block', seq='q412.0', shot='q412.0_s001.0', layer='main', version='v001',
		code='q412.0_s001.0-block-main-v001',
		warnings=[
			"'shots' folder found in path",
			"'preview' folder found in path",
			'layer folder missing'
			],
	) # shots & preview folders

	test(
		'block/q901.1/shots/q901.1_s001.0/main/v003/q901.1_s001.0-block-main-v003-beauty.%05d.%s',
		step='block', seq='q901.1', shot='q901.1_s001.0', layer='main', version='v003',
		code='q901.1_s001.0-block-main-v003',
		warnings=["'shots' folder found in path"]
	) # shots folder

	test(
		'block/q510.0/q510.0_s001.0/main/v001/q510.0_s001.0-block-main-v001-beauty.%05d.%s',
		step='block', seq='q510.0', shot='q510.0_s001.0', layer='main', version='v001',
		code='q510.0_s001.0-block-main-v001'
	)

	test(
		'anim/q301.0/shots/q301.0_s001.0/v001/preview/q301.0_s001.0_anim_v001.%05d.%s',
		code='q301.0_s001.0-anim-main-v001',
		warnings = [
			"'shots' folder found in path",
			"'preview' folder found in path",
			'layer folder missing'
		]
	) # shots & preview folders

	test(
		'anim/q301.0/shots/q301.0_s003.0/main/v001/q301.0_s003.0-anim-main-v001-beauty.%05d.%s',
		step='anim', seq='q301.0', shot='q301.0_s003.0', layer='main', version='v001',
		code='q301.0_s003.0-anim-main-v001',
		warnings=["'shots' folder found in path"]
	) # shots folder

	test(
		'anim/q402.0/q402.0_s001.0/main/v001/q402.0_s001.0-anim-main-v001-beauty.%05d.%s',
		step='anim', seq='q402.0', shot='q402.0_s001.0', layer='main', version='v001',
		code='q402.0_s001.0-anim-main-v001'
		)

	test(
		'anim/q0505.0/q505.0_s001.0/main/v004/q505.0_s001.0-anim-main-v004-beauty.%05d.%s',
		step='anim', seq='q0505.0', shot='q505.0_s001.0', layer='main', version='v004',
		code='q505.0_s001.0-anim-main-v004',
		warnings=['Wrong seq folder name: q0505.0']
	) # typo in seqdir name

	test(
		'cfxsim/q009.0/q009.0_s015.0/main/v001/q009.0_s015.0-cfxsim-main-v001.%05d.%s',
		step='cfxsim', seq='q009.0', shot='q009.0_s015.0', layer='main', version='v001',
		code='q009.0_s015.0-cfxsim-main-v001'
	)

	test(
		'animcache/q001.0/q001.0_s001.0/main/v001/q001.0_s001.0-animcache-main-v001.%05d.%s',
		step='animcache', seq='q001.0', shot='q001.0_s001.0', layer='main', version='v001',
		code='q001.0_s001.0-animcache-main-v001'
	)

	test(
		'animcache/q401.0/shots/q401.0_s001.0/main/v001/q401.0_s001.0-animcache-main-v001.%05d.%s',
		step='animcache', seq='q401.0', shot='q401.0_s001.0', layer='main', version='v001',
		code='q401.0_s001.0-animcache-main-v001',
		warnings=["'shots' folder found in path"]
	) # shots folder

	test(
		'assetsim/q018.0/shots/q018.0_s001.0/main/v001/preview/q018.0_s001.0_assetsim_v001.%05d.%s',
		step='assetsim', seq='q018.0', shot='q018.0_s001.0', layer='main', version='v001',
		code='q018.0_s001.0-assetsim-main-v001',
		warnings=[
			"'shots' folder found in path",
			"'preview' folder found in path"
		]
	) # deprecated step

	test(
		'cache_anim/q018.0/shots/q018.0_s001.0/main/v001/preview/q018.0_s001.0_cache_anim_v001.%05d.%s',
		step='cache_anim', seq='q018.0', shot='q018.0_s001.0', layer='main', version='v001',
		code='q018.0_s001.0-cache_anim-main-v001',
		warnings=[
			"'shots' folder found in path",
			"'preview' folder found in path"
		]
	) # deprecated step

	test(
		'preview/q018.0/q018.0_s001.0/test_with_hair/v001/q018.0_s001.0-preview-test_with_hair-v001.%05d.%s',
		step='preview', seq='q018.0', shot='q018.0_s001.0', layer='test', version='v001',
		code='q018.0_s001.0-preview-test_with_hair-v001'
	) # test layer

	test(
		'slaprender/q001.0/q001.0_s001.0/main/v001/q001.0_s001.0-slaprender-main-v001.%05d.%s',
		step='slaprender', seq='q001.0', shot='q001.0_s001.0', layer='main', version='v001',
		code='q001.0_s001.0-slaprender-main-v001'
		)
	test(
		'slaprender/q411.0/q411.0_s001.0/main/v001/q411.0_s001.0-slaprender-main-v001.%05d.%s',
		step='slaprender', seq='q411.0', shot='q411.0_s001.0', layer='main', version='v001',
		code='q411.0_s001.0-slaprender-main-v001'
	)

	test(
		'slaprender/q401.0/shots/q401.0_s001.0/main/v001/q401.0_s001.0-slaprender-main-v001.%05d.%s',
		step='slaprender', seq='q401.0', shot='q401.0_s001.0', layer='main', version='v001',
		code='q401.0_s001.0-slaprender-main-v001',
		warnings=["'shots' folder found in path"]
	) # shots folder

	test(
		'preview/q069.5/q069.5_s001.0/main/v001/q069.5_s001.0-preview-main-v001.%05d.%s',
		step='preview', seq='q069.5', shot='q069.5_s001.0', layer='main', version='v001',
		code='q069.5_s001.0-preview-main-v001'
	)

	test(
		'render/q017.0/q017.0_s001.0/main/v001/q017.0_s001.0-render-main-v001.%05d.%s',
		step='render', seq='q017.0', shot='q017.0_s001.0', layer='main', version='v001',
		code='q017.0_s001.0-render-main-v001'
	)

	test(
		'render/q401.0/shots/q401.0_s001.0/main/v001/q018.0_s003.0-fg-v003.%05d.%s',
		step='render', seq='q401.0', shot='q401.0_s001.0', layer='main', version='v001',
		code='q401.0_s001.0-render-main-v001',
		warnings=["'shots' folder found in path"]
	) # shots folder

	test(
		'render/q027.0/q027.0_s003.0/qudini_renderlayer1/v011/q027.0_s003.0-render-qudini_renderlayer1-v011.%05d.%s',
		step='render', seq='q027.0', shot='q027.0_s003.0', layer='main', version='v011',
		code='q027.0_s003.0-render-qudini_renderlayer1-v011'
	) # stupid layer name

	test(
		'slaprender/q411.0/q411.0_s001.0/main/v001',
		step='slaprender', seq='q411.0', shot='q411.0_s001.0', layer='main', version='v001',
		code='q411.0_s001.0-slaprender-main-v001',
		warnings=['Probably received a folder path, not a file path']
	) # stupid layer name

# from qshot.sql.model import Version
# paths = sorted([v.path_base for v in Version.find(Version.projectname=='sabeltann2')])
# print('\n'.join(paths))

# FAILS