"""
Over several years, there have been multiple different implementations of how
to save the grid - in both Qshot 2 and 3. We're collecting all the different
functionality in this one script, to try to make sense of them and reduce
everything down to ONE method.
"""
from __future__ import print_function
from qshot.qsix import basestring, long

import time
import datetime as dt

import qshot
from qshot import api
from qshot import constants as c
from qshot.qt import QtGui, QtCore, Qt
import qshot.core
import qshot.gui.readers as rd
from . import entity_grid

from qshot import loggers
LOG = loggers.getLogger(__name__)


def emitSaveTaskSignal(self, what, column, value):
	if what==c.grSave_saveTask:
		LOG.debug('%s - %s, %s' % (what, column, value))
		entities = []
		if self.first.sourcedata[c.ENTITY_TYPE]=='Task':
			step = self.first.sourcedata['step']
			for e in self.selectedEntities():
				entities.append({
				    '__debug': (e['code'], step, 'iw3dojwiojd'),
				    'id': e['id'],
				    c.HASH_TYPE: 'Task',
				    column: value
				})
		elif self.first.sourcedata['entity_type'] == c.DEADLINE_ENTITY_TYPE:
			step = self.first.sourcedata['step']
			entities = self.selectedEntities()
		else:
			LOG.debug('%s - %s, %s' % (what, column, value))
			step = self.first.kolumnConfig.step
			for entity in self.selectedEntities():
				tasks_by_step = dict((x['step'], x) for x in entity[qshot.RELX+'tasks'])
				task = tasks_by_step.get(step)
				if task:
					entities.append({
					    '__debug': (task['code'], step, '302jh230'),
					    'id': task['id'],
					    c.HASH_TYPE: 'Task',
					    column: value
					})
				else:
					entities.append({
					    '__debug': ('NO_TASK', step, 'jUlebrUs22'),
					    'id': entity['id'],
					    c.HASH_TYPE: entity[c.ENTITY_TYPE],
					    column: value
					})

		data = {
		    'step': step,
		    c.grSave_saveTask: 'e3od3owk',
		    c.grSave_multiColumns: [column],
		    c.grSave_entities: entities,
		    c.grSave_values: {column: value}
		}
		self.signal_command.emit(c.grSave_saveTask, data)

def GRID_onDataChanged(self,     # type: entity_grid.EntityGrid
                       column,   # type: str
                       entities, # type: list[dict]
                       value,    # type: str | int | long | float | bool | dt.date | dt.datetime
                       caller = '',
                       highlight = False,
                       hello = ''
                       ):
	"""
	Sets the value for a *single* column on any number of entities to the *same* value.

	Most of the time, this is called when ``Model.setData()`` is called - but it
	can also be called by '`save _multiple`', 'save _multiple_sep2014',
	'save _multiple_jan2017'.

	This calls APP.set_value(), then passes the result on to updateChangedColumn().

	Args example: ::

	 {'caller': 'Model.setData',
	  'column': 'code',
	  'highlight': False,
	  'entities': [{'code': u'09_tree_trunk_002', 'id': 1778L, ...}],
	  'value': u'asdad'}
	"""
	assert isinstance(column, basestring), TypeError("'column' must be string")
	assert isinstance(entities, (list, tuple)), TypeError("'entities' must be list")
	assert isinstance(caller, basestring), TypeError("'caller' must be string")
	assert isinstance(highlight, (bool, type(None))), TypeError("'highlight' must be bool")
	assert isinstance(value, (basestring, int, long, float, bool, dt.date, dt.datetime)), TypeError("value")

	entity_type = entities[0]['entity_type']
	ids = [x['id'] for x in entities]
	isinstance(self.appGrid, qshot.core.Application)
	self.appGrid.window.setCursor(Qt.BusyCursor)

	# -------------------------------------------------------------------------
	if (column in (c.CUSTCOL_CLOTHSIM, c.CUSTCOL_HANDS, c.CUSTCOL_SWORD)
	    and entities[0]['entity_type'] == 'Asset'):
		_disgustingCustomColumnHack(self, column, entities, value)
		return
	# -------------------------------------------------------------------------

	self._log.debug('%s - Tell app to save stuff on %s/%s'
	                % (self._logName, entity_type, ids))

	columnConfig = self.COLUMNS.get(column)

	if entity_type=='TaskGroup' and column in ('merged_label', 'merged_category'):
		# Really havent figured this out yet, so just doing it here
		# All the saving stuff needs an absolutely total refactor anyway
		multiSaveMegaRefactorOhNo = True
		result = api.set_column_value(entity_type = 'TaskGroup',
		                              ids = ids,
		                              column = 'label' if column=='merged_label' else 'category',
		                              value = value,
		                              return_type = 'dict')
		changed = []
		for ent in result:
			if column=='merged_label':
				changed.append({
				    'entity_type': 'TaskGroup',
				    'id': ent['id'],
				    'label': value + '*DYNAMIC UPDATE*',
				    'merged_label': value,
				})
			else:
				changed.append({
				    'entity_type': 'TaskGroup',
				    'id': ent['id'],
				    'category': value + '*DYNAMIC UPDATE*',
				    'merged_category': value,
				})
	else:
		result = api.set_column_value(entity_type = entity_type,
		                              ids = ids,
		                              column = column,
		                              value = value,
		                              return_type = 'dict')

		# Move this to app: Returning only the changed columns AS WELL AS any
		# other affected columns - eg frames/seconds when changing cut_in/out
		changed = []
		for ent in result:
			if column in ent:
				changed.append({
				    'entity_type': ent['entity_type'],
				    'id': ent['id'],
				    column: ent[column],
				})
			else:
				custom_column = [
				    x for x in ent[c.CUSTOM_COLUMNS]
				    if x['code'].endswith('/' + column)
				]
				if custom_column:
					changed.append({
					    'entity_type': ent['entity_type'],
					    'id': ent['id'],
					    column: custom_column[0]['value'],
					})
				else:
					qshot.RAISE_HELL('custom column travesty')

	# Update the source data and delete any cached attributes on each row.
	# Todo: highligh cells
	self._log.debug('%s - Save done - update grid' % self._logName)
	assert c.QGRID_UPDATEROWS

	self._gridUpdateRows(rowData = changed,
	                     highlight = len(changed) > 1,
	                     caller = 'save_refactor.GRID_onDataChanged') # reloadRefactor
	self.appGrid.window.setCursor(Qt.ArrowCursor)
	return result


