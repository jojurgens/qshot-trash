import time
import warnings
import qshot
#from qshot.api._base import resolve
from fnmatch import fnmatch
import qshot.programs.qube.qube_db as qdb # unused import, but sets sys.path
import qshot.sql.helpers as sqh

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
	if 'qshot' in name and 'resubmit' not in name:
		name
	#	#_handle_error('Please select an Arnold or Nuke job', error_level)
	#	return None, None, None, None
	if name.startswith('[qvisten] '):
		name = name.replace('[qvisten] ','')

	projectname, shotname, step, rtype = '', '', '', ''
	if ':' in name:
		projectname  = name.split(':')[0]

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


def get_jobtype(x):
	if 'preview' in x:
		return 'preview'
	elif 'still' in x:
		return 'preview'
	elif 'main' in x:
		return 'main'
	elif 'still' in x:
		return 'still'
	elif 'custom' in x:
		x = x.split(' - custom_')[1]
		return x.split(' v0')[0]
	else:
		return 'other'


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
             from_date = None,
             filter_by_date_what = None,
             filter_by_date = False,
             filter_by_status = False,
             status_complete = False,
             status_failed = False,
             status_pending = False,
             status_running = False,
             redshift = False,
             ** swallow):
	"""
	RenderTypes:

	  * All
	  * Render (all)
	  * Render (main)
	  * Preview
	  * Render/Preview
	  * Extra Layers
	  * Stills
	  * Houdini
	  * Nuke
	"""
	import pprint
	pprint.pprint(locals())
	#rendertype = rendertype.lower()
	# Render (shot)
	statuses = []
	if filter_by_status:
		if status_pending:
			statuses.extend(['blocked', 'pending'])
		if status_running:
			statuses.append('running')
		if status_failed:
			statuses.append('failed')
		if status_complete:
			statuses.append('complete')

	querystr = ("SELECT `id`,`name`,`status` FROM renderjob "
		        "\nWHERE (`name` LIKE '{0}:%' OR `name` LIKE '%] {0}:%')"
		        "AND deleted=0")

	# textsearch not implemented
	if textsearch:
		querystr += "\nAND `name` LIKE '%{0}%'".format(textsearch.replace('%','*'))

	cond = []
	if len(statuses)>1:
		querystr += "AND `status` IN ('{1}')"
		#cond.append(['status','is',statuses[0]])
	elif statuses:
		querystr += "AND `status` = '{1}'"
		cond.append(['status','is',statuses])

	if rendertype != 'All':
		if rendertype == 'Render (all)':
			querystr += ("AND `name` LIKE '%(arnold%'"
			             "AND `name` NOT LIKE '%(qshot%' AND `name` NOT LIKE '%(rvio%'")
			cond.extend([['name','contains','(arnold'],
			             ['name','not_contains','(qshot'],
			             ['name','not_contains','(rvio']])
		elif rendertype == 'Houdini':
			querystr += "AND `name` LIKE '%Houdini%'"
			#cond.append(['name','contains','Houdini'])
		elif rendertype == 'Nuke':
			querystr += "AND (`name` LIKE '%(nuke%' OR `name` LIKE '%_comp%)"
			#cond.append({'operator': 'any',
			#             'conditions': [['name','contains','nuke'],
			#                            ['name','contains','comp'],)

		elif rendertype == 'Render (main)':
			querystr += ("AND `name` LIKE '%main%arnold%'"
			             "AND chunks>1"
				         "AND `name` NOT LIKE '%preview%'")
			#cond.extend([['name','contains','main%arnold'],
			#             ['name','not_contains','preview'],
			#             ['chunks','larger_than',1]])

		elif rendertype == 'Preview':
			querystr += ("AND `name` LIKE '%preview%arnold%'"
			             "AND chunks>1")
			#cond.extend([['name','contains','preview%arnold'],
			#             ['chunks','larger_than',1]])

		elif rendertype == 'Extra Layers':
			querystr += ("AND `name` LIKE '%arnold%'"
			             "AND chunks>1"
				         "AND `name` NOT LIKE '%main%'")
			#cond.extend([['name','contains','arnold'],
			#             ['name','not_contains','main'],
			#             ['chunks','larger_than',1]])

		elif rendertype == 'Stills':
			querystr += ("\nAND (`name` LIKE '%(arnold%'"
				         "\nAND chunks=1")
			#cond.extend([['name','contains','arnold'],
			#             ['chunks','is',1]])

	querystr += ("AND `name` NOT LIKE '%(qshot%'"
	             "AND `name` NOT LIKE '%(rvio%'"
	             "AND `name` NOT LIKE '% cache %'"
	             "AND `name` NOT LIKE '%qshot%rvio%'")
	querystr = querystr.replace('AND ', '\n\tAND ')

	if filter_by_date and statuses not in (['blocked', 'pending'], ['running'],
	                                       ['blocked', 'pending', 'running']):
		date_clauses = ''
		if filter_by_date_what == 'Completed':
			date_clauses += "(`timecomplete` > '%s 00:00:00' AND `status`='complete')" % from_date
		elif filter_by_date_what == 'Submitted':
			date_clauses += "`timesubmit` > '%s 00:00:00'" % from_date
		elif filter_by_date_what == 'Started':
			date_clauses += "`timestart` > '%s 00:00:00'" % from_date
		else:
			date_clauses += ("((`timecomplete` > '{0} 00:00:00' OR `timecomplete` IS NULL)"
			                 "\n\t     OR `timesubmit` > '{0} 00:00:00'"
			                 "\n\t     OR (`timestart` > '{0} 00:00:00' OR `timestart` IS NULL))").format(from_date)
		if 'running' in statuses:
			querystr += "\n\tAND (status='running' OR %s)" % date_clauses
		else:
			querystr += "\n\tAND %s" % date_clauses

	querystr = querystr.format(projectname, "','".join(statuses))
	print '\n',querystr

	tm = time.time()
	jobs = sqh.execute(querystr)
	resolved_shots = {}
	ignore = []
	for job in jobs:
		job_projectname, job_shotname, job_step, job_rendertype \
		    = entities_from_jobname(job['name'], error_level='warn')
		resolved_shots.setdefault(job_shotname, [])
		if not job_shotname:
			print 'RESOLVE FAIL', job['name']
		else:
			resolved_shots[job_shotname].append(job)
