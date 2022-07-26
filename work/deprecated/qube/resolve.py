from __future__ import print_function
import sys, time
import re
from qshot.qsix import map2

# ------------------------------------------------------------------------------
# set sys.path
if __name__=='__main__':
	import os, imp
	print(' '.join(sys.argv))
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------

from qshot import Path
from qshot.api.db import execute_query, _update, _select
REGEX_SHOT = r'q\d{3}\.\d\_s\d{3}\.\d([a-z]|)'


def set_project_id():
	count = 0
	count += _update("UPDATE renderjob SET projectname='knutsen2'    WHERE project_id IS NULL AND name LIKE '%knutsen2%'")
	count += _update("UPDATE renderjob SET projectname='kutoppen2'   WHERE project_id IS NULL AND name LIKE '%kutoppen2%'")
	count += _update("UPDATE renderjob SET projectname='aukrustdoku'   WHERE project_id IS NULL AND name LIKE '%aukrustdoku%'")
	count += _update("UPDATE renderjob SET projectname='kardemommeby'   WHERE project_id IS NULL AND name LIKE '%kardemommeby%'")
	count += _update("UPDATE renderjob SET projectname='2020_for_our_air'   WHERE project_id IS NULL AND name LIKE '%2020_for_our_air%'")
	count += _update("UPDATE renderjob SET projectname='if_perfektevalg_2019'   WHERE project_id IS NULL AND name LIKE '%if_perfektevalg_2019%'")
	count += _update("UPDATE renderjob SET projectname='traktorbanen'   WHERE project_id IS NULL AND name LIKE '%traktorbanen%'")
	print('Updated projectname on %i jobs' % count)
	sys.stdout.flush()

	projectnames = _select('SELECT projectname FROM renderjob'
	                       ' WHERE project_id IS NULL AND projectname not in ("", "Kuddle_20162") '
	                       ' GROUP BY projectname')
	projectnames = [x['projectname'] for x in projectnames]
	if projectnames:
		if len(projectnames)==1:
			projects = _select(("SELECT code, id FROM Project"
			                    " WHERE code='%s'") % projectnames[0])
		else:
			projects = _select(('SELECT code, id FROM Project'
			                    ' WHERE code IN %s' % str(tuple(map2(str, projectnames)))))

		for proj in projects:
			statement = ("UPDATE RenderJob SET project_id={id}"
			             " WHERE project_id IS NULL and projectname='{code}'").format(**proj)
			print(statement)
			sys.stdout.flush()
			_update(("UPDATE RenderJob SET project_id={id}"
				     " WHERE project_id IS NULL and projectname='{code}'").format(**proj))


def set_shot_id(update_database=True):
	result = {'matched': [],
	          'no_match':[],
	          'not_shot': []}

	projects = _select(('SELECT projectname, project_id FROM renderjob'
	                    ' WHERE project_id IS NOT NULL AND shot_id IS NULL AND project_done=0'
	                    ' GROUP BY project_id'))
	for proj in projects:
		shots = _select('SELECT code, id FROM Shot WHERE project_id=%i ' % proj['project_id'])

		shots = dict((s['code'], s['id']) for s in shots)
		jobs = _select(('SELECT id, name FROM RenderJob'
		                ' WHERE project_id={} AND name LIKE "%q%_s%"'
		                '       AND shot_id IS NULL'
		                '       ORDER BY name')
		               .format(proj['project_id']))

		for j in jobs:
			shotname = re.search(REGEX_SHOT, j['name'])
			if shotname:
				shotname = shotname.group()
				if shotname in shots:
					result['matched'].append({'shotname': shotname, 'shot_id': shots[shotname],
					                          'jobname': j['name'], 'job_id': j['id']})
				else:
					result['no_match'].append({'shotname': shotname, 'shot_id': None,
					                           'jobname': j['name'], 'job_id': j['id']})
			else:
				result['not_shot'].append({'shotname': None, 'shot_id': None,
				                           'jobname': j['name'], 'job_id': j['id']})
	if update_database:
		for entry in result['matched']:
			statement = 'UPDATE RenderJob SET shot_id={shot_id} WHERE id={job_id};'.format(**entry)
			print(statement)
			sys.stdout.flush()
			_update(statement)
	return result

