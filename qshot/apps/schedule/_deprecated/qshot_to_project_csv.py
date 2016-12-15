import qshot
from qshot import sdict
from qshot.sql.model import Task, User
from qshot.config_tasks import Steps3
from qshot.api.user import get_user

STATUS = {
    'omt':	0,
    'wtg':	0,
    'hld':	0,
    'rdy':	0,
    'rej':	80,
    'ip':	50,
    'rev':	90,
    'apr':	95,
    'tfix':	'96%',
    'tchk':	'99%',
    'fin':	100}


def get_steps(entity_type):
	STEPS = {}
	if entity_type == 'Asset':
		step_codes = ('design', 'model', 'proxy', 'texture', 'shading',
				                    'shapes', 'rig', 'sim', 'setdress')
	else:
		step_codes = ('layout', 'block', 'anim', 'sim', 'light', 'render', 'fx', 'vfx', 'comp')
	for _i, _step in enumerate(step_codes):
		STEPS[_step] = '%02d %s' % (_i, _step)
	return STEPS

STEPS = get_steps('Shot')
IGNORE_STEPS = ('edit','editorial', 'focus')
PROJECTNAME = 'elias'
CUSTOM_FIELDS = False
OMNICODE = '666'
CATEGORY = False


class TaskList(object):

	def __init__(self, entity_type):
		steps = [Steps3().Asset, Steps3().Shot][entity_type=='Shot']
		users = User.find()
		users = dict((u.shortname, u) for u in users)
		self.project_id = None
		self.entity_type = entity_type
		self.TEXT = []

		if entity_type=='Asset':
			tasks = Task.find(Task.projectname==PROJECTNAME,
				              Task.asset_id != None,
				              joinedload=['asset'],
				              order_by=[Task.code])
			#
		else:
			tasks = Task.find(Task.projectname==PROJECTNAME,
				              Task.shot_id != None,
				              joinedload=['shot'],
				              order_by=[Task.code])
			#

		#print '\t'.join('Name Task Status Artist Duration'.split(' '))
		#self.TEXT.append('\t'.join('Name Task Status Artist Duration'.split(' ')))
		rows = sdict()
		for t in tasks:
			if t.step in ('fur','sim'): # global config
				continue
			username = ''
			if t.usernames:
				username = get_user(t.usernames, users.values())
##				if t.usernames == 'Otto': # elias hack
##					username = users['Svein.Otto'].name
##				else:
##					username = users[t.usernames].name

			project_id  = '666'#str(t.project.project_id)
			#entity_type = t.link_type
			if entity_type=='Asset':
				category    = t.asset.type.split(' ')[0]
				entity      = t.asset.code
			else:
				category    = t.shot.seqname
				entity      = t.shot.code

			task        = '%s-%s' % (project_id, t.code)
			status      = t.status or ''
			duration    = t.duration or ''
			if duration:
				#duration = '%s hrs' % (duration*7.5)
				duration = '%s days' % duration
			if status in ('wtg','-1'):
				status = ''
			status_int = STATUS.get(status, 0)

			#prinxt '\t'.join([t.asset.code, t.code, status, username, str(duration)])
			rows.setdefault(project_id, {'Asset':sdict(),
			                             'Shot': sdict()})
			if CATEGORY or self.entity_type=='Shot':
				rows[project_id][self.entity_type].setdefault(category, sdict())
				rows[project_id][self.entity_type][category].setdefault(entity, [])
			else:
				rows[project_id][self.entity_type].setdefault(entity, [])

			entry = {
				'project':      t.project,
				'project_code': t.project.code,
				'project_id':   t.project.project_id,
				'entity_type':  self.entity_type,
				'task':         '%s-%s' % (project_id, t.code),
				'weight':       666,
				'step':         t.step,
				'status':       str(status_int),
				'status_text':  status,
				'start_date':   t.start_date,
				'due_date':     t.due_date,
				'status_text':  status,
			    'duration':     duration,
				'usernames':    username,
				'entity_type':    'Asset',
			    'task_id':      t.id
			}
			if t.step in steps:
				entry['weight'] = steps[t.step]

			if entity_type=='Asset':
				entry.update({
				    'key': (project_id, entity_type, category, entity),
				    'entity': t.asset,
				    'entity_code': t.asset.code,
				    'asset_type': t.asset.type.split(' ')[0]
				})
			else:
				entry.update({
				    'key': (project_id, entity_type, t.shot.seqname, entity),
				    'entity': t.shot,
				    'entity_code': t.shot.code,
				    'category': t.shot.seqname
				})


			if CATEGORY or self.entity_type=='Shot':
				rows[project_id][entity_type][category][entity].append(entry)
			else:
				rows[project_id][entity_type][entity].append(entry)

		self.tasks = rows

		#for category, entities in self.iter_categories():
		for entity_code, tasks in self.iter_entities():
			if not tasks:
				continue

			project_id, entity_type, category, entity = tasks[0]['key']
			tasks_sorted = sorted(tasks, key=lambda t: (t['weight'],t['task']))

			if CATEGORY or self.entity_type=='Shot':
				self.tasks[project_id][entity_type][category][entity_code] = tasks_sorted
			else:
				self.tasks[project_id][entity_type][entity_code] = tasks_sorted
			#category[entity] = tasks_sorted
				#sort_by_step = dict(((steps[task['step'].weight], task['code']), task) for task in tasks)

				#entities
		#for t in self.iter_tasks():
		#	prinxt t['task'], t['step']


	def __getitem__(self, key):
		return self.tasks[key]

	def iter_projects(self):
		for project_id, entity_types in self.tasks.items():
			yield project_id, entity_types

	def iter_entity_types(self):
		for project_id, entity_types in self.iter_projects():
			for entity_type, entity_data in entity_types.items():
				yield entity_type, entity_data

	def iter_categories(self):
		for entity_type, entity_data in self.iter_entity_types():
			for category, category_data in entity_data.items():
				yield category, category_data

	def iter_sequences(self):
		for entity_type, entity_data in self.iter_entity_types():
			for seqname, shots in entity_data.items():
				yield seqname, shots

	def iter_entities(self):
		if self.entity_type=='Shot':
			for seqname, shotlist in self.iter_sequences():
				for shotname, tasks in shotlist.items():
					yield shotname, tasks
		else:
			for entity_type, entity_list in self.iter_entity_types():
				for entity_code, task_list in entity_list.items():
					#for entity_code, task in task_data
					yield entity_code, task_list
		# IF SHOT: ITER SEQS
