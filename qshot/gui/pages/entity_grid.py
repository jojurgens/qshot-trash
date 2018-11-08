import time
import warnings
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
import qshot.loggers as loggers
import qshot.qgrid2.controller as qgrid_controller
import entity_grid_load

_LOGNAME = loggers.get_logname(__file__)

C = qshot.constants

class PageGrid(qgrid_controller.Controller):
	# Class inherits from qgrid_controller.Controller, which serves NO purpose
	# at the moment. Just considering whether to combine the two
	_log = loggers.register_logger(_LOGNAME+'.PageGrid')

	def __init__(self, APPX, DADDY,
	             page_type = '',
	             project = None,
	             projectname = '',
	             parent_widget = None,
	             modules = None,
	             gridConfig = None,
	             subtabNameHack = None,
	             columnConfig = None,
	             objectName2018  = None,
	             addCustomColumns = False,
	             logName = '',
	             **swallow):
		import qshot.api
		assert isinstance(page_type, basestring)
		assert isinstance(projectname, basestring)
		assert isinstance(parent_widget, QtGui.QWidget)
		#assert gridConfig is None or isinstance(gridConfig, dict)
		assert modules is None or isinstance(modules, dict)

		import qshot.core.application
		assert (isinstance(APPX, qshot.core.application.Application)
		        or any([x in str(APPX) for x in ('PublishApp', 'QcutApp', 'QshotApp')]))
		##assert isinstance(project, dict) or 'CachedEntity' in str(project)

		# no, don't register this class. Parent class Controller already does that
		#self.appx = qshot.core.connect_to_app2(self, APPX, 'PageGrid')
		#assert self in self.appx.registry.connected_dict['PageGrid']

##		#self._DADDY = DADDY # never accessed?
##		self.CONTROLLER = self # Needed for backwards compatibility

		# The methods in GridInject really belong to the main PageGrid class, but we
		# keep them in a separate class for the time being
		self.gridUpdater = GridInject(self)
##		self._pageGui = DADDY
##		if hasattr(DADDY, 'DADDY'):
##			self._parentPage = DADDY.DADDY
##		else:
##			self._parentPage = 'UUUUUNKNOOOOOOOOOOWN'
		self.gridConfig = gridConfig
		self.page_type = page_type
		self.projectname = projectname
		self._parent_widget = parent_widget
		self.modules = modules or {}
		if not qshot.beta.SHARE_DATA:
			self.ENTITY_LIST2 = []
