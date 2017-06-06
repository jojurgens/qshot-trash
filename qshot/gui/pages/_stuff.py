from qshot.qt import QtCore, QtGui
Qt, pyqtSignal = QtCore.Qt, QtCore.Signal

"""The EntityPage_mainWidget class is put here, instead of in entity_page.py,
as running reload scripts doesnt work on it"""
class EntityPage_mainWidget(QtGui.QWidget):
	# these are used for sure
	# connected to slots on main window by QshotWindow.setup_pages
	signal_go_to_project = pyqtSignal(object, bool)
	signal_command = pyqtSignal(str, dict)

	SELECTION_CHANGED_SIGNAL = QtCore.Signal(object)
	signal_view_selection_changed_DATA          = QtCore.Signal(object, object, list)
	signal_after_view_selection_changed_DATA    = QtCore.Signal(object, object, list)
	signal_view_selection_changed_INDEXES       = QtCore.Signal(object, object, list)
	signal_after_view_selection_changed_INDEXES = QtCore.Signal(object, object, list)
	signal_view_selection_changed_VIEW          = QtCore.Signal(object)
	signal_after_view_selection_changed_VIEW    = QtCore.Signal(object)
	signal_data_loaded                          = pyqtSignal(object)
	signal_somethingHappened                    = QtCore.Signal(str, object)

	signal_set_window_title = QtCore.Signal(str)
	signal_set_url          = QtCore.Signal(dict)
	signal_show_message     = QtCore.Signal(str, str, str)
	signal_set_dirty = QtCore.Signal(dict)

	# dont know anout these
	kuk = pyqtSignal()
	signal_got_sequence_list = pyqtSignal(list)
	data_loaded              = pyqtSignal(list)
##	got_imseq = pyqtSignal(unicode, unicode, unicode)
	restore_defaults         = pyqtSignal()
	show_panel               = pyqtSignal(str)
	model_sorted             = pyqtSignal(int, int, str) # does nothing

	#set_debug_text = QtCore.Signal(str)

	switch_to = QtCore.Signal(str, list)

	# belongs to VersionPage
	load_media_from_versionpage   = QtCore.Signal(list)

	_sig_recv_detailpage_save_new = QtCore.Signal(list)
	_sig_recv_detailpage_updated  = QtCore.Signal(list)
	TISSEFANT = QtCore.Signal()


	def __init__(self, parent, page):
		super(EntityPage_mainWidget, self).__init__(parent)
		self.config_page = page.config_page# or self.__class__.__name__
		self.page = page
		self._NAME = page.objectName()+'/widget'
		self.setObjectName(self._NAME)