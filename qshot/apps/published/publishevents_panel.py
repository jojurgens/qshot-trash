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
import qshot.entities.filestructure.page.filestructure_cell as fcell
import qshot.entities.filestructure.page.filestructure_columns as fcolumns
import qshot.entities.qgrid_entities as qgrid_entities
import qshot.gui.datatypes.thumbnail
import qshot.gui.pages.entity_page

if qshot.QGRID1:
	import qshot.qgrid.data as qgrid_data
else:
	import qshot.qgrid2.data as qgrid_data


class IconCell(qgrid_data.Cell):

	def __init__(self, *args, **kwargs):
		self.PIXMAP = {}
		super(IconCell, self).__init__(*args, **kwargs)

	def dataSetter(self):
		tm = time.time()

		code = self._columnConfig.code
		data = self._rowSourceData
		savetype = ''
		img = None

		self.value =  data['code'] #dict((k,data[k]) for k in ('public', 'publish', 'release'))
		if 'svn' in data['message']:
			splat = data['message'].split(': ')
			num = '%04d' % int(splat[0].strip().split(' ')[1])
			data['message'] = splat[-1]
		else:
			num = '%04d' % data['code']

		if data['publish']:
			if data['public']:
				self.value_display = '%s - Public' % num
			else:
				self.value_display = '%s - Release' % num
			img = qicons.qshot.qpublish16
		elif data['snapshot']:
			self.value_display = '%s - Snapshot' % num
			img = qicons.actions.save_grey
		elif num=='0000':
			self.value_display = '%s - Register' % num
			img = qicons.actions.database_add
		else:
			self.value_display = '%s - ???' % num

		if img:
			if img not in self.PIXMAP:
				self.PIXMAP[img] = QtGui.QPixmap(img)
			self.pixmap = self.PIXMAP[img] # do it like other delegates, should be a method

		self._time = time.time()-tm
		return self.value_display


class ColumnConfig(fcolumns.ColumnConfig):
	__debug = register_logger(get_logname(__file__) + '.ColumnConfig').debug

	def getConfig(self, **x):
		columnConfig = [
		    ('hack',          '.',        'str',   False,  {'width':15, 'hidden':True, 'private':True}),
		    ('id',            '',         'id',    False,  {'width':15, 'hidden':True}), # stupid qgrid needs it}),
		    qshot.gui.datatypes.thumbnail.FilmStripColumn(width=40),
		    # `code` column shows  publish/snapshot state - not actual code column.
		    # Just a cheap hack in order to get default sort working
		    # broken in 2.2
		    ('code',          'Type',          'int',   False,  {'hidden':True, 'private':True,
		                                                         'width':30,
		                                                         'cellClass': IconCell,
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


import qshot.gui.menus
import qshot.lib.spyder.icon_manager as ima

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
				snap_path = Path(self.APP_HACK.context.path).parent / ent['snapshot_dir']
			except:
				snap_path = Path(ent['path_full']).parent /  ent['snapshot_dir']
			folders.append(snap_path)
		for f in folders:
			if f.isdir():
				Path(f).startfile()

	def _loadSnapshot(self):
		msg = 'This has not been implemented yet. Please extract the 7zip file in the snapshot folder and load that'
		self.APP_HACK.gui.show_info(msg, title='Nope, sorry')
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
			self.APP_HACK._something_happened('shithack_copy_thumbnail', {})

	def add_items_last(self):
		pass

class Page(qshot.gui.pages.entity_page.EntityPage):
	page_type = 'PublishEvent'
	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': ViewContextMenu,
	        #'GridContextMenuX_module': projectfile_menu,
	        'columns': ColumnConfig
	        },
	    'config': {
	        'auto_load': True,
	        'has_toolbar': True,
	        'gridViews-2017': ['grid'],
	        'has_sidebar': False,
	        'has_subtabs': False,
	        'gridConfig': {
	            'thumbnailRatio': 1.77777777
	        }
	    }
	}
	def __init__(self, *args, **kwargs):
		super(Page, self).__init__(*args, **kwargs)

	def load(self, projectfile):
		raise Exception('sljksdksldlskldksldlk')
##		if not projectfile:
##			self.clear()
##		return
##		from qshot.sql.model import ProjectFile
##		# quickfix with SqlAlchemy
##		projfile_id = projectfile[0].sourcedata['id']
##		projectfile = ProjectFile.find_one(ProjectFile.id==projfile_id)
##		publishevents = projectfile.assets[0].publish_events
##
##		# infinite recurse on extract() - fuck it
##		publishevents = [x.__dict__.copy() for x in publishevents]
##		for x in publishevents:
##			x['entity_type'] = 'PublishEvent'
##
##		self.GRID._afterLoad(publishevents, emit_selection_changed=True,
##		                     caller='FileStructure Page.load')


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
	page.build()
	#page.toolBar.view_buttons.hide()
	#page.toolBar.view_buttons.ALWAYS_HIDE_HACK = True
	#page.toolBar.view_buttons_menuButton.hide()
	#page.toolBar.view_buttons_menuButton.ALWAYS_HIDE_HACK = True
	page.GRID.LOADER._afterLoad(files)
	app.window = page.widget
	app.gui.apply_dark_scheme()
	app.window.resize(500, 700)
	return page


def standalone(filepath, parent=None, splashscreen=_SPLASHSCREEN, config_global=None):
	import qshot, qshot.qt
	qapp = QtGui.QApplication.instance() or QtGui.QApplication([])

	page = _standalone(filepath, parent, config_global)
	page.GRID.view().show()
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
	page.GRID.view().show()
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