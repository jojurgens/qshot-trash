__all__ = ['PageGrid', 'GridUpdater']

import qshot
from qshot.qsix import basestring
import qshot.constants as c
from qshot.qt import QtGui, QtCore
import qshot.core
from qshot import loggers
from qshot import qgrid
from . import get_page_module
from . import entity_grid_load

if qshot.TYPE_CHECKING:
	import qshot.application
	import qshot.api
	import qshot.thumbnail
	import qshot.gui.pages._stuff
	from qshot.qgrid2.columns import ColumnConfig, ColumnConfig2, ColumnConfig3 # type: ignore


class PageGrid(qgrid.Controller):
	# Class inherits from qgrid.Controller, which serves NO purpose
	# at the moment. Just considering whether to combine the two
	_log = loggers.getLogger(__name__+'.PageGrid')

	_dataSavedSignalFromPageGrid = QtCore.Signal(object, dict)

	finishedLoadingAllSignal = QtCore.Signal()
	"""
	Similar to the standard grid signal that is emitted when grid has
	been populated - `signal_data_loaded` - but this is only emitted after
	ALL data has been loaded, so that reciever also gets data that is lazy
	loaded after the main grid data is loaded.

	For example, after the shot data has been loaded into the shot grid
	(haha), we then load connected assets, tasks and versions. The shot
	details form needs access to ALL data - assets and main version, for
	example - so we delay refreshing it until all related data is loaded and
	this signal is emitted.
	"""

	def __init__(self,
				 APPX,                      # type: qshot.core.Application | qshot.application.QshotApp
				 DADDY,                     # type: qshot.gui.pages.entity_page_gui.EntityPage_Gui
				 page_type = '',            #
				 project = None,            # type: dict | None | qshot.api.ProjectEntity
	             projectname = '',          #
	             parent_widget = None,      # type: qshot.gui.pages._stuff.EntityPage_mainWidget | QtGui.QWidget | None
	             classes_or_modules = None, # type: dict | None
	             gridConfig = None,         # type: qshot.sdict | dict | None
	             subtabNameHack = None,     #
	             columnConfig = None,       # type: ColumnConfig | ColumnConfig2 | ColumnConfig3 | None
	             objectName2018  = '',      #
	             logName = '',              #
	             **swallow):
		if any([columnConfig, subtabNameHack, ]):
			qshot.RAISE_HELL('okay, its used')

		assert isinstance(page_type, basestring)
		assert isinstance(projectname, basestring)
		assert isinstance(parent_widget, QtGui.QWidget)
		#assert gridConfig is None or isinstance(gridConfig, dict)
		assert classes_or_modules is None or isinstance(classes_or_modules, dict)
		classes = classes_or_modules or {}

		# The methods in GridUpdater really belong to the main PageGrid class, but we
		# keep them in a separate class for the time being
		self.gridUpdater = GridUpdater(self)

		# can we deprecate any of these?
		self.gridConfig = gridConfig
		self.page_type = page_type
		self.projectname = projectname
		self._parent_widget = parent_widget
		self._selected_rows = []
		self._subtabNameHack = subtabNameHack
		self.__name__ = logName

		self.LOADER = entity_grid_load.GridLoader(self, APPX, project, parent=self,
		                                          pageType=self.page_type, DADDY=DADDY)

		if not columnConfig:
			if c.QGRID_COLUMNCONFIG in classes:
				columnClass = classes[c.QGRID_COLUMNCONFIG]
			else:
				module = get_page_module(self.page_type, self.projectname, c.QGRID_COLUMNCONFIG)
				columnClass = module.ColumnConfig # type: ignore

			# FIXME: ColumnConfig should take argument `project`, not `projectname`
			columnConfig = columnClass(project, self.gridConfig) # type: ColumnConfig | ColumnConfig2 | ColumnConfig3

		qgrid.Controller.__init__(self, # super
								  APPX = APPX,
								  parent = self._parent_widget,
								  classes = classes,
								  columnConfig = columnConfig,#.columns,
								  #subtabNameHack = self._subtabNameHack,
								  objectName2018 = objectName2018,
								  logName = logName,
								  **self.gridConfig)
		self.signal_modelDataEdited.connect(self._onDataChanged)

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

	def _onDataChanged(self, data):
		"""
		2020: Does anything other than ShotForm actually use this?
		2022: Oh yes it does

		Usually signalled by Controller.signal_modelDataEdited - as well as Page
		'save _multiple`', 'save _multiple_sep2014', 'save _multiple_jan2017'.
		This calls APP.set_column_value(), then passes the result on to updateRows().

		Example: ::

		    {'caller': 'Model.setData',
		    'column': 'hours',
		    'rows': [{'code': u'2022/4 - Pipeline / IT-Drift - Jo J. - Py3',
		             'entity_type': 'QoreEntry',
			         'id': 12624}],
		    'value': u'2'}

		"""
		# We really need a method like this on Page itself, to make it easy to
		# to set values without having to dig through obscure private methods.
		# Like when we want a custom gui to set values and have the grid update immediately.
		# column, rows, value, caller, highlight, hello=''
		self._log.debug('%s - Data changed (%s)' % (self.__name__, data['column']))
		data['entities'] = data.pop('rows') # so much ugliness

		import qshot.gui.pages.entity_grid_save_refactor as save
		save.GRID_onDataChanged(self, **data)
		self._dataSavedSignalFromPageGrid.emit(self, data)

	def _emit_layoutChanged(self):
		self._log.debug('')
		self.model()._emitLayoutChanged()

	def data(self):
		qshot.RAISE_HELL('grid.data()')
		return self.DATA

	# The view/view2 method should be deprecated, but needed for backwards compatibility
	def view(self):
		qshot.RAISE_HELL('grid.view()')
		return self.viewManager.currentView

	def view2(self):
		qshot.RAISE_HELL('grid.view2()')
		return self.viewManager.currentView

	# replacing with this, just so we can find the usages more easily
	def view3(self):
		# type () -> qgrid.view._ViewBase | qgrid.TreeView | qgrid.ListView
		return self.viewManager.currentView

	# reloadRefactor - deleted scrollToById
	def _debug_info(self):
		errlog = {'ERRLOG:current_filters': self.LOADER._currentFilters,
		          'ERRLOG:entitylist': [x.get('ID') for x in self.ENTITY_LIST2],
		          'ERRLOG:selected': [x.treeItemx.get('id')['value']\
		                              for x in self.view3().getSelected()\
		                              if not x.treeItemx.isGroupingRow],
		          'ERRLOG:daddy': self.DADDY._debug_info(detailed=False),
		          'ERRLOG:view': self.view2()}
		return errlog


