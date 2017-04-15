import warnings
import qshot
#from qshot.api._base import resolve
from fnmatch import fnmatch
import qshot.programs.qube.qube_db as qdb

def _handle_error(message, error_level='strict'):
	if error_level=='interactive':
		raw_input(message+'\n')
	elif error_level=='warn':
		warnings.warn(message)
	elif error_level=='print':
		print(message)
	elif error_level=='strict':
		raise qshot.ResolveError(message)

def entities_from_jobname(name, resolve_db=False, error_level='strict'):
	"""Qvisten specific - attempt to figure out project, shot and pipeline
	step from all the different ways Qube renders are named"""
	if 'qshot' in name:
		_handle_error('Please select an Arnold or Nuke job', error_level)
		return None, None, None, None
	if name.startswith('[qvisten] '):
		name = name.replace('[qvisten] ','')

	projectname, shotname, step, rtype = '', '', '', ''
	if ':' in name:
		projectname  = name.split(':')[0]

	if 'denoise ' in name:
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
	elif 'houdini' in name.lower():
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

def _test_entities_from_jobname():
	testdata = [
	    ('elias: q001.0_s001.0 - still v002 (arnold, Borja)',	                  ('elias', 'q001.0_s001.0', 'light', 'arnold_still')),
	    ('elias: q001.0_s001.0 - still v002 (ass, Borja)',	                      ('elias', 'q001.0_s001.0', 'light', 'ass_still')),
	    ('elias: q001.0_s001.0 - still v002 (redshift, Borja)',	                  ('elias', 'q001.0_s001.0', 'light', 'redshift_still')),
	    ('elias: q001.0_s001.0 - frame middle (arnold, alexander.edvard)',	      ('elias', 'q001.0_s001.0', 'light', 'arnold_still')),
	    ('elias: q001.0_s001.0 - main main frame middle (ass, Ola.Haldor)',	      ('elias', 'q001.0_s001.0', 'light', 'arnold_still')),

	    ('elias: q001.0_s001.0 - main v001 (arnold, Borja)',	                  ('elias', 'q001.0_s001.0', 'render', 'arnold')),
	    ('elias: q001.0_s001.0 - main v001 (arnold, Borja)',	                  ('elias', 'q001.0_s001.0', 'render', 'ass')),
	    ('elias: q001.0_s001.0 - fx_whitewater v001 (arnold, Torbjorn.Nymark)',	  ('elias', 'q001.0_s001.0', 'render', 'arnold')),

	    ('[qvisten] elias: Houdini_sim q001.0_s001.0.hip RENDER_MAIN',            ('elias', 'q001.0_s001.0', 'water', 'houdini')),
	    ('[qvisten] elias: Houdini_sim q001.0_s001.0.hip PREVIEW_MAIN',           ('elias', 'q001.0_s001.0', 'water', 'houdini')),
	    ('[qvisten] elias: Houdini_sim q001.0_s001.0.hip RENDER_MESH',            ('elias', 'q001.0_s001.0', 'water', 'houdini')),
	    ('[qvisten] elias: Houdini_sim q001.0_s001.0.hip RENDER_CUT_BOX',         ('elias', 'q001.0_s001.0', 'water', 'houdini')),
	    ('[qvisten] elias: Houdini_sim q001.0_s001.0.hip RENDER_WHITEWATER',      ('elias', 'q001.0_s001.0', 'water', 'houdini')),
	    ('[qvisten] elias: Houdini_sim q001.0_s001.0.hip RENDER_WHITEWATER_MAIN', ('elias', 'q001.0_s001.0', 'water', 'houdini')),
	    ('[qvisten] elias: Houdini_sim q001.0_s001.0.hip RENDER_CUT_BOX',         ('elias', 'q001.0_s001.0', 'water', 'houdini')),
	    ('[qvisten] elias: Houdini_sim q001.0_s001.0.hip RENDER_CUT_BOX',         ('elias', 'q001.0_s001.0', 'water', 'houdini')),
	    ('[qvisten] elias: Houdini_sim q001.0_s001.0.hip RENDER_CUT_BOX',         ('elias', 'q001.0_s001.0', 'water', 'houdini')),
	    ('[qvisten] elias: cache q001.0_anim.ma',                                 ('elias', '', 'cache_anim', 'maya')),
	    ('[qvisten] elias: cache q001.0_s001_s008_anim.ma',                       ('elias', '', 'cache_anim', 'maya')),
	    ('solan3: denoise q001.0_s001.0_anim1_t1_x1 (nuke, alvaro)',              ('solan3','q001.0_s001.0', 'denoise', 'nuke_denoise')),
	    ('solan3 move q001.0_s001.0',                                             ('solan3','q001.0_s001.0', '', 'command')),
	    ('qsubmit_redshift_test-6137 (redshift, jo)',                             ('', '', 'render', '')),
	    ('qsubmit_test-SO_MANY_CUTE_KITTENS_EVERYWHERE_LOL-4204 (redshift, jo)',  ('', '', 'render', '')),
	    ('knerten4: q001.0_s001.0 - main v001 (redshift, steven)',                ('knerten4', 'q001.0_s001.0', 'render', 'ass')),
	    ('elias: q001.0_s001.0_comp_v003_aef (nuke, alexander.edvard)',           ('elias', 'q001.0_s001.0', 'comp', 'nuke')),
	    ('RESUBMITTED BY KIND IT DUDE knerten4: q001.0_s001.0 - main v009 (redshift, alexander.edvard)',
	                                                                              ('RESUBMITTED BY KIND IT DUDE knerten4', 'q001.0_s001.0', 'render', 'redshift')),
	]
	for name, (project, shot, step, rtype) in testdata:
		result_projectname, result_shotname, result_step, result_rtype \
		    = entities_from_jobname(name, error_level='strict')
		print "'%s' '%s' '%s' '%s' - '%s'" % (project, shot, step, rtype, name)
		assert project == result_projectname
		assert result_shotname == shot
		assert result_step == step
		assert result_rtype == result_rtype

