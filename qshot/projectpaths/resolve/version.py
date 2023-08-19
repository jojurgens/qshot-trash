from __future__ import print_function

import os
import re
import warnings
import ntpath
import posixpath
import qshot
from qshot import Path

if __name__=='__main__':
	import sys
	sys.path.insert(0, '..')
	from resolve import version

	#//storage.qvisten.no/heltsuper/feature/output/cache_anim/q901.0/shots/q901.0_s002.0/main/v001/cache/ cache.qcache
	#//storage01.qvisten.no/rendertemp/heltsuper/output/groomdata/q901.0/shots/q901.0_s002.0/v001/cache
	version._ugly_assetsim_hack()
	version._test_versiondata()
	version._test_resolve_version()
	print('All tests passed')
	sys.exit(1)

def _ugly_assetsim_hack():
	#/storage01.qvisten.no/rendertemp/heltsuper/output/groomdata/q901.0/shots/q901.0_s002.0/v001/cache
	v = resolve_version('//qfile01.qvisten.no/temp-storage/heltsuper/output/'
						'assetsim/q901.0/shots/q901.0_s003.0/main/v001/cache/assetsim.usda')





	v = resolve_version(r'N:\spermageddon\feature\output\assetsim\q018.0\shots'
						r'\q018.0_s002.0\main\v001\preview')
	assert v.code == 'q018.0_s002.0_cache_anim_v001'

##	v = resolve_version('/storage01.qvisten.no/rendertemp/heltsuper/output/'
##						'groomdata/q901.0/shots/q901.0_s002.0/v001/cache')
##	assert v.code == 'q901.0_s002.0_cache_anim_v001'

##	v = resolve_version('storage01/rendertemp/heltsuper/output/groomdata'
##						'/q901.0/shots/q901.0_s004.0/v001/cache')
##	assert v.code == 'q901.0_s004.0_cache_anim_v001'
##
##	v = resolve_version('//storage.qvisten.no/heltsuper/feature/output/'
##						'cache_anim/q901.0/shots/q901.0_s002.0/main/v001/cache')
##	assert v.code == 'q901.0_s002.0_cache_anim_v001'

import qshot.lib.qtemplates as qtp
from .helpers import ResolvePathError
from .project import split_projectdir

REGEX_VERSION_NUMBER = r'v\d{3}' # Special thanks to Dyrkorn
if __name__=='__main__':
	assert re.search(REGEX_VERSION_NUMBER, 'foo/v001/').group(0)      == 'v001'
	assert re.search(REGEX_VERSION_NUMBER, 'foo/v001/').group(0)      == 'v001'
	assert re.search(REGEX_VERSION_NUMBER, 'foo/barf-v001/').group(0) == 'v001'

def is_versionnumber(text): # i hate regex
	return re.search(REGEX_VERSION_NUMBER, text) is not None

def get_versiondata(path):
	"""
	TODO: purged versions
	\\qfile01\storage\purgatory\heltsuper\feature\output\preview\q103.0\shots\q103.0_s004.0\bg-v001

	TODO: Resolve movs

	TODO: rendertemp - currently just an ugly hack
	'storage01/rendertemp/heltsuper/output/groomdata/q901.0/shots/q901.0_s004.0/v001/cache'
	"""
	# ERRORS:
	# 'N:/kardemommeby/feature/output/plate/q002-0_s001-0/q002-0_s001-0_Elements_FG'
	if isinstance(path, (list, tuple)):
		return [get_versiondata(p) for p in path]

	path = qtp.normpath(path)
	projectsplit = split_projectdir(path, return_data=True)
	data = projectsplit.copy()

	tokens = data['remain'].split('/')
	if len(tokens) < 6:
		raise ResolvePathError('Incomplete version path: %s' % path)
	data.pop('remain')

	_outputdir, data['step'], data['seq'], _shotsdir, data['shot'] = tokens[0:5]
	if data['step'] in ('groomdata', 'assetsim'):
		# Ugly assetsim resolve
		data['step'] = 'cache_anim'

	# the first part of each output path is easy to parse
	#'N:/kutoppen3/feature/output/cache_anim/q027.0/shots/q027.0_s002.0/
	# root                / ... / step      / seq  / ... / shot

	# But then there's a lot of variation in the last part of the path - even with the same step
	# ...shots\q005.3_s002.0\v001\preview
	# ...shots\q005.3_s002.0\main\v001\preview

	# I guess this part could use a refactor with lots of nifty regex'es,
	# but I have enough problems already
	# ['groomdata', 'q901.0', 'shots', 'q901.0_s002.0', 'v001', 'cache']"
	# some strange bug when running in qapi:
	#if tokens[0]=='groomdata':
	#	tok
	_tokens5 = tokens[5]
	_len_tokens = len(tokens)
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
			raise ResolvePathError('Incomplete version path')
		if is_versionnumber(tokens[6]):
			data['layer'] = tokens[5]
			data['version_number'] = tokens[6]
			data['tail'] = '/'.join(tokens[7:])
		else:
			raise ResolvePathError('Something didnt work')

	if 'layer' not in data:
		# we have some versions from 2016 and older where layer='main', but all newer
		# ones default to 'main'
		data['layer'] = 'main'

	#print(', '.join([data[k] for k in ('root', 'step', 'seq', 'shot', 'layer', 'version_number')]))
	#print(path)
	#print('{root:>30} / {step:>10} / {seq} / {shot} / {layer:<5}- {version_number}\n'.format(**data))
	return data


