from __future__ import print_function

import os, sys
import re
import warnings
import ntpath
import qshot
from qshot import Path

if __name__=='__main__':
	sys.path.insert(0, '..')
	from resolve import project
	project._test_resolve_project()
	project._test_split_projectdir()
	sys.exit(1)

import qshot.lib.qtemplates as qtp
from .helpers import ResolvePathError, simplify_path

def resolve_project(path, entity=False, sqlalchemy=False, return_is_unc=False):
	if isinstance(path, (list, tuple)):
		return [resolve_project(p, entity, sqlalchemy, return_is_unc) for p in path]
	from qshot.api import find_one, ProjectCache2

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

	found_projectdir_entry = [project for projectdir, project in by_projectdir.items()
							 if path.startswith(projectdir)]
	found_uncpath_entry = [project for uncpath, project in by_uncpath.items()
						   if path.startswith(uncpath)]

	if len(found_projectdir_entry)==1:
		project, is_unc = found_projectdir_entry[0], False
	elif len(found_uncpath_entry)==1:
		project, is_unc = found_uncpath_entry[0], True
	else:
		raise ResolvePathError('Could not resolve project from path %s' % path)

	if entity:
		project = find_one('Project', id=project['id'])
	elif sqlalchemy:
		from qshot.sql.model import Project
		project = Project.find_one(Project.id==project['id'])


	if return_is_unc:
		return project, is_unc
	else:
		return project
_resolve_project = resolve_project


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