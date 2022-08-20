from __future__ import print_function, absolute_import

from qshot.qt import Qt, QtGui, QtCore
import qshot.core
import qshot.gui.pages.entity_page as entity_page
from .config import getPageConfig

DETAILS_CONFIG_DEFAULTS = {
    'has_webview': True,
    'has_taskbox': False
}

class DetailsPanelBase(QtGui.QWidget):
	def __init__(self, parent, APPX, project, mainPage, standalone=False):
		self._log.debug('')
		self.DICT = self.__dict__
		super(DetailsPanelBase, self).__init__(parent) # reload fail
		self.project = project
		self.projectname = project['code']
		self._standalone = standalone

		assert isinstance(APPX, qshot.core.Application)
		assert isinstance(mainPage, entity_page.EntityPage)

		self.mainPage = mainPage

		# Resuse same object as on main page, for getting to all the different
		# panels and grid on both mainpage and this page, and so on. There's a
		# lot of trash code all over the place that attempts to get hold of
		# various panels, grids and widgets, that can all be accessed much more
		# easily by using this class instead
		self.PANELS = mainPage.PANELS

		self.app18 = qshot.core.connect_to_app2(self, APPX, 'Details')
		isinstance(self.app18, qshot.application.QshotApp)

		self.config_page = self.mainPage.config_page
		self.current_entity = None
		self.pconfig = getPageConfig(self.projectname)

		self.CONFIG = DETAILS_CONFIG_DEFAULTS.copy()
		for k,v in self._details_config_overides.items():
			self.CONFIG[k] = v

		from .shotform import Form
		self.form = Form(self, self.app18, self.pconfig)

		self.dirty = False
		self.initial_values = {}
		self.setting_initial_values = True

		# Build gui stuff on form. This all should  probably be moved down to form class
		self.gui = self._setupUi()
		self.form.gui = self.gui

		qshot.core.connect_to_app2(self.gui.f_tagstr, self.app18, 'TagEditor2')

		self.setting_initial_values = False
		self.form.main()

		# Load the ShotDetail tab's shotlist with the same shots as those that
		# are loaded on the main shot tab
		self._shotFormLoadSameAsMainGrid(parentRows = mainPage.ENTITY_LIST2,
										 parentSelection = mainPage.selectedEntities(),
										 parentFilters = mainPage.pageGrid.LOADER._currentFilters)

		if qshot.DEV:
			usdButton = QtGui.QPushButton('USD')
			usdButton.clicked.connect(lambda *x: showUsd(self, 0, self.gui.verticalLayout_12, usdButton))
			self.gui.verticalLayout_12.insertWidget(0, usdButton)