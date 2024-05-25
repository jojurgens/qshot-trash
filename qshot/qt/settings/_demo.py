import qshot
from qshot.qt import QtGui, QtCore
import qshot.qt.settings as qtsettings
from qshot.qt.settings.qsettings import QSettingsOverride


def _demo():

	class MyWidget(QtGui.QWidget):
		"""
		# A custom QWIdget class with a save and restore method. The text in the
		# QLineEdit will be saved and restored when the widget is closed and
		# opened again.
		"""
		def __init__(self, parent=None):
			super(MyWidget, self).__init__(parent)
			self.text = QtGui.QLineEdit()
			self.text.setPlaceholderText('Type something here')
			layout = QtGui.QVBoxLayout(self)
			layout.addWidget(self.text)

			# Add a close button
			self.closeButton = QtGui.QPushButton("Close")
			self.closeButton.clicked.connect(self.close)
			layout.addWidget(self.closeButton)

			self.settings = QSettingsOverride('Demo', 'QSettingsDemo')
			self.restore()

		def save(self):
			self.settings.setValue('text', self.text.text())
			self.settings.save()

		def restore(self):
			self.text.setText(self.settings.value('text', ''))

		def closeEvent(self, event):
			self.save()
			event.accept()

	qapp = QtGui.QApplication([])
	widget = MyWidget()
	widget.show()
	qapp.exec_()

	# Similar, but in this case the settings are saved automatically
	# when exiting the application:
	class MyWidget2(QtGui.QWidget):
		def __init__(self, parent=None):
			super(MyWidget2, self).__init__(parent)
			self.text = QtGui.QLineEdit()
			self.text.setPlaceholderText('Type something here')
			self.text.textChanged.connect(self.saveSettings)
			layout = QtGui.QVBoxLayout(self)
			layout.addWidget(self.text)

			# Add a close button
			self.closeButton = QtGui.QPushButton("Quit")
			self.closeButton.clicked.connect(qapp.quit)
			layout.addWidget(self.closeButton)

			self.settings = QSettingsOverride('Demo', 'QSettingsDemo')
			self.restore()

		def saveSettings(self, text):
			self.settings.setValue('text2', text)

		def restore(self):
			self.text.setText(self.settings.value('text2', ''))

	QSettingsOverride._cache = {}
	qtsettings.patchQSettings()
	qapp.aboutToQuit.connect(QSettingsOverride.saveOnQuit, QtCore.Qt.DirectConnection)

	widget2 = MyWidget2()
	widget2.show()

	qapp.exec_()