##		for category, category_data in self.iter_categories():
##			for entity_code, tasks in category_data.items():
##				yield entity_code, tasks

	def iter_tasks(self):
		for entity, tasks in self.iter_entities():
			for t in tasks:
				yield t


	def print_line(self, *args):
		title = args[-1]
		# omni number = '.'.join(map(str, args[:-1]))
		number = len(args)-1
		task = []
		if isinstance(args[-1], dict):
			t = args[-1]
			if self.entity_type == 'Shot':
				t['asset_type'] = ''
			step = t['step']
			if step in IGNORE_STEPS:
				return
			if step not in STEPS:
				print 'UNSUPPORTED STEP', step, t
				return
			row = [t['task'],           # Name
			       STEPS[t['step']],    # Text1
			       t['status_text'],    # Text2
			       t['asset_type'],     # Text3
			       t['entity_code'],    # Text4
			       t['task_id'],        # Text5
			       t['duration'],       # Scheduled_Work
			       t['start_date'],     # Start_Date
			       t['due_date'],       # Finish_Date
			       t['status'],         # Percent_Complete
			       t['usernames']       # Resource_Names
			    ]
			#t['status_text'], t['project_code'], 'Asset', t['asset_type'], t['entity_code'])
			#if CUSTOM_FIELDS:
			#	row.extend((t['project_code'], 'Asset', t['asset_type'], t['entity_code'], t['task_id'] ))
			line = '\t'.join(map(str, row))
		else:
			line = '\t'.join([args[-1], '', '', ''])

		print '%s\t%s' % (number, line)
		self.TEXT.append('%s\t%s' % (number, line))

	def print_(self):
		level_project = 0
		#print '\t'.join(['WBS Number', 'Title', 'Assigned', 'Duration', '%Done', 'Status Text'])
		#Outline_Number	Name	Scheduled_Work	Start_Date	Finish_Date	Resource_Names

		headers = ['Outline_Level',
		           'Name',
		           'Text1',
		           'Text2',
		           'Text3',
		           'Text4',
		           'Text5',
		           'Scheduled_Work',
		           'Start_Date',
		           'Finish_Date',
		           'Percent_Complete',
		           'Resource_Names'
		           #'Status Text', 'Project Name', 'Entity Type', 'Asset Type', 'Asset Name'
		           ]
		if CUSTOM_FIELDS:
			headers.extend(['Status Text', 'Project Name', 'Entity Type', 'Asset Type', 'Asset Name', 'Qshot Id'])

		print '\t'.join(headers)
		self.TEXT.append('\t'.join(headers))

		for project_id, projects in self.tasks.items():
			level_project += 1
			level_entity_type = 0
			self.print_line(level_project, project_id)

			for entity_type, entity_data in projects.items():
				level_entity_type += 1
				level_category = 0
				self.print_line(level_project, level_entity_type, entity_type)

				if CATEGORY or self.entity_type=='Shot':
					for category, category_data in entity_data.items():
						level_category += 1
						level_entity = 0
						self.print_line(level_project, level_entity_type, level_category, category)

						for entity_name, tasks in category_data.items():
							level_entity += 1
							level_task = 0
							self.print_line(level_project, level_entity_type, level_category, level_entity, entity_name)

							for task in tasks:
								level_task += 1
								self.print_line(level_project, level_entity_type, level_category, level_entity, level_task, task)
				else:
					level_entity = 0
					for entity_name, tasks in entity_data.items():
						level_entity += 1
						level_task = 0
						self.print_line(level_project, level_entity_type, level_entity, entity_name)

						for task in tasks:
							level_task += 1
							self.print_line(level_project, level_entity_type, level_entity, level_task, task)

	def save(self):
		from qshot import Path
		import socket, os
		path = Path(r'S:\pipeline\resources\msproject\csv\qshot_%s_%s.csv'\
		            % (qshot.USERNAME, socket.gethostname().lower()))
		path = path.append_date(now=True)
		path.write('\n'.join(self.TEXT))
		print path
		path.parent.startfile()
		return path

if __name__=='__main__':
	tasks = TaskList('Shot')
	tasks.print_()
	tasks.save()
##	try:
##		tasks = TaskList('Asset')
##		tasks.print_()
##		tasks.save()
##	except Exception as err:
##		import qshot.lib.error_handling as error
####		try:
####			error.ERROR(err, mail=False)
####		except:
####			error.ERROR(err, mail=True)
##
##		print '\n\n' + ('-'*80) + '\n\n'
##		#error.ERROR(err, mail=False)
##		#print '\n\n' + ('-'*80) + '\n\n'
##
##
##		raw_input('\nAn error has ocurredTake a screenshot of this window and send it to Jo')