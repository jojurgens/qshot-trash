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
	if 'qshot' in name:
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

# x='158809 158812 158815 158818 158821 158824 158827 158832 158900 158903 158906 158909 158912 158915 158918 158921 158924 158927 158930 158933 158936 158939 158942 158945 158949 158952 158955 158958 158961 158964 158967 158970 158973 158976 158997 159061 159064 159067 159070 159073 159076 159079 159082 159085 159088 159091 159101 159104 159107 159110 159386 159389 159392 159395 159398 159401 159404 159407 159557 159563 159566 159569 159613 159616 159619 159622 159625 159638 159645 159648 159651 159680 159683 159687 159694 159727 159730 159733 159736 159739 159742 159745 159748 159751 159754 159757 159760 159763 159766 159769 159772 159775 159778 159781 159884 159887 159890 159893 159896 159899 159902 159905 159908 159911 159914 159917 159920 159923 159926 159929 159932 159935 159938 159941 159944 159947 159950 159953 159956 159959 159962 159965 159968 159971 159974 159977 159980 159983 159986 159989 159992 159995 159998 160014 160017 160020 160023 160026 160135 160138 160141 160144 160147 160156 160159 160162 160165 160168 160219 160225 160228 160231 160234 160237 160240 160243 160246 160249 160252 160255 160258 160261 160264 160267 160270 160273 160276 160279 160282 160285 160288 160291 160294 160297 160300 160303 160306 160380 160383 160386 160389 160392 160395 160398 160401 160624 160627 160630 160633 160636 160639 160642 160703 160706 160709 160804 160807 160810 160910 160936 160939 160942 160945 160948 160951 160954 160957 160960 160963 160966 161001 161091 161094 161097 161100 161103 161106 161109 161112 161115 161118 161121 161206 161209 161212 161215 161280 161284 161900 161905 161939 162071 162148 162151 162167 162170 162234 162237 162240 162243 162248 162251 162254 162257 162260 162263 162266 162269 162272 162275 162278 162281 162284 162287 162290 162293 162296 162299 162302 162305 162308 162311 162314 162317 162320 162323 162326 162359 162362 162365 162368 162380 162504 162507 162510 162610 162613 162616 162619 162622 162625 162628 162631 162634 162637 162640 162643 162649 162652 162655 162658 162661 162664 162974 162977 162980 162983 162986 162989 163098 163101 163104 163107 163110 163113 163116 163119 163122 163125 163156 163159 163162 163165 163168 163171 163174 163177 163180 163183 163283 163286 163289 163292 163295 163298 163301 163304 163307 163538'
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
             status_running = False, ** swallow):
	rendertype = rendertype.lower()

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

	# SELECT `name` FROM job  WHERE (`name` LIKE 'knerten4:%' OR `name` LIKE '%] knerten4:%')
	# AND `status` = 32 AND `name` LIKE '%(redshift%'

	querystr = ("SELECT `id`,`name`,`status` FROM renderjob "
		        "\nWHERE (`name` LIKE '{0}:%' OR `name` LIKE '%] {0}:%')"
		        "\nAND deleted=0")

	# textsearch not implemented
	if textsearch:
		querystr += "\nAND `name` LIKE '%{0}%'".format(textsearch.replace('%','*'))

	if len(statuses)>1:
		querystr += "\nAND `status` IN ('{1}')"
	elif statuses:
		querystr += "\nAND `status` = '{1}'"
	if 'pending' in statuses:
		querystr += "\nAND `id` NOT IN (163628,163619)"

	if 'arnold' in rendertype:
		querystr += "\nAND `name` LIKE '%(arnold%'"
	elif 'redshift' in rendertype:
		querystr += "\nAND `name` LIKE '%(redshift%'"
	elif 'houdini' in rendertype:
		querystr += "\nAND `name` LIKE '%: Houdini%'"
	elif 'nuke' in rendertype or 'comp' in rendertype:
		querystr += "\nAND `name` LIKE '%(nuke%'"
	elif rendertype == 'render (shot)':
		querystr += ("\nAND (`name` LIKE '%main%(arnold%'"
				     "\n     OR `name` LIKE '%main%(redshift%')"
				     "\nAND `name` NOT LIKE '%main main%'")
	elif rendertype == 'render (all)':
		querystr += "\nAND (`name` LIKE '%(arnold%' OR `name` LIKE '%(redshift%')"
	elif rendertype == 'render (still)':
		querystr += "\nAND (`name` LIKE '%still%' OR `name` LIKE '%main main%')"
	elif rendertype == 'render (extra layers)':
		querystr += ("\nAND (`name` LIKE '%(arnold%'"
		             " OR `name` LIKE '%(redshift%')"
		             "\nAND `name` NOT LIKE '%main%'")

	querystr += "\nAND `name` NOT LIKE '%(qshot%' AND `name` NOT LIKE '%(rvio%'"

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
			                 "\n     OR `timesubmit` > '{0} 00:00:00'"
			                 "\n     OR (`timestart` > '{0} 00:00:00' OR `timestart` IS NULL))").format(from_date)
		if 'running' in statuses:
			querystr += "\nAND (status='running' OR %s)" % date_clauses
		else:
			querystr += "\nAND %s" % date_clauses


	querystr = querystr.format(projectname, "','".join(statuses))
	print querystr,'\n','-'*100

	jobs = sqh.execute(querystr)
	resolved = []
	ignore = []
	for job in jobs:
		#print '{id}/{status}: {name}'.format(**job)
		job_projectname, job_shotname, job_step, job_rendertype \
		    = entities_from_jobname(job['name'], error_level='warn')
		#print projectname, shotname, step, rtype
		#print
		# all
		# render (all)
		# render (shot)
		# render (still)
		# houdini
		# nuke
		# rvio142213
		if job_projectname.lower() == projectname.lower():
			if rendertype == 'all':
				resolved.append([job['id'], job['name'], job_shotname])
			elif rendertype == 'render (all)' \
				 and job_rendertype in ('arnold', 'redshift', 'arnold_still', 'redshift_still'):
				resolved.append([job['id'], job['name'], job_shotname])
			elif rendertype in ('render (shot)', 'render (extra layers)') \
				 and job_rendertype in ('arnold', 'redshift'):
				resolved.append([job['id'], job['name'], job_shotname])
			elif rendertype == 'render (still)'\
				 and job_rendertype in ('arnold_still', 'redshift_still'):
				resolved.append([job['id'], job['name'], job_shotname])
			elif rendertype == 'houdini' and job_rendertype == 'houdini':
				resolved.append([job['id'], job['name'], job_shotname])
			elif rendertype == 'nuke' and job_rendertype == 'nuke':
				resolved.append([job['id'], job['name'], job_shotname])
			else:
				ignore.append([job['id'], job['name'], job_shotname])


	##print 'RESOLVED:'
	##resolved = sorted(resolved, key=lambda x: x[2])
	##for x in resolved:
	##	print 'ok - {0}/{2}: {1}'.format(*x)
	##
	##print 'IGNORE:'
	##ignore = sorted(ignore, key=lambda x: x[2])
	##for x in ignore:
	##	print 'ignore {0}/{2}: {1}'.format(*x)
	return [x[2] for x in resolved]



if __name__=='__main__':
	_test_entities_from_jobname()

	#print entities_from_jobname('elias: q026.0_s004.0 - main v003 (arnold, Torbjorn.Nymark)')