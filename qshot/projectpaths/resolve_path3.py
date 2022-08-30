"""
Final attempt at cleaning up and refactoring resolve_path before we begin
extracting it to a standalone package
"""
from __future__ import print_function
import os
import re
import warnings
import qshot
from qshot import Path
import ntpath
import posixpath

class ResolveError(Exception):
	pass

ERROR_LEVEL = 'strict'

def normpath(path, fslash=True):
	# todo: Handle unc paths
	path = os.path.normpath(path)
	if path=='.':
		path = ''
	if not path:
		return ''

	if fslash:
		path = path.replace('\\','/')
		if path.endswith('/'):
			path = path[:-1]
	else:
		path = path.replace('/','\\')
		if path.endswith('\\'):
			path = path[:-1]

	#if first part of path is a driveletter, make it upper case
	if path[1]==':':
		path = path[0].upper()+path[1:]
	return path
_normpath = normpath # backw compatibility

def _simplify_path(path):
	path = normpath(path)
	return path.lower().replace('.qvisten.no', '')

def _handle_error(message, error_level='strict'):
	if error_level.startswith('warn'):
		warnings.warn(message)
	elif error_level=='print':
		print(message)
	elif error_level=='strict':
		raise ResolveError(message)


def resolve_project(path, return_is_unc=False):
	from qshot.api.cache import ProjectCache2

	# We use only lowercase for matching, and remove domain name from unc paths,
	# since its use is rather inconsistent.
	# ToDo: We curentlky return the project's original path_root/pathunc instead,
	#       of what was provided to this function, but maybe we should return the
	#       same as what was provided
	path = _simplify_path(path)


	# Fetch ALL projects from database in order to find a matching path_root
	# or path_unc. I've tried a million ways over the years to make this
	# function completely abstract, but there's simply too much variation in
	# project root paths, so this is the one place where we HAVE to hit the
	# database. It's pretty darn fast though (with direct db connection - how
	# it works with QApi remains to be seen)
	by_projectdir, by_uncpath = {}, {}

	for pth, prj in ProjectCache2.by_projectdir().items():
		pth = _simplify_path(pth)
		by_projectdir[pth] = prj

	for pth, prj in ProjectCache2.by_pathunc().items():
		pth = _simplify_path(pth)
		by_uncpath[pth] = prj

	found_projectdir_entry = [project for projectdir, project in by_projectdir.items()
							 if path.startswith(projectdir)]
	found_uncpath_entry = [project for uncpath, project in by_uncpath.items()
						   if path.startswith(uncpath)]

	if len(found_projectdir_entry)==1:
		return (found_projectdir_entry[0], False) if return_is_unc else found_projectdir_entry[0]
	elif len(found_uncpath_entry)==1:
		return (found_uncpath_entry[0], True) if return_is_unc else found_uncpath_entry[0]

	raise ResolveError('Could not resolve project from path %s' % path)
_resolve_project = resolve_project


def _test_resolve_project():
	assert _resolve_project('N:/heltsuper/feature/asset')                   .code == 'heltsuper'
	assert _resolve_project(r'\\storage.qvisten.no\heltsuper\feature')      .code == 'heltsuper'
	assert _resolve_project(r'\\storage\heltsuper\feature')                 .code == 'heltsuper'
	assert _resolve_project(r'N:\2020_knutsen2\asset')                      .code == 'knutsen2'
	assert _resolve_project(r'Q:\hunderfossen\2021_dragonride')             .code == 'dragonride'
	assert _resolve_project(r'K:\aukrust\2020_accellerator')                .code == 'accellerator'
	assert _resolve_project('P:/wiseguy/2020_partnertrailer')               .code == '2020_partnertrailer'
	assert _resolve_project('K:/aukrust/2021_tidende')                      .code == '2021_tidende'

	assert _resolve_project('//STORAGE01/feature/2020_kutoppen2')           .code == 'kutoppen2'
	assert _resolve_project('//STORAGE01.QVISTEN.no/feature/2020_kutoppen2').code == 'kutoppen2'

if __name__=='__main__':
	_test_resolve_project()


