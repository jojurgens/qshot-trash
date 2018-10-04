import datetime as dt
import qshot
from qshot.qt.widgets.lineEdit2 import FunkyLineEdit
from qshot.qt import QtGui, QtCore, Qt

class DateLineEdit(FunkyLineEdit):
	def __init__(self, parent=None, dateFormatString='%Y-%m-%d %H:%M',
	             minimumEmitLength=3, delay=None, highlight=False,
	             showClearButton=False):
		args = locals(); del args['self']
		self._dateFormatString = args.pop('dateFormatString')
		self._validatedText = ''
		super(DateLineEdit, self).__init__(**args)

##	def setValue(self, text, blockSignals=True, setClearButton=True, ):
##		self.setText(text, blockSignals=blockSignals)
##		if setClearButton:
##			self.updateClearButton(text)


	def onTextEdited(self, text):
		#if self.styleSheet():
		self.validate()
		#	self.setStyleSheet('')

	def setText(self, text, blockSignals=False):
		if isinstance(text, (dt.datetime, dt.date)):
			text = text.strftime(self._dateFormatString)
		elif isinstance(text, (QtCore.QDateTime,QtCore.QDate)):
			text = text.toPyDate().strftime(self._dateFormatString)
		self._textWhenFocused = text
		super(DateLineEdit, self).setText(text)
		if not blockSignals and self.validate(text):
			self.funkyTextDone_notTested.emit(text)

##	def text(self):
##		qshot.RAISE_HELL('Use getValue')

	def getValue(self):
		text = self.text()
		if text:
			return dt.datetime.strptime(text, self._dateFormatString)
		return text


	def validate(self, text='', showMessage=False):
		text = text or self.text()
		self.setStyleSheet('border: 1px solid rgb(40,40,40)')
		if not text:
			self._validatedText = text
			return True
		try:
			dt.datetime.strptime(text, self._dateFormatString)
		except:
			try:
				dt.datetime.strptime(values['interview'],self._dateFormatString.split(' ')[0])
			except:
				if showMessage:#text != self._validatedText and showMessage:
					message = ("Text in 'Interview' column is incorrectly formatted. "
					           "Please make sure it's something like '2018-02-16 14:50' or '2018-02-16'"
					           "TEXT: %s\n"
					           "PREV: %s") % (text, self._validatedText)
					QtGui.QMessageBox.critical(self.parent(), 'Date Format Error',
					                           ("Text in 'Interview' column is incorrectly formatted. "
					                            "Please make sure it's something like '2018-02-16 14:50' or '2018-02-16'"),
					                           QtGui.QMessageBox.Ok)
				self._validatedText = text
				self.setStyleSheet('border: 1px solid red')
				return False
		self._validatedText = text
		return True

##	def getValue(self):
##		text = super(DateLineEdit, self).text()
##
##	text = getValue