class GridUpdater(object): # QGRID_UPDATEROWS: Renamed from GridInject
	_log = loggers.getLogger('qshot.gui.LOAD.GridUpdater')
	def __init__(self, grid):
		self.daddyGrid = grid

	# reloadRefactor - deleted insertGridRows

	def _updateChildTasks(self, tasks):
		"""
		Updates task summary cells (in Asset, Sequence, Shot pages)
		after saving tasks.

		:param list tasks: list of ``TaskEnity`` objects. Tasks are saved by
		``api_task.create_or_update()``, which returns ``TaskEntity`` objects for
		all tasks being updated, including those that have the same value already.
		"""
		c.REFACTOR_THE_SHIT_OUT_OF_THIS
		self._log.debug('_updateChildTasks')#; step/column %s/%s = %s (%s tasks)' % (step, column, value, len(tasks)))
		if any([isinstance(t, dict) for t in tasks]):
			raise TypeError('Expected TaskEntity')

		if self.daddyGrid.page_type=='Task':
			raise Exception('Should be using inject_update_records()')

		tasks = {ent_id: t for ent_id, t in tasks.items()}

		# Update tasks that already exist on entities
		for entity_id, newtask in tasks.items():
			row = self.daddyGrid.DATA.find('id', entity_id)[0]
			tasklist = row[qshot.RELX+'tasks']
			existing_task = [t for t in tasklist if t['id']==newtask['id']]
			if existing_task:
				existing_task[0].update(newtask)
			else:
				row[qshot.RELX+'tasks'].append(newtask)
			row._rowCachedAttributes18.clear()

	def updateThumbnail(self, id, thumbnail):
		row = {'id': id}
		if isinstance(thumbnail, basestring):
			row['_thumbnail'] = thumbnail
			row['thumbnail'] = qshot.thumbnail.extract_thumbnail(thumbnail) # thumb-json-2021
		else:
			row['_thumbnail'] = str(thumbnail)
			row['thumbnail'] = thumbnail

		self.daddyGrid._gridUpdateRows([row], secret='20i2092')
		dlg = self.daddyGrid.VIEW.delegates
		dlg.get('thumbnail', dlg.get('_thumbnail'))._loadedPixmaps.clear()
		# reloadRefactor
		"""
		self.daddyGrid._updateRowsOnControllerDEPRECATED([row]) # pretty much only use of this method on Controller
		# self.daddyGrid._updateRowsOnController([row]) # pretty much only use of this method on Controller
		self.daddyGrid.VIEW.delegates['thumbnail']._loadedPixmaps.clear()
		"""
		# reloadRefactor from dev:
		"""
		from qshot.qgrid.config import CRASHY
		if CRASHY.deprecateInjectGrid:
			self.daddyGrid.LOADER.reload17()
		else:
			self.daddyGrid._updateRowsOnController([row]) # pretty much only use of this method on Controller
			self.daddyGrid.VIEW.delegates['thumbnail']._loadedPixmaps.clear()
		"""

	def injectColumn2017(self, key, new_data, caller, highlight=NotImplemented):
		"""
		Applies updated data on cells in one specific column, for example
		task or version columns in shotlist.

		2021: This is used in a lot of places, but should be replaced wih updateRows(),
		which takes a list of changes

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
		self.daddyGrid.DATA._dataUpdateRows(dataNewStyle)

	## # reloadRefactor - Deleted GridUpdater.__injectColumn2017_OLD_STYLE()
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
