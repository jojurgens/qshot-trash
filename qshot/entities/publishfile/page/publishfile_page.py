from qshot.qt import QtGui,QtCore,Qt
import qshot.api as api
import qshot.gui.pages.entity_page
import publishfile_scratch as scratch
from qshot._config._default_projects import DEFAULT_PROJECTS

class Page(qshot.gui.pages.entity_page.EntityPage):
	page_type = 'PublishFile'
	_config_overrides = {
	    'config': {
	        'auto_load': True,
	        'has_toolbar': True,
	        'has_sidebar': False,
	        'has_subtabs': True,
	        'gridConfig': {
	            'thumbnailRatio': 1.77777777,
	            'hello_0': 'Page._config_overrides'
	        }
	    }
	}
	def __init__(self, parent, *args, **kwargs):
		super(Page, self).__init__(parent, *args, **kwargs)

	"""
	SELECT * ProjectFile.code AS ProjectFile_code, ProjectFile.created_by_str ...
	FROM ProjectFile, x_Asset_ProjectFile
	WHERE 1 = x_Asset_ProjectFile.Asset_id
	  AND ProjectFile.id = x_Asset_ProjectFile.ProjectFile_id;
	"""
	def load(self, parentEntity):
		reload(scratch)
		filters = self.toolBar.getFilters()
		files = scratch.load(parentEntity, **filters)

##		files = scratch.load(parentEntity, **filters)
##		for i, f in enumerate(files):
##			files[i] = api.Entity(f)


		self.GRID._afterLoad(files, emit_selection_changed=True,
		                     caller='FileStructure Page.load')




def standalone(parent, config_global, config_page=None, gridConfig=None):
	if not config_global:
		from qshot.gui.main_config import Config
		config_global = Config(parent)

	page = Page(parent,
                app_id = ('qScripts', 'PublishFilePage'),
                project = DEFAULT_PROJECTS['no_project'],
                projectname = DEFAULT_PROJECTS['no_project']['code'],
	            #config_page = {'hello': 'publishfile_page.standalone()'},
                config_global = config_global,
                gridConfig = {'tiss': 'promp'})
	page.build()
##	page.toolBar.view_buttons.hide()
##	page.toolBar.view_buttons.ALWAYS_HIDE_HACK = True
##	page.toolBar.view_buttons_menuButton.hide()
##	page.toolBar.view_buttons_menuButton.ALWAYS_HIDE_HACK = True
	return page


if __name__=='__main__':
	app = QtGui.QApplication([])
	page = standalone(None, None)
	page.GRID.view().show()
	page.widget.show()
	app.exec_()