def split_projectdir(path, return_data=False):
	"""
	Splits the path into two parts - the project root folder and remainder. ::

        >>> split_projectdir('N:/heltsuper/feature/asset')
        [Path(u'N:/heltsuper/feature/'), 'asset']
        >>> split_projectdir('//qfile02/heltsuper/feature/asset')
        [Path(u'//qfile02/heltsuper/feature/'), 'asset']
        >>> split_projectdir(r'N:\2020_knutsen2\asset')
        [Path(u'N:/2020_knutsen2'), 'asset']
        >>> split_projectdir(r'Q:\hunderfossen\2021_dragonride//asset')
        [Path(u'Q:/hunderfossen/2021_dragonride'), 'asset']
        >>> split_projectdir(r'K:\aukrust\2020_accellerator/asset')
        [Path(u'K:/aukrust/2020_accellerator'), 'asset']

	"""
	# FIXME:
	# This returns projectdir/uncpath as it is fornatted in Qshot - not the way it is passed
	# remainder of path is retured lowercase.
	path = normpath(path)
	path_simplified = _simplify_path(path)
	project, is_unc = _resolve_project(path, return_is_unc=True)

	data = {'project': project, 'is_unc': is_unc}
	def _get_remain(start):
		# This is the tricky part: We use a lower case version of the path for matching,
		# but we want to return with the original case for the none-projectdir part of the path
		#	path_simplified.split(path_unc_simplified+'/')[-1]
		if path_simplified == start:
			return ''
		_, remain_simplified = path_simplified.split(start)
		end_length = len(remain_simplified)
		remain = path[-(end_length-1):]
		return remain

	if is_unc:
		data['root'] = Path(project.path_unc)
		rootdir_simplified = _simplify_path(project.path_unc)

		if path_simplified.startswith(rootdir_simplified):
			data['remain'] = _get_remain(rootdir_simplified)
		elif path.startswith(project.path_unc):
			data['remain'] = _get_remain(project.path_unc)
	else:
		data['root'] = Path(project.path_root)
		path_root_simplified = _simplify_path(project.path_root)

		if path_simplified.startswith(path_root_simplified):
			data['remain'] = _get_remain(path_root_simplified)

	if 'remain' not in data:
		raise ResolveError('Failed to split path on projectdir')
	elif return_data:
		return data
	else:
		return data['root'], data['remain']

def _test_split_projectdir():
	split_projectdir(r"N:\kardemommeby\feature\output\cache_anim\q007.0\shots\q007.0_s003.0\v001\preview\q007.0_s003.0_cache_anim_v001.03021.png") \
		== ('N:/kardemommeby/feature',
			'output/cache_anim/q007.0/shots/q007.0_s003.0/v001/preview/q007.0_s003.0_cache_anim_v001.03021.png')

	assert split_projectdir(r'\\storage\heltsuper\feature/foo') \
		   == ('//storage.qvisten.no/heltsuper/feature', 'foo')
	assert split_projectdir(r'\\storage.qvisten.no\heltsuper\feature/fOo') \
		   == ('//storage.qvisten.no/heltsuper/feature', 'fOo')

	assert split_projectdir(r'N:\2020_knutsen2\\Assets/fooBar') \
		   == ('N:/2020_knutsen2', 'Assets/fooBar')
	assert split_projectdir(r'Q:\hunderfossen\2021_dragonride/foo') \
		   == ('Q:/hunderfossen/2021_dragonride', 'foo')
	assert split_projectdir(r'K:\aukrust\2020_accellerator/output/foo') \
		   == ('K:/aukrust/2020_accellerator', 'output/foo')
	assert split_projectdir('P:/creative_outpost/2020_for_our_air') \
		   == ('P:/creative_outpost/2020_for_our_air', '')
	assert split_projectdir('P:/wiseguy/2020_partnertrailer/asset') \
		   == ('P:/wiseguy/2020_partnertrailer', 'asset')
	assert split_projectdir(r'k:\aukrust\2021_TIDENDE/asset') \
		   == ('K:/aukrust/2021_tidende', 'asset')
	assert split_projectdir(r'K:\aukrust\2021_tidende/') \
		   == ('K:/aukrust/2021_tidende', '')
	assert split_projectdir(r'\\stOrage.qviSten.NO/kutoppen3\\feature///\\\/') \
		   == ('//storage/kutoppen3/feature', '')

	# and NOW the tricky part
	assert split_projectdir(r'k:\aukrUst\/2021_TIDENDE/asset/caseSensitivitySucks.ma') \
		   == ('K:/aukrust/2021_tidende', 'asset/caseSensitivitySucks.ma')
	assert split_projectdir(r'\\storage.qvisten.no/kutoppen3\\feature\output\layout'
							r'\q001.5\shots\q001.5_s001.0\Bolle-v001\preview') \
		   == ('//storage/kutoppen3/feature',
			   'output/layout/q001.5/shots/q001.5_s001.0/Bolle-v001/preview')

