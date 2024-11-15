import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth

import qshot.apps.qclock.config as qclock_config
from qshot.gui.form import entity_form as entity_form
from . import qclock_form_ui as ui

if qshot.TYPE_CHECKING:
	from qshot.apps.qclock.app import QClockApp # type: ignore # noqa
	from qshot.apps.qclock.datatypes import QClockRow, DayPlaceHolder, TaskWorkEntry # type: ignore # noqa

class QClockForm(entity_form.Form):
	entity_type = 'QClock'
	#valueChanged = QtCore.Signal(dict)
	_uiClass = ui.Ui_Form

	def saveForm(self, values=None):
		# type: (dict) -> None
		if not self.current_entity:
			return
		initialValues = self.widget._initialValues

		for d in ('mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun'):
			for what in ('Comment', 'Hours'):
				old = initialValues[d+what]
				new = values[d+what]
				if old in (None, '') and new in (None, ''):
					continue
				if old in (None, 0) and new in (None, 0):
					continue
				if old != new:
					emitData = {
						'what': what.lower(),
						'column': d,
						'date': values[d+'Date'],
						'value': new,
						'rows': [self.widget._currentRow]
					}
					app = qshot.get_app(self)
					app.message_from_child(qclock_config.constants.FORM_SAVED, emitData)
	"""
	def setEnabled(self, a0):
		super(QClockForm, self).setEnabled(a0)

	def setDisabled(self, a0):
		super(QClockForm, self).setDisabled(a0)
	"""

class FormWidget(entity_form.FormWidget):
	_titleColumn = 'code'
	_loadCounter = 0
	def setEnabled(self, a0):
		# form sometimes gets disabled when it isn't meant to, because no rows
		# get passed here after edir. Bloody annoying, so just swallow any disabling here
		super(FormWidget, self).setEnabled(True)
	def setDisabled(self, a0):
		super(FormWidget, self).setDisabled(False)

	def __init__(self, *x, **xx):
		super(FormWidget, self).__init__(*x, **xx)
		app = qshot.get_app(self) # type: QClockApp
		try:
			app._app_connect(self.objectName(), self)
		except:
			app.register_widget(self.objectName(), self)
		self._currentRow = {'id': -1}

	def build(self, uiClass):
		entity_form.FormWidget.build(self, uiClass) # super
		for d in ('mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun'):
			getattr(self.gui, d+'Date').hide()

	@property
	def widgets(self):
		if not self._widgets:
			for day in ('mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun'):
				for name, widget in self.gui.__dict__.items():
					if name.startswith(day):
						self._widgets[name] = widget
		return self._widgets

	def _connectWidgetsToSave(self):
		for d in ('mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun'):
			def foo(*x):
				self.emitChanged()
			self.widgets[d+'Hours'].looseFocus.connect(foo)
			self.widgets[d+'Comment'].looseFocus.connect(foo)

	def values(self, *args, **kwargs):
		values = {}
		for d in ('mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun'):
			for what in ('Comment', 'Hours', 'Date'):
				values[d+what] = qth.getValue(getattr(self.gui, d+what))
		return values

		#if not self._initialValues:
		#	warnings.warn('_initialValues is None? Has anything been loaded in the form yet?')
		#	return
        #
		#for d in ('mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun'):
		#	for what in ('Comment', 'Hours'):
		#		key = d+what
		#		old, new = self._initialValues[key], values[key]
		#		if old != new:
		#			if old in ('', None) and new in ('', None):
		#				pass
		#			elif old in (0, None) and new in (0, None):
		#				pass
		#			else:
		#				changedValues[key] = new
		#				changedValues[d+'Date'] = values[d+'Date']
        #
		#for k,v in values.items():
		#	if k not in self._initialValues:
		#		continue
		#	if v != self._initialValues[k]:
		#		if not (self._initialValues[k] is None and v==''):
		#			changedValues[k] = v
		#return values

	def populate(self, values):
		# type: (QClockRow) -> None
		self._loadCounter += 1
		self._currentRow = values
		self._initialValues = {}

		if qshot.DEBUGMODE:
			self.gui.titleLabel.setText('%s (%s)' % (
			    values.qr_taskgroup_label, self._loadCounter))
		else:
			self.gui.titleLabel.setText(values.qr_taskgroup_label)

		for d in ('mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun'):
			day = values.qr_days[d] # type: TaskWorkEntry | DayPlaceHolder
			try:
				date    = day.tw_date
				hours   = day.tw_hours
				comment = day.tw_comment
			except:
				date  = day['date']
				hours = day.get('hours')
				comment = day.get('comment')

			# Set day/date on label above each input widget
			qth.setValue2(
			    self.widgets[d+'Label2'],
			    date.strftime('%a, %B %d').replace(' 0', ' ')
			)

			qth.setValue2(self.widgets[d+'Hours'], hours or 0)
			qth.setValue2(self.widgets[d+'Comment'], comment or '')
			qth.setValue2(self.widgets[d+'Date'], date)
			self.widgets[d+'Hours'].setStyleSheet('' if hours else 'color:rgb(150,150,150)')
			self.widgets[d+'Label1'].setStyleSheet('' if hours else 'color:rgb(150,150,150)')
			self.widgets[d+'Label2'].setStyleSheet('' if hours else 'color:rgb(150,150,150)')
			self._initialValues[d+'Hours']   = hours
			self._initialValues[d+'Comment'] = comment


	def contextChanged(self, context):
		# Find the context.qclock_entries day entry that matches what's
		# currently loaded in form
		updatedRows = [x for x in context.qclock_entries if x['id']==self._currentRow['id']]
		if updatedRows:
			self.populate(updatedRows[0])

QClockForm._formWidgetClass = FormWidget

if __name__=='__main__':
	from qshot.qt import QtGui
	app = QtGui.QApplication([])
	widget = QClockForm(None, None)
	widget.show()
	app.exec_()
