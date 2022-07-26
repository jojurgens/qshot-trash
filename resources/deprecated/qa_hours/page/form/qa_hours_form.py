##from __future__ import absolute_import

from qshot.qt import QtGui, QtCore, Qt
from qshot.gui.form import entity_form
import qshot.entities.version.page.version_cell as version_cell
from qa_hours.page.form import qa_hours_form_ui as ui
from qshot.qsix import range2

class Form(entity_form.Form):
	entity_type = 'Computer'
	uiClass = ui.Ui_Form

class FormWidget(entity_form.FormWidget):
	_titleColumn = 'code'

	def build(self, uiClass):
		entity_form.FormWidget.build(self, uiClass) # super

		for i in range2(1, 32):
			w = QtGui.QWidget(self)
			w.setMinimumHeight(35)
			w.setContentsMargins(0,0,0,0)
			self.gui.daysLayout.addWidget(w)

			lay = QtGui.QHBoxLayout(w)
			#w.setLayout(w)

			label = QtGui.QLabel(self)
			label.setText(str(i))
			label.setMinimumSize(QtCore.QSize(75, 0))
			label.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
			lay.addWidget(label)

			dayHours = QtGui.QDoubleSpinBox(self)
			dayHours.setButtonSymbols(QtGui.QDoubleSpinBox.NoButtons)
			lay.addWidget(dayHours)

			dayComment = QtGui.QLineEdit(self)
			lay.addWidget(dayComment)

			setattr(self.gui, 'w_sheet_day_%s' % i, dayHours)
			setattr(self.gui, 'w_sheet_day_%s_text' % i, dayComment)

	def populate(self, values):
		values = values.copy()
		for k, v in values.items():
			if ' ' in k:
				k = k.replace(' ', '_')
				values[k] = v
			if 'sheet_day_' in k and 'text' not in k:
				if v:
					self.widgets[k].setStyleSheet('')
				else:
					self.widgets[k].setStyleSheet('color: grey')

		entity_form.FormWidget.populate(self, values)


class DayRow(QtGui.QWidget):
	def __init__(self, day):
		DayRow.__init__(self) # super

		lay = QtGui.QHBoxLayout(self.widget)
		lay.setObjectName(_fromUtf8("horizontalLayout"))

		label = QtGui.QLabel(self.widget)
		label.setMinimumSize(QtCore.QSize(75, 0))
		label.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		lay.addWidget(label)

		dayHours = QtGui.QDoubleSpinBox(self.widget)
		lay.addWidget(dayHours)

		dayComment = QtGui.QLineEdit(self.widget)
		lay.addWidget(dayComment)

		setattr(self, 'w_sheet_day_%s' % i, dayHours)
		setattr(self, 'w_sheet_day_%s_text%s' % i, dayHours)


##	##def _getValue(self, name, values):
##		if name=='_metadata':
##			value = version_cell.dataSetter_versionMetaData(0, 0, 0, values)
##			value = value['display']
##		elif name=='path':
##			value = unicode(values.get('path_proxy', '')
##							or values.get('path_fullres', '')
##							or values.get('path_movie', ''))
##		else:
##			value = values.get(name)
##		return name, value

Form._formWidgetClass = FormWidget

if __name__=='__main__':
	from qshot.qt import QtGui
	app = QtGui.QApplication([])
	widget = Form(None, None)
	widget.show()
	app.exec_()