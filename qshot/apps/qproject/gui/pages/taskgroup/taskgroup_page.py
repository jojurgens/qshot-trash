import time
import qshot.constants as c
import qshot.gui.pages.entity_page as entity_page
import qshot.apps.qproject.gui.pages.taskgroup.form.taskgroup_form as form
import qshot.apps.qproject.gui.pages.taskgroup.form.taskgroup_datatree as datatree
from qshot.gui.pages.page_config import DefaultPageConfig
import qshot.gui.pages.tabs.tabpanel as tabpanel
from qshot.gui import menus
from qshot import loggers
import sqlalchemy as sqa

class LinkedTaskWorksTab(tabpanel.PagePanel):
	_log = loggers.getLogger(__name__ + '.LinkedActivitiesTab')

	def loadPanel(self, parentPageData, **secretArg):
		ids = [x['id'] for x in parentPageData]
		conditions = {
            'conditions': {
                'operator': 'all',
                'hello': 'LinkedActivitiesTab.loadPanel',
                'conditions': [['taskgroup_id', 'is', ids]],
            }
        }
		self.content.loadManager.gigaLoad(
            conditions, clear=False, caller='LinkedTaskWorksTab'
        )


class Page(entity_page.EntityPage):
	page_type = 'TaskGroup'
	_log = loggers.getLogger(__name__ + '.Page')

	_config_overrides = {
        'pageConfig2017': DefaultPageConfig(
            has_sidebar=True,
            sidebar_width=350,
            auto_load=True,
            rightTabs2023=[
                (
                    'Form',
                    {
                        'class': form.Form,
                        'trf_pageType': 'TaskGroup',
                        'trf_hello': 'f3fqf',
                        'code': 'version',
                        'name': 'Form',
                        'icon': 'qicons.actions.edit_document',
                        },
                    ),
                (
                    'Data',
                    {
                        'class': datatree.SearchListWidget,
                        'trf_pageType': 'Position',
                        'trf_hello': 'f3fqf',
                        'code': 'version',
                        'name': 'Data',
                        'icon': "qicons.actions.edit_document",
                        },
                    ),
                (
                    'QClock Entries',
                    {
                        'class': LinkedTaskWorksTab,
                        'trf_pageType': 'TaskWork',
                        'code': 'taskworks',
                        'name': 'Work',
                        'icon': 'qicons.launcher.clock',
                        'trf_hello': '2dk23939',
                        },
                    ),
                ],
            ),
        c.PAGE_CLASSES: {
            c.QGRID_MENU: menus.ViewContextMenu
            },
    }

	def __init__(self, *x, **xx):
		super(Page, self).__init__(*x, **xx)
		self.createActivitiesDialog = None
		self.createActivitiesApp = None

	def _command_delegator(self, what, args):
		if what=='showCreateActivityPanel':
			self.showCreateActivityPanel()
		else:
			super(Page, self)._command_delegator(what, args)

	def showCreateActivityPanel(self, *x):
		if not self.createActivitiesDialog:
			tm = time.time()
			import qshot.apps.qclock.gui.create_activity_panel.create_activity_panel as cractv
			self._log.debug(
				'Imported create_activity_panel in {:.1f} sec'.format(time.time() - tm)
			)

			tm = time.time()
			app, dlg = cractv.make_dialog(self.widget, None, hideOnClose=True)
			self.createActivitiesApp, self.createActivitiesDialog = app, dlg
			self._log.debug(
				'Built Create Activitypanel in {:.1f} sec'.format(time.time() - tm)
			)

		self.createActivitiesDialog.show()

		# hacking like it's 2018
		try:
			selectedProject = self.sidebar.boxes['project_id'].getGuiValues()
			if len(selectedProject)==1:
				self.createActivitiesApp.window.projectButton.setProject(selectedProject[0])
		except:
			self.createActivitiesApp.window.projectButton.setProject(self.project)

class ProjectPage_TaskGroupTab(Page):

	_config_overrides = {
        'pageConfig2017': DefaultPageConfig(
            has_sidebar = False,
            auto_load=True,
            rightTabs2023 = [],
            ),
        c.PAGE_CLASSES: {
            c.QGRID_MENU: menus.ViewContextMenu
            },
    }
