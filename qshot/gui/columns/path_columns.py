import qshot
from qshot import Path
from qshot.qt import QtGui
import qshot.icons2 as qicons
import qshot.qgrid2.data as qgrid_data
import qshot.qgrid2.columns as qgrid_columns
import qshot.gui.menus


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
		key = self.first.kolumnConfig.code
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
		appi = qshot.core.get_app_from_parent(self)
		if not self._changePathsAction:
			from qshot.gui.widgets.filepath_widgets import ChangePathsAction
			entities = self.selectedEntities()
			self.changePathsAction = \
			    ChangePathsAction(appi, self.first.sourcedata['entity_type'],
			                      self.first.kolumnConfig.code,
			                      getEntitiesFunction=self.selectedEntities)
		self.changePathsAction.showGui(self)


class PathColumn(qgrid_columns.Column):
	_defaults = {
		'datatype': 'str',
	    'editable': True,
		'cellContextMenu': PathContextMenu,
	    'showCellTooltip': True,
	    'wordwrap': True,
	}
	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		value = rowDataX[colConfigX.code]
		if value:
			entry = {'value':   value,
			         'display': value,
			         'sort':    value.lower(),
			         'edit':    value,
			         'hello':  '0diw0id0iw'}
			if not getattr(colConfigX, 'isFileName', None):
				from qshot.projectpaths.resolve_path import expand_basepath
				entry['edit'] = expand_basepath(rowDataX['project']['path_root'], value)
		else:
			entry = self._empty
		return entry

	def validateColumn(self, widget, rowData, value):
		if getattr(self, 'isFileName', None):
			return True, value, ''
		from qshot.projectpaths.resolve_path import _normpath
		project_root = _normpath(rowData['project']['path_root'])
		path = _normpath(value).replace(project_root+'/', '')
		return True, path, ''



class AssetPathColumn(PathColumn):
	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		entry = super(AssetPathColumn, self).dataSetter(itemX, rowObjectX, colConfigX, rowDataX)
		if isinstance(entry, qgrid_columns._EmptyCellValues):
			return entry
		# Move this to api or reader! A method for it exists on model.Asset, but not elsehwre
		if rowDataX['_path_meta']:
			meta = eval(rowDataX['_path_meta'])
		else:
			meta = {'root_exists': None, 'ref_exists': None}

		code = colConfigX.code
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
			entry['display'] = '<font color=grey>%s</font>' % entry['display']
		return entry

class AssetPathMenu(PathContextMenu):
	def add_items(self):
		super(AssetPathMenu, self).add_items()
		#self.__debug('')
		data = self.first.sourcedata