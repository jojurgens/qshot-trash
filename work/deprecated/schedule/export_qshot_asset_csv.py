from __future__ import print_function
import os,sys
from qshot.qsix import unicode
from qshot.qsix import map2
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

from qshot import sdict, odict, USERNAME
from qshot.sql.model import Task, User, Asset
from qshot.config.tasks import Steps3
import qshot.config.tasks as config_tasks
import qshot.api as api
import qshot.api.cache as api_cache

STATUS = {
    'omt':	0,
    'wtg':	0,
    'hld':	0,
    'rdy':	0,
    'rej':	80,
    'ip':	50,
    'anim_ready':	55,
    'view':	51,
    'rev':	90,
    'apr':	95,
    'tfix':	96,
    'tchk':	97,
    'wish':	99,
    'fin':	100}

PROJECTNAME = 'kutoppen'
PROJECT_ID = '009' # Qvisten project id, not database id!
CUSTOM_FIELDS = False
SHOW_SHOTS = True
CATEGORY = False
TEST_API_SQA = False

# change usernames that are different in Qshot and Windows -
# Qshot name first, then Windows name
REPLACE_USERNAMES = {
    'Otto': 'Svein.Otto'
}

def _delete_locals(loc, keys):
	for k in keys:
		loc.pop(k, None)


class TaskList(object):
	def __init__(self, entity_type):
		self.steps = odict()
		for step in config_tasks.get_steps3(entity_type, PROJECTNAME):
			self.steps[step.code] = step
		del(step)

		users = User.find()
		users = dict((u.shortname, u) for u in users)

		self.project = api_cache.ProjectCache().get(PROJECTNAME)
		self.entity_type = entity_type
		self.TEXT = []

		if entity_type=='Asset':
			#api3_assets = find('Asset', projectname='kutoppen')
			#api3_assets.fetch_shots()
			# Fetch all tasks with assets
			#qshot 3 api version
			api3_tasks = api.find('Task', [['project_id','is',self.project['id']],
			                               ['asset_id', 'is_not','$NULL']])
			api3_assets = api3_tasks.fetch_assets()
			#shots_we_dont_need_this = api3_assets.fetch_shots()

			if TEST_API_SQA:
				sqa_tasks = Task.find(Task.projectname==PROJECTNAME,
					              Task.asset_id != None,
					              joinedload=['asset'],
					              order_by=[Task.code])
				API_TASKS = dict((t['id'], t) for t in api3_tasks)
				SQL_TASKS = dict((t['id'], t) for t in sqa_tasks)
				for id, task in API_TASKS.items():
					sqltask = SQL_TASKS[id]
					assert task['asset']['id'] == sqltask.__dict__['asset'].id
				del(sqa_tasks)
##		else:
##			tasks = Task.find(Task.projectname==PROJECTNAME,
##				              Task.shot_id != None,
##				              joinedload=['shot'],
##				              order_by=[Task.code])

		#print '\t'.join('Name Task Status Artist Duration'.split(' '))
		#self.TEXT.append('\t'.join('Name Task Status Artist Duration'.split(' ')))
		rows = sdict()
		LIMIT_STEP_TO_TYPE = {
		    'fur': ['char','char_subasset'],
		    'shapes': ['char','char_subasset'],
		    'setdress': ['set'],
		}
		EXCLUDE_STEPS_FROM_TYPE = {
		    'water': ['shapes','setdres']
		}

		for t in api3_tasks:
			if t.step.lower() in LIMIT_STEP_TO_TYPE\
			   and t.asset.type.lower() not in LIMIT_STEP_TO_TYPE[t.step.lower()]:
				print('SKIP 1', t.code)
				continue

			elif t.asset.type.lower() in EXCLUDE_STEPS_FROM_TYPE \
				and t.step.lower() in EXCLUDE_STEPS_FROM_TYPE[t.asset.type.lower()]:
					print('SKIP 2', t.code)
					continue

			else:
				username = ''
				if t.usernames:
					user = get_user(t.usernames, list(users.values()))
					if user:
						username = user.name_os

##				if t.usernames:
##					username = users[t.usernames].name
##					for qs, win in REPLACE_USERNAMES.items():
##						if t.usernames==qs:
##							username = qs
##				else:
##					username = ''

##				PROJECT_ID  = str(t.project.PROJECT_ID)
##				entity_type = t.link_type
				if entity_type=='Asset':
					if t.asset.retired:
						continue
					category    = t.asset.type.split(' ')[0]
					entity      = t.asset.code
##				else:
##					category    = t.shot.seqname
##					entity      = t.shot.code

				task        ='%s-%s' % (PROJECT_ID, t.code)
				status      = t.status or ''
##				duration    = t.duration or ''
##				if duration:
####					duration = '%s hrs' % (duration*7.5)
##					duration = '%s days' % duration
				if status in ('wtg','-1'):
					status = ''
				status_int = STATUS.get(status, 0)

##				prinxt '\t'.join([t.asset.code, t.code, status, username, str(duration)])
				rows.setdefault(PROJECT_ID, {'Asset':sdict(),
					                         'Shot': sdict()})
