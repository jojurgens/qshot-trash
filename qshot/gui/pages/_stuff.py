import sys
import qshot.config as CONFIG
from qshot.qt import QtCore, QtGui
Qt, QtCore.Signal = QtCore.Qt, QtCore.Signal

"""
The EntityPage_mainWidget class is put here, instead of in the actual entity_page module,
as running qshot.lib.refresh fails a lot otherwise"""
class EntityPage_mainWidget(QtGui.QWidget):
	# these are used for sure
	signal_go_to_project = QtCore.Signal(object, bool)
	signal_command = QtCore.Signal(str, dict)
	signal_showDialog = QtCore.Signal(str)

	signal_gridSelectionChanged = QtCore.Signal(dict)
	signal_afterGridSelectionChanged = QtCore.Signal(dict)
	signal_data_loaded               = QtCore.Signal(object)
	signal_somethingHappened         = QtCore.Signal(str, object)

	signal_set_window_title = QtCore.Signal(str)
	signal_set_dirty = QtCore.Signal(dict)

	# dont know anout these
	signal_got_sequence_list = QtCore.Signal(list)
	data_loaded              = QtCore.Signal(list)
	restore_defaults         = QtCore.Signal()
	show_panel               = QtCore.Signal(str)
	model_sorted             = QtCore.Signal(int, int, str) # does nothing

	switch_to = QtCore.Signal(str, list)

	# belongs to VersionPage
	load_media_from_versionpage   = QtCore.Signal(list)

	_sig_recv_detailpage_save_new = QtCore.Signal(list)
	_sig_recv_detailpage_updated  = QtCore.Signal(list)
	TISSEFANT = QtCore.Signal()


	def __init__(self, parent, page, objectName2018):
		super(EntityPage_mainWidget, self).__init__(parent)
		self.config_page = page.config_page
		self.page = page
		self.objectName2018 = QtGui.setObjectName2018(self, objectName2018)