def _disgustingCustomColumnHack(self, colname, entities, value):
	# Save asset custom_columns on shots, when change is made in an asset
	# list in gui. This is sooo hacky, but just need it to work so Raymond
	# can get on with his thing. BigTime refactor will be done later
	assert c.CUSTOM_COLUMNS # ide helper

	checkboxValues = dict((ass['id'], ass[colname])
	                      for ass in self.ENTITY_LIST2)
	#asset_ids = [ass['id'] for ass in assets if ass[c.CUSTCOL_CLOTHSIM]]
	shot_ids = [entities[0]['SHOT_IDS'][0]]

	for ent in entities:
		assert ent['entity_type'] == 'Asset'
		assert ent['id'] in checkboxValues
		checkboxValues[ent['id']] = value
	checkedAssets = [id for id, state in checkboxValues.items() if state]

	self._log.debug('Call appGrid.api.set_column_value to set %s = %s')
	result = api.set_column_value('Shot',
	                              ids = shot_ids,
	                              column = colname,
	                              value = checkedAssets,
	                              return_type = 'dict')

	# inject changed value
	changed = [{
	    'entity_type': 'Asset',
	    'id': entities[0]['id'],
	    'customColumnJallaBalla': True,
	    colname: value}]

	self._log.debug('%s - Save done - update grid' % self._logName)
	assert c.QGRID_UPDATEROWS
	self._gridUpdateRows(changed, highlight=True,
	                     caller='save_refactor._disgustingCustomColumnHack')
	self.view3().repaint()

	# Somehow we need to update the parent shot grid - but we don't wanna spend
	# time on that now, so just do it in a quick and ugly way.
	# Get hold of parent Shot page - just FUCK it and go via app
	self._log.warn('Ugly shot page update hack')
	from qshot.api import find
	shots = find('Shot', id=shot_ids[0], map_entity=True)
	shots.fetch_custom_columns()

	shotChanged = [{
	    'entity_type': 'Shot',
	    'id': shot_ids[0],
	    colname: shots[0][colname]
	}]

	shotpage = self.appGrid.page()
	assert c.QGRID_UPDATEROWS
	shotpage.pageGrid._gridUpdateRows(shotChanged, highlight=True,
	                                  caller='save_refactor._disgustingCustomColumnHack')# reloadRefactor
	self.appGrid.window.setCursor(Qt.ArrowCursor)
	shotpage.pageGrid.view3().repaint()


