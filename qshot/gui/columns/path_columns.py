import qshot
from qshot import Path
from qshot.qt import QtGui
import qshot.icons2 as qicons
import qshot.qgrid2.data as qgrid_data
import qshot.qgrid2.columns as qgrid_columns
import qshot.gui.menus


class PathCell(qgrid_data.Cell):
	def set_data(self):
		from qshot.projectpaths.resolve_path import expand_basepath
		self.value_display = self.value_sort = self.value_group = self.value
		if not getattr(self._columnConfig, 'isFileName', None):
			self.value_edit = expand_basepath(self._rowSourceData['project']['path_root'],
				                              self.value)

	def validate(self, value):
		if getattr(self._columnConfig, 'isFileName', None):
			return True, value, ''
		from qshot.projectpaths.resolve_path import _normpath
		project_root = _normpath(self._rowSourceData['project']['path_root'])
		path = _normpath(value).replace(project_root+'/', '')
		return True, path, ''


class PathContextMenu(qshot.gui.menus.ViewContextMenu):
	def __init__(self, *args, **kwargs):
		super(PathContextMenu, self).__init__(*args, **kwargs)
		self._changePathsAction = None

	def add_items_first(self):
		self.makeAction('Open Folder', self.openFolder, icon=qicons.folder_open)
		super(PathContextMenu, self).add_items_first()

	def add_items(self):
		super(PathContextMenu, self).add_items()
		self.makeAction('Search/replace paths', self.changePaths)

	def openFolder(self):
		from qshot.projectpaths.resolve_path import expand_basepath
		key = self.first.columnConfig.code
		entities = self.selectedEntities()
		project_root = entities[0]['project']['path_root']

		paths = []
		files = []
		missing = []
		for x in self.selectedEntities():
			p = Path(expand_basepath(project_root, x[key]))
			if p.exists():
				if p.isfile():
					files.append(p)
				else:
					paths.append(p)
			else:
				missing.append(p)

		paths = set(paths)
		for p in paths:
			p.startfile()
		if len(files)==1:
			files[0].selectfile()
		elif files:
			for p in [x.parent for x in files]:
				p.startfile()

		if missing:
			QtGui.QMessageBox.warning(self, 'Missing Files',
			                          'Could not find %s' % ', '.join(missing),
			                          QtGui.QMessageBox.Ok)

	def changePaths(self):
		app = qshot._get_app_from_parent(self)
		if not self._changePathsAction:
			from qshot.gui.widgets.filepath_widgets import ChangePathsAction
			entities = self.selectedEntities()
			self.changePathsAction = \
			    ChangePathsAction(app, self.first.sourcedata['entity_type'],
			                      self.first.columnConfig.code,
			                      getEntitiesFunction=self.selectedEntities)
		self.changePathsAction.showGui(self)


class PathColumn(qgrid_columns.Column):
	_defaults = {
		'datatype': 'str',
	    'editable': True,
		#'cellDelegateClass': PathDelegate,
		'cellClass': PathCell,
		'cellContextMenu': PathContextMenu,
	    'showTooltip': True,
	    'wordwrap': True,
	}



class AssetPathCell(qgrid_entities.PathCell):
	def setCellData(self):
		super(AssetPathCell, self).set_data()
		#tm = time.time()
		#super(AssetPathCell, self).setCellData()
		self.setTextColor()
		#self._cellTime = time.time()-tm

	def setTextColor(self):
		meta = self._rowSourceData['path_meta']
		if not meta:
			return
		code = self._columnConfig.code
		color = ''
		if code=='path_root':
			if meta['root_exists'] is False:
				color = 'red'
			elif meta['root_exists'] is None:
				color = 'grey'

		elif code=='path_ref':
			if meta['ref_exists'] is False:
				color = 'red'
			elif meta['ref_exists'] is None:
				color = 'grey'
		if color:
			self.value_display = '<font color=grey>%s</font>' % self.value_display


class AssetPathMenu(PathContextMenu):
	def add_items(self):
		super(AssetPathMenu, self).add_items()
		#self.__debug('')
		data = self.first.sourcedata



class AssetCell(qgrid_data.Cell):
	# almost identical to titsEditor.Cell

	def set_data(self):
		self.value = self._rowSourceData.get(self._columnConfig.code) or ''
		names = []
		text = self.value
		asstype = self._rowSourceData['type'].lower()
		if asstype == 'char':
			text = '<font color=%s>%s</font>' % (COLORS.asset.char, text)
		elif 'morten' in asstype or 'bakery' in asstype:
			text = '<font color=%s>%s</font>' % (COLORS.asset.prop_morten, text)
		elif 'bakery' in asstype:
			text = '<font color=%s>%s</font>' % (COLORS.asset.prop_bakery, text)
		elif asstype.startswith('prop'):
			text = '<font color=%s>%s</font>' % (COLORS.asset.prop, text)
		elif 'set' in asstype:
			text = '<font color=%s>%s</font>' % (COLORS.asset.set, text)
		else:
			text = '<font color=lightgrey>%s</font>' % text

		self.value_display = text
		self.value_sort = self.value or 'zzzzzz'