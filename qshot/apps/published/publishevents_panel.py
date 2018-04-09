import os, sys
import time

_SPLASHSCREEN = None
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

	from _qshot_bootstrap import _show_splashscreen
	_qapp, _SPLASHSCREEN = _show_splashscreen('snapshot_history.png')


import qshot
from qshot import Path
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
from qshot.loggers import register_logger, get_logname
from qshot.config import default_projects as _default_projects
import qshot.qgrid2.data as qgrid_data
import qshot.entities.qgrid_entities as qgrid_entities
import qshot.gui.pages.entity_page
import projectfile.projectfile_cell as fcell
import projectfile.projectfile_columns as fcolumns


class ColumnConfig(fcolumns.ColumnConfig):
	__debug = register_logger(get_logname(__file__) + '.ColumnConfig').debug

	def getConfig(self, **x):
		columnConfig = [
		    ('hack',          '.',        'str',   False,  {'width':15, 'hidden':True, 'private':True}),
		    ('id',            '',         'id',    False,  {'width':15, 'hidden':True}), # stupid qgrid needs it}),
		    ('thumbnail',     '',         'thumbnail',False,  {'width':40}),
		    # `code` column shows  publish/snapshot state - not actual code column.
		    # Just a cheap hack in order to get default sort working
		    # broken in 2.2
		    ('code',          'Type',          'int',   False,  {'width':30,
		                                                         'dataSetter': dataSetter_code,
		                                                         'cellDelegateClass': qgrid_entities.IconTextDelegate}),
		    ('created_at',    'Date',     'date',   False,  {'hidden':False}),
		    ('created_by_str','Artist',   'str',   False,  {'hidden':False}),
			##('code',          '',         'str',   False,  {'hidden': True,
		    ##                                                'width':250,
		    ##                                                'cellClass': fcell.ProjectFilesIconCell,
		    ##                                                'cellDelegateClass': fcell.ProjectFileIconDelegate}),
		    ('name',          'Revision',  'str',  False,  {'width':150,
		                                                    'hidden': True,
		                                                    'cellClass': fcell.ProjectFilesIconCell,
		                                                    'cellDelegateClass': fcell.ProjectFileIconDelegate}),
		    ('publish',       '',         'bool',  False,  {'hidden':True, 'width':30}),
		    ('snapshot',      '',         'bool',  False,  {'hidden':True, 'width':30}),
		    ('snapshot_file', '',         'str',   False,   {'hidden':True, 'width':100}),
		    ('message',       '',         'str',   True,  {'html': True, 'wordwrap': True, 'width':250}),
		    ('link_type',     '',         'str',   False,  {'hidden':True}),
		    ('link_code',     'Link',     'str',   False,  {'hidden':True}),
		    ('step',          '',         'str',   False,  {'hidden':True, 'private':True}),
		    ('tagstr',        '',         'str',   False,  {'hidden':True})
		]
		return columnConfig

	def getColumnWidths(self):
		return {' ': 30}


def dataSetter_code(item, rowObject, colConfig, rowData):
	savetype = ''
	result = {}
	result['value'] =  rowData['code'] #dict((k,rowData[k]) for k in ('public', 'publish', 'release'))

	if 'svn' in rowData['message']:
		splat = rowData['message'].split(': ')
		num = '%04d' % int(splat[0].strip().split(' ')[1])
		rowData['message'] = splat[-1]
	elif isinstance(rowData['code'], (int,long)):
		num = '%04d' % rowData['code']
	else:
		num = rowData['code']

	if rowData['publish']:
		if rowData['public']:
			result['display'] = 'Publish'
		else:
			result['display'] = 'Release'
		result['icon'] = qicons.qshot.qpublish16.getQPixmap()
	elif rowData['snapshot']:
		result['display'] = 'Snapshot'
		result['icon'] = qicons.actions.save_grey.getQPixmap()
	elif num=='0000':
		result['display'] = 'Register'
		result['icon'] = qicons.actions.database_add.getQPixmap()
	else:
		result['display'] = 'Unknown'

	return result



import qshot.gui.menus
import qshot.qt.spyder.icon_manager as ima

