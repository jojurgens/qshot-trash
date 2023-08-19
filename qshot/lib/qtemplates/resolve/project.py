from __future__ import print_function

import os, sys

if __name__=='__main__':
	"""
	# When running this module directly, run unittests for it and exit
	import sys
	folders = __file__.replace('\\', '/').split('/')
	testdir = '/'.join(folders[:-3]) + '/tests'
	sys.path.append(testdir)
	import unittest
	import test_resolve # type: ignore
	suite = unittest.TestLoader().loadTestsFromTestCase(test_resolve.TestResolveProject)
	unittest.TextTestRunner(verbosity=1).run(suite)
	sys.exit(1)"""

	from qshot.lib.qtemplates.resolve import project # type: ignore
	project._test_resolve_project()
	project._test_split_projectdir()
	sys.exit(1)

from .helpers import normpath, simplify_path
from ..exceptions import ResolvePathError

def resolve_project(path, entity=False, sqlalchemy=False, return_is_unc=False):
	if isinstance(path, (list, tuple)):
		return [resolve_project(p, entity, sqlalchemy, return_is_unc) for p in path]
	from qshot.api import find_one, ProjectCache2, ProjectEntity # type: ignore

	# We use only lowercase for matching, and remove domain name from unc paths,
	# since its use is rather inconsistent.
	# ToDo: We curently return the project's original path_root/pathunc instead,
	#       of what was provided to this function, but maybe we should return the
	#       same as what was provided
	path = simplify_path(path)

	if 'rendertemp' in path or 'temp-storage' in path:
		# Ugly hack no 381761
		if 'rendertemp' in path:
			projectname = path.split('rendertemp/')[1].split('/')[0]
		else:
			projectname = path.split('temp-storage/')[1].split('/')[0]

		if entity:
			project = find_one('Project', code=projectname)
		elif sqlalchemy:
			from qshot.sql.model import Project
			project = Project.find_one(Project.code==projectname)
		else:
			project = ProjectCache2.get(projectname)
		if return_is_unc:
			return project, True
		else:
			return project

	# Fetch ALL projects from database in order to find a matching path_root
	# or path_unc. I've tried a million ways over the years to make this
	# function completely abstract, but there's simply too much variation in
	# project root paths, so this is the one place where we HAVE to hit the
	# database. It's pretty darn fast though (with direct db connection - how
	# it will work with QApi remains to be seen) and uses api.ProjectCache,
	# which only hits the database the first time it is instanced
	by_projectdir, by_uncpath = {}, {}

	for pth, prj in ProjectCache2.by_projectdir().items():
		pth = simplify_path(pth)
		by_projectdir[pth] = prj

	for pth, prj in ProjectCache2.by_pathunc().items():
		pth = simplify_path(pth)
		by_uncpath[pth] = prj

	found_projectdir_entry = [
		project for projectdir, project in by_projectdir.items()
		if path.startswith(projectdir)
	]
	found_uncpath_entry = [
		project for uncpath, project in by_uncpath.items()
		if uncpath in path
	]

	if len(found_projectdir_entry) == 1:
		project, is_unc = found_projectdir_entry[0], False
	elif len(found_uncpath_entry) == 1:
		project, is_unc = found_uncpath_entry[0], True
	else:
		raise ResolvePathError('Could not resolve project from path %s' % path)

	if entity:
		if not isinstance(project, ProjectEntity):
			project = find_one('Project', id=project['id'], map_entity=True)
	elif sqlalchemy:
		from qshot.sql.model import Project
		project = Project.find_one(Project.id==project['id'])


	if return_is_unc:
		return project, is_unc
	else:
		return project
_resolve_project = resolve_project


