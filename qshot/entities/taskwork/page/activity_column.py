import qshot
import qshot.qgrid.formatters as frm
from qshot.gui.widgets import value_widgets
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

		FOO = False
		if not FOO:
			return

		for tw in taskworks: # tw=taskworks[0]
			formatting_args = dict(
			    tw = tw,
			    taskgroup = correct_taskgroup,
			    tw__tg_correct = (
			        'CHANGE TASKGROUP ON TW: '
			        if correct_taskgroup != tw.taskgroup else
			        'Correct TaskGroup on tw:'
			    ),
			    tw__task_tg_correct = (
			        'CHANGE TASKGROUP ON TASK:\n'
			        if correct_taskgroup != tw.task.taskgroup else ''
			    ),
			    tw__task_taskgroup = tw.task.taskgroup,
			    tw__taskgroup = tw.taskgroup,
			    tw__task = tw.task,
			    tw__task_entity = tw.task.asset or tw.task.sequence,
			)

			msg = (
		        '{tw__tg_correct} {taskgroup}\n'
		        '{tw__task_tg_correct}tw.taskgroup      = {tw__taskgroup}\n'
		        'tw.task.taskgroup = {tw__task_taskgroup}\n'
		        'tw                = {tw}\n'
		        'tw.task           = {tw__task}\n'
		        'tw.task.entity    = {tw__task_entity}\n'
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
	# january
	"""
JULIAN correct taskgroup byt wrong on task

Correct TaskGroup on tw: TaskGroup('fullgass/46: Animasjon / Char look (462034))', number=462034, id=2196)
CHANGE TASKGROUP ON TASK:
tw.taskgroup      = TaskGroup('fullgass/46: Animasjon / Char look (462034))', number=462034, id=2196)
tw.task.taskgroup = TaskGroup('sabeltann2/46: Animasjon / Char look (462034))', number=462034, id=1956)
tw                = TaskWork('fullgass / reodor_look - Julian (2024-01-26)', hours=7.5, id=158750)
tw.task           = Task('fullgass/reodor_look/Julian/', id=339450)
tw.task.entity    = Asset('fullgass/reodor', id=13748, type='Char')
changed: tw.taskgroup, tw.task.taskgroup

----------------------------------------------------------------------------------------------------
Correct TaskGroup on tw: TaskGroup('fullgass/46: Animasjon / Char look (462034))', number=462034, id=2196)
CHANGE TASKGROUP ON TASK:
tw.taskgroup      = TaskGroup('fullgass/46: Animasjon / Char look (462034))', number=462034, id=2196)
tw.task.taskgroup = TaskGroup('sabeltann2/46: Animasjon / Char look (462034))', number=462034, id=1956)
tw                = TaskWork('fullgass / reodor_look - Julian (2024-01-25)', hours=3.0, id=158751)
tw.task           = Task('fullgass/reodor_look/Julian/', id=339450)
tw.task.entity    = Asset('fullgass/reodor', id=13748, type='Char')
changed: tw.taskgroup, tw.task.taskgroup


JULIJA sabe/sperm comp misssaaaisgs

CHANGE TASKGROUP ON TW:  TaskGroup('sabeltann2/46: Animasjon / Comp (467020))', number=467020, id=2325)
CHANGE TASKGROUP ON TASK:
tw.taskgroup      = TaskGroup('spermageddon/COMP*', number=434228, id=1818)
tw.task.taskgroup = TaskGroup('spermageddon/COMP*', number=434228, id=1818)
tw                = TaskWork('sabeltann2 / q505.0_comp - Julija (2024-01-23)', hours=3.0, id=158248)
tw.task           = Task('sabeltann2/q505.0_comp//wtg', id=345531)
tw.task.entity    = Sequence('sabeltann2/q505.0', id=5146)
changed: tw.taskgroup, tw.task.taskgroup

----------------------------------------------------------------------------------------------------
CHANGE TASKGROUP ON TW:  TaskGroup('sabeltann2/46: Animasjon / Comp (467020))', number=467020, id=2325)
CHANGE TASKGROUP ON TASK:
tw.taskgroup      = TaskGroup('spermageddon/COMP*', number=434228, id=1818)
tw.task.taskgroup = TaskGroup('spermageddon/COMP*', number=434228, id=1818)
tw                = TaskWork('sabeltann2 / q505.0_comp - Julija (2024-01-24)', hours=3.5, id=158509)
tw.task           = Task('sabeltann2/q505.0_comp//wtg', id=345531)
tw.task.entity    = Sequence('sabeltann2/q505.0', id=5146)
changed: tw.taskgroup, tw.task.taskgroup




----------------------------------------------------------------------------------------------------
CHANGE TASKGROUP ON TW:  TaskGroup('spermageddon/LIGHT*', number=434226, id=1385)
tw.taskgroup      = TaskGroup('sabeltann2/46: Animasjon / Light (466020))', number=466020, id=2281)
tw.task.taskgroup = TaskGroup('spermageddon/LIGHT*', number=434226, id=1385)
tw                = TaskWork('spermageddon / q091.0_light - Borja (2024-01-19)', hours=3.5, id=158037)
tw.task           = Task('spermageddon/q091.0_light/Borja/apr', id=332541)
tw.task.entity    = Sequence('spermageddon/q091.0', id=4994)
changed: tw.taskgroup, tw.task.taskgroup

[evaluate selection on lines 100-137 from activity_column.py]
----------------------------------------------------------------------------------------------------
CHANGE TASKGROUP ON TW:  TaskGroup('spermageddon/LIGHT*', number=434226, id=1385)
tw.taskgroup      = TaskGroup('sabeltann2/46: Animasjon / Light (466020))', number=466020, id=2281)
tw.task.taskgroup = TaskGroup('spermageddon/LIGHT*', number=434226, id=1385)
tw                = TaskWork('spermageddon / q091.0_light - Borja (2024-01-16)', hours=5.0, id=158029)
tw.task           = Task('spermageddon/q091.0_light/Borja/apr', id=332541)
tw.task.entity    = Sequence('spermageddon/q091.0', id=4994)
changed: tw.taskgroup, tw.task.taskgroup

----------------------------------------------------------------------------------------------------
CHANGE TASKGROUP ON TW:  TaskGroup('spermageddon/LIGHT*', number=434226, id=1385)
tw.taskgroup      = TaskGroup('sabeltann2/46: Animasjon / Light (466020))', number=466020, id=2281)
tw.task.taskgroup = TaskGroup('spermageddon/LIGHT*', number=434226, id=1385)
tw                = TaskWork('spermageddon / q091.0_light - Borja (2024-01-17)', hours=7.5, id=158030)
tw.task           = Task('spermageddon/q091.0_light/Borja/apr', id=332541)
tw.task.entity    = Sequence('spermageddon/q091.0', id=4994)
changed: tw.taskgroup, tw.task.taskgroup

----------------------------------------------------------------------------------------------------
CHANGE TASKGROUP ON TW:  TaskGroup('spermageddon/LIGHT*', number=434226, id=1385)
tw.taskgroup      = TaskGroup('sabeltann2/46: Animasjon / Light (466020))', number=466020, id=2281)
tw.task.taskgroup = TaskGroup('spermageddon/LIGHT*', number=434226, id=1385)
tw                = TaskWork('spermageddon / q091.0_light - Borja (2024-01-18)', hours=7.5, id=158034)
tw.task           = Task('spermageddon/q091.0_light/Borja/apr', id=332541)
tw.task.entity    = Sequence('spermageddon/q091.0', id=4994)
changed: tw.taskgroup, tw.task.taskgroup

----------------------------------------------------------------------------------------------------
CHANGE TASKGROUP ON TW:  TaskGroup('spermageddon/LIGHT*', number=434226, id=1385)
tw.taskgroup      = TaskGroup('sabeltann2/46: Animasjon / Light (466020))', number=466020, id=2281)
tw.task.taskgroup = TaskGroup('spermageddon/LIGHT*', number=434226, id=1385)
tw                = TaskWork('spermageddon / q091.0_light - Borja (2024-01-19)', hours=3.5, id=158037)
tw.task           = Task('spermageddon/q091.0_light/Borja/apr', id=332541)
tw.task.entity    = Sequence('spermageddon/q091.0', id=4994)
changed: tw.taskgroup, tw.task.taskgroup

----------------------------------------------------------------------------------------------------
CHANGE TASKGROUP ON TW:  TaskGroup('spermageddon/LIGHT*', number=434226, id=1385)
tw.taskgroup      = TaskGroup('sabeltann2/46: Animasjon / Light (466020))', number=466020, id=2281)
tw.task.taskgroup = TaskGroup('spermageddon/LIGHT*', number=434226, id=1385)
tw                = TaskWork('spermageddon / q091.0_light - Borja (2024-01-23)', hours=7.5, id=158809)
tw.task           = Task('spermageddon/q091.0_light/Borja/apr', id=332541)
tw.task.entity    = Sequence('spermageddon/q091.0', id=4994)
changed: tw.taskgroup, tw.task.taskgroup

----------------------------------------------------------------------------------------------------
CHANGE TASKGROUP ON TW:  TaskGroup('spermageddon/LIGHT*', number=434226, id=1385)
tw.taskgroup      = TaskGroup('sabeltann2/46: Animasjon / Light (466020))', number=466020, id=2281)
tw.task.taskgroup = TaskGroup('spermageddon/LIGHT*', number=434226, id=1385)
tw                = TaskWork('spermageddon / q091.0_light - Borja (2024-01-15)', hours=2.5, id=157301)
tw.task           = Task('spermageddon/q091.0_light/Borja/apr', id=332541)
tw.task.entity    = Sequence('spermageddon/q091.0', id=4994)
changed: tw.taskgroup, tw.task.taskgroup
	"""

	# older
	"""
CHANGE TASKGROUP ON TW:  TaskGroup('spermageddon/LIGHT*', number=434226, id=1385)
CHANGE TASKGROUP ON TASK:
tw.taskgroup      = TaskGroup('sabeltann2/46: Animasjon / Light (466020))', number=466020, id=2281)
tw.task.taskgroup = TaskGroup('sabeltann2/46: Animasjon / Light (466020))', number=466020, id=2281)
tw                = TaskWork('spermageddon / q091.0_light - Borja (2024-01-12)', hours=5.5, id=157269)
tw.task           = Task('spermageddon/q091.0_light/Borja/rev', id=332541)
tw.task.entity    = Sequence('spermageddon/q091.0', id=4994)
changed: tw.taskgroup, tw.task.taskgroup


CHANGE TASKGROUP ON TW:  TaskGroup('sabeltann2/46: Animasjon / Char look (462034))', number=462034, id=1956)
tw.taskgroup      = TaskGroup('sabeltann2/46: Animasjon / Asset supervisor (462010))', number=462010, id=1953)
tw.task.taskgroup = TaskGroup('sabeltann2/46: Animasjon / Char look (462034))', number=462034, id=1956)
tw                = TaskWork('sabeltann2 / uniFemaleA_look - Randi (2024-01-05)', hours=0.5, id=157408)
tw.task           = Task('sabeltann2/uniFemaleA_look/Martina/rev', id=336906)
tw.task.entity    = Asset('sabeltann2/uniFemaleA', id=13707, type='Char')
changed: tw.taskgroup, tw.task.taskgroup


Bjarmi latest:
CHANGE TASKGROUP ON TASK:
tw.taskgroup      = TaskGroup('sabeltann2/46: Animasjon / Prop groom (462077))', number=462077, id=2115)
tw.task.taskgroup = TaskGroup('fullgass/46: Animasjon / Prop groom (462077))', number=462077, id=2212)
tw                = TaskWork('sabeltann2 / wigRichWoman_q005_groom - Bjarmi (2023-11-27)', hours=1.0, id=151427)
tw.task           = Task('sabeltann2/wigRichWoman_q005_groom/Bjarmi/fin', id=341896)
tw.task.entity    = Asset('sabeltann2/wigRichWoman_q005', id=13820, type='Prop')
changed: tw.taskgroup, tw.task.taskgroup


KRISTINA 7/8 nov tech/q15 layout

Correct TaskGroup on tw: TaskGroup('sabeltann2/46: Animasjon / Set look (462054))', number=462054, id=1999)
CHANGE TASKGROUP ON TASK:
tw.taskgroup      = TaskGroup('sabeltann2/46: Animasjon / Set look (462054))', number=462054, id=1999)
tw.task.taskgroup = TaskGroup('sabeltann2/46: Animasjon / Tech fix (463094))', number=463094, id=1988)
tw                = TaskWork('sabeltann2 / abraHavnTownSquareExt_look - Randi (2023-10-23)', hours=1.5, id=146203)
tw.task           = Task('sabeltann2/abraHavnTownSquareExt_look/Julian/ip', id=312605)
tw.task.entity    = Asset('sabeltann2/abraHavnTownSquareExt', id=13459, type='Set')
changed: tw.taskgroup, tw.task.taskgroup




Set taskgroup to: TaskGroup('sabeltann2/46: Animasjon / Char rig (462035))', number=462035, id=1960)
tw.taskgroup      = TaskGroup('bukkene/CHAR RIG*', number=434224, id=1078)
tw.task.taskgroup = TaskGroup('sabeltann2/46: Animasjon / Char rig (462035))', number=462035, id=1960)
tw                = TaskWork('sabeltann2 / uniMaleA_rig - Juliette B. (2023-11-07)', hours=1.0, id=148603)
tw.task           = Task('sabeltann2/uniMaleA_rig/Juliette B./ip', id=336922)
tw.task.entity    = Asset('sabeltann2/uniMaleA', id=13706, type='Char')
changed: tw.taskgroup, tw.task.taskgroup

----------------------------------------------------------------------------------------------------
Set taskgroup to: TaskGroup('sabeltann2/46: Animasjon / Char rig (462035))', number=462035, id=1960)
tw.taskgroup      = TaskGroup('bukkene/CHAR RIG*', number=434224, id=1078)
tw.task.taskgroup = TaskGroup('sabeltann2/46: Animasjon / Char rig (462035))', number=462035, id=1960)
tw                = TaskWork('sabeltann2 / uniChildB_rig - Juliette B. (2023-10-30)', hours=None, id=148338)
tw.task           = Task('sabeltann2/uniChildB_rig/Juliette B./wtg', id=336920)
tw.task.entity    = Asset('sabeltann2/uniChildB', id=13705, type='Char')
changed: tw.taskgroup, tw.task.taskgroup

----------------------------------------------------------------------------------------------------
Set taskgroup to: TaskGroup('sabeltann2/46: Animasjon / Char rig (462035))', number=462035, id=1960)
tw.taskgroup      = TaskGroup('bukkene/CHAR RIG*', number=434224, id=1078)
tw.task.taskgroup = TaskGroup('sabeltann2/46: Animasjon / Char rig (462035))', number=462035, id=1960)
tw                = TaskWork('sabeltann2 / uniFemaleA_rig - Juliette B. (2023-10-30)', hours=None, id=148339)
tw.task           = Task('sabeltann2/uniFemaleA_rig/Juliette B./wtg', id=336921)
tw.task.entity    = Asset('sabeltann2/uniFemaleA', id=13707, type='Char')
changed: tw.taskgroup, tw.task.taskgroup

----------------------------------------------------------------------------------------------------
Set taskgroup to: TaskGroup('sabeltann2/46: Animasjon / Char rig (462035))', number=462035, id=1960)
tw.taskgroup      = TaskGroup('bukkene/CHAR RIG*', number=434224, id=1078)
tw.task.taskgroup = TaskGroup('sabeltann2/46: Animasjon / Char rig (462035))', number=462035, id=1960)
tw                = TaskWork('sabeltann2 / uniMaleA_rig - Juliette B. (2023-10-30)', hours=None, id=148340)
tw.task           = Task('sabeltann2/uniMaleA_rig/Juliette B./ip', id=336922)
tw.task.entity    = Asset('sabeltann2/uniMaleA', id=13706, type='Char')
changed: tw.taskgroup, tw.task.taskgroup




BJARMI
Set taskgroup to: TaskGroup('sabeltann2/46: Animasjon / Prop groom (462077))', number=462077, id=2115)
tw.taskgroup      = TaskGroup('fullgass/46: Animasjon / Char groom (462037))', number=462037, id=2199)
tw.task.taskgroup = TaskGroup('sabeltann2/46: Animasjon / Char groom (462037))', number=462037, id=1955)
tw                = TaskWork('sabeltann2 / uniFemaleA_groom - Bjarmi (2023-11-07)', hours=None, id=148587)
tw.task           = Task('sabeltann2/uniFemaleA_groom/Bjarmi/apr', id=336912)
tw.task.entity    = Asset('sabeltann2/uniFemaleA', id=13707, type='Char')
changed: tw.taskgroup, tw.task.taskgroup
....................................................................................................



RANDI

Set taskgroup to: TaskGroup('sabeltann2/46: Animasjon / Tech fix (463094))', number=463094, id=1988)
tw.taskgroup      = TaskGroup('sabeltann2/46: Animasjon / Tech fix (463094))', number=463094, id=1988)
tw.task.taskgroup = TaskGroup('sabeltann2/46: Animasjon / Set look (462054))', number=462054, id=1999)
tw                = TaskWork('sabeltann2 / abraHavnTownSquareExt_look - Randi (2023-10-26)', hours=None, id=146935)
tw.task           = Task('sabeltann2/abraHavnTownSquareExt_look/Julian/ip', id=312605)
tw.task.entity    = Asset('sabeltann2/abraHavnTownSquareExt', id=13459, type='Set')
changed: tw.taskgroup, tw.task.taskgroup


	"""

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


def activityCellData(_, __, colConfig, rowData, hoursPage=False): # dataGetter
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