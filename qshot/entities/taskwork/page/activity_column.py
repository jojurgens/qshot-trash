import qshot
from qshot.lib import qdebug
import qshot.qgrid.formatters as frm
from qshot.gui.widgets import value_widgets
import qshot.qgrid2.formatters
from qshot.sql.model import TidsBiffen
from qshot.sql.model import TaskWork, TaskGroup
from qshot.apps.qclock.config import columnkeys as _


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
import logging
LOG = logging.getLogger(__name__)

class ActivityMenu(value_widgets.SimpleCellValueMenu):
	def __init__(self, parent, column, entities, values, **swallow):
		QtGui.QMenu.__init__(self, parent)
		LOG.debug('building menu')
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

	def emitSave(self, value):
		_debug = {
		    'boooh': [],
		    'value': value,
		    'biffer': []
		}
		taskworks = TaskWork.find(TaskWork.id.in_([e['id'] for e in self._entities]))
		correct_taskgroup = TaskGroup.find_one(TaskGroup.id==value['id'])

		LOG.warn('disabled save')

		FOO = False
		if not FOO:
			return

		for tw in taskworks: # tw=taskworks[0]
			formatting_args = dict(
			    tw = tw,
			    taskgroup = correct_taskgroup,
			    tw_tg_correct = (
			        'CHANGE TASKGROUP ON TW: '
			        if correct_taskgroup != tw.taskgroup else
			        'Correct TaskGroup on tw:'
			    ),
			    tw_task_tg_correct = (
			        'CHANGE TASKGROUP ON TASK:\n'
			        if correct_taskgroup != tw.task.taskgroup else ''
			    ),
			    tw_task_taskgroup = tw.task.taskgroup,
			    tw_taskgroup = tw.taskgroup,
			    tw_task = tw.task,
			    tw_task_entity = tw.task.asset or tw.task.sequence,
			)

			msg = (
		        '{tw_tg_correct} {taskgroup}\n'
		        '{tw_task_tg_correct}tw.taskgroup      = {tw_taskgroup}\n'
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


def taskCellData(_x, __x, colConfig, rowData): # dataGetter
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


def activityCellData(_x, __x, colConfig, rowData, hoursPage=False): # dataGetter
	if rowData['step']:
		html = u'<img src=":/step/%s"> ' % rowData['step']
	else:
		html = ''

	html += u'<b><font color=lightgreen>{label}</b></font>'
	if not hoursPage:
		html += (
	    u'<br>'
	    u'<font color=#B4B4B4>{number}: </font>'
	    u'<font color=lightblue>{category}</font>'
	)
	#if qshot.DEBUGMODE:
	#	html += '<font color=grey> #9sa</font>'
	html = html.format(
        number = rowData['taskgroup.number'],
        category = rowData['taskgroup.category'],
        label = rowData['taskgroup.label']
    )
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