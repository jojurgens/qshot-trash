#!/usr/bin/python
# -*- coding: utf-8-*-

import time
# ------------------------------------------------------------------------------
# set sys.path
import os,sys,imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

from qshot import Path
import qshot.sql.helpers as sqh
import qshot.sql.model as m
import qshot.sql.events
import qshot.api as api

##SKIP_PROJECTS = SELECT COUNT(projectname), projectname FROM task GROUP BY projectname
SKIP_PROJECTS = ()
##('pelle2 solan knerten_02 knerten_03 big_buck_bunny dmt assetlib_demo '
##                 'hakkebakke_pilot '
##                 'pelle2_animatic1 stratos_madcon fjordland_alver coop_bygg_truck '
##                 'coop_bygg_container kongsberg hunderfossen_felleskjopet hydro_seeds '
##                 'jotun matrevolusjon elkjop_2010_jul pombar_2010_watermonster').split(' ')

TIMING = {}

def timing(func):
	def wrapper(*args, **kwargs):
		name = str(func).split(' ')[1]
		tm = time.time()
		result = func(*args, **kwargs)
		TIMING[(name, args)] = round(time.time()-tm, 3)
		print '%s: %s seconds' % (name, round(time.time()-tm, 3))
		return result
	return wrapper


@timing
def cleanup_project_paths():
	def _print(what, key, project, path):
		try:
			print ' '.join([what, key, project.code, path])
		except:
			print ' '.join([what, key, str(project.id)])

	projects = m.Project.find()
	for pr in projects:
##		if pr.path_online:
##			pr.path_offline = pr.path_online
##			pr.path_online = None
##		pr.path_offline_exists = pr.path_online_exists
##		pr.path_online_exists = None
##		continue

		for key in ('root',):#'movie', 'online', 'offline', 'root'):
			path = pr['path_'+key]
			if path and path.startswith('//'):
				pr['path_'+key] = path.replace('/','\\')
			path = Path(path)

			if path in (None, '', '.'):
				#_print('nada',key,pr, path)
				if pr['path_'+key+'_exists'] is not None:
					_print('nada',key,pr, path)
					pr['path_'+key+'_exists'] = None

			elif path.exists():
				if not pr['path_'+key+'_exists']:
					_print('exists',key,pr, path)
					pr['path_'+key+'_exists'] = True
			else:
				if pr['path_'+key+'_exists'] is not False:
					_print('missing',key,pr, path)
					pr['path_'+key+'_exists'] = False
	m.Project.commit()


def check_version_exists(projectname, **kwargs):
	versions = api.find('Version', projectname=projectname)
	v = versions[0]
	v.path()

def set_shot_thumbnail(projectname, **kwargs):
	def equals(a,b):
		if a in (None,'',{}) and b in (None,'',{}):
			return True
		return a == b
	shots = api.find('Shot', projectname=projectname)
	shots.fetch_master_versions()
	for s in shots:
		if not s.version_latest:
			#print 'no version:', s
			continue
		s_thumb = s.thumbnail
		v_thumb = s.version_latest.get('thumbnail', {})
		same = equals(s_thumb.get('thumbnail_path'),
		              v_thumb.get('thumbnail_path'))
		if not same:
			print '\ns:', s.code, s_thumb.get('thumbnail_path'),\
						'\nv:', s.version_latest.code, v_thumb.get('thumbnail_path')
			s.set('_thumbnail', str(v_thumb))
	s.commit(events=False)

if __name__=='__main__':
	check_version_exists('olsenbanden_2016')