import calendar
import qshot
from qshot import qgrid
from qshot.entities.task.page import task_columns
import qshot.qgrid.columns as qgrid_columns
import qshot.qgrid.formatters as frm
from qshot.entities.qclock.page.qclock_delegates import HoursDelegate
from qshot.gui.widgets import value_widgets
from qshot.apps.qclock.config import QCLOCK_DEV
import qshot.qgrid2.formatters
from qshot.sql.model import TidsBiffen
from qshot.sql.model import TaskWork, TaskGroup


def getFuckadoodle(x):
    x

TASKWORK_QUERY = """
SELECT IF (LENGTH(TaskGroup.category) > 0,
        TaskGroup.category,
        TaskGroupDefault.category_label
    ) AS "taskgroup.category",
    IF (LENGTH(TaskGroup.label) > 0,
        TaskGroup.label,
        TaskGroupDefault.label
    ) AS "taskgroup.label",
    TaskGroupDefault.category AS "tdef.category",
    TaskGroupDefault.number AS "tdef.number",
    TaskGroup.id            AS "taskgroup.id",
    TaskGroup.step          AS "taskgroup.step",
    TaskGroup.ended         AS "taskgroup.ended"

    FROM TaskGroup
        LEFT OUTER JOIN TaskGroupDefault ON TaskGroup.taskgroupdefault_id = TaskGroupDefault.id

    WHERE TaskGroup.retired = 0
    AND TaskGroup.project_id=%i
"""


import qshot.qt.qthelpers as qth
from qshot.qt import QtGui
from qshot.config.tasks.step import STEPS3

class ActivityMenu(value_widgets.SimpleCellValueMenu):
	def __init__(self, parent, column, entities, values, **swallow):
		QtGui.QMenu.__init__(self, parent)
		self._column = column
		self._entities = entities
		self._addNewLabel = False
		self.setStyleSheet('')
		if values:
			qshot.RAISE_HELL('Not supposed to get this argument')

		values = self.getTaskGroups(entities)
		active = {}
		ended = {}
		for category, taskgroups in values.items():
			for tg in taskgroups:
				if tg['ended']:
					ended.setdefault(category, [])
					ended[category].append(tg)
				else:
					active.setdefault(category, [])
					active[category].append(tg)

		addSections = hasattr(self, 'addSection')
		def addActions(menu, values):
			if qshot.USERNAME != 'jo.jurgens':
				from qshot import icons2 as qicons
				qth.makeAction(
			        menu, "Changing activities has been disabled because it's too bloody buggy at the moment. Please ask pipe to fix",
			        icon=qicons.icons.bug,
				    enabled=False
			    )
				return
			for category in sorted(values):
				if addSections:
					menu.addSection(category)
				else:
					menu.addSeparator()
					#qth.makeAction(self, category.upper(), enabled=False)

				activities = sorted(values[category], key=lambda ac: ac['code'])
				for ac in activities:
					prefix = '' if addSections else '   '
					step = STEPS3._all.get(ac['step'])
					qth.makeAction(
						menu, prefix + ac['code'],
						lambda x, v=ac: self.emitSave(v),
						step.icon.QIcon if step else None
					)
		addActions(self, active)
		if ended:
			endedMenu = QtGui.QMenu(self)
			endedMenu.setTitle('Ended')
			self.addMenu(endedMenu)
			addActions(endedMenu, ended)

		#for e in self._entities:
		#	data = qshot._entity_hash(e)
		#	if e['taskgroup']:
		#		data['orig_taskgroup'] = e['taskgroup'].copy()
		#	if e['task']:
		#		data['task'] = e['task'].copy()
		#	_debug['entities'].append(data)
        #
		#args1 = {
		#	'colname': 'taskgroup_id',
		#	'ids': [e['id'] for e in self._entities],
		#	'value': value['id']
		#}
		#JULIETTE_RIG = False
		#if JULIETTE_RIG:
		#	taskwork = TaskWork.find_one(TaskWork.id==self._entities[0]['id'])
		#	correct_taskgroup = TaskGroup.find_one(TaskGroup.id==1960)
		#	wrong_taskgroup = TaskGroup.find_one(TaskGroup.id==1078)
		#	taskwork.taskgroup = correct_taskgroup
		#	taskwork.task.taskgroup = correct_taskgroup
        #
		#	for e in self._entities:
		#		tb_args = dict(
		#			code='Change Activity on TaskWork %s (fuckshitBUGcock)' % e['id'],
		#			column='taskgroup_id',
		#			value=correct_taskgroup.id,
		#			taskwork_id=taskwork.id,
		#			user_id=self._entities[0]['user_id'],
		#		)
		#		tbrecord = TidsBiffen(**tb_args)
		#		tbrecord.add_to_session(commit=True)
		#	_debug['biffer'].append(tbrecord.id)
        #
        #
		#else:

	def emitSave(self, value):
		_debug = {
		    'boooh': [],
		    'value': value,
		    'biffer': []
		}
		taskworks = TaskWork.find(TaskWork.id.in_([e['id'] for e in self._entities]))
		correct_taskgroup = TaskGroup.find_one(TaskGroup.id==value['id'])

		FOO = False
		if not FOO:
			return

		for tw in taskworks: # tw=taskworks[0]
			formatting_args = dict(
			    tw = tw,
			    taskgroup = correct_taskgroup,
			    tw_task_taskgroup = tw.task.taskgroup,
			    tw_taskgroup = tw.taskgroup,
			    tw_task = tw.task,
			    tw_task_entity = tw.task.asset or tw.task.sequence,
			)

			msg = (
		        'Set taskgroup to: {taskgroup}\n'
		        'tw.taskgroup      = {tw_taskgroup}\n'
		        'tw.task.taskgroup = {tw_task_taskgroup}\n'
		        'tw                = {tw}\n'
		        'tw.task           = {tw_task}\n'
		        'tw.task.entity    = {tw_task_entity}\n'
		        'changed: tw.taskgroup, tw.task.taskgroup\n'
		        .format(**formatting_args)
		    )

			print('-'*100)
			print(msg)

			_debug['boooh'].append(msg)
			tw.taskgroup = correct_taskgroup
			tw.task.taskgroup = correct_taskgroup
			tw.debug =  msg
		TaskWork.commit()

		for e in self._entities: # e = self._entities[0]
			if e['hours']:
				tb_args = dict(
					code        = 'Change Activity on TaskWork %s (fuckshitBUGcock)' % e['id'],
					column      = 'taskgroup_id',
					value       = msg,
					taskwork_id = e['id'],
					user_id     = e['user_id'],
				)
				tbrecord = TidsBiffen(**tb_args)
				tbrecord.add_to_session(commit=True)
				_debug['biffer'].append(tbrecord.id)

		try:
			raise Exception('TaskGroup FUCKERY')
		except:
			qshot.report_exception(force=True)