##		self.RECEIVED = []
		self._selected_rows = []
		self._subtabNameHack = subtabNameHack
		self._logName = logName

		self.LOADER = entity_grid_load.GridLoader(self, APPX, project, parent=self,
		                                          pageType=self.page_type, DADDY=DADDY)

		if not columnConfig:
			if 'columns' in self.modules and callable(self.modules['columns']):
				columnClass = self.modules['columns']
			else:
				module = qshot.core.get_page_module(self.page_type, self.projectname,
				                                    'columns', modules=self.modules)
				columnClass = module.ColumnConfig
			# this shit, man - classes is passing the module, not the class. Need to refactor
			columnConfig = columnClass(projectname = project,
			                           gridConfig = self.gridConfig)

		if 'acceptDrops' not in self.gridConfig:
			self.gridConfig['acceptDropXXX'] = self.page_type in ['Shot', 'Asset', 'Assetfile']
		if 'enableDragXXX' not in self.gridConfig:
			self.gridConfig['enableDragXXX'] = self.page_type in ['Shot', 'Asset']

		qgrid_controller.Controller.__init__(self, # super
		                                     APPX = APPX,
		                                     parent = self._parent_widget,
		                                     classes = self.modules,
		                                     columnConfig = columnConfig.columns,
		                        			 columnConfigVersion = getattr(columnConfig, 'COLUMNCONFIG_VERSION', None),
		                                     #subtabNameHack = self._subtabNameHack,
		                                     objectName2018 = objectName2018,
		                                     logName = logName,
		                                     addCustomColumns = addCustomColumns,
		                                     **self.gridConfig)
		self.signal_modelDataEdited.connect(lambda x: self._onDataChanged(**x))
		self._views = self.viewManager
		self.select_rows_by_id = self.viewManager.selectRowsById


	if qshot.beta.SHARE_DATA:
		@property
		def ENTITY_LIST2(self):
			return self.DATA.gridRows18

	# big bug: This query is goddamn slow if the sequences have no tasks! 2014-05-02
	def __save(): pass

	def _onDataChanged(self, column, rows, value, caller='', highlight=False, hello=''):
		"""
		Usually signalled by Controller.signal_modelDataEdited - as well as Page
		'save _multiple`', 'save _multiple_sep2014', 'save _multiple_jan2017'.
		This calls APP.set_column_value(), then passes the result on to updateRows().
		"""
		# We really need a mthod like this on Page itself, to make it easy to
		# to set values without having to dig throigh obscure private methods.
		# Like when we want a custom gui to set values and have the grid update immediately.
		self._log.debug('%s - Data changed (%s)' % (self._logName, column))
		if CONFIG.debugging.grid_save_refactor:
			import entity_grid_save_refactor as save
			return save.GRID_onDataChanged(self, column, rows, value,
			                               caller, highlight, hello)

		if caller not in ('Model.setData', 'save'+'_multiple_jan2017',
		                  '_command_delegator>save'+'_multiple_sep2014'):
			qshot.RAISE_HELL("_onDataChanged caller='%s'" % caller)
		assert isinstance(column, basestring),  TypeError("'column' must be string")
		assert isinstance(rows, (list, tuple)), TypeError("'rows' must be list")
		assert isinstance(caller, basestring),  TypeError("'caller' must be string")
		assert isinstance(highlight, (bool, type(None))),       TypeError("'highlight' must be bool")
		assert isinstance(value, (basestring,int,float,bool)), TypeError("value")

		self.appx.window.setCursor(Qt.BusyCursor)

		if rows[0]['entity_type'] == 'Take'\
	       and (column=='status'\
	            or isinstance(column, dict) and column.get('code')=='status'):
			#228b status
			import qshot.programs.dragon.commands as take_commands
			changed = False
			for row in rows:
				changed_shot, changed_status = \
			        take_commands.set_take_status(row, value, widget=self.view3())
				if changed_shot or changed_status:
					changed = True
			if not changed:
				return

		result = self.appx.set_column_value(entity_type = rows[0]['entity_type'],
		                                    ids = [d['id'] for d in rows],
		                                    column = column,
		                                    value = value,
		                                    return_type='dict')

		# Move this to app: Returning only the changed columns AS WELL AS any
		# other affected columns - eg frames/seconds when changing cut_in/out
		changed = []
		for x in result:
			changed.append({'entity_type': x['entity_type'], 'id': x['id'],
			                column: x[column]})

		# Update the source data and delete any cached attributes on each row.
		# Todo: highligh cells
		self.gridUpdater.updateRows(changed, highlight=len(changed)>1, caller='PageGrid.onDataChanged')

		self.appx.window.setCursor(Qt.ArrowCursor)
		#self._emit_layoutChanged()

	def _emit_layoutChanged(self):
		self._log.debug('')
		self.model().layoutChanged.emit()

	def data(self):
		qshot.RAISE_HELL('grid.data()')
		return self.DATA

	# The view/view2 method should be deprecated, but needed for backwards compatibility
	def view(self):
		return self.views.currentView

	def view2(self):
		return self.views.currentView

	# replacing with this, just so we can find the usages more easily
	def view3(self):
		return self.views.currentView

	def scrollToById(self, ids):
		self._log.debug('%s - Scroll to id %s' % (self._logName, ids))
		if isinstance(ids, (int, long)):
			ids = [ids]
		scrollToIndex = None
		# todo: try to do this on first AND last row
		# todo: Have a Controller.ensureVisible() method
		for index in self.view3().getIndexes(): # index = self.view2().getIndexes()[0]
			item = index.internalPointer()
			if item.isGroupingRow:
				continue
			id = item.itemRowSourceData['id']
			if id==ids[0]:
				scrollToIndex = index
				break
		if scrollToIndex:
			self.view3().scrollTo(scrollToIndex, QtGui.QAbstractItemView.EnsureVisible)

	def _debug_info(self):
		errlog = {'ERRLOG:current_filters': self._current_filters,
		          'ERRLOG:entitylist': [x.get('ID') for x in self.ENTITY_LIST2],
		          'ERRLOG:selected': [x.treeItemx.get('id')['value']\
		                              for x in self.view3().getSelected()\
		                              if not x.treeItemx.isGroupingRow],
		          'ERRLOG:daddy': self.DADDY._debug_info(detailed=False),
		          'ERRLOG:view': self.view2()}
		return errlog


