import qshot
import qshot.qt.all as qt
from qshot.entities.task.page import task_page
from qshot.entities.note.page import note_page

if qshot.TYPE_CHECKING:
	from qshot.apps.myspace import _all

class Boobs(qt.QWidget):
	def __init__(
		    self,
		    parent, # type: QStackedWidget
		    parentPage, # type: qshot.apps.myspace.gui.myspace_page.Page
		    app, # type: qshot.apps.myspace.gui.myspace_page.MySpaceApp
		    initialView=''
		):
		"""
		>>> self.__dict__
		{'_built': True,
		 '_initialView': '',
		 'app': <qshot.apps.myspace.gui.myspace_page.MySpaceApp object at 0x00000126813D4B48>,
		 'mainLayout': <PySide2.QtWidgets.QVBoxLayout object at 0x00000126867461C8>,
		 'page': <qshot.apps.myspace.gui.pages.TaskListPage object at 0x0000012683226088>,
		 'parentPage': <qshot.apps.myspace.gui.myspace_page.Page object at 0x0000012686586608>}
		 """
		super(Boobs, self).__init__(parent)
		self.mainLayout = qt.QVBoxLayout()
		self.setLayout(self.mainLayout)
		self._built = False
		self.page = None # type: qshot.apps.myspace.gui.pages.TaskListPage
		self.parentPage = parentPage # type: qshot.apps.myspace.gui.myspace_page.Page
		self._initialView = initialView
		self.app = app
		self.app.subscribe(self, 'user')

	def contextChanged(self, context):
		context

	def propsChanged(self, props):
		self.load()

class TaskList(Boobs):

	def load(self):
		#projects = [
		#	1564, 1594, 98, 1769, 1877, 1600, 1773, 1854, 1785, 1630, 1784, 1692, 1799, 1888, 1644, 1783, 1712,
		#	1853, 1704, 1701, 1879, 1763, 1889, 1772, 1599, 1771, 1011, 1774, 1855, 1779, 1890, 1509, 1546, 1778,
		#	1576, 1548, 1856, 1776, 1090, 1476, 1759, 1757, 1790, 1787, 1401, 1631, 1573, 943, 1770, 1609
		#	]
		conditions = {
			'conditions': [
				#['project_id', 'is', projects],
				['status', 'is', ['ip', 'rej', 'view', 'run', 'rev']],
				['usernames', 'is', self.app.context.user['shortname']],
				['step', 'is_not', ['breakdown', 'editorial', 'shoot', 'xsheet']],
				['link_type', 'is', ['Asset', 'Shot']]
			],
			'operator': 'and'
		}

		self.page.pageGrid.LOADER.load17(
			conditions, clear=True, force=True, inject=False
			)

	#def contextChanged(self, context):
	#	context
  #
	#def propsChanged(self, props):
	#	props

	def showEvent(self, event):
		if not self._built:
			self.build()
			self.load()
		super(TaskList, self).showEvent(event)

	def build(self):
		page = TaskListPage(
			self,
			self.app,
			project = {
				'code': 'NO_PROJECT',
				#'config': {},
				'entity_type': 'Project',
				'#hello238': 'qshot.config.default_projects',
				'id': -1,
				#'name': 'NO_PROJECT',
				#'path_template': 2020,
				#'project_type': '3d',
				#'technique': 'NO_PROJECT'
			},
			#initialView = self._initialView,
			objectName2018 = self.parentPage.config_page['objectName2018'] + '/TaskList',
			#subtab = True,
			has_sidebar = False,
			has_details = False,
			has_subtabs = 1,
			has_right_sidebar = False
		)
		page.buildPage()
		page.toolBar.hide()
		if page.bottomPane:
			page.bottomPane.hide()
		page.rightPane.hide()
##		if self._initialView=='cardView':
##			page.gui.guiGrid.viewManager.setLayout('cardView', 'foober')
		self.page = page
		self.mainLayout.addWidget(page.widget)
		self._built = True
		return page


class TaskListPage(task_page.Page):

	_config_overrides = {
        #c.PAGE_CLASSES: {
        #    c.QGRID_MENU: task_menu.ViewContextMenu
        #},
        #'pageConfig2017': {
        #    'sidebar_width': 240,
        #    'has_right_sidebar': True,
        #    'hello': 'sldkslkd30iw3 (%s)' % __file__,
        #},
        'gridConfig2017': {
			'defaultGrouping': 'step', # qclock
            'thumbnailRatio': 1.77777777
			##	        'initialView': 'cardView',
        }
    }

	#def __init__(self, *args, **kwargs):
	#	super(TaskListPage, self).__init__(*args, **kwargs)
	#	self.app._app_connect(self)
    #
	#def contextChanged(self, context):
	#	context
    #
	#def propsChanged(self, props):
	#	props


