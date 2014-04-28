import qshot
import qshot.qt.qthelpers as qth
from qshot.gui.pages.page_layout import *
from qshot.entities.user.page.user_details import Details
import qshot.entities.user.page.ui.user_page_ui as ui
#import qshot.qt.widgets.stateful

from qshot.loggers import register_logger
_LOGNAME = 'qshot.entities.user.page.user_page'

class PageLayout(QtCore.QObject):
	__debug = register_logger(_LOGNAME+'.PageLayout').debug
	__signal = register_logger(_LOGNAME+'.PageLayout.signals').warn

	pagelayout_filters_changed = QtCore.pyqtSignal(dict)

	def __init__(self, parent, widget_name=None, _USER_IN_PROJECT_PAGE_HACK___basic_layout=False):
		super(PageLayout, self).__init__(parent)
		self.__DICT = self.__dict__
		#form = QtGui.QWidget(self)
		self.widget = QtGui.QWidget(parent)
		self.widget.setContentsMargins(0,0,0,0)

		gui = self.gui = ui.Ui_Form()
		self.gui.setupUi(self.widget)

		if _USER_IN_PROJECT_PAGE_HACK___basic_layout:
			if hasattr(self.gui, 'tabWidget'):
				self.gui.tabWidget.hide()
			if hasattr(self.gui, 'tabWidget_2'):
				self.gui.tabWidget_2.hide()

		self.details = Details(self, self.gui)


	def emit_signal(self, signal, *args):
		name = str(signal).split(' ')[2]
		try:
			self.__signal(u'emit %s(*%s)' % (name, args))
		except:
			self.__signal(u'emit %s(...)' % name)

		signal.emit(*args)




class SubTabs(QtGui.QTabWidget):
	def __init__(self, parent):
		super(SubTabs, self).__init__(parent)
		self.addTab(QtGui.QWidget(), 'fest')
		self.addTab(QtGui.QWidget(), 'fyll')
		self.addTab(QtGui.QWidget(), 'spy')