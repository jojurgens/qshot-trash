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

	def setCellData(self):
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
		    ('code',          'Type',     'int',   False,  {'hidden': False,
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



class Page(qshot.gui.pages.entity_page.EntityPage):
	page_type = 'PublishEvent'
	_config_overrides = {
	    'classes': {
	        #'GridContextMenuX': projectfile_menu.ViewContextMenu,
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
	def __init__(self, parent, **kwargs):
		super(Page, self).__init__(parent, **kwargs)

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
	if not config_global:
		from qshot.gui.main_config import Config
		config_global = Config(parent)

	page = Page(parent,
                app_id = ('qScripts', 'PublishEventPage'),
                project = _default_projects['no_project'],
                projectname = _default_projects['no_project']['code'],
                config_global = config_global)
	page.build()
	page.toolBar.view_buttons.hide()
	page.toolBar.view_buttons.ALWAYS_HIDE_HACK = True
	page.toolBar.view_buttons_menuButton.hide()
	page.toolBar.view_buttons_menuButton.ALWAYS_HIDE_HACK = True
	return page


if __name__=='__main__':
	qapp = QtGui.QApplication([])
	page = standalone(None, None)
	page.GRID.view().show()
	page.widget.show()
	qapp.exec_()
