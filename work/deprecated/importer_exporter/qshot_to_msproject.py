# -*- coding: latin1-*-

import qshot
from qshot import sdict, odict
from qshot.sql.model import Task, User
#from qshot.config.tasks import Steps3, STEP_STATUS_CONFIG
from qshot.config.tasks.step_status_config_2017 import STEP2017
#ASSETSTEP_WEIGHTS = STEP_STATUS_CONFIG.tasks.all.steps.Asset_numbers
from qshot.api.user import get_user
import qshot.sql.model as m

STATUS_WEIGHT = {
    'omt':	0,
    'wtg':	0,
    'hld':	0,
    'rdy':	0,
    'rej':	80,
    'ip':	50,
    'rev':	90,
    'apr':	95,
    'tfix':	96,
    'tchk':	97,
    'wish':	97,
    'fin':	100}


##def get_steps(entity_type):
##	STEPS = {}
##	if entity_type == 'Asset':
##		step_codes = ('design', 'model', 'proxy', 'texture', 'shading',
##		              'shapes', 'rig', 'sim', 'setdress')
##	else:
##		step_codes = ('layout', 'block', 'anim', 'sim', 'light', 'render', 'fx', 'vfx', 'comp')
##	for _i, _step in enumerate(step_codes):
##		STEPS[_step] = '%02d %s' % (_i, _step)
##	return STEPS

#STEPS = get_steps('Shot')
IGNORE_STEPS = ('edit','editorial', 'focus')
PROJECTNAME = 'kutoppen'
CATEGORY = False

##STEPS = {
##    'Asset': {
##        'design': 110,
##        'model': 120,
##        'texture': 130,
##        'look': 140,
##        'shapes': 150,
##        'rig': 160
##    },
##    'Sequence': {
##        'layout': 110,
##        'block': 120,
##        'anim': 130,
##        'cache_anim': 140,
##        'light': 150,
##        'render': 160,
##        'comp': 170}
##}

##STEPS = {
##    'design':  110,
##    'model':   120,
##    'texture': 130,
##    'look':    140,
##    'shapes':  150,
##    'rig':     160,
##
##    'layout':   210,
##    'block':    220,
##    'anim':     230,
##    'cache_anim': 240,
##    'light':    250,
##    'render':   260,
##    'comp':     270
##}


class TaskList(object):

	def __init__(self, projectname, entity_type):
		self.entity_type = entity_type
		self.projectname = projectname
##		self.steps = (Steps3().Shot if entity_type in ('Sequence','Shot')
##		              else Steps3().Asset)

		users = User.find()
		users = dict((u.shortname, u) for u in users)

		self.project_id = None
		self.TEXT = []

		if entity_type=='Asset':
			tasks = Task.find(Task.projectname==PROJECTNAME,
				              Task.asset_id != None,
			                  #Task.code.like('klara%'),
				              joinedload=['asset'],
				              order_by=[Task.code])
		else:
			tasks = Task.find(Task.projectname==PROJECTNAME,
				              Task.sequence_id!= None,
				              joinedload=['sequence'],
				              order_by=[Task.code])

		#print '\t'.join('Name Task Status Artist Duration'.split(' '))
		#self.TEXT.append('\t'.join('Name Task Status Artist Duration'.split(' ')))
		rows = sdict()