if __name__=='__main__':
	_test_split_projectdir()


REGEX_SHOTNAME = r'^q\d{3}\.\d\_s\d{3,4}\.\d\w{0,1}$'

def get_shotname(path, error_level='strict'):
	"""
	This is pretty rough. Will be improved. ::

        _resolve_shotname('q901.1_s005.0b')
        'q901.1_s005.0b'
        _resolve_shotname('q901.1_s005.0_ballebolle')
        'q901.1_s005.0'
        _resolve_shotname('N:/movies/q901.1_s005.0_ballebolle.mov')
        'q901.1_s005.0'

	"""
	path = normpath(path)
	tokens = path.split('/')
	tokens.reverse()
	for token in tokens:
		# Only accept folders that contain a shot name and nothing more
		# uckit, deal with the rest later
		if token.startswith('q'):
			token = '_'.join(token.replace(' ', '_').replace('-', '_').split('_')[:2])
			if re.match(REGEX_SHOTNAME, token):
				return token
	_handle_error("Failed to extract shot name from path '%s'" % path, error_level)
	return ''
_get_shotname = get_shotname

if __name__=='__main__':
	_get_shotname('q901.1_s005.0b')
	_get_shotname('q901.1_s005.0_ballebolle')
	_get_shotname('N:/movies/q901.1_s005.0_ballebolle.mov')


###REGEX_VERSION_NUMBER_AFTER_HYPHEN = r'(?<=-)v\d{3}'
###REGEX_VERSION_NUMBER_BEFORE_SLASH = r'v\d{3}(?=/)'
###REGEX_VERSION_NUMBER_AFTER_SLASH = r'Kyrre is a really stupid name - but Gyrd is even worse'

REGEX_VERSION_NUMBER = r'v\d{3}'
if __name__=='__main__':
	# Spewcial thanks to Dyrkorn
	print(re.search(REGEX_VERSION_NUMBER, 'foo/v001/').group(0))
	print(re.search(REGEX_VERSION_NUMBER, 'foo/v001/').group(0))
	print(re.search(REGEX_VERSION_NUMBER, 'foo/barf-v001/').group(0))

def is_versionnumber(text): # i hate regex
	return re.search(REGEX_VERSION_NUMBER, text) is not None

def get_versiondata(path):
	"""
	TODO: purged versions
	\\qfile01\storage\purgatory\heltsuper\feature\output\preview\q103.0\shots\q103.0_s004.0\bg-v001

	TODO: Resolve movs
	"""
	path = normpath(path)
	projectsplit = split_projectdir(path, return_data=True)
	data = projectsplit.copy()

	tokens = data['remain'].split('/')
	if len(tokens) < 6:
		raise ResolveError('Incomplete version path')
	data.pop('remain')

	_outputdir, data['step'], data['seq'], _shotsdir, data['shot'] = tokens[0:5]

	# the first part of each output path is easy to parse
	#'N:/kutoppen3/feature/output/cache_anim/q027.0/shots/q027.0_s002.0/
	# root                / ... / step      / seq  / ... / shot

	# But then there's a lot of variation in the last part of the path - even with the same step!
	# ...shots\q005.3_s002.0\v001\preview
	# ...shots\q005.3_s002.0\main\v001\preview

	# I guess this part could use a refactor with lots of nifty regex'es,
	# but I have enough problems already
	if '-v' in tokens[5]:
		data['version_number'] = tokens[5].split('-')[-1] # need a regex here
		data['layer'] = tokens[5].split('-')[0]
		data['tail'] = '/'.join(tokens[6:])
	elif tokens[5].startswith('v') and is_versionnumber(tokens[5].split('-')[0]):
		if '-' in tokens[5]:
			data['layer'], data['version_number'] = tokens[5].split('-')
		else:
			data['version_number'] = tokens[5]
		data['tail'] = '/'.join(tokens[6:])
	else:
		# layer/v001 type path
		if len(tokens) < 7:
			raise ResolveError('Incomplete version path')
		if is_versionnumber(tokens[6]):
			data['layer'] = tokens[5]
			data['version_number'] = tokens[6]
			data['tail'] = '/'.join(tokens[7:])
		else:
			raise ResolveError('Something didnt work')

	if 'layer' not in data:
		# we have some versions from 2016 and older where layer='main', but all newer
		# ones default to 'main'
		data['layer'] = 'main'

	#print(', '.join([data[k] for k in ('root', 'step', 'seq', 'shot', 'layer', 'version_number')]))
	#print(path)
	#print('{root:>30} / {step:>10} / {seq} / {shot} / {layer:<5}- {version_number}\n'.format(**data))
	return data