##				if CATEGORY or self.entity_type=='Shot':
##					rows[PROJECT_ID][self.entity_type].setdefault(category, sdict())
##					rows[PROJECT_ID][self.entity_type][category].setdefault(entity, [])
##				else:
				rows[PROJECT_ID][self.entity_type].setdefault(entity, [])

				entry = {
					'project':     t.project,
					'project_code':t.project.code,
				    'project_id':   t.project.project_id,
					'entity_type': self.entity_type,
					'task':       '%s-%s' % (PROJECT_ID, t.code),
					'weight':      self.steps[t.step].weight,
					'step':        t.step,
					'status':      str(status_int),
					'status_text': status,
					'start_date':  t.start_date,
					'due_date':    t.due_date,
					'due_date':    t.due_date,
					'status_text': status,
				    'worked':       t.worked or 0,
				    'days_adjust':  t.days_adjust or 0,
				    'bid_days':     t.bid_days or 0,
					'usernames':   username,
					'entity_type': 'Asset',
					'task_id':     t.id
				}
				if entity_type=='Asset':
					entry.update({
						'key': (PROJECT_ID, entity_type, category, entity),
						'entity': t.asset,
						'entity_code': t.asset.code,
						'asset_type': t.asset.type.split(' ')[0]
					})
##				else:
##					entry.update({
##					    'key': (PROJECT_ID, entity_type, t.shot.seqname, entity),
##					    'entity': t.shot,
##					    'entity_code': t.shot.code,
##					    'category': t.shot.seqname
##					})
##
##
##				if CATEGORY or self.entity_type=='Shot':
##					rows[PROJECT_ID][entity_type][category][entity].append(entry)
##				else:
				rows[PROJECT_ID][entity_type][entity].append(entry)

##self.tasks = rows

		#for category, entities in self.iter_categories():
		for entity_code, tasks in self.iter_entities():
			if not tasks:
				continue

			PROJECT_ID_BANANA, entity_type, category, entity = tasks[0]['key']
			tasks_sorted = sorted(tasks, key=lambda t: (t['weight'],t['task']))

##			if CATEGORY or self.entity_type=='Shot':
##				self.tasks[PROJECT_ID][entity_type][category][entity_code] = tasks_sorted
##			else:
			self.tasks[PROJECT_ID][entity_type][entity_code] = tasks_sorted
			#category[entity] = tasks_sorted
				#sort_by_step = dict(((self.steps[task['step'].weight], task['code']), task) for task in tasks)

				#entities
		#for t in self.iter_tasks():
		#	prinxt t['task'], t['step']

	def __getitem__(self, key):
		return self.tasks[key]

	def iter_projects(self):
		for PROJECT_ID, entity_types in self.tasks.items():
			yield PROJECT_ID, entity_types

	def iter_entity_types(self):
		for PROJECT_ID, entity_types in self.iter_projects():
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
##		if self.entity_type=='Shot':
##			for seqname, shotlist in self.iter_sequences():
##				for shotname, tasks in shotlist.items():
##					yield shotname, tasks
##		else:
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
			# skip duration
			row = [t['task'],
			     t['start_date'], t['due_date'], t['status'], t['status_text'],
			     t['usernames'], t['bid_days'], self.steps[t['step']]]
			#t['status_text'], t['project_code'], 'Asset', t['asset_type'], t['entity_code'])
			if CUSTOM_FIELDS:
				row.extend((t['project_code'], 'Asset', t['asset_type'], t['entity_code'], t['task_id'] ))
			row = [x or '' for x in row]
			line = '\t'.join(map2(str, row))
		else:
			line = u'\t'.join([unicode(args[-1]), '', '', ''])

		print('%s\t%s' % (number, line))
		self.TEXT.append('%s\t%s' % (number, line))

	def print_(self):
		level_project = 0
		#print '\t'.join(['WBS Number', 'Title', 'Assigned', 'Duration', '%Done', 'Status Text'])
		#Outline_Number	Name	Scheduled_Work	Start_Date	Finish_Date	Resource_Names

		# skip duration - Scheduled_Work
		headers = ['Outline_Level', 'Name',
		           'Start_Date', 'Finish_Date', 'Percent_Complete', 'Status Text',
		           'Resource_Names', 'Bid Days', 'Step'
		           #'Status Text', 'Project Name', 'Entity Type', 'Asset Type', 'Asset Name'
		           ]
		if CUSTOM_FIELDS:
			headers.extend(['Status Text', 'Project Name', 'Entity Type', 'Asset Type', 'Asset Name', 'Qshot Id'])

		print('\t'.join(headers))
		self.TEXT.append('\t'.join(headers))

		for PROJECT_ID, projects in self.tasks.items():
			level_project += 1
			level_entity_type = 0
			self.print_line(level_project, PROJECT_ID)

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
##		path = Path(r'S:\pipeline\resources\msproject\csv\qshot_asset_%s_%s.csv'\
##		            % (USERNAME, socket.gethostname().lower()))
		path = Path(r'S:\pipeline\resources\msproject\csv\%s_qshot_asset3.csv' % PROJECTNAME)
		#path = path.append_date(now=True)
		path.write('\n'.join(self.TEXT))
		print(path)
		path.parent.startfile()
		return path

if __name__=='__main__':
	tasks = TaskList('Asset')
	tasks.print_()
	path = tasks.save()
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