##		self.signal_command.emit('save_multiple', args1)
##
##		args2 = {
##			'colname': 'taskgroup_name',
##			'ids': [e['id'] for e in self._entities],
##			'value': value['code']
##		}
##		self.signal_command.emit('save_multiple', args2)
##
##		args3 = {
##		    'colname': 'status',
##			'ids': [e['id'] for e in self._entities],
##			'value': 'taskgroupfix'
##		}
##		self.signal_command.emit('save_multiple', args3)
##
##		### Force update of Activity column - way too hard with all this shit code
##		##for e in self._entities:
##		##	#from qshot.api import resolve_one
##		##	#from qshot.api.taskwork import _get_taskwork_name
##		##	#task = resolve_one('Task', e['task'])
##        ##    #
##		##	#groupname, tw_name = _get_taskwork_name(
##		##	#    task = task,
##		##	#    entity = task.asset or task.sequence,
##		##	#    user = resolve_one('User', e['user']),
##		##	#    date = e['date']
##		##	#)
##		##	self.signal_command.emit('refreshCellOhMyGod', {
##		##		'colname': 'taskgroup.category_number',
##		##		'id': e['id'], 'value': value['number']
##		##	})
##		##	self.signal_command.emit('refreshCellOhMyGod', {
##		##		'colname': 'taskgroup.label',
##		##		'id': e['id'], 'value': value['code']
##		##	})
##		##	self.signal_command.emit('refreshCellOhMyGod', {
##		##		'colname': 'code',
##		##		'id': e['id'], 'value': e['code']
##		##	})
##		TIFFBIFF = 1
##		if TIFFBIFF:
##			from qshot.sql.model import TidsBiffen
##			for e in self._entities:
##				tb_args = dict(
##					code='Change Activity on TaskWork %s (fuckshitBUGcock)' % e['id'],
##					column='taskgroup_id',
##					value=value.get('id'),
##					taskwork_id=e['id'],
##					user_id=e['user_id'],
##				)
##				tbrecord = TidsBiffen(**tb_args)
##				tbrecord.add_to_session(commit=True)
##			_debug['biffer'].append(tbrecord.id)
##
##		# FAEN I HELVETE
##		#from qshot.sql.model import Task, TaskGroup
##		#correct_taskgroup = TaskGroup.find_one(TaskGroup.id==value['id'])
##		#task_ids = [e['task.id'] for e in self._entities]
##		#tasks = Task.find(Task.id.in_(task_ids))
##		#changes = {
##		#    'taskworks': qshot._entity_hash(self._entities),
##		#    'changes': []
##		#}
##		"""[Task(code='Regi - Regiss?r', id=311667)]
##		TaskGroup(code='REGISS?R*', projectname='pusling', id=1095, tb=3212103)"""
##		SATAN = False
##		if SATAN:
##			for t in tasks:
##				if t.taskgroup != correct_taskgroup:
##					changes['changes'].append({
##						'task':     qshot._entity_hash(t),
##						'previous_taskgroup': qshot._entity_hash(t.taskgroup),
##						'new_taskgroup': qshot._entity_hash(correct_taskgroup),
##					})
##					t.taskgroup = correct_taskgroup
##
##		if changes['changes']:
##			Task.commit()
##			qshot.report_message(
##			    'Updated taskgroup on task',
##			    level = 'warn',
##			    payload_data = changes,
##			    force = True
##			)
##		else:
##			qshot.report_message(
##			    'Changed taskgroups',
##			    level = 'warn',
##			    payload_data = changes,
##			    force = True
##			)



	@classmethod
	def getTaskGroups(cls, taskworks):
		project_id = taskworks[0]['project.id']
		query = TASKWORK_QUERY % project_id
		#query += ' AND TaskGroup.ended=0'
		from qshot.sql.helpers import execute_query
		taskgroups = execute_query(query)
		entries = {}
		hideHack = (
			'ANIM Karl', 'ANIM Insert Name', 'ANIM Ulrik', 'ANIM Christos',
			'ANIM David', 'ANIM Adrian', 'ANIM Ulrik Intern', 'ANIM William'
		)
		for tg in taskgroups:
			if any([tg['taskgroup.label'].startswith(x) for x in hideHack]):
				continue
			category = tg['tdef.category']
			if any([
				tg['taskgroup.label'].lower().startswith(asset_type)
				for asset_type in ('char', 'prop', 'set')
			]):
				category = category + ' (Asset)'
			entries.setdefault(category, [])
			taskgroup_name = (
				'%s %s / %s (%s)'
				% (tg['tdef.category'].split(' ')[0],
				   tg['taskgroup.category'],
				   tg['taskgroup.label'],
				   tg['tdef.number']))
			taskgroup_name = taskgroup_name.replace('\n', ' ').replace('\r', ' ')[:254]
			#boom = False
			##for asset_type in ('char', 'prop', 'set'):
			##	if tg['taskgroup.label'].lower().startswith(asset_type):
			##		asset_entries[asset_type].append({
			##		'id': tg['taskgroup.id'],
			##		'code': taskgroup_name
			##		})
			##		boom = True
			##		break

			#if not boom:
			entries[category].append({
				'id':    tg['taskgroup.id'],
				'code':  taskgroup_name,
			    'step':  tg['taskgroup.step'],
			    'ended': tg['taskgroup.ended']
			})
		return entries