def _test_versiondata():
	def _do_test(path, **expect):
		data = get_versiondata(path)
		for k, v in expect.items():
			if k=='projectname':
				assert data['project'].code == v
			else:
				if data[k] != v:
					raise AssertionError(r"%s: Expected '%s, got '%s' (%s)"
										 % (k, v, data[k], path))

	_do_test(r'\\storage\kutoppen3\feature\output\preview\q002.0\shots\q002.0_s002.0\main-v003',
			 projectname='kutoppen3', step='preview', seq='q002.0', shot='q002.0_s002.0', layer='main', version_number='v003')

	_do_test(r'N:\kutoppen3\feature\output\layout\q001.5\shots\q001.5_s001.0\v001\preview',
			 projectname='kutoppen3', step='layout', seq='q001.5', shot='q001.5_s001.0', layer='main', version_number='v001')

	_do_test(r'\\storage\kutoppen3\\feature\output\layout\q001.5\shots\q001.5_s001.0\bolle-v001\preview',
			 step='layout', seq='q001.5', shot='q001.5_s001.0', layer='bolle', version_number='v001')

	_do_test(r'\\storage\kutoppen3\\feature\output\layout\q001.5\shots\q001.5_s001.0\balle/v123\preview',
			 step='layout', seq='q001.5', shot='q001.5_s001.0', layer='balle', version_number='v123')

	try:
		get_versiondata(r'\\storage.qvisten.no/kutoppen3\\feature\output\layout\q001.5\shots\q001.5_s001.0')
	except ResolveError as err:
		assert str(err)=='Incomplete version path'
	try:
		get_versiondata(r'\\storage.qvisten.no/kutoppen3\\feature\output\layout\q001.5\shots\q001.5_s001.0')
	except ResolveError as err:
		assert str(err)=='Incomplete version path'

	#				step='layout', seq='q001.5', shot='q001.5_s001.0', layer='balle', version_number='v123')
	_do_test(r'\\storage.qvisten.no/kutoppen3\\\feature\output\preview\q901\shots\q901_s003\bikkjeburger-v123',
			 projectname='kutoppen3', step='preview', seq='q901', shot='q901_s003', layer='bikkjeburger', version_number='v123')

	_do_test(r'N:\heltsuper\feature\output\render\q046.0\shots\q046.0_s004.0\bg-v003',
			 layer='bg', version_number='v003')
	_do_test(r'n:\heltsuper\feature\output\render\q118.0\shots\q118.0_s007.0\crackedHammer/v003',
			 layer='crackedHammer', version_number='v003')
	_do_test(r'N:\heltsuper\feature\output\block\q005.3\shots\q005.3_s001.0\v666',
			 layer='main', version_number='v666')


	_do_test(r"N:\heltsuper\feature\output\anim\q005.3\shots\q005.3_s001.0\v001\preview\q005.3_s001.0_anim_v001.01003.jpg",
			 step='anim', shot='q005.3_s001.0', version_number='v001')

	# inconsistent cache_anim paths on HeltSuper!
	_do_test(r'N:\heltsuper\feature\output\cache_anim\q005.3\shots\q005.3_s002.0\v001\preview',
			 step='cache_anim', shot='q005.3_s002.0', layer='main', version_number='v001')
	_do_test(r'N:\heltsuper\feature\output\cache_anim\q005.3\shots\q005.3_s002.0\main\v001\preview',
			 step='cache_anim', shot='q005.3_s002.0', layer='main', version_number='v001')

	_do_test(r"N:\kardemommeby\feature\output\cache_anim\q007.0\shots\q007.0_s003.0\v001\preview\q007.0_s003.0_cache_anim_v001.03021.png",
			 step='cache_anim', shot='q007.0_s003.0', layer='main', version_number='v001',
			 tail='preview/q007.0_s003.0_cache_anim_v001.03021.png')
	_do_test(r'\\storage\kutoppen3\feature\output\cache_anim\q027.0\shots\q027.0_s002.0\main\v001\preview',
			 step='cache_anim', shot='q027.0_s002.0', layer='main', version_number='v001',
			 tail='preview')

