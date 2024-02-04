import sys
import qshot.config as CONFIG
from qshot.qt import QtCore, QtGui, setStrictObjectName
Qt, QtCore.Signal = QtCore.Qt, QtCore.Signal

"""
The EntityPage_mainWidget class is put here, instead of in the actual
entity_page module, as running `qdebug.refresh()` fails a lot otherwise
"""
class EntityPage_mainWidget(QtGui.QWidget):
	signal_go_to_project        = QtCore.Signal(object, bool)
	signal_command              = QtCore.Signal(str, dict)
	signal_showDialog           = QtCore.Signal(str)
	signal_data_loaded          = QtCore.Signal(object)
	signal_gridSelectionChanged = QtCore.Signal(dict)
	signal_afterGridSelectionChanged = QtCore.Signal(dict)
	signal_pageBuilt            = QtCore.Signal(object)
	signal_subTabBuilt          = QtCore.Signal(dict)

	_editedHoursTempSignal = QtCore.Signal(object, object)

	def __init__(self, parent, page, objectName2018):
		super(EntityPage_mainWidget, self).__init__(parent)
		self.config_page = page.config_page
		self.page = page
		self.objectName2018 = setStrictObjectName(self, objectName2018)

	def saveSettings(self):
		return self.page.saveSettings()