class TaskBoard(Boobs):
	def __init__(
		    self,
		    parent, # type: QtGui.QStackedWidget
		    parentPage, # type: qshot.apps.myspace.gui.myspace_page.Page
		    app, # type: qshot.apps.myspace.gui.myspace_page.MySpaceApp
		    initialView=''
		):
		super(TaskBoard, self).__init__(parent, parentPage, app, initialView)
		#self.mainLayout = qt.QHBoxLayout()  # Use horizontal layout for 3 columns
		#self.setLayout(self.mainLayout)
		#self._built = False
		#self.parentPage = parentPage
		#self.app = app
		#self._initialView = initialView

		# Initialize placeholders for task pages
		self.taskListReady = None
		self.taskListInProgress = None
		self.taskListApproval = None

		#self.app = app
##		#self.app._app_connect(self)
		#self.app.subscribe(self, 'user')

	def contextChanged(self, context):
		context

	def propsChanged(self, props):
		self.load()


	def load(self):
		if not self._built:
			return
		#projects = [
        #    1564, 1594, 98, 1769, 1877, 1600, 1773, 1854, 1785, 1630, 1784, 1692, 1799, 1888, 1644, 1783, 1712,
        #    1853, 1704, 1701, 1879, 1763, 1889, 1772, 1599, 1771, 1011, 1774, 1855, 1779, 1890, 1509, 1546, 1778,
        #    1576, 1548, 1856, 1776, 1090, 1476, 1759, 1757, 1790, 1787, 1401, 1631, 1573, 943, 1770, 1609
        #]

		# Conditions for "Ready" tasks
		conditions_ready = {
            'conditions': [
                #['project_id', 'is', projects],
                ['status', 'is', ['rdy']],
                ['usernames', 'is', self.app.context.user['shortname']],
                ['step', 'is_not', ['breakdown', 'editorial', 'shoot', 'xsheet']],
                ['link_type', 'is', ['Asset', 'Shot']]
                ],
            'operator': 'and',
        }
		self.taskListReady.pageGrid.LOADER.load17(
            conditions_ready, clear=True, force=True, inject=False
        )

		# Conditions for "In Progress" tasks
		conditions_in_progress = {
            'conditions': [
                #['project_id', 'is', projects],
                ['status', 'is', ['ip']],
                ['usernames', 'is', self.app.context.user['shortname']],
                #['step', 'is_not', ['breakdown', 'editorial', 'shoot', 'xsheet']],
                ['link_type', 'is', ['Asset', 'Shot']]
			],
            'operator': 'and',
        }
		self.taskListInProgress.pageGrid.LOADER.load17(
            conditions_in_progress, clear=True, force=True, inject=False
        )

		# Conditions for "Approval" tasks
		conditions_approval = {
            'conditions': [
                #['project_id', 'is', projects],
                ['status', 'is', ['rev']],
                ['usernames', 'is', qshot.LoggedInUser.shortname],
                #['step', 'is_not', ['breakdown', 'editorial', 'shoot', 'xsheet']],
                ['link_type', 'is', ['Asset', 'Shot']]
                ],
            'operator': 'and',
        }
		self.taskListApproval.pageGrid.LOADER.load17(
            conditions_approval, clear=True, force=True, inject=False
        )

	def showEvent(self, event):
		if not self._built:
			self.build()
			self.load()
		super(TaskBoard, self).showEvent(event)

	def build(self):
		# First column: Ready
		readyLayout = qt.QVBoxLayout()
		readyLabel = qt.QLabel("Ready")
		readyLayout.addWidget(readyLabel)
		self.taskListReady = self._create_task_page()
		readyLayout.addWidget(
			self.taskListReady.pageGrid.viewManager.currentView
		)

		# Second column: In Progress
		inProgressLayout = qt.QVBoxLayout()
		inProgressLabel = qt.QLabel("In Progress")
		inProgressLayout.addWidget(inProgressLabel)
		self.taskListInProgress = self._create_task_page()
		inProgressLayout.addWidget(
			self.taskListInProgress.pageGrid.viewManager.currentView
		)

		# Third column: Approval
		approvalLayout = qt.QVBoxLayout()
		approvalLabel = qt.QLabel("Approval")
		approvalLayout.addWidget(approvalLabel)
		self.taskListApproval = self._create_task_page()
		approvalLayout.addWidget(
			self.taskListApproval.pageGrid.viewManager.currentView
		)

		# Add the 3 layouts to the main layout
		self.mainLayout.addLayout(readyLayout)
		self.mainLayout.addLayout(inProgressLayout)
		self.mainLayout.addLayout(approvalLayout)

		self._built = True

	def _create_task_page(self):
		page = TaskListPage(
            self,
            self.app,
            project={
                'code': 'NO_PROJECT',
                'entity_type': 'Project',
                '#hello238': 'qshot.config.default_projects',
                'id': -1,
                },
            objectName2018=self.parentPage.config_page['objectName2018'] + '/T',
            has_sidebar=False,
            has_details=False,
            has_subtabs=1,
            has_right_sidebar=False
        )
		page.buildPage()
		page.toolBar.hide()
		if page.bottomPane:
			page.bottomPane.hide()
		page.rightPane.hide()
		page.toolBar.view_buttons.viewSlider_thumbnails.setMaximum(720)
		page.toolBar.view_buttons.viewSlider_thumbnails.setValue(100)
		page.gui.guiGrid.viewManager.setLayout('cardView', 'foober')
		return page


