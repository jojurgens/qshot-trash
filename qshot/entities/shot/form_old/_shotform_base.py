from qshot.qt import Qt, QtGui, QtCore
import qshot.core
import qshot.gui.pages.entity_page as entity_page
from qshot.entities.shot.form_old.config import getPageConfig

DETAILS_CONFIG_DEFAULTS = {
    'has_webview': True,
    'has_taskbox': False
}

class Details(QtGui.QWidget):
	def __init__(self, parent, APPX, project, mainPage, standalone=False):
		self._log.debug('')
		self.DICT = self.__dict__
		super(Details, self).__init__(parent) # reload fail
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
		self._current_quicktime = None
##		self._webView_current_size = [0,0]
		self.pconfig = getPageConfig(self.projectname)

		self.CONFIG = DETAILS_CONFIG_DEFAULTS.copy()
		for k,v in self._details_config_overides.items():
			self.CONFIG[k] = v

		from qshot.entities.shot.form_old.shitform import Form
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
##		self._signalProxy_resized = \
##	        qshot.qt.delayedSignalProxy.Signal Proxy(self._resized,
##		                                         delay=0.2,
##		                                         slot=self._delayed_resizeEvent)

##		if qshot.__version__.startswith('2'):
##			self.formGrid.LOADER = self.formGrid # compatibility hack
##			self.mainPageGrid.LOADER = self.mainPageGrid # compatibility hack
		self._load_shot_grid(self.mainPage.ENTITY_LIST2,
		                     self.mainPageGrid.LOADER._current_filters)

		if qshot.DEV:
			usdButton = QtGui.QPushButton('USD')
			usdButton.clicked.connect(lambda *x: showUsd(self, 0, self.gui.verticalLayout_12, usdButton))
			self.gui.verticalLayout_12.insertWidget(0, usdButton)