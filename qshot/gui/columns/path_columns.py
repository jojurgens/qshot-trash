import qshot
from qshot import qgrid
from qshot import Path, loggers
from qshot.qt import QtGui
import qshot.icons2 as qicons
import qshot.gui.menus
from qshot import qgrid
from qshot.projectpaths.resolve_path_old import _normpath


class PathContextMenu(qshot.gui.menus.ViewContextMenu):
	_log = loggers.getLogger(__name__+'.PathContextMenu')

	def __init__(self, *args, **kwargs):
		super(PathContextMenu, self).__init__(*args, **kwargs)
		self._searchReplacePathsAction = None

	def add_items_first(self):
		self.makeAction('Open Folder', self.openFolder, icon=qicons.folder_open)
		super(PathContextMenu, self).add_items_first()

	def add_items(self):
		super(PathContextMenu, self).add_items()
		self.makeAction('Search/replace paths', self.searchReplacePaths)

	def openFolder(self):
		entities = self.selectedEntities()
		paths = []
		files = []
		missing = []
		for x in self.selectedEntities():
			p = self.expandPath(x)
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

	def expandPath(self, entity):
		from qshot.projectpaths.resolve_path_old import expand_basepath
		if entity['entity_type']=='Project':
			return Path(entity[self.first.kolumnConfig.code])
		project_root = entity['project']['path_root']
		key = self.first.kolumnConfig.code
		path = expand_basepath(project_root, entity[key])
		return Path(path)


class PathColumn(qgrid.columns.Column):
	_defaults = {
		'datatype': 'str',
	    'editable': True,
		'cellContextMenu': PathContextMenu,
	    'showCellTooltip': True,
	    'wordwrap': True,
	}
	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		value = rowDataX[colConfigX.code] or ''
		if value:
			value = value.replace('\\', '/')
			entry = {'value':   value,
			         'display': value,
			         'sort':    value.lower(),
			         'edit':    value,
			         'hello':  '0diw0id0iw'}
			if colConfigX.code=='path_unc':
				if value.startswith('//') and os.name=='nt':
					# Show UNC paths with backward slash when double clicking (for easier pasting in Windows Explorer)
					entry['edit'] = entry['edit'].replace('/', '\\')
			elif not getattr(colConfigX, 'isFileName', None):
				from qshot.projectpaths.resolve_path_old import expand_basepath
				projectdir = (rowDataX['path_root'] if rowDataX['entity_type']=='Project'
							  else rowDataX['project']['path_root'])
				entry['edit'] = expand_basepath(projectdir, value)
				if value.startswith('//') and os.name=='nt':
					# Show UNC paths with backward slash when double clicking (for easier pasting in Windows Explorer)
					entry['edit'] = entry['edit'].replace('/', '\\')
		else:
			entry = self._empty
		return entry

	def validateColumn(self, widget, rowData, value):
		if getattr(self, 'isFileName', None):
			return True, value, ''

		projectdir = (rowData['path_root'] if rowData['entity_type']=='Project'
					  else rowData['project']['path_root']).replace('\\', '/')
		path = _normpath(value).replace(projectdir+'/', '')
		return True, path, ''


class AssetPathColumn(PathColumn):
	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		entry = super(AssetPathColumn, self).dataSetter(itemX, rowObjectX, colConfigX, rowDataX)
		if isinstance(entry, qgrid.columns._EmptyCellValues):
			return entry

		code = colConfigX.code
		color = ''
		if code=='path_root':
			color = '' if rowDataX['root_exists']==1 else 'grey'
		else:
			color = '' if rowDataX['rig_exists']==1 else 'grey'
		if color:
			entry['display'] = '<font color=grey>%s</font>' % entry['display']
		return entry

import os
from qshot.actions.bloody_mess import resolve_asset_db_path
class AssetPathColumn2(PathColumn):
	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		fullPath =  resolve_asset_db_path(rowDataX)
		if not fullPath:
			return {'value': '', 'sort': 'zzzZZZzzz', 'display': '', 'hello': 'de2121'}

		entry = {
		    'value':   fullPath,
		    'sort':    fullPath.lower(),
		    'edit':    fullPath,
		    'hello':  '2d2qdf2f'
		}
		html = []
		for ex, pth in (('root_exists', 'path_root'), ('rig_exists', 'path_ref')):
			if rowDataX[ex]==1:
				html.append(rowDataX[pth] or '')
			else:
				html.append('<font color=grey>%s</font>' % rowDataX[pth])

		entry['display'] = '<br>'.join(html)
		return entry

class AssetPathMenu(PathContextMenu):
	def add_items(self):
		super(AssetPathMenu, self).add_items()
		#self._log.debug('')
		data = self.first.sourcedata


class AssetPathMenu2(PathContextMenu):
	def expandPath(self, entity):
		path = resolve_asset_db_path(entity)
		return Path(path)
