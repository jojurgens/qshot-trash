from qshot.api.db import execute

def set_project_id():
	projectnames = execute('SELECT projectname FROM renderjob'
	                       ' WHERE project_id IS NULL'
	                       '  AND projectname!="" '
	                       ' GROUP BY projectname')
	projectnames = [x['projectname'] for x in projectnames]
	if projectnames:
		if len(projectnames)==1:
			projects = execute(('SELECT code, id FROM Project '
			                    "WHERE code='%s'") % projectnames[0])
		else:
			projects = execute(('SELECT code, id FROM Project '
			                    'WHERE code IN %s' % str(tuple(map(str, projectnames)))))
		for proj in projects:
			execute(("UPDATE RenderJob SET project_id={id}"
				     " WHERE project_id IS NULL and projectname='{code}'").format(**proj))

def set_shot_id():
	statmnt = ('SELECT projectname, project_id FROM renderjob'
	           ' WHERE project_id IS NOT NULL AND shot_id IS NULL GROUP BY project_id')
	projects = execute(statmnt)
	for proj in projects:
		print 'FUCK YEAH', proj['projectname']
		statmnt = 'SELECT code, id FROM Shot WHERE project_id=%i' % proj['project_id']
		shots = execute(statmnt)
		shots = dict((s['code'], s['id']) for s in shots)
		jobs = execute(('SELECT id, name FROM RenderJob'
		                ' WHERE project_id=%i ORDER BY name') % proj['project_id'])
		print '\n'.join([j['name'] for j in jobs])
		for j in jobs:
			for strip in [': denoise',' move']
			tokens = j['name'].split(' ')
			if len(tokens)>1:
				if tokens[1].strip().startswith('q') and 's' in tokens[1]:
					shotname = tokens[1].split(' ')[0]
					#print shotname, j['name']
				else:
					print j['name']

		shots
if __name__=='__main__':
	#set_project_id()
	set_shot_id()

##REGEX_SHOT1 = r'q\d{3}\.\d\_s\d{3,4}\.\d([a-z]{0,1}|[0-9]{0,1})$'
##REGEX_SHOT2 = r'q\d{3}\.\d\_s\d{3,4}\.\d([a-z]{0,1})'
##REGEX_SHOT2 = r'q\d{3}\.\d\_s\d{3,4}\.\d([a-z]{0,1})'
##
##import re
##reg1 = re.compile(REGEX_SHOT1)
##reg2 = re.compile(REGEX_SHOT2)
##result1 = re.match(REGEX_SHOT1, 'kuken: q001.0_s001.0 vladivostok')
##result2 = re.match(REGEX_SHOT2, 'kuken: q001.0_s001.0 vladivostok')
##print result1#, result1.group()
##print result2#, result2.group()
##re

##def entities_from_jobname(name, resolve_db=False, error_level='strict'):
##	"""Qvisten specific - attempt to figure out project, shot and pipeline
##	step from all the different ways Qube renders are named"""
##	if 'qshot' in name:
##		name
##	#	#_handle_error('Please select an Arnold or Nuke job', error_level)
##	#	return None, None, None, None
##	if name.startswith('[qvisten] '):
##		name = name.replace('[qvisten] ','')
##
##	projectname, shotname, step, rtype = '', '', '', ''
##	if ':' in name:
##		projectname  = name.split(':')[0]
##
##	if 'denoise ' in name:
##		# This assumes standard shot name length, so will break on eg q001.0_s001.0b
##		shotname = name.replace('denoise ', '').split(': ')[1][:13]
##		return projectname, shotname, 'denoise', 'nuke_denoise'
##	elif 'solan3 move ' in name:
##		shotname = name.split(' ')[-1]
##		return 'solan3', shotname, '', 'command'
##	elif ': q' in name:
##		shotname = 'q'+name.split(': q')[1][:12]
##	elif 'Houdini_sim q' in name:
##		shotname = 'q'+name.split('Houdini_sim q')[1][:12]
##		step = 'water'
##		rtype = 'houdini'
##	elif ': cache ' in name:
##		step = 'cache_anim'
##		rtype = 'maya'
##	#else:
##	#	_handle_error('Cannot figure out what shot this is', error_level)
##	#	return None, None, None, None
##
##	if '(ass' in name or '(arnold' in name or '(redshift' in name:
##		if 'still ' in name or 'frame ' in name or 'main main' in name:
##			step = 'light'
##			if '(ass' in name:
##				rtype = 'ass_still'
##			elif '(redshift' in name:
##				rtype = 'redshift_still'
##			else:
##				rtype = 'arnold_still'
##		else:
##			step = 'render'
##	elif fnmatch(name, 'cache*anim'):
##		step = 'cache_anim'
##	elif 'houdini' in name.lower():
##		step = 'water'
##	elif 'cleanup' in name:
##		step = 'cleanup'
##	elif 'comp' in name:
##		step = 'comp'
##	if not rtype:
##		if '(nuke' in name:
##			rtype = 'nuke'
##		if '(arnold' in name:
##			rtype = 'arnold'
##		if '(redshift' in name:
##			rtype = 'redshift'
##	#else:
##	#	#_handle_error('Cannot figure out what task step this is', error_level)
##	#	#return None, None, None, None
##	return projectname, shotname, step, rtype
##
##
##def get_jobtype(x):
##	if 'preview' in x:
##		return 'preview'
##	elif 'still' in x:
##		return 'preview'
##	elif 'main' in x:
##		return 'main'
##	elif 'still' in x:
##		return 'still'
##	elif 'custom' in x:
##		x = x.split(' - custom_')[1]
##		return x.split(' v0')[0]
##	else:
##		return 'other'
##if __name__=='__main__':
##	#from qshot.sql.helpers import execute
##	for project in ('elias','kutoppen','solan2','hakkebakke','solan3','knutsen',
##	                'nsb_app_2017','kuddle','Kuddle_2016','pondus','olsenbanden_2016','sabeltann',
##	                'Amnesty_international','Kongsberg_DC','kongsberg_ics',
##	                'kongsberg_kda','kongsberg_protector','kongsberg_UAE',
##	                'Kreftforeningen_krafttak','morkel'):
##		print "UPDATE renderjob SET projectname='{0}' WHERE name LIKE '{0}%' and projectname='';".format(project)
##
##	for project in ('elias','kutoppen','solan2','hakkebakke','solan3','knutsen'):
##		print "SELECT * FROM renderjob WHERE projectname IS NULL AND name LIKE '%{0}%';".format(project)
