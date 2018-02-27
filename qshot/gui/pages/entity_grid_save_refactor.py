"""
Over several years, there have been multiple different implementations of how
to save the grid - in both Qshot 2 and 3. We're collecting all the different
functionality in this one script, yto try to make sense of them and reduce
everything down to ONE method.

Set qshot.config.debug2.grid_save_refactor to True to enable this.
"""
from  qshot import constants as C
from qshot.qt import QtGui, QtCore, Qt
import qshot.core
from entity_grid import PageGrid, GridInject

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
	  'rows': [{'code': u'09_tree_trunk_002', 'id': 1778L, ...}],
	  'value': u'asdad'}
	"""
	if caller not in ('Model.setData', 'save_multiple_jan2017',
                      '_command_delegator>save_multiple_sep2014'):
		raise qshot.DebugError("_onDataChanged caller='%s'" % caller)
	##if hello not in (:
	##	raise qshot.DebugError('GRID_onDataChanged hello')
	assert isinstance(column, basestring),  TypeError("'column' must be string")
	assert isinstance(rows, (list, tuple)), TypeError("'rows' must be list")
	assert isinstance(caller, basestring),  TypeError("'caller' must be string")
	assert isinstance(highlight, (bool, type(None))),       TypeError("'highlight' must be bool")
	assert isinstance(value, (basestring,int,float,bool)), TypeError("value")

	isinstance(self.appx, qshot.core.Application)

	self.appx.window.setCursor(Qt.BusyCursor)

	if rows[0]['entity_type'] == 'Take' and column=='status':
		return _onTakeStatusChanged(rows, self, value)

	# fix later:
	# Always call App.validator when setting values, although its only used on Asset.code now.
	##if not not all([self.appx.gui.validate(self.page_type, column, value, rows):
	##	# Just reload whole grid, so updated value is removed.
	##	# Of course this should be done in a  better way
	##	self.reload()
	##	return

	# Look for validator method on the ColumnConfig. It might be better if App
	# handles that, but deal with later. Just want it to work RIGHT NOW.
	# Actuallly, there should be one place for both app/gui and model validators
	colConfig = self.CONTROLLER.columns().get(column)

	if colConfig and hasattr(colConfig, 'validate'):
		raise qshot.DebugError('colConfig.validate')

	elif colConfig and hasattr(colConfig, 'validateColumn'):
		if len(rows) != 1:
			raise qshot.FUCK_THIS_SHIT('sdlsdoojdojsd')
		success, value, message = colConfig.validateColumn(value, rows[0])
		if not success:
			self.appx.gui.show_error(message)
			self.LOADER.reload17(caller='validation failed')
			return

	ARGS = dict(entity_type = rows[0]['entity_type'],
	            ids = [d['id'] for d in rows],
	            key = column,
	            value = value,
	            return_type='dict')
	"""
	  {'entity_type': 'Asset',
	   'ids': [1394L],
	   'key': 'path_ref',
	   'return_type': 'dict',
	   'value': 'asd'}
	  """
	result = self.appx.api.set_column_value(**ARGS)

	# Move this to app: Returning only the changed columns AS WELL AS any
	# other affected columns - eg frames/seconds when changing cut_in/out
	changed = []
	for x in result:
		changed.append({'entity_type': x['entity_type'], 'id': x['id'],
	                    column: x[column]})

	# Update the source data and delete any cached attributes on each row.
	# Todo: highligh cells
	self.gridUpdater.updateChangedColumn(changed, highlight=len(changed)>1)
	self.appx.window.setCursor(Qt.ArrowCursor)


def _onTakeStatusChanged(rows, self, value):
	import qshot.programs.dragon.commands as take_commands
	changed = False
	for row in rows:
		changed_shot, changed_status = \
	        take_commands.set_take_status(row, value, widget=self.view2())
		if changed_shot or changed_status:
			changed = True
	if not changed:
		return

	#self._emit_layoutChanged()



def PAGE_command_delegator(self, what, args):
	isinstance(self.GRID, PageGrid)
	if what=='save_multiple':
		if self.page_type=='Shot':
			import qshot.sm.gui.shotform_scratch as scratch
			scratch.save_MULTI_SHITBANG(self, **args)
		else:
			data = []
			for id in args['ids']:
				data.append({'entity_type': self.page_type, 'id': id})

			GRID_onDataChanged(self.GRID,
			                   column = args['colname'],
			                   rowdata = data,
			                   value = args['value'],
			                   caller = '_command_delegator>save_multiple')

	elif what=='save_multiple_sep2014':
		GRID_onDataChanged(self.GRID,
		                   column = args['key'],
		                   rows = [{'entity_type': x[0], 'id': x[1]}
		                           for x in args['entities']],
		                   value = args['value'],
		                   highlight = args.get('highlight'),
		                   caller = '_command_delegator>save_multiple_sep2014')

	elif what=='save_multiple_jan2017':
		"""
		{'column': 'status',
		'hello': 93391019,
		'rows': [{'code': u'08_a-team_019_comp', 'entity_type': 'Task', 'id': 7687L}],
		'value': 'hand'}
		"""
##		if self.page_type=='Shot':
##			import qshot.sm.gui.shotform_scratch as scratch
##			scratch.save_MULTI_SHITBANG(self, **args)
		GRID_onDataChanged(self.GRID, caller='save_multiple_jan2017', **args)
		if 'tm' in args:
			print '_command_delegator SAVE',round(time.time()-args['tm'], 3), 'sec:'
		# from save_multiple_sep2014
##		if self.page_type == 'Take' and key=='main'
##		  or args.get('reloadGrid')):
##			self.reloadGridFromPage('saved Take.main')
##			if self.GUI.subTabParent():
##				self.GUI.subTabParent().reloadGridFromPage()


def PAGE_set_task_value(self, args):
	"""Usually called from taskmenu"""
	# Todo: Move this to app, merge with set_task_multiple_values()
	#self.__log.debug('')
	isinstance(self.GRID.gridUpdater, GridInject)
	import qshot.api.task as api_task # lazy import
	self.widget.setCursor(Qt.BusyCursor)

	saved_tasks = api_task.create_or_update(args['step'],
                                            args['entities'],
                                            return_entities = True,
                                            **args['values'])

	if saved_tasks:
		if self.page_type=='Task':
			if args['key']=='artist':
				args['key'] = 'usernames'
			self.GRID.gridUpdater.injectColumn2017(args['key'], saved_tasks,
		                                           'set_task_value')
		else:
			# todo 2017-05-13>
			# This method is getting both value and values as args
			#   {'entities': [('Task', 7700L)],
			#    'hello': '_TaskSummaryMenu_base.emit_signal() #484012',
			#    'key': 'status',
			#    'step': 'block',
			#    'value': 'rdy',
			#    'values': {'status': 'rdy'}}
			self.GRID.gridUpdater._injectTasksAfterSave(saved_tasks, args['step'],
		                                                args['key'], args['value'])

	from qshot.entities.note.create_task_status_notes import show_taskstatus_notes_dialog
	note = show_taskstatus_notes_dialog(self.widget, self.page_type,
                                        args['step'], self.selectedEntities(),
                                        args['values'])
	if note  and self.note_widget:
		# todo: Reload parent when this is called from subtab
		self.note_widget.reloadNotes()

	self.widget.setCursor(Qt.ArrowCursor)


def PAGE_set_task_multiple_values(self, step, entities, values, **swallow):
	# Todo: Move this to app, merge with set_task_value()
	self.widget.setCursor(Qt.BusyCursor)
	import qshot.api.task as api_task # lazy import
	assert isinstance(values, dict)

	for k, v in values.items():
		values[str(k)] = v
	api_task.create_or_update(step, entities, **values)

	import qshot.entities.note.create_task_status_notes as cr_notes
	create_status_note = \
        cr_notes.show_taskstatus_notes_dialog(self.widget, self.page_type, step,
                                              self.selectedEntities(), values)

	self.reloadGridFromPage('set_task_multiple_values', busyCursor=False)
	if create_status_note:
		self.note_widget.reloadNotes()
	self.widget.setCursor(Qt.ArrowCursor)