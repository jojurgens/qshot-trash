import re
from qshot import Path
from qshot.api.db import execute
REGEX_SHOT = r'q\d{3}\.\d\_s\d{3}\.\d([a-z]|)'

def set_project_id():
	count = 0
	count += execute("UPDATE renderjob SET projectname='kutoppen' WHERE NAME LIKE '%kutoppen%' AND project_id IS NULL")
	count += execute("UPDATE renderjob SET projectname='pode' WHERE NAME LIKE '[pode]%' AND project_id IS NULL")
	count += execute("UPDATE renderjob SET projectname='sabeltann' WHERE NAME LIKE '%sabeltann%' AND project_id IS NULL")
	count += execute("UPDATE renderjob SET projectname='solan3' WHERE NAME LIKE '%solan3%' AND project_id IS NULL")
	print 'Updated projectname on %i jobs' % count
	projectnames = execute('SELECT projectname FROM renderjob'
	                       ' WHERE project_id IS NULL AND projectname!="" '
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
			statement = ("UPDATE RenderJob SET project_id={id}"
			             " WHERE project_id IS NULL and projectname='{code}'").format(**proj)
			print statement
			execute(("UPDATE RenderJob SET project_id={id}"
				     " WHERE project_id IS NULL and projectname='{code}'").format(**proj))


def set_shot_id(update_database=True):
	result = {'matched': [],
	          'no_match':[],
	          'not_shot': []}

	projects = execute(('SELECT projectname, project_id FROM renderjob'
	                    ' WHERE project_id IS NOT NULL AND shot_id IS NULL AND project_done=0'
	                    ' GROUP BY project_id'))
	for proj in projects:
		#print 'FUCK YEAH', proj['projectname']
		shots = execute('SELECT code, id FROM Shot WHERE project_id=%i ' % proj['project_id'])

		shots = dict((s['code'], s['id']) for s in shots)
		jobs = execute(('SELECT id, name FROM RenderJob'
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
			print statement
			execute(statement)
	return result

def set_rendertype():
	sql = Path(__file__).parent / 'sql/set_rendertype.sql'
	sql = '\n'.join([x for x in sql.lines() if not x.startswith('#')])
	sql = [x.strip() for x in sql.split(';') if x] # .replace('\n',' ').replace('\t',' ')
	for i, statement in enumerate(sql):
		print i, ' '.join(statement.split()), '\n'
		execute(statement)


if __name__=='__main__':
	set_project_id()
	set_shot_id()
	set_rendertype()