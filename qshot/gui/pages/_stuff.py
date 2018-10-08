import sys
import qshot.config as CONFIG
from qshot.qt import QtCore, QtGui
Qt, pyqtSignal = QtCore.Qt, QtCore.Signal

"""
The EntityPage_mainWidget class is put here, instead of in the actual entity_page module,
as running qshot.lib.refresh fails on the on it"""
class EntityPage_mainWidget(QtGui.QWidget):
	# these are used for sure
	# connected to slots on main window by QshotWindow.setup_pages
	signal_go_to_project = pyqtSignal(object, bool)
	signal_command = pyqtSignal(str, dict)

	signal_gridSelectionChanged = QtCore.Signal(dict)
	signal_afterGridSelectionChanged = QtCore.Signal(dict)
	signal_data_loaded               = pyqtSignal(object)
	signal_somethingHappened         = QtCore.Signal(str, object)

	signal_set_window_title = QtCore.Signal(str)
	signal_set_dirty = QtCore.Signal(dict)

	# dont know anout these
	kuk = pyqtSignal()
	signal_got_sequence_list = pyqtSignal(list)
	data_loaded              = pyqtSignal(list)
	restore_defaults         = pyqtSignal()
	show_panel               = pyqtSignal(str)
	model_sorted             = pyqtSignal(int, int, str) # does nothing

	switch_to = QtCore.Signal(str, list)

	# belongs to VersionPage
	load_media_from_versionpage   = QtCore.Signal(list)

	_sig_recv_detailpage_save_new = QtCore.Signal(list)
	_sig_recv_detailpage_updated  = QtCore.Signal(list)
	TISSEFANT = QtCore.Signal()


	def __init__(self, parent, page, objectName2018):
		super(EntityPage_mainWidget, self).__init__(parent)
		self.config_page = page.config_page# or self.__class__.__name__
		self.page = page
		self.objectName2018 = QtGui.setObjectName2018(self, objectName2018)


##import qshot.qt.window as qtwindow
##import qshot.icons2 as qicons
##
##class CreateEntity(qtwindow.MainWindow):
##	# Avoid qshot.lib.refresh errors
##	before_save = QtCore.pyqtSignal()
##	after_save = QtCore.pyqtSignal(list)
##	shotgun_submit_done = QtCore.pyqtSignal()

##	def __new__(cls, parent, project=None, sequence=None, standalone=False, **whatever):
##		# dont remeber why we're using __new__
##
##		windowIcon = [qicons.qshot, qicons.maya_logo]['maya' in sys.executable]
##
##		logname = 'qgui.create_entities.Create' + cls.entity_type
##		cls.__debug = qshot.loggers.register_logger(logname).debug
##
##		return qtwindow.MainWindow.__new__(cls)
