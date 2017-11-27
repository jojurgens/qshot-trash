import time
import qshot
from qshot.qt import QtGui,QtCore,Qt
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
			entity_dir = qshot.Path(self.APP_HACK.context.path).parent
			folders.append(entity_dir+'/'+ent['snapshot_dir'])
		for f in folders:
			if f.isdir():
				qshot.Path(f).startfile()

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



def standalone(parent, config_global):
	import datetime
	FILES = [
	    {'_thumbnail': u"{'thumbnail_sizes': [(320, 180)], 'thumbnail_origin': 'c:\\\\users\\\\frode\\\\appdata\\\\local\\\\temp\\\\screengrab__frode_STASJON84_2017-09-20_13.05.48.png', 'thumbnail_source_date': '2017-09-20 13:05:49', 'thumbnail_source': 'S:/pipeline/qshot_storage2/animando/thumbnail_source/kutoppen/PublishEvent/2295/screengrab__frode_STASJON84_2017_09_20_13.05.48.png', 'thumbnail_source_filesize': 211.73, 'thumbnail_fit': '', 'thumbnail_path': u'S:/pipeline/qshot_storage2/animando/thumbnails/kutoppen/PublishEvent/2295/thumbnail_320.png', 'thumbnail_date': '2017-09-20 13:06:17', 'thumbnail_source_dimensions': (783, 440)}",
	    'audit': None,
	    'code': 39,
	    'created_at': datetime.datetime(2017, 9, 20, 13, 6, 17),
	    u'created_by_id': None,
	    'created_by_str': u'frode',
	    'data': None,
	    'entity_type': 'PublishEvent',
	    'id': 2295L,
	    'link_code': u'bernt',
	    'link_type': u'Asset',
	    'master': False,
	    'message': u'skinned toes and fingers',
	    'name': u'',
	    'path_base': None,
	    u'project_id': 999L,
	    'projectname': u'kutoppen',
	    'public': False,
	    'publish': False,
	    'release': False,
	    'retired': False,
	    'snapshot': True,
	    'snapshot_file': u'bernt_rig.ma',
	    'step': u'rig',
	    'tagstr': u'',
	    'updated_at': datetime.datetime(2017, 9, 20, 13, 6, 17),
	    u'updated_by_id': None,
	    'updated_by_str': u'frode'},
	   {'_thumbnail': u"{'thumbnail_sizes': [(320, 180)], 'thumbnail_origin': 'c:\\\\users\\\\frode\\\\appdata\\\\local\\\\temp\\\\screengrab__frode_STASJON84_2017-09-19_17.30.42.png', 'thumbnail_source_date': '2017-09-19 17:30:42', 'thumbnail_source': 'S:/pipeline/qshot_storage2/animando/thumbnail_source/kutoppen/PublishEvent/2287/screengrab__frode_STASJON84_2017_09_19_17.30.42.png', 'thumbnail_source_filesize': 161.49, 'thumbnail_fit': '', 'thumbnail_path': u'S:/pipeline/qshot_storage2/animando/thumbnails/kutoppen/PublishEvent/2287/thumbnail_320.png', 'thumbnail_date': '2017-09-19 17:31:10', 'thumbnail_source_dimensions': (793, 446)}",
	    'audit': None,
	    'code': 38,
	    'created_at': datetime.datetime(2017, 9, 19, 17, 31, 9),
	    u'created_by_id': None,
	    'created_by_str': u'frode',
	    'data': None,
	    'entity_type': 'PublishEvent',
	    'id': 2287L,
	    'link_code': u'bernt',
	    'link_type': u'Asset',
	    'master': False,
	    'message': u'so yeah',
	    'name': u'',
	    'path_base': None,
	    u'project_id': 999L,
	    'projectname': u'kutoppen',
	    'public': False,
	    'publish': False,
	    'release': False,
	    'retired': False,
	    'snapshot': True,
	    'snapshot_file': u'bernt_rig.ma',
	    'step': u'rig',
	    'tagstr': u'',
	    'updated_at': datetime.datetime(2017, 9, 19, 17, 31, 10),
	    u'updated_by_id': None,
	    'updated_by_str': u'frode'},
	   {'_thumbnail': u"{'thumbnail_sizes': [(320, 180)], 'thumbnail_origin': 'c:\\\\users\\\\frode\\\\appdata\\\\local\\\\temp\\\\screengrab__frode_STASJON84_2017-09-14_18.31.10.png', 'thumbnail_source_date': '2017-09-14 18:31:10', 'thumbnail_source': 'S:/pipeline/qshot_storage2/animando/thumbnail_source/kutoppen/PublishEvent/2263/screengrab__frode_STASJON84_2017_09_14_18.31.10.png', 'thumbnail_source_filesize': 108.02, 'thumbnail_fit': '', 'thumbnail_path': u'S:/pipeline/qshot_storage2/animando/thumbnails/kutoppen/PublishEvent/2263/thumbnail_320.png', 'thumbnail_date': '2017-09-14 18:31:38', 'thumbnail_source_dimensions': (672, 378)}",
	    'audit': None,
	    'code': 37,
	    'created_at': datetime.datetime(2017, 9, 14, 18, 31, 38),
	    u'created_by_id': None,
	    'created_by_str': u'frode',
	    'data': None,
	    'entity_type': 'PublishEvent',
	    'id': 2263L,
	    'link_code': u'bernt',
	    'link_type': u'Asset',
	    'master': False,
	    'message': u'bernt',
	    'name': u'',
	    'path_base': None,
	    u'project_id': 999L,
	    'projectname': u'kutoppen',
	    'public': False,
	    'publish': False,
	    'release': False,
	    'retired': False,
	    'snapshot': True,
	    'snapshot_file': u'bernt_rig.ma',
	    'step': u'rig',
	    'tagstr': u'',
	    'updated_at': datetime.datetime(2017, 9, 14, 18, 31, 38),
	    u'updated_by_id': None,
	    'updated_by_str': u'frode'}]

	class App(qshot.core.Application):
		__id__ =  qshot.__id__[0], qshot.__id__[1]+'-edekodkep0'
		__name__ =  'edekodkep0'
	app = App()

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
	page.GRID.LOADER._afterLoad(FILES)
	app.window = page.widget
	app.gui.apply_dark_scheme()
	return page


if __name__=='__main__':
	qapp = QtGui.QApplication([])
	page = standalone(None, None)
	page.GRID.view().show()
	page.widget.show()
	qapp.exec_()