class NoteTab(Boobs):
	def __init__(
		    self,
		    parent, # type: QtGui.QStackedWidget
		    parentPage, # type: qshot.apps.myspace.gui.myspace_page.Page
		    app, # type: qshot.apps.myspace.gui.myspace_page.MySpaceApp
	        inbox=True,
	        outbox=False,
	        subscribed=False
	    ):
		super(NoteTab, self).__init__(parent, parentPage, app)
		#self.mainLayout = qt.QVBoxLayout()
		#self.setLayout(self.mainLayout)
		self._inbox = inbox
		self._outbox = outbox
		self._subscribed = subscribed
##		self._built = False
##		self.page = None
##		self.parentPage = parentPage

		#self.app = app
		#self.app._app_connect(self)

	#def contextChanged(self, context):
	#	context
    #
	#def propsChanged(self, props):
	#	props

	def showEvent(self, event):
		if not self._built:
			self.build()
			self.load()
		super(NoteTab, self).showEvent(event)

	def build(self):
		page = NoteBoxPage(
            self,
            self.app,
            project = {
                'code': 'NO_PROJECT',
                #'config': {},
                'entity_type': 'Note',
                '#hello238': 'qshot.config.default_projects',
                'id': -1,
                #'name': 'NO_PROJECT',
                #'path_template': 2020,
                #'project_type': '3d',
                #'technique': 'NO_PROJECT'
                },
            #initialView = 'cardView',
            objectName2018 = self.parentPage.config_page['objectName2018'] + '/notePage',
            #subtab = True,
            has_sidebar = False,
            has_details = False,
            has_subtabs = False,
            has_right_sidebar = False
        )
		page.buildPage()
##		self.gui.noteBoxLayout.addWidget(self.notePage.widget)

##		page.buildPage()
		page.toolBar.hide()
		if page.bottomPane:
			page.bottomPane.hide()
##		if self._initialView=='cardView':
##			page.gui.guiGrid.viewManager.setLayout('cardView', 'foober')
		page.toolBar.view_buttons.viewSlider_thumbnails.setMaximum(320)
		self.page = page
		self.mainLayout.addWidget(page.widget)
		self._built = True
		return page

	def load(self):
		if not self._built:
			return
		note_args = {
            'add_project': True,
		    'user': self.app.context.user,
            'filters': {
                'active_projects': True,
                'all': False,
                'author': None, # self.app.comtext.user['shortname'],
                'closed': False,
                'link_code': '',
                'note_created': None,
                'note_created_enable': False,
                'note_created_when': 'On/After',
                'project': None,
                #'sent': False,
                'step': '',
                'subject': '',
                'tasks': True,
                'text_search': '',
                'type': 'all'
            }
        }
		if self._inbox:
			note_args['filters']['sent'] = False
		elif self._outbox:
			note_args['filters']['sent'] = True

		from qshot.entities.note.page.note_page_scratch import find_notes
		notes = find_notes(**note_args)
		self.page.pageGrid.LOADER.fillGrid(notes)


class NoteBoxPage(note_page.Page):
	pass
##	def __init__(self, *args, **kwargs):
##		super(NoteBoxPage, self).__init__(*args, **kwargs)
####		self.app._app_connect(self)
##		self.app.subscribe(self, 'user')

	#def contextChanged(self, context):
	#	context
    #
	#def propsChanged(self, props):
	#	props

class ImageWindow(qt.QWidget):
	def __init__(self, parent):
		super(ImageWindow, self).__init__(parent)

		layout = qt.QVBoxLayout(self)
		scroll_area = qt.QScrollArea(self)
		layout.addWidget(scroll_area)

		image_label = qt.QLabel(self)
		pixmap = qt.QPixmap(r'S:\pipeline\qshot_storage2\misc\stuff\brynjar.png')
		image_label.setPixmap(pixmap)

		scroll_area.setWidget(image_label)
		scroll_area.setWidgetResizable(True)
		scroll_area.setVerticalScrollBarPolicy(qt.Qt.ScrollBarAlwaysOff)
		scroll_area.setHorizontalScrollBarPolicy(qt.Qt.ScrollBarAlwaysOff)