##		.append([job_shotname, job])
##		if job_projectname.lower() == projectname.lower():
##			if rendertype == 'all':
##				resolved.append([job['id'], job['name'], job_shotname])
##			elif rendertype == 'render (all)' \
##				 and job_rendertype in ('arnold', 'redshift', 'arnold_still', 'redshift_still'):
##				resolved.append([job['id'], job['name'], job_shotname])
##			elif rendertype in ('render (shot)', 'render (extra layers)') \
##				 and job_rendertype in ('arnold', 'redshift'):
##				resolved.append([job['id'], job['name'], job_shotname])
##			elif rendertype == 'render (still)'\
##				 and job_rendertype in ('arnold_still', 'redshift_still'):
##				resolved.append([job['id'], job['name'], job_shotname])
##			elif rendertype == 'houdini' and job_rendertype == 'houdini':
##				resolved.append([job['id'], job['name'], job_shotname])
##			elif rendertype == 'nuke' and job_rendertype == 'nuke':
##				resolved.append([job['id'], job['name'], job_shotname])
##			else:
##				ignore.append([job['id'], job['name'], job_shotname])
##
##
##	##print 'RESOLVED:'
##	##resolved = sorted(resolved, key=lambda x: x[2])
##	##for x in resolved:
##	##	print 'ok - {0}/{2}: {1}'.format(*x)
##	##
##	##print 'IGNORE:'
##	##ignore = sorted(ignore, key=lambda x: x[2])
##	##for x in ignore:
##	##	print 'ignore {0}/{2}: {1}'.format(*x)
##	print '\nFound %i jobs; resolved %i' % (len(jobs), len(resolved))
##	print '-' * 100

	print ('\nFound {} jobs and resolved {} shots in {:.2f} sec\n{}'
	       .format(len(jobs), len(resolved_shots), time.time()-tm, '-' * 100))
	return resolved_shots.keys()



if __name__=='__main__':
	_test_entities_from_jobname()

	#print entities_from_jobname('elias: q026.0_s004.0 - main v003 (arnold, Torbjorn.Nymark)')