##		resolve = []
##		for t in tasks:
##			if t.usernames: # username
##				user = get_user(t.usernames, users.values())
##				resolve.append( '%s %s' % (t.usernames, user))
##				#print t.usernames, '>', username
##		for x in sorted(list(set(resolve))):
##			print x

		resolve = []
		for t in tasks:
			username = ''
			if t.usernames:
				user = get_user(t.usernames, users.values())
				if user:
					username = user.name_os

			project_id  = '999'#str(t.project.project_id)
			#entity_type = t.link_type
			if entity_type=='Asset':
				category    = t.asset.type.split(' ')[0]
				entity_name      = t.asset.code
			elif entity_type=='Sequence':
				category    = ''
				entity_name      = t.sequence.code
			else:
				category    = t.shot.seqname
				entity_name      = t.shot.code

			task        = '%s-%s' % (project_id, t.code)
			status      = t.status or ''
			if status in ('wtg','-1'):
				status = ''
			#status_int = STATUS_WEIGHT.get(status, 0)

			#prinxt '\t'.join([t.asset.code, t.code, status, username, str(duration)])
			rows.setdefault(project_id, {'Asset':sdict(),
			                             'Shot': sdict(),
			                             'Sequence': sdict()})

			if CATEGORY or self.entity_type=='Shot':
				rows[project_id][self.entity_type].setdefault(category, sdict())
				rows[project_id][self.entity_type][category].setdefault(entity_name, [])
			else:
				rows[project_id][self.entity_type].setdefault(entity_name, [])
			isinstance(t, m.Task)
			entity = t.asset
			stepnum = STEP2017.get(t.step,{}).get('weight', 9999)
			entry = {
				'project':      t.project,
				'project_code': t.project.code,
				'project_id':   t.project.project_id,
				'entity_type':  self.entity_type,
				'name':         entity.code, #'%s-%s' % (project_id, t.code),
				#'weight':       self.steps[t.step].weight,
				'step':         t.step,
				'stepnum':      stepnum,
				'status_weight': STEP2017.get(status, 0),
				'status':       t.status,
				'start_date':   t.start_date,
				'due_date':     t.due_date,
				'status_text':  status,
			    'worked':       t.worked or 0,
			    'days_adjust':  t.days_adjust or 0,
			    'bid_days':     t.bid_days or 0,
			    'remaining':    t.remaining or 0,
				'usernames':    username,
				'entity_type':  'Asset',
			    'task_id':      t.id
			}
			#if t.step in self.steps:
			#	entry['weight'] = self.steps[t.step]

			if entity_type=='Asset':
				entry.update({
				    'key': (project_id, entity_type, category, entity_name, stepnum),
				    'entity': t.asset,
				    'entity_code': t.asset.code,
				    'asset_type': t.asset.type.split(' ')[0]
				})
			elif entity_type=='Sequence':
				entry.update({
				    'key': (project_id, entity_type, t.sequence.code, entity_name),
				    'entity': t.shot,
				    'entity_code': t.shot.code,
				    'category': t.shot.seqname
				})
			else:
				entry.update({
				    'key': (project_id, entity_type, t.shot.seqname, entity_name),
				    'entity': t.shot,
				    'entity_code': t.shot.code,
				    'category': t.shot.seqname
				})

			for k,v in entry.items():
				if v is None:
					entry[k] = ''


			if CATEGORY or self.entity_type=='Shot':
				rows[project_id][entity_type][category][entity_name].append(entry)
			else:
				rows[project_id][entity_type][entity_name].append(entry)

		self.tasks = rows

		#for category, entities in self._iter_categories():
		for entity_code, tasks in self.iter_entities():
			if not tasks:
				continue

			project_id, entity_type, category, entity_name, x = tasks[0]['key']
			tasks_sorted = sorted(tasks, key=lambda t: t['key'])

			if CATEGORY or self.entity_type=='Shot':
				self.tasks[project_id][entity_type][category][entity_code] = tasks_sorted
			else:
				self.tasks[project_id][entity_type][entity_code] = tasks_sorted
			#category[entity_name] = tasks_sorted
				#sort_by_step = dict(((self.steps[task['step'].weight], task['code']), task) for task in tasks)

				#entities
		#for t in self._iter_tasks():
		#	prinxt t['task'], t['step']


	def __getitem__(self, key):
		return self.tasks[key]

	def _iter_projects(self):
		for project_id, entity_types in self.tasks.items():
			yield project_id, entity_types

	def _iter_entity_types(self):
		for project_id, entity_types in self._iter_projects():
			for entity_type, entity_data in entity_types.items():
				yield entity_type, entity_data

##	def _iter_categories(self):
##		for entity_type, entity_data in self._iter_entity_types():
##			for category, category_data in entity_data.items():
##				yield category, category_data

	def _iter_sequences(self):
		for entity_type, entity_data in self._iter_entity_types():
			for seqname, shots in entity_data.items():
				yield seqname, shots

	def iter_entities(self):
		if self.entity_type=='Shot':
			for seqname, shotlist in self._iter_sequences():
				for shotname, tasks in shotlist.items():
					yield shotname, tasks
		else:
			for entity_type, entity_list in self._iter_entity_types():
				for entity_code, task_list in entity_list.items():
					#for entity_code, task in task_data
					yield entity_code, task_list
		# IF SHOT: ITER SEQS