def taskCellData(_, __, colConfig, rowData): # dataGetter
	if rowData['asset.id']:
		html = (
		    ''
			'<b>{assetname}</b>'
		    ' <font color=grey>({assettype}) </font>'
		)
	elif rowData['sequence.id']:
		html = (
			'<b><font color=lightblue>{seqname}</b></font>'
		)
	else:
		html = ''

	html = html.format(
	    seqname = rowData['sequence.code'] or rowData['asset.code'],
	    assetname = rowData['asset.code'] or rowData['asset.code'],
	    assettype = rowData['asset.type'],
	    username = rowData['username'],
	)
	# <><font color=grey>({nfi_number})</font>'
	return {
	    'value': rowData['sequence.code'] or rowData['asset.code'] or '',
	    'display': html
    }


def activityCellData(_, __, colConfig, rowData): # dataGetter
	html = (
	    u'<b><font color=lightgreen>{label}</b></font>'
	    u'<br>'
	    u'<font color=#B4B4B4>{number}: </font>'
	    u'<font color=lightblue>{category}</font>'
	    .format(
	        number = rowData['taskgroup.number'],
	        category = rowData['taskgroup.category'],
	        label = rowData['taskgroup.label']
	    )
	)
	# '- <font color=#EEE8AA>{username}</b></font>'
	# <><font color=grey>({nfi_number})</font>'

	return {
	    'value': u'{number} - {actv}'.format(
	        number = rowData['taskgroup.number'],
	        actv = rowData['taskgroup.label']
	    ),
	    'display': html
    }

def dateCellData(_, __, colConfig, rowData): # dataGetter
	cellData = frm.date_dataSetter(_, __, colConfig, rowData)
	text = cellData['display'].replace(', 00:00', '')
	if '\n' in text:
		html = '{}<br><font color=grey>{}<br></font>'.format(*text.split('\n'))
	else:
		html = text + '<br>'
	cellData['display'] = html
	cellData['group'] = cellData['display'].split('\n')[0]
	return cellData