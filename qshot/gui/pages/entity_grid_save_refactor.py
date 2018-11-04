"""
Over several years, there have been multiple different implementations of how
to save the grid - in both Qshot 2 and 3. We're collecting all the different
functionality in this one script, to try to make sense of them and reduce
everything down to ONE method.

Set qshot.config.debug2.grid_save_refactor to True to enable this.
"""
import qshot
from qshot import constants as C
from qshot.qt import QtGui, QtCore, Qt
import qshot.core
from entity_grid import PageGrid, GridInject
import qshot.loggers2 as loggers
LOG = loggers.getLogger(loggers.getLogName(__file__))

def emitSaveSignal(self, what, column, value):
	if what==C.grSave_saveTask:
		LOG.debug('%s - %s, %s' % (what, column, value))
		#self.__debug('emit_set_status %s' % (status_code))
		entities = []
		if self.first.sourcedata[C.ENTITY_TYPE]=='Task':
			step = self.first.sourcedata['step']
			for e in self.selectedEntities():
				entities.append({
				    '__code': e['code'], 'id': e['id'],
				    '__step': step,
				    C.HASH_TYPE: 'Task',
				    column: value,
				    '__'+C.grSave_saveTask: 'iw3dojwiojd'})
		else:
			LOG.debug('%s - %s, %s' % (what, column, value))
			step = self.first.kolumnConfig.step
			for entity in self.selectedEntities():
				tasks_by_step = dict((x['step'], x) for x in entity[qshot._RELX+'tasks'])
				task = tasks_by_step.get(step)
				if task:
					entities.append({
						'__code': task['code'], 'id': task['id'],
						'__step': step,
						C.HASH_TYPE: 'Task',
						column: value,
						'__'+C.grSave_saveTask: '302jh230'})
				else:
					entities.append({
						'__code': entity['code'], 'id': entity['id'],
						'__step': step,
						C.HASH_TYPE: entity[C.ENTITY_TYPE],
						column: value,
						'__'+C.grSave_saveTask: '3u39ue'})

		data = {
	        'step': step,
		    C.grSave_saveTask: 'e3od3owk',
	        C.grSave_multiColumns: [column],
		    C.grSave_entities: entities,
	        C.grSave_values: {column: value}
	    }
		LOG.debug('Emit %s' % C.grSave_saveTask)
		self.signal_command.emit(C.grSave_saveTask, data)

def GRID_onDataChanged(self, column, entities, value, caller='', highlight=False, hello=''):
	"""
	Sets the value for a *single* column on any number of entities to the *same* value.

	Most of the time, this is called when ``Model.setData()`` is called - but it
	can also be called by '`save _multiple`', 'save _multiple_sep2014', 'save _multiple_jan2017'.

	This calls APP.set_value(), then passes the result on to updateChangedColumn().

	Args example: ::

	 {'caller': 'Model.setData',
	  'column': 'code',
	  'highlight': False,
	  'entities': [{'code': u'09_tree_trunk_002', 'id': 1778L, ...}],
	  'value': u'asdad'}
	"""
	if caller not in ('Model.setData', 'save'+'_multiple_jan2017',
                      '_command_delegator>save'+'_multiple_sep2014',
	                  'details_scratch.save', 'setSails-buttonCallback'):
		qshot.RAISE_HELL("_onDataChanged caller='%s'" % caller)
##	if hello not in (:
##		qshot.RAISE_HELL('GRID_onDataChanged hello')
	assert isinstance(column, basestring),  TypeError("'column' must be string")
	assert isinstance(entities, (list, tuple)), TypeError("'entities' must be list")
	assert isinstance(caller, basestring),  TypeError("'caller' must be string")
	assert isinstance(highlight, (bool, type(None))),       TypeError("'highlight' must be bool")
	assert isinstance(value, (basestring,int,float,bool)), TypeError("value")
	entity_type = entities[0]['entity_type']
	ids = [x['id'] for x in entities]
	isinstance(self.appGrid, qshot.core.Application)

	self.appGrid.window.setCursor(Qt.BusyCursor)

	if entity_type == 'Take' and column=='status':
		self._log.debug('%s - Return _onTakeStatusChanged()' % self._logName)
		return _onTakeStatusChanged(self, rows, value)

	# -------------------------------------------------------------------------
	if (column==C.CLOTH_PROPT_HACK and entities[0]['entity_type']=='Asset'):
		_disgustingCustomColumnHack(self, entities, value)
		return
	# -------------------------------------------------------------------------

	self._log.debug('%s - Tell app to save stuff on %s/%s' % (self._logName, entity_type, ids))
	result = self.appGrid.api.set_column_value(entity_type = entity_type,
	                                           ids = ids,
	                                           column = column,
	                                           value = value,
	                                           return_type = 'dict')

	# Move this to app: Returning only the changed columns AS WELL AS any
	# other affected columns - eg frames/seconds when changing cut_in/out
	changed = []
	for ent in result:
		if column in ent:
			changed.append({'entity_type': ent['entity_type'],
				            'id': ent['id'],
				            column: ent[column]})
		else:
			qshot._CUSTOM_COLUMNS # ide helper
			custom_column = [c for c in ent[C.properties] if c['code'].endswith('/'+column)]
			if custom_column:
				changed.append({'entity_type': ent['entity_type'],
				                'id': ent['id'],
				                column: custom_column[0]['value']})
			else:
				qshot.RAISE_HELL('custom column fuckfail')

	# Update the source data and delete any cached attributes on each row.
	# Todo: highligh cells
	self._log.debug('%s - Save done - update grid' % self._logName)
	self.gridUpdater.updateRows(changed, highlight=len(changed)>1, caller='save_refactor.GRID_onDataChanged')
	self.appGrid.window.setCursor(Qt.ArrowCursor)