def get_jobs(projectname = '',
             rendertype = '',
             textsearch = '',
             filter_by_date = False,
             filter_by_date_select_period = False,
             filter_by_date_what = False,
             filter_by_status = False,
             status_complete = False,
             status_failed = False,
             status_pending = False,
             status_running = False):
	reload(qdb)
	rendertype = rendertype.lower()

	statuses = []
	if filter_by_status:
		if status_pending:
			statuses.extend([qdb.QUBE_STATUS['blocked'],
			                 qdb.QUBE_STATUS['pending']])
		if status_running:
			statuses.append(qdb.QUBE_STATUS['running'])
		if status_failed:
			statuses.append(qdb.QUBE_STATUS['failed'])
		if status_complete:
			statuses.append(qdb.QUBE_STATUS['complete'])

	# SELECT `name` FROM job  WHERE (`name` LIKE 'knerten4:%' OR `name` LIKE '%] knerten4:%')
	# AND `status` = 32 AND `name` LIKE '%(redshift%'

	querystr = ("SELECT `id`,`name`,`status` FROM job "
	            " WHERE (`name` LIKE '{0}:%' OR `name` LIKE '%] {0}:%')")

	# textsearch not implemented
	if textsearch:
		querystr += " AND `name` LIKE '%{0}%'".format(textsearch.replace('%','*'))

	if len(statuses)>1:
		querystr += " AND `status` IN ({1})"
	elif statuses:
		querystr += " AND `status` = {1}"

	if 'arnold' in rendertype:
		querystr += " AND `name` LIKE '%(arnold%'"
	elif 'redshift' in rendertype:
		querystr += " AND `name` LIKE '%(redshift%'"
	elif 'houdini' in rendertype:
		querystr += " AND `name` LIKE '%: Houdini%'"
	elif 'nuke' in rendertype or 'comp' in rendertype:
		querystr += " AND `name` LIKE '%(nuke%'"
	querystr += " AND `name` NOT LIKE '%(qshot%'"
	querystr += " AND `name` NOT LIKE '%(rvio%'"

	querystr = querystr.format(projectname, ','.join(map(str, statuses)))
	print querystr
	jobs = qdb.execute_query(querystr)
	resolved = []
	ignore = []
	for job in jobs:
		#print '{id}/{status}: {name}'.format(**job)
		job_projectname, job_shotname, job_step, job_rendertype = entities_from_jobname(job['name'], error_level='warn')
		#print projectname, shotname, step, rtype
		#print
		# all
		# render (all)
		# render (shot)
		# render (still)
		# houdini
		# nuke
		# rvio
		if job_projectname == projectname:
			if rendertype == 'all':
				resolved.append([job['id'], job['name'], job_shotname])
			elif rendertype == 'render (all)' \
			     and job_rendertype in ('arnold', 'redshift', 'arnold_still', 'redshift_still'):
				resolved.append([job['id'], job['name'], job_shotname])
			elif rendertype == 'render (shot)' \
			     and job_rendertype in ('arnold', 'redshift'):
				resolved.append([job['id'], job['name'], job_shotname])
			elif rendertype == 'render (still)'\
			     and job_rendertype in ('arnold_still', 'redshift_still'):
				resolved.append([job['id'], job['name'], job_shotname])
			elif rendertype == 'houdini' and job_rendertype == 'houdini':
				resolved.append([job['id'], job['name'], job_shotname])
			elif rendertype == 'nuke' and job_rendertype == 'houdini':
				resolved.append([job['id'], job['name'], job_shotname])
			else:
				ignore.append([job['id'], job['name'], job_shotname])


	print 'RESOLVED:'
	resolved = sorted(resolved, key=lambda x: x[2])
	for x in resolved:
		print 'ok - {0}/{2}: {1}'.format(*x)

	print 'IGNORE:'
	ignore = sorted(ignore, key=lambda x: x[2])
	for x in ignore:
		print 'ignore {0}/{2}: {1}'.format(*x)
	return [x[2] for x in resolved]



if __name__=='__main__':
	_test_entities_from_jobname()

	#print entities_from_jobname('elias: q026.0_s004.0 - main v003 (arnold, Torbjorn.Nymark)')