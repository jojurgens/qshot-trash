import qshot
import qshot.qt.qthelpers as qth
from qshot.gui.pages.page_layout import *
from qshot.entities.project.page.project_details import Details
import qshot.entities.project.page.ui.project_page2_ui as ui
#import qshot.gui.settings


from qshot.loggers import register_logger
_LOGNAME = 'qshot.entities.project.page.project_page'

class PageLayout(QtCore.QObject):
	__debug = register_logger(_LOGNAME+'.PageLayout').debug
	__signal = register_logger(_LOGNAME+'.PageLayout.signals').warn

	pagelayout_filters_changed = QtCore.pyqtSignal(dict)
	detailpage_saved_updates2 = QtCore.pyqtSignal(list)
	detailpage_saved_new2 = QtCore.pyqtSignal(list)
	show_info_popup2 = QtCore.pyqtSignal(list)


	def __init__(self, parent, widget_name=None):
		super(PageLayout, self).__init__(parent)
		self.__DICT = self.__dict__
		#form = QtGui.QWidget(self)
		self.widget = QtGui.QWidget(parent)
		self.widget.setContentsMargins(0,0,0,0)

		gui = self.gui = ui.Ui_Form()
		self.gui.setupUi(self.widget)

		settings = QtCore.QSettings(*qshot.__id__)

		splitter_state = settings.value('project_splitters')
		if splitter_state:
			self.gui.grid_subtabs_splitter.restoreGeometry(splitter_state['splitter1_geo'])
			self.gui.grid_subtabs_splitter.restoreState(splitter_state['splitter1_state'])
			self.gui.grid_details_splitter.restoreGeometry(splitter_state['splitter2_geo'])
			self.gui.grid_details_splitter.restoreState(splitter_state['splitter2_state'])

		self.details = Details(self, self.gui)

		# connect stuff
		self.details.detailpage_saved_new.connect(
		    lambda x: self.emit_signal(self.detailpage_saved_new2, x))

		self.details.detailpage_saved_updates.connect(
		    lambda x: self.emit_signal(self.detailpage_saved_updates2, x))

		self.details.show_info_popup.connect(
		    lambda x: self.emit_signal(self.show_info_popup2, x))

##		self.details.detailpage_saved_new.connect(
##		    lambda x:self.detailpage_saved_new.emit(x))
##		    lambda x: self.emit_signal(self.detailpage_saved_new.emit, x))
##		self.details.show_info_popup.connect(self.show_info_popup)


		gui.flt_my_projects.clicked.connect(
		    lambda *x: self.pagelayout_filters_changed.emit(self.get_filters()))

		for combo in (gui.flt_project_type, gui.flt_status, gui.flt_technique,
		              gui.flt_year, gui.flt_location):
			combo.currentIndexChanged.connect(
			    lambda *x: self.pagelayout_filters_changed.emit(self.get_filters()))

		gui.flt_search_text.textEdited.connect(
		    lambda x: self.pagelayout_filters_changed.emit(self.get_filters()))


	def emit_signal(self, signal, *args):
		name = str(signal).split(' ')[2]
		try:
			self.__signal(u'emit %s(*%s)' % (name, args))
		except:
			self.__signal(u'emit %s(...)' % name)

		signal.emit(*args)


	def get_filters(self):
		values = {}
		fields = dict((name[4:], widget) for name, widget in self.gui.__dict__.items() \
	                  if name.startswith('flt_'))
		for name, widget in fields.items():
			values[name] = qth.getValue(widget)
		return values


##	def show_info_popup(self, lines, timeout=4000):
##		from qshot.qt.gpl.message import PopupMessageWidget
##		popup = PopupMessageWidget(self.widget)
##		popup.showMessage('<br>'.join(lines), timeout=timeout)
##
##		left_pos = (self.widget.width()/2) - (popup.width()/2)
##		popup.updatePosition(QtCore.QPoint(left_pos, 30))
##		return popup


class SubTabs(QtGui.QTabWidget):
	def __init__(self, parent):
		super(SubTabs, self).__init__(parent)
		self.addTab(QtGui.QWidget(), 'fest')
		self.addTab(QtGui.QWidget(), 'fyll')
		self.addTab(QtGui.QWidget(), 'spy')