##		for category, category_data in self._iter_categories():
##			for entity_code, tasks in category_data.items():
##				yield entity_code, tasks

##	def _iter_tasks(self):
##		for entity, tasks in self.iter_entities():
##			for t in tasks:
##				yield t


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
			if step not in STEP2017:
				print 'UNSUPPORTED STEP', step, t
				return


			MAPPING = {'task_id':   'Text2',
				       'entity_id': 'Text1',
				       'step':      'Text4',
				       'frames':    'Text20',
				       'shotcount': 'Text21',
				       'bid_days':  'Text10',
				       'adjust':    'Number12',
				       'worked':    'Text11',
				       'remaining': 'Text13',}

			row = odict()
			row['Name']              = t['entity']['code']
			row['Active']            = 'Yes'
			row['Priority']          = '500'
			row[MAPPING['task_id']]  = t['task_id'] # Text2 > Qshot Task Id
			row['Unique Id']         = '' # Ms Project row id
			row[MAPPING['entity_id']]= t['entity']['id'] # Qshot Asset/Seq/Shot id
			row[MAPPING['step']]     = '%s %s' % (t['stepnum'], t['step'].capitalize())
			row['Resource Names']    = t['usernames']
			row[MAPPING['bid_days']] = str(t['bid_days']).replace('.',',')
			row[MAPPING['adjust']]   = str(t['days_adjust']).replace('.',',')
			row[MAPPING['worked']]   = str(t['worked']).replace('.',',')
			row['Percent_Complete'] = t['status_weight']
			row[MAPPING['frames']]   = ''
			row[MAPPING['shotcount']]= ''

##			#if CUSTOM_FIELDS:
##			#	row.extend((t['project_code'], 'Asset', t['asset_type'], t['entity_code'], t['task_id'] ))
			line = u'\t'.join(map(unicode, row.values()))
		else:
			line = '\t'.join([args[-1], '', '', ''])

		print u'%s\t%s' % (number, line)
		self.TEXT.append(u'%s\t%s' % (number, line))

	def print_(self):
		level_project = 0
		#print '\t'.join(['WBS Number', 'Title', 'Assigned', 'Duration', '%Done', 'Status Text'])
		#Outline_Number	Name	Scheduled_Work	Start_Date	Finish_Date	Resource_Names

		# shitcock hack

		MAPPING = {'task_id':   'Text2',
	               'entity_id': 'Text1',
	               'step':      'Text4',
	               'frames':    'Text20',
	               'shotcount': 'Text21',
	               'bid_days':  'Text10',
	               'adjust':    'Number12',
	               'worked':    'Text11',
	               'remaining': 'Text13',
	               }

		row = odict()
		row['Outline_Level']     = 0
		row['Name']              = 0
		row['Active']            = 0
		row['Priority']          = 0
		row[MAPPING['task_id']]  = 0
		row['Unique Id']         = 0
		row[MAPPING['entity_id']]= 0
		row[MAPPING['step']]     = 0
		row['Resource Names']    = 0
		row[MAPPING['bid_days']] = 0
		row[MAPPING['adjust']]   = 0
		row[MAPPING['worked']]   = 0
		row['Percent_Complete']  = 0
		row[MAPPING['frames']]   = 0
		row[MAPPING['shotcount']]= 0
		headers = row.keys()

		##if CUSTOM_FIELDS:
		##	headers.extend(['Status Text', 'Project Name', 'Entity Type', 'Asset Type', 'Asset Name', 'Qshot Id'])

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
		path = Path(r'S:\pipeline\resources\msproject\csv\qshot_%s_%s.csv' % (self.entity_type, self.projectname))
		path = path.append_date(now=True, format='%Y-%m-%d_%H.%M')
		path.write('\n'.join(self.TEXT), encoding='latin1')
		print path
		path.parent.startfile()
		return path

if __name__=='__main__':
	tasks = TaskList(PROJECTNAME, 'Asset')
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