class GridInject(object):
	_log = loggers.register_logger('qshot.LOADING.GridInject')
	def __init__(self, grid):
		self.daddyGrid = grid

	def insertGridRows(self, rows, scrollTo=True, highlight=0, selectRows=True):#, selectRows=False, highlight=0):
		# This really belongs to Controller, but various issues with grid having to
		# have loaded first and so on.
		self._log.notice('')

		if not isinstance(rows, (list,tuple)):
			raise TypeError('39238: Expected list')

		if not all([type(x) is type(rows[0]) for x in rows]):
			raise TypeError('Elements of rows have different types')

		if any([isinstance(x, dict) for x in rows]):
			if qshot._QGRID_ENTITY:
				# by default, row data is just list of dicts. But we support
				# EntityList as well
				import qshot.api.entitylist as entitylist # lazy import
				rows = [entitylist.dict_to_entity(x['entity_type'], x) for x in rows]

		ids = [x['id'] for x in rows]
		if selectRows is True:
			selectRows = ids
		self.daddyGrid.LOADER.fillGrid(rows, inject=True, caller='PageGrid.insertGridRows',
		                          emit_selection_changed=True, highlight=highlight,
		                          selectRows=selectRows)

		if scrollTo:
			self.daddyGrid.scrollToById(ids[0])
		self.daddyGrid.model().layoutChanged.emit()

	def _updateChildTasks(self, tasks):
		"""
		Updates task summary cells (in Asset, Sequence, Shot pages)
		after saving tasks.

		:param list tasks: list of ``TaskEnity`` objects. Tasks are saved by
		``api_task.create_or_update()``, which returns ``TaskEntity`` objects for
		all tasks being updated, including those that have the same value already.
		"""
		self._log.debug('_updateChildTasks')#; step/column %s/%s = %s (%s tasks)' % (step, column, value, len(tasks)))
		if any([isinstance(t, dict) for t in tasks]):
			raise TypeError('Expected TaskEntity')

		if self.daddyGrid.page_type=='Task':
			raise Exception('Should be using inject_update_records()')

		tasks = dict((ent_id, t.extract()) for ent_id, t in tasks.items())
		orphans = {}
		# Update tasks that already exist on entities
		for entity_id, newtask in tasks.items():
			row = self.daddyGrid.DATA.find_one('id', entity_id)
			tasklist = row[qshot._RELX+'tasks']
			existing_task = [t for t in tasklist if t['id']==newtask['id']]
			if existing_task:
				existing_task[0].update(newtask)
			else:
				#orphans[entity_id] = newtask
				row[qshot._RELX+'tasks'].append(newtask)
			row._rowCachedAttributes18.clear()

	def updateRows(self, updatedEntities, highlight=False,
	               caller='', destroyCache=True, blockSignals=False):
		"""
		Applies updated data from list of records to corresponding rows.
		Records that aren't already displayed are ignored. Only columns
		specified in each ``updatedEntities`` entry ar modified - the rest
		are left untouched.

		[{'entity_type': 'Shot', 'id': 28272, 'title': u'titties'},
		 {'entity_type': 'Shot', 'id': 28277, 'title': u'titties'}]
		 """
		# Called by GridLoader.injectAssets_callback
		#           PageGrid.onDataChanged
		#           save_refactor.GRID_onDataChanged
		#           save_refactor._disgustingCustomColumnHack
		if caller not in ('GridLoader.injectAssets_callback', 'PageGrid.onDataChanged',
		                  'save_refactor.GRID_onDataChanged', 'save_refactor._disgustingCustomColumnHack'):
			qshot.RAISE_HELL('updateRows')

		for ent in updatedEntities:
			for k, v in ent.items():
				if k in ('tasks', 'assets'):
					# api.EntityList stupidity hack
					ent[qshot._RELX+k] = ent.pop(k)
					qshot.RAISE_HELL('TASKS/ASSETS')

		self._log.debug('updateRows (%i entities), caller: %s' % (len(updatedEntities), caller))
		self.daddyGrid.DATA.updateRows(updatedEntities)
		sourceData = self.daddyGrid.sourceData()

	def updateRows_OLD_STYLE(self, updatedEntities, highlight=False,
	                         caller='', destroyCache=True, blockSignals=False):

		for entry in updatedEntities:
			currentData = [e for e in sourceData if e['id']==entry['id']][0]

			for key, value in entry.items():
				# Handle injecting assets/tasks. Copied from injectColumn2017 - not in use yet
				if key=='tasks':
					qshot.RAISE_HELL('Copied this from injectColumn2017 - not in use yet')
					if qshot._QGRID_ENTITY: # breakpoint 2018-05-14
						rowdata.set_relationship_attr(key, inject_data, use_list=False)
					else:
						rowdata[qshot._RELX+key] = inject_data
				elif key=='assets':
					qshot.RAISE_HELL('Copied this from injectColumn2017 - not in use yet')
					# Cheap hack. We used to have separate html colors for this
					# but that has to wait
					inject_data = '#'.join([x['code'] for x in inject_data])
					if qshot._QGRID_ENTITY:
						rowdata.set_relationship_attr(key, inject_data, use_list=False)
					else:
						rowdata[qshot._RELX+key] = inject_data
				elif key not in ('id', 'entity_type'):
					currentData[key] = value

			# Find grid rows with ids matching those we want to update
			gridRows = self.daddyGrid.DATA.find('id', currentData['id'])
			if not gridRows:
				# Handle missing rows. Copied from injectColumn2017 - not in use yet
				# The row we're supposed to inject can't be found.
				# That's probably because the grid contents have changed in the
				# meantime, so just pretend like nothing happened and move on
				#
				# FixMe: Guess this should be done above when getting currentData,
				# but need to test that currentData doesn't contain entities that
				# are no longer displayed in the grid
				self._log.warn(u"Nothing to inject for '{key}' on {entity_type} {id}/{code}"
				               .format(key=key, **rowdata))
				continue

			for row in gridRows:
				for k, v in entry.items():
					if destroyCache:
						row._rowCachedAttributes18.clear()
					elif k in row._rowCachedAttributes18:
						row._rowCachedAttributes18.pop(k)

		if not highlight and not blockSignals:
			self.daddyGrid.MODEL.layoutChanged.emit()
		# Temporarily deprecated updateOthers functionality - Look for any
		# other cells that may have changed and update those

	def updateThumbnail(self, id, thumbnail):
		#row = self.daddyGrid.DATA.find_one('id', id)
		row = {'id': id}
		if isinstance(thumbnail, basestring):
			row['_thumbnail'] = thumbnail
		else:
			row['_thumbnail'] = str(thumbnail)
		row.pop('thumbnail', None)
		self.daddyGrid.updateRows([row])
		self.daddyGrid.VIEW.delegates['thumbnail']._loadedPixmaps.clear()

	def injectColumn2017(self, key, new_data, caller, highlight=NotImplemented):
		"""
		Applies updated data on cells in one specific column, for example
		task or version columns in shotlist.

		``key`` is name of column to be updated. ``data`` is dict ordered by
		entity id,  with values to inject.
		For example: ``key = 'shot_count';  data = {5087: 4, 5089: 0, 5106: 10}``

		key = 'version_latest'
		data = {25773: <VersionEntity q001.0_s001.0_comp_v002 (odd/46021)>,
                25774: <VersionEntity q001.0_s002.0_comp_v002 (odd/46024)>,
				25776: <VersionEntity q001.0_s004.0_comp_v003 (odd/46279)>,
				25905: <VersionEntity q001.0_s001.5_comp_v001 (odd/45953)>,
				26293: <VersionEntity q001.0_s005.0_comp_v001 (odd/47069)>}

		key = 'assets'
		data = {28277: [{'code': 'Ludvig', 'entity_type': 'Asset', 'hello': 'w30ejke309', 'id': 6557L, 'shortname': 'L','type': 'Char'},
		                 {'code': 'House Ext.', 'entity_type': 'Asset', ...

		key = 'Lu'
		data = {28272: False, 28277: False}
		"""
		self._log.nag('injectColumn2017 (%s on %i entities) - caller: %s' % (key, len(new_data), caller))
		if not caller.startswith('GridLoader') and caller not in ('reader.load_takes','assetboxes.save'):
			caller # breakpoint 2018-06-01
		dataNewStyle = []
		if key in ('tasks', 'assets'):
			# api.EntityList stupidity hack
			key = qshot._RELX+key
		for id, value in new_data.items():
			dataNewStyle.append({'id': id, key: value})
		self.daddyGrid.DATA.updateRows(dataNewStyle)
		return

	def __injectColumn2017_OLD_STYLE(self, key, new_data, caller, highlight=NotImplemented):
		DATA = {}
		loaded_rows = dict((x['id'],x) for x in self.daddyGrid.ENTITY_LIST2)
		if isinstance(new_data, list):
			new_data = dict((x['id'],x) for x in new_data)

		for row in self.daddyGrid.DATA.gridRows18:
			if row._rowCachedAttributes18:
				# If any of the columns being injected are already stored as
				# cached attributes (on task columns, for example), remove them
				# so that they are set again with the new data
				cache = row._rowCachedAttributes18
				if key=='tasks':
					[cache.pop(k) for k in cache.keys() if k.startswith('task:')]
				else:
					cache.pop(key, None) # 'assets' or '_assets'?

		for id, inject_data in new_data.items():
			if isinstance(inject_data, dict) and key!='version_latest':
				raise TypeError('new_data')
			rowdata = loaded_rows.get(id)

			if not rowdata:
				# The row we're supposed to inject can't be found.
				# That's probably because the grid contents have changed in the
				# meantime, so just pretend like nothing happened and move on
				##warnings.warn(u"Nothing to inject for '%s' on %s %s/%s"
				##              % (key, rowdata['entity_type'], rowdata['id'], rowdata['code']))
				continue

			# Stupid: We should have some way of knowing how the data should be
			# injected - probably set that in the grid's column config.

			if key=='tasks':
				# 2.6.8:
				# for name in ['task:'+step, 'task:%s.status_changed'%step,
				# 'task:%s.status_changed_by'%step]:
				#for entry in inject_data:
				if qshot._QGRID_ENTITY:
					rowdata.set_relationship_attr(key, inject_data, use_list=False)
				else:
					rowdata[qshot._RELX+key] = inject_data

			elif key=='assets':
				# Cheap hack. We used to have separate html colors for this
				# but that has to wait
				inject_data = '#'.join([x['code'] for x in inject_data])
				if qshot._QGRID_ENTITY:
					rowdata.set_relationship_attr(key, inject_data, use_list=False)
				else:
					rowdata[qshot._RELX+key] = inject_data
				continue
			else:
				C.grSave_saveTask # debugging
				rowdata[key] = inject_data


	##def destroyCache(self, column, ids):#, load_id=None, highlight=False):
	##	"""
	##	Destroy the cached value for given column. This is useful for columns
	##	whose displayed value are a combination of other columns (for example
	##	version summary). When the values change in the source columns, the
	##	,display value for the summary column needs to be recalculated. Deleting
	##	the cache forces it to be re-evaluated.
	##	"""
	##	for row in self.daddyGrid.DATA.gridRows18:
	##		if row['id'] in ids and row._rowCachedAttributes18:
	##			# If any of the columns being injected are already stored as
	##			# cached attributes (on task columns, for example), remove them
	##			# so that they are set again with the new data
	##			row._rowCachedAttributes18.pop(column, None)

	def _debug_info(self):
		return {'ERRLOG': 'not implemented'}