def _split_projectdir(path):
	r"""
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

	from qshot import Path

	# FIXME:
	# This returns projectdir/uncpath as it is fornatted in Qshot - not the way it is passed.
	# The remainder of the path is returned lowercase.
	path = normpath(path)
	path_simplified = simplify_path(path)
	if 'rendertemp' in path or 'temp-storage' in path:
		# _ugly_assetsim_hack()
		try:
			splat = Path(path).splitall(windows=True) # type: ignore
		except:
			# Linux fix not avauilable on qshot-master yet
			splat = Path(path).splitall()
		if splat[2]=='output':
			# Different behaviour on Python 3.10? We keep getting different
			# results with QApi
			data = {
				'root': Path(*splat[:2]),
				'remain': '/'.join(splat[2:])
			}
		else:
			data = {
				'root': Path(*splat[:3]),
				'remain': '/'.join(splat[3:])
			}
		data['project'], data['is_unc'] = resolve_project(path, return_is_unc=True) # type: ignore
	else:
		project, is_unc = resolve_project(path, return_is_unc=True) # type: ignore
		path_root = project.path_root # type: ignore
		path_unc = project.path_unc # type: ignore

		data = {'project': project, 'is_unc': is_unc}

		if is_unc:
			data['root'] = Path(path_unc)
			rootdir_simplified = simplify_path(path_unc)

			if path_simplified.startswith(rootdir_simplified):
				data['remain'] = _split_projectdir_get_remain(path, path_simplified, rootdir_simplified)
			elif path.startswith(path_unc):
				data['remain'] = _split_projectdir_get_remain(path, path_simplified, rootdir_simplified)
		else:
			data['root'] = Path(path_root)
			rootdir_simplified = simplify_path(path_root)

			if path_simplified.startswith(rootdir_simplified):
				data['remain'] = _split_projectdir_get_remain(path, path_simplified, rootdir_simplified)

	if 'remain' not in data:
		raise ResolvePathError('Failed to split path on projectdir')
	return data

def split_projectdir(path):
	data = _split_projectdir(path)
	return data['root'], data['remain']


def _split_projectdir_get_remain(path, path_simplified, rootdir_simplified):
	# This is the tricky part: We use a lower case version of the path for matching,
	# but we want to return with the original case for the none-projectdir part of the path
	#	path_simplified.split(path_unc_simplified+'/')[-1]
	if path_simplified == rootdir_simplified:
		return ''
	_, remain_simplified = path_simplified.split(rootdir_simplified)
	end_length = len(remain_simplified)
	remain = path[-(end_length-1):]
	return remain


def _test_resolve_project():
	assert _resolve_project('/storage01.qvisten.no/feature/2021_heltsuper/feature/output'
							'/cache_anim/q901.0/shots/q901.0_s004.0/main/v001/cache') \
		   .code == 'heltsuper'
	assert _resolve_project('/storage01/feature/2021_heltsuper/feature/output'
							'/cache_anim/q901.0/shots/q901.0_s002.0/main/v001/preview') \
		   .code == 'heltsuper'
	assert _resolve_project('N:/heltsuper/feature/asset')                   .code == 'heltsuper'
	assert _resolve_project(r'\\storage01.qvisten.no\feature\2021_heltsuper\feature') .code == 'heltsuper'
	assert _resolve_project(r'\\storage01\feature/2021_heltsuper\feature')            .code == 'heltsuper'
	assert _resolve_project(r'N:\2020_knutsen2\asset')                      .code == 'knutsen2'
	assert _resolve_project(r'Q:\hunderfossen\2021_dragonride')             .code == 'dragonride'
	assert _resolve_project(r'K:\aukrust\2020_accellerator')                .code == 'accellerator'
	assert _resolve_project('P:/wiseguy/2020_partnertrailer')               .code == '2020_partnertrailer'
	assert _resolve_project('K:/aukrust/2021_tidende')                      .code == '2021_tidende'

	assert _resolve_project('//STORAGE01/feature/2020_kutoppen2')           .code == 'kutoppen2'
	assert _resolve_project('//STORAGE01.QVISTEN.no/feature/2020_kutoppen2').code == 'kutoppen2'

	multipaths = _resolve_project(['K:/aukrust/2021_tidende',
								   '//STORAGE01.QVISTEN.no/feature/2020_kutoppen2'])
	assert [pr.code for pr in multipaths] == ['2021_tidende', 'kutoppen2']

	prj_api = _resolve_project('N:/heltsuper/feature/', entity=True)
	prj_sqa = _resolve_project('N:/heltsuper/feature/', sqlalchemy=True)

	assert str(prj_api).startswith('<ProjectEntity')
	assert str(prj_sqa).startswith('Project(')


def _test_split_projectdir():
	split_projectdir(r"N:\kardemommeby\feature\output\cache_anim\q007.0\shots\q007.0_s003.0\v001\preview\q007.0_s003.0_cache_anim_v001.03021.png") \
		== ('N:/kardemommeby/feature',
			'output/cache_anim/q007.0/shots/q007.0_s003.0/v001/preview/q007.0_s003.0_cache_anim_v001.03021.png')

	assert split_projectdir(r'\\storage01\feature/2021_heltsuper\feature/foo') \
		   == ('//storage01.qvisten.no/feature/2021_heltsuper/feature', 'foo')
	assert split_projectdir(r'\\storage01.qvisten.no\feature/2021_heltsuper\feature/fOo') \
		   == ('//storage01.qvisten.no/feature/2021_heltsuper/feature', 'fOo')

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
	assert split_projectdir(r'\\stOrage.qviSten.NO/film/kutoppen3\\feature///\\\/') \
		   == ('//storage.qvisten.no/film/kutoppen3/feature', '')

	# and NOW the tricky part
	assert split_projectdir(r'k:\aukrUst\/2021_TIDENDE/asset/caseSensitivitySucks.ma') \
		   == ('K:/aukrust/2021_tidende', 'asset/caseSensitivitySucks.ma')
	assert split_projectdir(r'\\storage.qvisten.no/film/kutoppen3\\feature\output\layout'
							r'\q001.5\shots\q001.5_s001.0\Bolle-v001\preview') \
		   == ('//storage.qvisten.no/film/kutoppen3/feature',
			   'output/layout/q001.5/shots/q001.5_s001.0/Bolle-v001/preview')

	# hm, passing ONLY projectdir as unc without domain, and getting
	# correct unc root back WITH domain
	assert split_projectdir(r'\\stOrage/film/kutoppen3\\feature///\\\/') \
		   == ('//storage.qvisten.no/film/kutoppen3/feature', '')

if __name__=='__main__':
	# see top of file
	pass