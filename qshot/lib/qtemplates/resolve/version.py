from __future__ import print_function

import re

if __name__=='__main__':
	# When running this module directly, run unittests for it and exit
	
	#//storage.qvisten.no/heltsuper/feature/output/cache_anim/q901.0/shots/q901.0_s002.0/main/v001/cache/ cache.qcache
	#//storage01.qvisten.no/rendertemp/heltsuper/output/groomdata/q901.0/shots/q901.0_s002.0/v001/cache
	from qshot.lib.qtemplates.resolve import version
	version._ugly_assetsim_hack()
	version._test_versiondata()
	version._test_resolve_version()
	print('All tests passed')
	
	import sys
	folders = __file__.replace('\\', '/').split('/')
	testdir = '/'.join(folders[:-3]) + '/tests'
	sys.path.append(testdir)
	import unittest
	import test_resolve # type: ignore
	suite = unittest.TestLoader().loadTestsFromTestCase(test_resolve.TestResolveProject)
	unittest.TextTestRunner(verbosity=1).run(suite)
	
	sys.exit(1)


from ..exceptions import ResolvePathError
from .. import util
from .project import _split_projectdir

if False:
	from . import version_2023 as _resolve_version_new # avpid circular import

REGEX_VERSION_NUMBER = r'v\d{3}' # Special thanks to Dyrkorn
if __name__=='__main__':
	assert re.search(REGEX_VERSION_NUMBER, 'foo/v001/').group(0)      == 'v001' # type: ignore
	assert re.search(REGEX_VERSION_NUMBER, 'foo/v001/').group(0)      == 'v001' # type: ignore
	assert re.search(REGEX_VERSION_NUMBER, 'foo/barf-v001/').group(0) == 'v001' # type: ignore


def is_versionnumber(text): # i hate regex
	return re.search(REGEX_VERSION_NUMBER, text) is not None


def get_versiondata(path, check_compatibility=True):
	# type: (str, bool) -> _resolve_version_new.ResolvedVersionData
	r"""
	Exctracts various version data by parsing the path to a version and
	making some educaed guesses. This is a VERY hand crafted and hacky
	solution that works with most Qvisten version paths as of 2024, but will
	need to be kept up to date in the future. 
	"""
	#
	"""
	TODO: purged versions
	\\qfile01\storage\purgatory\heltsuper\feature\output\preview\q103.0\shots\q103.0_s004.0\bg-v001

	TODO: Resolve movs

	TODO: rendertemp - currently just an ugly hack
	'storage01/rendertemp/heltsuper/output/groomdata/q901.0/shots/q901.0_s004.0/v001/cache'
	"""

	if ('sabeltann2' in path or 'fullgass' in path) and check_compatibility:
		raise NotImplementedError('Use qtemplates.resolve.version_2023 for new projects')
	# ERRORS:
	# 'N:/kardemommeby/feature/output/plate/q002-0_s001-0/q002-0_s001-0_Elements_FG'
	if isinstance(path, (list, tuple)):
		return [get_versiondata(p) for p in path]

	path = util.normpath(path)
	projectsplit = _split_projectdir(path)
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


def resolve_version(path, sqlalchemy=False, data=None, **swallow):
	"""
	Given a path to a version folder, returns the matching api.Entity -
	or SqlAlchemy record if ``sqlalchemy`` is True.

	ToDo: Deal with duplicate versions! For now, just return the newest
	"""
	if isinstance(path, (list, tuple)):
		return [resolve_version(p, sqlalchemy) for p in path]

	if not data:
		data = get_versiondata(path) # type: dict # type: ignore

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
		versions = find('Version', **args) # type: ignore
		versions.execute()

	if not versions:
		return
	elif len(versions)>1:
		print('WARNING: Multiple identical versions exist. Returning the newest')
		versions = sorted(versions, key=lambda x: x.newest)
		return versions[-1]
	else:
		return versions[0]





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
