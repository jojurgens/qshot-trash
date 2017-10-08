"""
Create a form design in Qt Designer, where each form widgets is prefixed with
`w_`. Qshot automatically populates the form with values for all widget it can
find that match a key in the data being passed.

To save the form, call Form.get_values(), which collects all input data in any
`w_*` widgets. Then do your own magic with the collected data.
"""
from functools import partial
from qshot.qt import QtCore, QtGui
import qshot.qt.qthelpers as qth
from qshot.entities.candidate.form import candidate_form_ui
import qshot.entities.candidate.form.candidate_form_scratch as scratch

class Form(object):
	def __init__(self, parent, appx):
		self.appx = appx
		self.widget = FormWidget(parent, self)
		self.widget.gui.b_save.clicked.connect(self.save)
		scratch
		self.current_entity = None

	def load(self, columnConfig, rows):
		if not rows:
			self.widget.clear()
			self.current_entity = None
			return
		else:
			self.widget.populate(rows[0])
			self.current_entity = rows[0]

	def save(self):
		values = self.widget.getValues()
		save_values = {}
		for k, v in values.items():
			if k not in self.current_entity or k=='id':
				print 'not in model', k
			else:
				save_values[k] = v
		from qshot.sql.model import Candidate
		cand = Candidate.find_one(Candidate.id==self.current_entity['id'])
		for k, v in save_values.items():
			if v != cand[k]:
				print 'set %s=%s' % (k,v)
				cand[k] = v
		cand.commit()

	def show(self):
		import qshot.qt.darkscheme
		qshot.qt.darkscheme.applyScheme(self.widget)
		self.widget.show()


class FormWidget(QtGui.QFrame):
	def __init__(self, parent, daddy):
		super(FormWidget, self).__init__(parent)
		self.daddy = daddy

		self.gui = candidate_form_ui.Ui_Frame()
		self.gui.setupUi(self)

		# All widgets in the ui file that we inted to populate with data are
		# prefixed with w_
		self.widgets = dict((name[2:], widget) \
		                    for name, widget in self.gui.__dict__.items() \
		                    if name.startswith('w_'))

		# Qt Designer doesn't set layout properly on , so child widgets may not be
		# bound to the edges of the parent widget correctly. We can't be sure what
		# the name of the top layout is when regenerating the ui file in the
		# future, so should find a better solution to this (maybe look for the
		# layout that has the expected children)

		# edit: First this worked and now it doesn't. Damnit. Have to put a QSpacer
		# at the end, which adds some ugly extra space under the last widget
		self.setLayout(self.gui.verticalLayout_12)
		self.gui.scrollAreaWidgetContents.setLayout(self.gui.verticalLayout_6)

		self.gui.b_create.clicked.connect(self._connectWidgetsToSave)

		self.ksdjhsjh = qth.makeAction(self, 'JJHJHJ', self._connectWidgetsToSave, shortcut='Alt+s')

	def load(self, *args, **kwargs):
		"""EntityPage._onSwitchTabsRight() calls load on the actual widget (this class),
		so this is a cheap hack to pass responsibility up to the Form class"""
		if (args, kwargs) == (([],), {}):
			return
		self.daddy.load(*args, **kwargs)

	def __setMultiEnableState(self):
		"""Not implemented"""
		##for w in self.single_save_widgets:
		##	w.setDisabled(self.multi_selected)

	def clear(self):
		for name, widget in self.widgets.items():
			setWidgetValue(self, widget, name, None)

	def populate(self, values):
		if not values:
			clear(self)
			return

		for name, widget in self.widgets.items():
			if name in values:
				setWidgetValue(self, widget, name, values[name])

	def getValues(self):
		values = {}

		for name, widget in self.widgets.items():
			onOffCheckBox = getattr(self, 'cb_'+name, None)
			if onOffCheckBox:
				onOffCheckBox = onOffCheckBox.checked()
			if not onOffCheckBox:
				#if hasattr(widget, 'getValue'):
				try:
					values[name] = qth.getValue(widget)
				except Exception as err:
					print 'Error on widget w_%s: %s' % (name, repr(err))

		return values

	def _connectWidgetsToSave(self):
		reload(scratch)
		for name, widget in self.widgets.items():
			scratch.connectWidgetToSave(self, name, widget)

	def widgetLostFocus(self, widget, value):
		"""Called when ``looseFocus`` is emitted by the EditWidgets.
		This fires off ``save``."""
		key = widget.objectName()[2:]
		self.__debug(key)
##		if key in ('sm_puppet', 'sm_prop_anim'):
##			print 'FOCUS LOST ON TAG WIDGET'

		if widget._defaultValue in (None, '') and value in (None,''):
			return
		if widget._defaultValue != value:
			self.DADDY.save(widget, value)
		elif key == 'sm_prop_anim' and (widget._defaultValue or value):
			print 'SKIP %s: old/new value: %s/%s' % (key, widget._defaultValue, value)


def setWidgetValue(self, widget, name, value):
	onOffCheckBox = getattr(self, 'cb_'+name, None)
	onOff = onOffCheckBox.checked() if onOffCheckBox else None

	if value is None:
		if isinstance(widget, (QtGui.QSpinBox, QtGui.QDoubleSpinBox)):
			qth.setValue(widget, -1)
			widget._defaultValue = None
		elif isinstance(widget, QtGui.QDateEdit):
			widget.setDate(QtCore.QDate.currentDate())
			widget._defaultValue = None
			if onOffCheckBox:
				onOffCheckBox.setChecked(False)
			return

	if hasattr(widget, 'setValue'):
		widget.setValue(value)
	else:
		qth.setValue(widget, value)

	widget._defaultValue = value

##	path_fields = dict((name[2:], widget) for name, widget in self.gui.__dict__.items() \
##                  if name.startswith('f_path'))

##	if hasattr(self.gui,'title_label'):
##		if self.multi_selected:
##			self.gui.title_label.setText('%i Projects selected'%len(rows))
##		else:
##			name, year = rows[0]['name'], rows[0]['year']
##			if year and year not in name:
##				name = '%s (%s)' % (name, year)
##			self.gui.title_label.setText(name)
##
##	self.gui.f_id.setText(','.join(map(str, [row['id'] for row in rows])))

##def set_widget_value(self, name, widget, rows):
##	if self.multi_selected:
##		values = [row[name] for row in rows]
##		multiple_values = not all([v==values[0] for v in values[1:]])
##		if multiple_values:
##			if isinstance(widget, QtGui.QLineEdit):
##				widget.setText('multiple values')
##
##			elif isinstance(widget, QtGui.QComboBox):
##				widget._QCombo_setMultiCock(widget, True)
##
##			else:
##				print 'multiple_values', name, widget
##		else:
##			if isinstance(widget, QtGui.QComboBox):
##				widget._QCombo_setMultiCock(widget, False)
##			qth.setValue(widget, rows[0][name])
##
##	else:

if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = Form(None, None)
	widget.show()
	app.exec_()