def set_rendertype():
	sql = Path(__file__).parent / 'sql/set_rendertype2.sql'
	skrap = lambda x: any([x.startswith(y) for y in ('#','/*','*/')])
	sql = '\n'.join([x for x in sql.lines() if not skrap(x)])
	sql = [x.strip() for x in sql.split(';') if x.strip()] # .replace('\n',' ').replace('\t',' ')
	for i, statement in enumerate(sql):
		tm = time.time()
		#print ' '.join(statement.split()), '\n'
		execute_query(statement, _kdowbfpo2bfol='ejdieje0wjeo')
		print('SQL {num} of {count} in {tm} sec - {stmnt}'
		      .format(num=i+1, count=len(sql), tm=round(time.time()-tm, 3),
		              stmnt= ' '.join(statement.split())))
		sys.stdout.flush()

from fnmatch import fnmatch
def entities_from_jobname(name, resolve_db=False, error_level='strict'):
	"""
	**Deprecated.** Qvisten specific function - still used by Qube page in Qshot
	and qube_jobinfo3.get_jobs()

	This is some crazy ugly code that is only for demo purposes.

	Attempts to figure out project, shot and pipeline
	step from all the different ways Qube renders are named"""
	if 'qshot' in name and 'resubmit' not in name:
		name
	#	#_handle_error('Please select an Arnold or Nuke job', error_level)
	#	return None, None, None, None
	if name.startswith('[qvisten] '):
		name = name.replace('[qvisten] ','')

	projectname, shotname, step, rtype = '', '', '', ''
	if ':' in name:
		projectname  = name.split(':')[0]
	elif name.startswith('kutoppen '):
		try:
			projectname = 'kutoppen'
			shotname = name.split(' ')[1][:13]
			layer = name.split(' - ')[1].split(' ')[0]
		except Exception as err:
			layer = repr(err)

	if 'denoise ' in name:
		# This assumes standard shot name length, so will break on eg q001.0_s001.0b
		shotname = name.replace('denoise ', '').split(': ')[1][:13]
		return projectname, shotname, 'denoise', 'nuke_denoise'
	elif 'solan3 move ' in name:
		shotname = name.split(' ')[-1]
		return 'solan3', shotname, '', 'command'
	elif ': q' in name:
		shotname = 'q'+name.split(': q')[1][:12]
	elif 'Houdini_sim q' in name:
		shotname = 'q'+name.split('Houdini_sim q')[1][:12]
		step = 'water'
		rtype = 'houdini'
	elif ': cache ' in name:
		step = 'cache_anim'
		rtype = 'maya'
	#else:
	#	_handle_error('Cannot figure out what shot this is', error_level)
	#	return None, None, None, None

	if '(ass' in name or '(arnold' in name or '(redshift' in name:
		if 'still ' in name or 'frame ' in name or 'main main' in name:
			step = 'light'
			if '(ass' in name:
				rtype = 'ass_still'
			elif '(redshift' in name:
				rtype = 'redshift_still'
			else:
				rtype = 'arnold_still'
		else:
			step = 'render'
	elif fnmatch(name, 'cache*anim'):
		step = 'cache_anim'
	elif 'houdini' in name.lower() and 'elias:' in name:
		step = 'water'
	elif 'cleanup' in name:
		step = 'cleanup'
	elif 'comp' in name:
		step = 'comp'
	if not rtype:
		if '(nuke' in name:
			rtype = 'nuke'
		if '(arnold' in name:
			rtype = 'arnold'
		if '(redshift' in name:
			rtype = 'redshift'
	#else:
	#	#_handle_error('Cannot figure out what task step this is', error_level)
	#	#return None, None, None, None
	return projectname, shotname, step, rtype

if __name__=='__main__':
	set_project_id()
	set_shot_id()
	set_rendertype()