def PAGE_command_delegator(self, what, args):
	# Nightmare code stuck in eternal refactor.
	# It's a mess, but it works
	isinstance(self.pageGrid, entity_grid.PageGrid)
	if what==c.grSave_saveTask:
		how = ('c.grSave_saveTask', 'saveTask2018')
		result = saveTask2018(self, args)

	elif what=='save_multiple':
		if self.page_type=='Shot':
			how = ('save_multiple-shot', '_uglyOldMultiSaveShots')
			changes = _uglyOldMultiSaveShots(self, **args)
		else:
			how = ('save_multiple', 'GRID_onDataChanged')
			data = []
			for id in args['ids']:
				data.append({'entity_type': self.page_type, 'id': id})

			result = GRID_onDataChanged(self.pageGrid,
			                            column = args['colname'],
			                            entities = data,
			                            value = args['value'],
			                            caller = '_command_delegator>save_multiple')

	elif what=='save_multiple_sep2014':
		how = ('save_multiple_sep2014', 'GRID_onDataChanged')
		result = GRID_onDataChanged(
		    self.pageGrid,
		    column = args['key'],
		    entities = [{'entity_type': x[0], 'id': x[1]} for x in args['entities']],
		    value = args['value'],
		    highlight = args.get('highlight'),
		    caller = '_command_delegator>save'+'_multiple_sep2014')

	elif what=='save_multiple_jan2017':
		# It SEEMS this is ONLY emitted by StatusContextMenu
		"""
        {'column': 'status',
        'hello': 93391019,
        'rows': [{'code': u'08_a-team_019_comp', 'entity_type': 'Task', 'id': 7687L}],
        'value': 'hand'}
        """
		how = ('save_multiple_jan2017', 'GRID_onDataChanged')
		result = GRID_onDataChanged(self.pageGrid, caller='save'+'_multiple_jan2017', **args)
		if 'tm' in args:
			print('_command_delegator SAVE', round(time.time()-args['tm'], 3), 'sec:')

def _uglyOldMultiSaveShots(self, colname, ids, value):
	# Worthless shit code, gonna refactor
	LOG.debug('_uglyOldMultiSaveShots')
	data = []
	for id in ids:
		data.append({'entity_type': 'Shot', 'id': id})

	goToHellYouPieceOfShit = getattr(self, 'formGrid', self.pageGrid)
	goToHellYouPieceOfShit._onDataChanged(colname, data, value,
	                                      caller = 'details_scratch.save_MULTI_SHITBANG')
	try:
		name = self.formGrid.COLUMNS[colname]['nicename']
		try:
			if len(ids)==1:
				self.form.show_message(['Saved %s on 1 shot' % name])
			else:
				self.form.show_message(['Saved %s on %i shots' % (name, len(ids))])
		except Exception as err:
			print(err)
	except:
		pass

qshot._SPAGHETTI = 'save tasks need total refactor'
def saveTask2018(self, args):
	self._log.debug('Save task')
	isinstance(self.pageGrid.gridUpdater, entity_grid.GridUpdater)
	import qshot.api.task as api_task # lazy import
	self.widget.setCursor(Qt.BusyCursor)
	currentSelection = self.selectedEntities()

	tasks = api_task._deprecated_create_update(args['step'],
	                                           args[c.grSave_entities],
	                                           return_entities = True,
	                                           **args[c.grSave_values])
	if not tasks:
		# debug
		tasks = api_task._deprecated_create_update(args['step'],
		                                           args[c.grSave_entities],
		                                           return_entities = True,
		                                           **args[c.grSave_values])
	if not all([isinstance(x, dict) for x in tasks]):
		# Disgusting bugs here - we're using ugly old api_task._deprecated_create_update().
		# Among other things, it returns entities or records, and we need tasks
		# that have been fetched by reader in order to insert a bunch of extra
		# columns. We won't fix more than asolutely necessary
		task_ids = [t.id for t in tasks]
		tasks2 = rd.find_tasks([['id','is', task_ids]])
		try:
			tasks = tasks2._raw
		except:
			tasks = tasks2

	if tasks:
		if self.page_type=='Task':
			assert c.QGRID_UPDATEROWS
			self.pageGrid._gridUpdateRows(tasks, caller='saveTask2018') # qclock
		else:
			injectData = {}
			for t in tasks:
				linkId = t[t['link_type'].lower()+'_id']
				injectData[linkId] = t
			self.pageGrid.gridUpdater._updateChildTasks(injectData)

	self.widget.setCursor(Qt.ArrowCursor)
	if 'status' in args['values']:
		showNoteDialog(self, args, currentSelection)

def showNoteDialog(self, args, currentSelection):
	"""
	Show Note dialog if new status is Rejected, TechFix or Pause
	"""
	import qshot.entities.note.create_task_status_notes as crnote
	status = args['values']['status']
	if status in crnote._SHOW_DIALOG_WHEN_SETTING_STATUSES:
		note = crnote.showTaskStatusNotesDialog(
		    parent = self.widget,
		    entity_type = self.page_type,
		    step = args['step'],
		    entities = currentSelection,
		    status = status
		)
		if note and self.rightPane:
			# todo: Reload parent when this is called from subtab
			crnote._reloadNotePanelUglyHack(self)

	if args['step'] == 'anim' \
	   and all([e.get('status') in ('apr', 'fin')
	             for e in args['entities']]):
		self._command_delegator(c.SUBMIT_CACHE,
		                        {'show_question': True,
		                                 'message': ('Do you want to submit a final cache'
		                                             ' of approved shots?')})