def resolve_version(path, **swallow):
	"""
	Given a path to a version folder, returns the matching SqlAlchemy record

	ToDo: Deal with duplicate versions! For now, just return the newest
	"""
	data = get_versiondata(path)
	from qshot.api import find
	versions = find('Version',
				   project_id = data['project'].id,
				   shotname = data['shot'],
				   step = data['step'],
				   layer = data['layer'])
	if not versions:
		print('FAIL', path)
	elif len(versions)>1:
		print('MULTI', path)
	elif not versions:
		print('FITTE')

def _test_versiondata():
	# ToDo: Some proper unit tests with SqLite. These tests use the actual
	# database as of August 2022, and will eventually start failing when we
	# archive projects to different servers

	def _do_test(path, **expect):
		data = get_versiondata(path)
		for k, v in expect.items():
			if k=='projectname':
				assert data['project'].code == v
			else:
				if data[k] != v:
					raise AssertionError(r"%s: Expected '%s, got '%s' (%s)"
										 % (k, v, data[k], path))

	resolve_version(r'\\storage\kutoppen3\feature\output\preview\q002.0\shots\q002.0_s002.0\main-v003',
			 projectname='kutoppen3', step='preview', seq='q002.0', shot='q002.0_s002.0', layer='main', version_number='v003')

	resolve_version(r'N:\kutoppen3\feature\output\layout\q001.5\shots\q001.5_s001.0\v001\preview',
			 projectname='kutoppen3', step='layout', seq='q001.5', shot='q001.5_s001.0', layer='main', version_number='v001')

	assert resolve_version(r'\\storage\kutoppen3\\feature\output\layout\q001.5\shots\q001.5_s001.0\bolle-v001\preview') is None
	assert resolve_version(r'\\storage\kutoppen3\\feature\output\layout\q001.5\shots\q001.5_s001.0\balle/v123\preview') is None


	resolve_version(r'N:\heltsuper\feature\output\render\q046.0\shots\q046.0_s004.0\bg-v003',
			 layer='bg', version_number='v003')
	resolve_version(r'n:\heltsuper\feature\output\render\q118.0\shots\q118.0_s007.0\crackedHammer/v003',
			 layer='crackedHammer', version_number='v003')
	resolve_version(r'N:\heltsuper\feature\output\block\q005.3\shots\q005.3_s001.0\v666',
			 layer='main', version_number='v666')


	resolve_version(r"N:\heltsuper\feature\output\anim\q005.3\shots\q005.3_s001.0\v001\preview\q005.3_s001.0_anim_v001.01003.jpg",
			 step='anim', shot='q005.3_s001.0', version_number='v001')

	# inconsistent cache_anim paths on HeltSuper!
	resolve_version(r'N:\heltsuper\feature\output\cache_anim\q005.3\shots\q005.3_s002.0\v001\preview',
					step='cache_anim', shot='q005.3_s002.0', layer='main', version_number='v001')
	resolve_version(r'N:\heltsuper\feature\output\cache_anim\q005.3\shots\q005.3_s002.0\main\v001\preview',
					step='cache_anim', shot='q005.3_s002.0', layer='main', version_number='v001')

	resolve_version(r"N:\kardemommeby\feature\output\cache_anim\q007.0\shots\q007.0_s003.0\v001\preview\q007.0_s003.0_cache_anim_v001.03021.png",
					step='cache_anim', shot='q007.0_s003.0', layer='main', version_number='v001',
					tail='preview/q007.0_s003.0_cache_anim_v001.03021.png')
	resolve_version(r'\\storage\kutoppen3\feature\output\cache_anim\q027.0\shots\q027.0_s002.0\main\v001\preview',
					step='cache_anim', shot='q027.0_s002.0', layer='main', version_number='v001',
					tail='preview')

if __name__=='__main__':
	_test_versiondata()