def _disgustingCustomColumnHack(self, entities, value):
	# Save asset custom_columns on shots, when change is made in
	# an asset list in gui. This is gonna be sooo fucking hacky, but
	# just need it to work so Raymond can get on with his thing.
	# Major refactor will be done later
	qshot._CUSTOM_COLUMNS # ide helper

	checkboxValues = dict((ass['id'], ass[C.CLOTH_PROPT_HACK])
	                      for ass in self.ENTITY_LIST2)
	#asset_ids = [ass['id'] for ass in assets if ass[c.CLOTH_PROPT_HACK]]
	shot_ids = [entities[0]['SHOT_IDS'][0]]

	for ent in entities:
		assert ent['entity_type'] == 'Asset'
		assert ent['id'] in checkboxValues
		checkboxValues[ent['id']] = value
	checkedAssets = [id for id, state in checkboxValues.items() if state]

	self._log.debug('Call appGrid.api.set_column_value to set %s = %s')
	result = self.appGrid.api.set_column_value('Shot',
	                                           ids = shot_ids,
	                                           column = C.CLOTH_PROPT_HACK,
	                                           value = checkedAssets,
	                                           return_type = 'dict')

	# inject changed value
	changed = [{
	    'entity_type': 'Asset',
	    'id': entities[0]['id'],
	    'customColumnJallaBalla': True,
	    C.CLOTH_PROPT_HACK: value}]

	self._log.debug('%s - Save done - update grid' % self._logName)
	self.gridUpdater.updateRows(changed, highlight=True,
	                            caller='save_refactor._disgustingCustomColumnHack')
	self.view3().repaint()

	# Oh my God, let's try to make Python BLEED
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
	    C.CLOTH_PROPT_HACK: shots[0][C.CLOTH_PROPT_HACK]
	}]

	shotpage = self.appGrid.page()
	shotpage.pageGrid.gridUpdater.updateRows(shotChanged, highlight=True,
	                                         caller='save_refactor._disgustingCustomColumnHack')
	self.appGrid.window.setCursor(Qt.ArrowCursor)
	shotpage.pageGrid.view3().repaint()


def _onTakeStatusChanged(self, rows, value):
	import qshot.programs.dragon.commands as take_commands
	changed = False
	for row in rows:
		changed_shot, changed_status = \
	        take_commands.set_take_status(row, value, widget=self.view3())
		if changed_shot or changed_status:
			changed = True
	if not changed:
		return


def PAGE_command_delegator(self, what, args):
	isinstance(self.pageGrid, PageGrid)
	if what==C.grSave_saveTask:
		saveTask2018(self, args)

	elif what=='save_multiple':
		if self.page_type=='Shot':
			import qshot.sm.gui.shotform_scratch as scratch
			scratch.save_MULTI_SHITBANG(self, **args)
		else:
			data = []
			for id in args['ids']:
				data.append({'entity_type': self.page_type, 'id': id})

			GRID_onDataChanged(self.pageGrid,
			                   column = args['colname'],
			                   entities = data,
			                   value = args['value'],
			                   caller = '_command_delegator>save_multiple')

	elif what=='save_multiple_sep2014':
		GRID_onDataChanged(self.pageGrid,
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
##		if self.page_type=='Shot':
##			import qshot.sm.gui.shotform_scratch as scratch
##			scratch.save_MULTI_SHITBANG(self, **args)
		GRID_onDataChanged(self.pageGrid, caller='save'+'_multiple_jan2017', **args)
		if 'tm' in args:
			print '_command_delegator SAVE',round(time.time()-args['tm'], 3), 'sec:'
		# from save _multiple_sep2014
##		if self.page_type == 'Take' and key=='main'
##		  or args.get('reloadGrid')):
##			self.reloadGridFromPage('saved Take.main')
##			if self.GUI.subTabParent():
##				self.GUI.subTabParent().reloadGridFromPage()



def saveTask2018(self, args):
	isinstance(self.pageGrid.gridUpdater, GridInject)
	import qshot.api.task as api_task # lazy import
	self.widget.setCursor(Qt.BusyCursor)
	currentSelection = self.selectedEntities()

	tasks = api_task.create_or_update(args['step'],
	                                  args[C.grSave_entities],
	                                  return_entities = True,
	                                  **args[C.grSave_values])
	if not tasks:
		# debug
		tasks = api_task.create_or_update(args['step'],
			                              args[C.grSave_entities],
			                              return_entities = True,
			                              **args[C.grSave_values])

	if tasks:
		if self.page_type=='Task':
			self.pageGrid.updateRows(tasks)
		else:
			injectData = {}
			for t in tasks:
				linkId = t[t['link_type'].lower()+'_id']
				injectData[linkId] = t
			self.pageGrid.gridUpdater._updateChildTasks(injectData)

	from qshot.entities.note.create_task_status_notes import show_taskstatus_notes_dialog
	note = show_taskstatus_notes_dialog(self.widget, self.page_type,
                                        args['step'], currentSelection,
                                        args['values'])
	if note and self.panels['noteWidget']:
		# todo: Reload parent when this is called from subtab
		self.panels['noteWidget'].reloadNotes()

	self.widget.setCursor(Qt.ArrowCursor)
