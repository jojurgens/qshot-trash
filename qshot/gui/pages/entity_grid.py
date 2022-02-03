import time
import warnings
import qshot
import qshot.constants as c
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
from qshot import loggers
import qshot.qgrid.controller as qgrid_controller
import entity_grid_load

C = qshot.constants

class PageGrid(qgrid_controller.Controller):
	# Class inherits from qgrid_controller.Controller, which serves NO purpose
	# at the moment. Just considering whether to combine the two
	_log = loggers.getLogger(__name__+'.PageGrid')
	_dataSavedSignal = QtCore.Signal(object, dict)
	finishedLoadingAllSignal = QtCore.Signal()

	def __init__(self, APPX, DADDY,
	             page_type = '',
	             project = None,
	             projectname = '',
	             parent_widget = None,
	             modules = None, # actually contains classes? Confusink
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
		##if modules:
		##	qshot.RAISE_HELL('Deprecated modules argument')

		import qshot.core.application
		assert (isinstance(APPX, qshot.core.application.Application)
		        or any([x in str(APPX) for x in ('PublishApp', 'QcutApp', 'QshotApp')]))

		# The methods in GridInject really belong to the main PageGrid class, but we
		# keep them in a separate class for the time being
		self.gridUpdater = GridInject(self)

		self.gridConfig = gridConfig
		self.page_type = page_type
		self.projectname = projectname
		self._parent_widget = parent_widget
		self.modules = modules or {}
		self._selected_rows = []
		self._subtabNameHack = subtabNameHack
		self.__name__ = logName

		self.LOADER = entity_grid_load.GridLoader(self, APPX, project, parent=self,
		                                          pageType=self.page_type, DADDY=DADDY)

		if not columnConfig:
			#if 'Columns' in self.modules and callable(self.modules['columns']):
			#	qshot.RAISE_HELL("'Columns' in self.modules")
			#	columnClass = self.modules['Columns']
			#else:
			module = qshot.core.get_page_module(self.page_type, self.projectname,
												c.QGRID_COLUMNS)#, modules=self.modules)
			columnClass = module.ColumnConfig

			# this shit, man - classes is passing the module, not the class. Need to refactor
			# FIXME: ColumnConfig should take argument `project`, not `projectname`
			columnConfig = columnClass(project, self.gridConfig)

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

	def __repr__(self):
		rpr = super(PageGrid, self).__repr__()
		try:
			return rpr.replace(' at ',
							   str(' (%s/%s) at ' % (self.projectname, self.page_type)))
		except:
			return rpr

	@property
	def ENTITY_LIST2(self):
		if not self.DATA:
			return [] # probably empty grid
		return self.DATA.gridRows18

	# big bug: This query is goddamn slow if the sequences have no tasks! 2014-05-02
	def __save(): pass

	def _onDataChanged(self, column, rows, value, caller='', highlight=False, hello=''):
		"""
		2020: Does anything other than ShotForm actually use this?

		Usually signalled by Controller.signal_modelDataEdited - as well as Page
		'save _multiple`', 'save _multiple_sep2014', 'save _multiple_jan2017'.
		This calls APP.set_column_value(), then passes the result on to updateRows().
		"""
		# We really need a method like this on Page itself, to make it easy to
		# to set values without having to dig through obscure private methods.
		# Like when we want a custom gui to set values and have the grid update immediately.
		self._log.debug('%s - Data changed (%s)' % (self.__name__, column))

		import entity_grid_save_refactor as save
		result = save.GRID_onDataChanged(self, column, rows, value,
										 caller, highlight, hello)
		self._dataSavedSignal.emit(self, {'column': column, 'rows': rows,
										  'value': value, 'result': result})

	def _emit_layoutChanged(self):
		self._log.debug('')
		self.model().layoutChanged.emit()

	def data(self):
		qshot.RAISE_HELL('grid.data()')
		return self.DATA

	# The view/view2 method should be deprecated, but needed for backwards compatibility
	def view(self):
		qshot.RAISE_HELL('grid.view()')
		return self.views.currentView

	def view2(self):
		qshot.RAISE_HELL('grid.view2()')
		return self.views.currentView

	# replacing with this, just so we can find the usages more easily
	def view3(self):
		return self.views.currentView

	def scrollToById(self, ids):
		self._log.debug('%s - Scroll to id %s' % (self.__name__, ids))
		if isinstance(ids, (int, long)):
			ids = [ids]
		scrollToIndex = None
		# todo: try to do this on first AND last row
		# todo: Have a Controller.ensureVisible() method
		for index in self.view3().getIndexes('PageGrid.scrollToById'): # index = self.view2().getIndexes()[0]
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
		errlog = {'ERRLOG:current_filters': self.LOADER._currentFilters,
		          'ERRLOG:entitylist': [x.get('ID') for x in self.ENTITY_LIST2],
		          'ERRLOG:selected': [x.treeItemx.get('id')['value']\
		                              for x in self.view3().getSelected()\
		                              if not x.treeItemx.isGroupingRow],
		          'ERRLOG:daddy': self.DADDY._debug_info(detailed=False),
		          'ERRLOG:view': self.view2()}
		return errlog

	def _gridUpdateRows(self, *args, **kwargs):
		# Placeholder for compatibility with crashy updateRows branch
		self.gridUpdater.updateRows(*args, **kwargs)


class GridInject(object):
	_log = loggers.getLogger('qshot.LOADING.GridInject')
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
		# Seems this is only used when udating tasks rom Gallery image viewer
		self._log.debug('_updateChildTasks')#; step/column %s/%s = %s (%s tasks)' % (step, column, value, len(tasks)))
		if any([isinstance(t, dict) for t in tasks]):
			raise TypeError('Expected TaskEntity')

		if self.daddyGrid.page_type=='Task':
			raise Exception('Should be using inject_update_records()')

		tasks = {ent_id: t for ent_id, t in tasks.items()}
		orphans = {}
		# Update tasks that already exist on entities
		for entity_id, newtask in tasks.items():
			row = self.daddyGrid.DATA._find_one_row('id', entity_id)
			tasklist = row[qshot.RELX+'tasks']
			existing_task = [t for t in tasklist if t['id']==newtask['id']]
			if existing_task:
				existing_task[0].update(newtask)
			else:
				#orphans[entity_id] = newtask
				row[qshot.RELX+'tasks'].append(newtask)
			row._rowCachedAttributes18.clear()

	def updateRows(self, updatedEntities, highlight=False,
	               caller='', destroyCache=True, blockSignals=False):
		"""
		Applies updated data from list of records to corresponding rows.
		Records that aren't already displayed are ignored. Only columns
		specified in each ``updatedEntities`` entry ar modified - the rest
		are left untouched.

		[{'entity_type': 'Shot', 'id': 28272, 'title': 'Foo'},
		 {'entity_type': 'Shot', 'id': 28277, 'title': 'Barf'}]
		 """
		#if caller not in ('GridLoader.injectAssets_callback',
		#				  'PageGrid.onDataChanged',
		#				  'save_refactor.GRID_onDataChanged',
		#				  'save_refactor._disgustingCustomColumnHack',
		#				  'shot_actions.addAssets',
		#				  'slate.Page.slateUpdated',
		#				  'slate.Page.takeUpdated',
		#				  'saveTask2018'):
		#	qshot.RAISE_HELL('updateRows')

		if not isinstance(updatedEntities, (list, tuple)):
			updatedEntities = [updatedEntities]
		for ent in updatedEntities:
			for k, v in ent.items():
				if k in ('tasks', 'assets'):
					# api.EntityList stupidity hack
					ent[qshot.RELX+k] = ent.pop(k)
					qshot.RAISE_HELL('TASKS/ASSETS')

		self._log.debug('updateRows (%i entities), caller: %s' % (len(updatedEntities), caller))
		self.daddyGrid.DATA.updateRows(updatedEntities)
##		sourceData = self.daddyGrid.sourceData()

	## Deleted GridInject.updateRows_OLD_STYLE()
	##  last seen in a74e5548fc3f0e7fb499d387faa53d1e68632af3 - last changed May 2018

	def updateThumbnail(self, id, thumbnail):
		row = {'id': id}
		if isinstance(thumbnail, basestring):
			row['_thumbnail'] = thumbnail
			row['thumbnail'] = qshot.thumbnail.extract_thumbnail(thumbnail) # thumb-json-2021
		else:
			row['_thumbnail'] = str(thumbnail)
			row['thumbnail'] = thumbnail

		self.daddyGrid.VIEW.delegates['thumbnail']._loadedPixmaps.clear()

		from qshot.qgrid2.config import CRASHY
		if CRASHY.deprecateInjectGrid:
			self.daddyGrid.LOADER.reload17()
		else:
			self.daddyGrid._updateRowsOnController([row]) # pretty much only use of this method on Controller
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
		if not caller.startswith('GridLoader') and caller not in ('reader.load_takes','assetboxes.save', 'shotform_assetboxes.save'):
			assert qshot._BREAKPOINT # breakpoint 2018-06-01
		dataNewStyle = []
		if key in ('tasks', 'assets'):
			# api.EntityList stupidity hack
			key = qshot.RELX+key
		for id, value in new_data.items():
			dataNewStyle.append({'id': id, key: value})
		self.daddyGrid.DATA.updateRows(dataNewStyle, secret='skdjksjd')
		return

	## Deleted GridInject.__injectColumn2017_OLD_STYLE()
	##  last seen in a74e5548fc3f0e7fb499d387faa53d1e68632af3 - last changed May 2018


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
