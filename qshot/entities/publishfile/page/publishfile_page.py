from qshot.qt import QtGui,QtCore,Qt
import qshot.gui.pages.entity_page
from qshot._config._default_projects import DEFAULT_PROJECTS

class Page(qshot.gui.pages.entity_page.EntityPage):
	page_type = 'PublishFile'
	_config_overrides = {
	    'config': {
	        'auto_load': True,
	        'has_toolbar': True,
	        'has_sidebar': False,
	        'has_subtabs': False,
	    }
	}
	def __init__(self, parent, *args, **kwargs):
		super(Page, self).__init__(parent, *args, **kwargs)

	def load(self, publishEvents):
		from qshot.sql.model import PublishEvent
		# qucikfix with SqlAlchemy
		pevent = publishEvents[0].sourcedata
		pevent = PublishEvent.find_one(PublishEvent.id==pevent['id'])
		files = pevent.published_files
		files = [x.extract() for x in files]
		self.GRID._afterLoad(files, emit_selection_changed=True,
		                     caller='ProjectFiles Page.load')



def standalone(parent, config_global):
	if not config_global:
		from qshot.gui.main_config import Config
		config_global = Config(parent)

	page = Page(parent,
                app_id = ('qScripts', 'PublishFilePage'),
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
