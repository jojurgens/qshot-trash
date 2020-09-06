# -*- coding: utf-8-*-

import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons2
import qshot.qgrid2.constants as qgconst
from qshot.ui.sabeltann_sails_ui import Ui_Dialog


class SetSails(QtGui.QDialog):
	setSail = QtCore.Signal(str, bool)
	def __init__(self, parent):
		super(SetSails, self).__init__(parent)
		self.ui = Ui_Dialog()
		self.ui.setupUi(self)
		self.ui.warnLabel.hide()
		self.setWindowTitle(u'Set Sails! ™')

		for letter in list('abcdefghijk'):
			butt = getattr(self.ui, 'w_'+letter)
			butt.clicked[bool].connect(
			    lambda state, letter=letter: self.setSail.emit(letter, state))

	def setCheckedButtons(self, slectionData):
		self.ui.warnLabel.setText(' Warning: Multiple shots with different values selected')
		self.ui.warnLabel.hide()
		mismatch = False
		rowData = slectionData[qgconst.SL_ROWDATA]

		for letter in list('abcdefghijk'):
			getattr(self.ui, 'w_'+letter).setDisabled(not rowData)
		if not rowData:
			self.ui.warnLabel.setVisible(True)
			self.ui.warnLabel.setText('No shots selected')
			return

		if len(rowData) > 1:
			for letter in list('bcdefghijk'):
				key = 'sail_'+letter
				firstValue = rowData[0][key]
				if any([x[key]!=firstValue for x in rowData[1:]]):
					mismatch = True
					break
			self.ui.warnLabel.setVisible(mismatch)

		rowdata = slectionData[qgconst.SL_ROWDATA][0]
		for letter in list('abcdefghijk'):
			butt = getattr(self.ui, 'w_'+letter)
			qth.setValue2(butt, rowdata['sail_'+letter])


def showSetSailsWindow(parent, pageSet):
	def buttonCallback(dlg, letter, state):
		page = pageSet.currentPage()
		assert page.pageType=='Shot' and page.project['code']=='sabeltann'
		rows = page._pageSelectedEntities()
		if not rows:
			QtGui.QMessageBox.warning(page.widget, 'Nothing selected',
			                          'Please select at least one shot in the main shotlist',
			                          QtGui.QMessageBox.Ok)
			return
		dlg.setCursor(Qt.BusyCursor)
		page.pageGrid._onDataChanged(column = 'sail_'+letter,
		                             rows = page._pageSelectedEntities(),
		                             value = state,
		                             caller = 'setSails-buttonCallback')
		page.pageGrid.view3().repaint()
		dlg.setCursor(Qt.ArrowCursor)
		#QtGui.QApplication.processEvents()

	dlg = SetSails(parent)
	dlg.setSail.connect(lambda letter, state: buttonCallback(dlg, letter, state))
	pageSet.subPage_gridSelectionChanged.connect(dlg.setCheckedButtons)
	dlg.setCheckedButtons({qgconst.SL_ROWDATA: pageSet.currentPage().selectedEntities()})
	dlg.show()
	return dlg
