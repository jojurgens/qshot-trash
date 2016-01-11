from qshot.qt import QtCore, QtGui
Qt, pyqtSignal = QtCore.Qt, QtCore.pyqtSignal

"""The EntityPage_mainWidget class is put here, instead of in entity_page.py,
as running reload scripts doesnt work on it"""
class EntityPage_mainWidget(QtGui.QWidget):
	# these are used for sure
	# connected to slots on main window by QshotWindow.setup_pages
	signal_go_to_project = pyqtSignal(object, bool)
	signal_command = pyqtSignal(str, dict)

	signal_view_selection_changed_DATA          = QtCore.pyqtSignal(object, object, list)
	signal_after_view_selection_changed_DATA    = QtCore.pyqtSignal(object, object, list)
	signal_view_selection_changed_INDEXES       = QtCore.pyqtSignal(object, object, list)
	signal_after_view_selection_changed_INDEXES = QtCore.pyqtSignal(object, object, list)
	signal_view_selection_changed_VIEW          = QtCore.pyqtSignal(object)
	signal_after_view_selection_changed_VIEW    = QtCore.pyqtSignal(object)
	signal_view_doubleclicked                   = QtCore.pyqtSignal(object, object)
	signal_data_loaded                          = pyqtSignal(object)

	signal_set_window_title = QtCore.pyqtSignal(str)
	signal_set_url          = QtCore.pyqtSignal(dict)
	signal_show_message     = QtCore.pyqtSignal(str, str, str)
	signal_show_info_popup  = QtCore.pyqtSignal(str, int)
	signal_set_dirty = QtCore.pyqtSignal(dict)

	# dont know anout these
	kuk = pyqtSignal()
	signal_got_sequence_list = pyqtSignal(list)
	data_loaded              = pyqtSignal(list)
##	got_imseq = pyqtSignal(unicode, unicode, unicode)
	restore_defaults         = pyqtSignal()
	show_panel               = pyqtSignal(str)
	model_sorted             = pyqtSignal(int, int, str) # does nothing

	#set_debug_text = QtCore.pyqtSignal(str)

	switch_to = QtCore.pyqtSignal(str, list)

	# belongs to VersionPage
	load_media_from_versionpage   = QtCore.pyqtSignal(list)

	_sig_recv_detailpage_save_new = QtCore.pyqtSignal(list)
	_sig_recv_detailpage_updated  = QtCore.pyqtSignal(list)
	TISSEFANT = QtCore.pyqtSignal()


	def __init__(self, parent, page):
		super(EntityPage_mainWidget, self).__init__(parent)
		self.config_page = page.config_page# or self.__class__.__name__
		self.page = page
		self._NAME = page.objectName()+'/widget'
		self.setObjectName(self._NAME)