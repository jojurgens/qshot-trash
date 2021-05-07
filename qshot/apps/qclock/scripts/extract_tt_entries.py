from qshot.api import execute_query

if __name__=='__main__':
	tasks = execute_query('SELECT code, id, project_id, projectname, _metadata, _thumbnail'
						  ' FROM Task'
						  ' WHERE _metadata IS NOT NULL and shot_id IS NULL AND retired=0')
	print('Found %i tasks' % len(tasks))
	for t in tasks:
		try:
			data = eval(t['_metadata'])
		except:
			continue
		if isinstance(data, dict):
			for day in data.get('days', []):
				day.update(t)
				day['code'] = t['code'].replace('_'+day['step'], '')
				stmnt = ("INSERT INTO taskwork (projectname, code, date,"
				         " username, step, hours, project_id, task_id, _thumbnail)"
						 " VALUES ('{projectname}', '{code}', '{date}', '{user}',"
						 " '{step}', {hours}, {project_id}, {id}, \"{_thumbnail}\");")\
					.format(**day)
				print(stmnt)