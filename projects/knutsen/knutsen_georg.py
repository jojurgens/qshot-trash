from qshot import sdict
from qshot.sql.model import Task, User
from qshot.config_tasks import Steps3

STATUS = {
    'omt':	0,
    'wtg':	0,
    'hld':	0,
    'rdy':	0,
    'rej':	80,
    'ip':	50,
    'rev':	90,
    'apr':	95,
    'fin':	100}


class TaskList(object):

	def __init__(self):
		steps = Steps3().Asset
		users = User.find()
		users = dict((u.shortname, u) for u in users)

		tasks = Task.find(Task.projectname=='knutsen', joinedload=['asset'])
		print '\t'.join('Name Task Status Artist Duration'.split(' '))
		rows = sdict()
		for t in tasks:
			if t.step in ('design', 'fur','sim'):
				continue
			username = ''
			if t.usernames:
				username = users[t.usernames].name

			project_id  = str(t.project.project_id)
			entity_type = t.link_type
			category    = t.asset.type.split(' ')[0]
			entity      = t.asset.code
			task        ='%s-%s' % (project_id, t.code)
			status      = t.status or ''
			duration    = t.duration or ''
			if status in ('wtg','-1'):
				status = ''
			status_int = STATUS.get(status, 0)

			#print '\t'.join([t.asset.code, t.code, status, username, str(duration)])
			rows.setdefault(project_id, {'Asset':{},'Shot':{}})
			rows[project_id]['Asset'].setdefault(category, sdict())
			rows[project_id]['Asset'][category].setdefault(entity, [])

			entry = {
			    'key': (project_id, entity_type, category, entity),
				'project': t.project,
				'project_id': t.project.project_id,
				'entity_type': 'Asset',
				'entity': t.asset,
				'entity_code': t.asset.code,
				'category': t.asset.type.split(' ')[0],
				'entity': t.asset.code,
				'task': '5003-'+t.code,
				'weight': steps[t.step].weight,
				'step': t.step,
				'status': str(status_int),
				'status_text': status,
				'duration': duration,
				'usernames': username}
			rows[project_id]['Asset'][category][entity].append(entry)
		self.tasks = rows

		#for category, entities in self.iter_categories():
		for entity_code, tasks in self.iter_entities():
			project_id, entity_type, category, entity = tasks[0]['key']
			tasks_sorted = sorted(tasks, key=lambda t: (t['weight'],t['task']))
			self.tasks[project_id][entity_type][category][entity_code] = tasks_sorted
			#category[entity] = tasks_sorted
				#sort_by_step = dict(((steps[task['step'].weight], task['code']), task) for task in tasks)

				#entities
		for t in self.iter_tasks():
			print t['task'], t['step']

	def __getitem__(self, key):
		return self.tasks[key]

	def iter_projects(self):
		for project_id, projects in self.tasks.items():
			yield project_id, projects

	def iter_entity_types(self):
		for project_id, projects in self.iter_projects():
			for entity_type, entity_data in projects.items():
				yield entity_type, entity_data

	def iter_categories(self):
		for entity_type, entity_data in self.iter_entity_types():
			for category, category_data in entity_data.items():
				yield category, category_data

	def iter_entities(self):
		for category, category_data in self.iter_categories():
			for entity_code, tasks in category_data.items():
				yield entity_code, tasks

	def iter_tasks(self):
		for entity, tasks in self.iter_entities():
			for t in tasks:
				yield t

# WBS Number,Title,Start,End,Time,Effort,%Done,Cost,Assigned,Planned Start,Start Variance,Planned End,End Variance,Constraint Start,Constraint End,Prerequisites,NoteContents,Priority,Resources Cost,Total Task Cost
tasks = TaskList()
level_project = 0
print '\t'.join(['WBS Number', 'Title', 'Assigned', 'Duration', '%Done', 'Status Text'])
def print_line(*args):
	title = args[-1]
	number = '.'.join(map(str, args[:-1]))
	task = []
	if isinstance(args[-1], dict):
		t = args[-1]
		t = (t['task'], t['usernames'], t['duration'], t['status'], t['status_text'])
		line = '\t'.join(map(str, t))
	else:
		line = '\t'.join([args[-1], '', '', ''])
	print '%s\t%s' % (number, line)

for project_id, projects in tasks.tasks.items():
	level_project += 1
	level_entity_type = 0
	print_line(level_project, project_id)

	for entity_type, entity_data in projects.items():
		level_entity_type += 1
		level_category = 0
		print_line(level_project, level_entity_type, entity_type)

		for category, category_data in entity_data.items():
			level_category += 1
			level_entity = 0
			print_line(level_project, level_entity_type, level_category, category)

			for entity_name, tasks in category_data.items():
				level_entity += 1
				level_task = 0
				print_line(level_project, level_entity_type, level_category, level_entity, entity_name)

				for task in tasks:
					level_task += 1
					print_line(level_project, level_entity_type, level_category, level_entity, level_task, task)