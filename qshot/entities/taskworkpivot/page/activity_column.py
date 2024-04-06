import qshot
import qshot.qt.qthelpers as qth
from qshot.qt import QtGui
from qshot import qgrid
import qshot.qgrid2.formatters
from qshot.gui.widgets import value_widgets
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
    TaskGroup.id            AS "taskgroup.id"

    FROM TaskGroup
        LEFT OUTER JOIN TaskGroupDefault ON TaskGroup.taskgroupdefault_id = TaskGroupDefault.id

    WHERE TaskGroup.retired = 0
    AND TaskGroup.project_id=%i
"""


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

		if qshot.USERNAME != 'jo.jurgens':
			return

		values = self.getTaskGroups(entities)
		addSections = hasattr(self, 'addSection')
		for category in sorted(values):
			if addSections:
				self.addSection(category)
			else:
				self.addSeparator()
				#qth.makeAction(self, category.upper(), enabled=False)

			activities = sorted(values[category], key=lambda ac: ac['code'])
			for ac in activities:
				prefix = '' if addSections else '   '
				qth.makeAction(self, prefix + ac['code'],
							   lambda x, v=ac: self.emitSave(v))

	def emitSave(self, value):
		LOG.warn('disabled save')
		return
		args = {
			'colname': 'taskgroup_id',
			'ids': [e['id'] for e in self._entities],
			'value': value['id']
		}
		self.signal_command.emit('save_multiple', args)

		args2 = {
			'colname': 'taskgroup_name',
			'ids': [e['id'] for e in self._entities],
			'value': value['code']
		}
		self.signal_command.emit('save_multiple', args2)

		args3 = {
			'colname': 'status',
			'ids': [e['id'] for e in self._entities],
			'value': 'taskgroupfix'
		}
		self.signal_command.emit('save_multiple', args2)

		from qshot.sql.model import TidsBiffen
		for e in self._entities:
			tb_args = dict(
				code='Change Activity on TaskWork %s' % e['id'],
				column='taskgroup_id',
				value=value.get('id'),
				taskwork_id=e['id'],
				user_id=e['user_id'],
			)
			tbrecord = TidsBiffen(**tb_args)
			tbrecord.add_to_session(commit=True)

	@classmethod
	def getTaskGroups(cls, taskworks):
		project_id = taskworks[0]['project.id']
		query = TASKWORK_QUERY % project_id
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
				'id': tg['taskgroup.id'],
				'code': taskgroup_name
			})
		return entries

class ActivityColumn(qgrid.columns.Column):
	def __init__(self, **kwargs):
		args = {
		    'code': 'code',
		    'nicename': 'Activity',
		    'datatype': 'str',
		    'editable': False,
		    'wordwrap': True,
		    #'listValues': taskworkpivot_cell.getFuckadoodle,
		    'cellContextMenu': ActivityMenu,
		    #'dataSetter': activity_column.activityDataSetter,
		    'html': True,
		    'cellContextMenuArgs': {
		        'addNew': False,
		        'addNewLabel': 'Add new type...',
		        'values':  []
		    }
		}
		super(ActivityColumn, self).__init__(**args)


	def dataSetter(self, x, xx, colConfig, rowData): # dataGetter
		statuses = [d['status'] for d in rowData[_.tpiv_dates].values() if d['hours']]
		if not statuses:
			color = 'lightgrey'
		elif list(set(statuses)) == ['apr']:
			color = 'lightgreen'
		else:
			color = 'lightblue'
		html = (
		    u'<b><font color={firstRowColor}>{label}</b></font>'
		    u'<br><font color=#969696>{number}'
		    .format(
		        firstRowColor=color,
		        label=rowData['taskgroup']['label'],
		        number=rowData['taskgroup']['number'],
		    )
		)
		if rowData['task']['link_type'] in ('Sequence', 'Asset'):
			html += (
				' - <font color=#969696>%s</font>'
				%  '_'.join(rowData['task']['code'].split('_')[:-1])
			.format(**rowData)
		)
		return {
		    'value':     u'{number} - {label}'.format(**rowData['taskgroup']),
		    'sortValue': u'{number} - {label}'.format(**rowData['taskgroup']),
		    'groupValue': rowData['taskgroup']['label'],
		    'display':    html
		}