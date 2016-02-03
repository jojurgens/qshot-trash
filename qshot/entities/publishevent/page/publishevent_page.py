from qshot.qt import QtGui,QtCore,Qt
import qshot.gui.pages.entity_page
from qshot._config._default_projects import DEFAULT_PROJECTS

class Page(qshot.gui.pages.entity_page.EntityPage):
	page_type = 'PublishEvent'
	_config_overrides = {
	    'config': {
	        'auto_load': True,
	        'has_toolbar': True,
	        'has_sidebar': False,
	        'has_subtabs': False,
	        'gridConfig': {
	            'thumbnailRatio': 1.77777777,
	            'hello-#722-B': 'publishevent_page.Page._config_overrides'
	        }
	    },
	    'gridConfig': {'yet_another_one': 'ha ha ha'}
	}
	def __init__(self, parent, *args, **kwargs):
		super(Page, self).__init__(parent, *args, **kwargs)

	def load(self, projectfile):
		if not projectfile:
			self.clear()
		return
		from qshot.sql.model import ProjectFile
		# qucikfix with SqlAlchemy
		projfile_id = projectfile[0].sourcedata['id']
		projectfile = ProjectFile.find_one(ProjectFile.id==projfile_id)
		publishevents = projectfile.assets[0].publish_events

		# infinite recurse on extract() - fuck it
		publishevents = [x.__dict__.copy() for x in publishevents]
		for x in publishevents:
			x['entity_type'] = 'PublishEvent'

		self.GRID._afterLoad(publishevents, emit_selection_changed=True,
		                     caller='FileStructure Page.load')



def standalone(parent, config_global):
	if not config_global:
		from qshot.gui.main_config import Config
		config_global = Config(parent)

	page = Page(parent,
                app_id = ('qScripts', 'PublishEventPage'),
                project = DEFAULT_PROJECTS['no_project'],
                projectname = DEFAULT_PROJECTS['no_project']['code'],
                config_global = config_global)
	page.build()
	page.toolBar.view_buttons.hide()
	page.toolBar.view_buttons.ALWAYS_HIDE_HACK = True
	page.toolBar.view_buttons_menuButton.hide()
	page.toolBar.view_buttons_menuButton.ALWAYS_HIDE_HACK = True
	return page


if __name__=='__main__':
	app = QtGui.QApplication([])
	page = standalone(None, None)
	page.GRID.view().show()
	page.widget.show()
	app.exec_()