class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	#__logname = 'qgui.menus.ViewContextMenu'
	#__debug = qshot.loggers.register_logger(__logname).debug

	def add_items(self):
		self.makeAction('Open Snapshot Folder',
		                self._openDir,
		                icon = ima.icon('fileopen'))
		self.makeAction('Load Snapshot',
		                self._loadSnapshot,
		                icon = qicons.qshot.maya3_open)
		self.makeAction('Assign Thumbnail to main file',
		                self._assignThumbnail,
		                icon = qicons.gui.thumbnail_fit_square)

	def _openDir(self):
		ents = self.selectedEntities()
		folders = []
		# obviously this needs a single fucntion somewhere
		#projectdir
		#path_template = '{entity_dir}/{snapshot_dir}'
		for ent in self.selectedEntities(): # ent = self.selectedEntities()[0]
			try:
				snap_path = Path(self.app18_HACK.context.path).parent / ent['snapshot_dir']
			except:
				snap_path = Path(ent['path_full']).parent /  ent['snapshot_dir']
			folders.append(snap_path)
		for f in folders:
			if f.isdir():
				Path(f).startfile()

	def _loadSnapshot(self):
		msg = 'This has not been implemented yet. Please extract the 7zip file in the snapshot folder and load that'
		self.app18_HACK.gui.show_info(msg, title='Nope, sorry')
		self._openDir()

	def _assignThumbnail(self):
		entity = self.selectedEntities()[0]
		projectfile = entity['PROJECTFILE_WHORE_HACK']
		pub_id, prf_id = entity['id'], projectfile['id']
		from qshot.api.db import execute
		if projectfile['id']:
			statement = ('UPDATE ProjectFile SET _thumbnail="%s" WHERE id=%i' % (entity['_thumbnail'],projectfile['id']))
			print statement
			execute(statement)
			self.app18_HACK._something_happened('shithack_copy_thumbnail', {})

	def add_items_last(self):
		pass

class Page(qshot.gui.pages.entity_page.EntityPage):
	page_type = 'PublishEvent'
	_refactor_page_constructor = True

	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': ViewContextMenu,
	        #'GridContextMenuX_module': version_menu,
	        'columns': ColumnConfig
	    },
	    'pageConfig2017': {
	        'sidebar_width': 280,
	        'has_toolbar': True,
	        'gridViews-2017': ['grid'],
	        'has_subtabs': False,
	    },
	    'gridConfig2017': {
	        'thumbnailRatio': 1.77777777,
	    }
	}

##	_config_overrides = {
##	    'classes': {
##	        'GridContextMenuX': ViewContextMenu,
##	        #'GridContextMenuX_module': projectfile_menu,
##	        'columns': ColumnConfig
##	        },
##	    'config': {
##	        'has_toolbar': True,
##	        'gridViews-2017': ['grid'],
##	        'has_subtabs': False,
##	        'gridConfig': {
##	            'thumbnailRatio': 1.77777777
##	        }
##	    }
##	}


def _standalone(filepath, parent=None, config_global=None):
	import datetime
	import qshot.apps.published.load as load
	files = load.loadSnapshotList(None, filepath, None, True)

	class SnapshotHistoryApp(qshot.core.Application):
		__id__ =  qshot.__id__[0], qshot.__id__[1]+'-edekodkep0'
	app = SnapshotHistoryApp()

	if not config_global:
		from qshot.gui.main_config import GuiConfig
		config_global = GuiConfig(parent, app)

	page = Page(parent, app,
                #app_id = ('qScripts', 'PublishEventPage'),
                project = _default_projects['no_project'],
                projectname = _default_projects['no_project']['code'],
                config_global = config_global)
	page.buildPage()
	#page.toolBar.view_buttons.hide()
	#page.toolBar.view_buttons.ALWAYS_HIDE_HACK = True
	#page.toolBar.view_buttons_menuButton.hide()
	#page.toolBar.view_buttons_menuButton.ALWAYS_HIDE_HACK = True
	page.pageGrid.LOADER._afterLoad(files)
	app.window = page.widget
	app.gui.apply_dark_scheme()
	app.window.resize(500, 700)
	return page


def standalone(filepath, parent=None, splashscreen=_SPLASHSCREEN, config_global=None):
	import qshot, qshot.qt
	qapp = QtGui.QApplication.instance() or QtGui.QApplication([])

	page = _standalone(filepath, parent, config_global)
	page.pageGrid.view().show()
	page.widget.show()
	page.widget.setWindowTitle('Snapshot History')
	page.widget.setWindowIcon(qicons.actions.save_grey.QIcon)
	qshot.qt.set_windows_app_id('SnapshotHistory')
	if splashscreen:
		splashscreen.hide()
		splashscreen.deleteLater()
	sys.exit(qapp.exec_())


def standalone_maya(filepath, config_global=None):
	import qshot, qshot.qt
	parent = qshot.qt.getWindowParent()

	dialog = QtGui.QDialog(parent)
	dialog.setWindowTitle('Snapshot History')
	dialog.setWindowIcon(qicons.actions.save_grey.QIcon)
	dialog.resize(500, 700)
	lay = QtGui.QVBoxLayout(dialog)

	page = _standalone(filepath, dialog, config_global)
	page.pageGrid.view().show()
	lay.addWidget(page.widget)
	dialog.show()

	if not hasattr(parent, '_SNAPSHOT_HISTORY'):
		parent._SNAPSHOT_HISTORY = []
	# todo: test how to parent/weakref dialogs like this, where user may open
	# multiple at the same time
	parent._SNAPSHOT_HISTORY.append(dialog)
	return dialog

if __name__=='__main__':
	standalone(sys.argv[-1])