def resolve_version(path, sqlalchemy=False, **swallow):
	"""
	Given a path to a version folder, returns the matching api.Entity -
	or SqlAlchemy record if ``sqlalchemy`` is True.

	ToDo: Deal with duplicate versions! For now, just return the newest
	"""
	if isinstance(path, (list, tuple)):
		return [resolve_version(p, sqlalchemy) for p in path]

	data = get_versiondata(path)
	args = {
		'project_id': data['project'].id,
		'shotname': data['shot'],
		'step': data['step'],
		'layer': data['layer']
	}
	if sqlalchemy:
		from qshot.sql.model import Version
		versions = Version.find_by(**args)
	else:
		from qshot.api import find
		versions = find('Version', **args)
		versions.execute()

	if not versions:
		return
	elif len(versions)>1:
		print('WARNING: Multiple identical versions exist. Returning the newest')
		versions = sorted(versions, key=lambda x: x.newest)
		return versions[-1]
	else:
		return versions[0]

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

	_do_test(r'\\storage\film\kutoppen3\feature\output\preview\q002.0\shots\q002.0_s002.0\main-v003',
			 projectname='kutoppen3', step='preview', seq='q002.0', shot='q002.0_s002.0', layer='main', version_number='v003')

	_do_test(r'N:\kutoppen3\feature\output\layout\q001.5\shots\q001.5_s001.0\v001\preview',
			 projectname='kutoppen3', step='layout', seq='q001.5', shot='q001.5_s001.0', layer='main', version_number='v001')

	_do_test(r'\\storage\film\kutoppen3\\feature\output\layout\q001.5\shots\q001.5_s001.0\bolle-v001\preview',
			 step='layout', seq='q001.5', shot='q001.5_s001.0', layer='bolle', version_number='v001')

	_do_test(r'\\storage\film\kutoppen3\\feature\output\layout\q001.5\shots\q001.5_s001.0\balle/v123\preview',
			 step='layout', seq='q001.5', shot='q001.5_s001.0', layer='balle', version_number='v123')

	try:
		get_versiondata(r'\\storage.qvisten.no/film/kutoppen3\\feature\output\layout\q001.5\shots\q001.5_s001.0')
	except ResolvePathError as err:
		assert str(err).startswith('Incomplete version path')
	try:
		get_versiondata(r'\\storage.qvisten.no/film/kutoppen3\\feature\output\layout\q001.5\shots\q001.5_s001.0')
	except ResolvePathError as err:
		assert str(err).startswith('Incomplete version path')

	_do_test(r'\\storage.qvisten.no/film/kutoppen3\\\feature\output\preview\q901\shots\q901_s003\bikkjeburger-v123',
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
	_do_test(r'\\storage\film\kutoppen3\feature\output\cache_anim\q027.0\shots\q027.0_s002.0\main\v001\preview',
			 step='cache_anim', shot='q027.0_s002.0', layer='main', version_number='v001',
			 tail='preview')

	multipaths = get_versiondata([r'N:\heltsuper\feature\output\cache_anim\q005.3\shots\q005.3_s002.0\v001\preview',
								  r"N:\kardemommeby\feature\output\cache_anim\q007.0\shots\q007.0_s003.0\v001"])
	assert [x['shot'] for x in multipaths] == ['q005.3_s002.0', 'q007.0_s003.0']

def _test_resolve_version():
	# ToDo: Some proper unit tests with SqLite. These tests use the actual
	# database as of August 2022, and will eventually start failing when we
	# archive projects to different servers

	vrs_api = resolve_version(r'\\storage\film\kutoppen3\feature\output\preview\q002.0\shots\q002.0_s002.0\main-v003')

	vrs_sqa = resolve_version(r'\\storage\film\kutoppen3\feature\output\preview\q002.0\shots\q002.0_s002.0\main-v003',
							  sqlalchemy=True)
	assert str(vrs_api).startswith('<VersionEntity')
	assert str(vrs_sqa).startswith('Version(')

	resolve_version(r'N:\kutoppen3\feature\output\layout\q001.5\shots\q001.5_s001.0\v001\preview',
			 projectname='kutoppen3', step='layout', seq='q001.5', shot='q001.5_s001.0', layer='main', version_number='v001')

	assert resolve_version(r'\\storage\film\kutoppen3\\feature\output\layout\q001.5\shots\q001.5_s001.0\bolle-v001\preview') is None
	assert resolve_version(r'\\storage\film\kutoppen3\\feature\output\layout\q001.5\shots\q001.5_s001.0\balle/v123\preview') is None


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
	resolve_version(r'\\storage\film\kutoppen3\feature\output\cache_anim\q027.0\shots\q027.0_s002.0\main\v001\preview',
					step='cache_anim', shot='q027.0_s002.0', layer='main', version_number='v001',
					tail='preview')

	multipaths = resolve_version([r"N:\heltsuper\feature\output\cache_anim\q005.3\shots\q005.3_s002.0\main\v001",
								  r'N:\kardemommeby\feature\output\cache_anim\q007.0\shots\q007.0_s003.0\v001\preview'])
	print([x.code for x in multipaths] )
	assert [x.code for x in multipaths] == ['q005.3_s002.0_cache_anim_v001',
											'q007.0_s003.0_cache_anim_v001']

if __name__=='__main__':
	# see top of file
	pass