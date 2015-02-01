from qshot.qt import QtCore, QtGui, Qt
import qshot.entities.note.page.note_sidebar as note_sidebar
_fromUtf8 = unicode

class Ui_Form(object):
	def setupUi(self, Form):
		Form.setObjectName(_fromUtf8("Form"))

		Form.resize(154, 276)

		Form.setStyleSheet(_fromUtf8(""))
		self.verticalLayout_2 = QtGui.QVBoxLayout(Form)
		self.verticalLayout_2.setContentsMargins(10,0,0,0)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.verticalLayout = QtGui.QVBoxLayout()
		self.verticalLayout.setSpacing(10)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.button_inBox = QtGui.QPushButton(Form)
		self.button_inBox.setStyleSheet(note_sidebar.STYLESHIT)
		self.button_inBox.setCheckable(True)
		self.button_inBox.setChecked(True)
		self.button_inBox.setFlat(False)
		self.button_inBox.setObjectName(_fromUtf8("pushButton"))

		self.buttonGroup = QtGui.QButtonGroup(Form)
		self.buttonGroup.setObjectName(_fromUtf8("buttonGroup"))

		self.buttonGroup.addButton(self.button_inBox)
		self.verticalLayout.addWidget(self.button_inBox)
		self.button_sentNotes = QtGui.QPushButton(Form)
		self.button_sentNotes.setStyleSheet(note_sidebar.STYLESHIT)
		self.button_sentNotes.setCheckable(True)
		self.button_sentNotes.setFlat(False)
		self.button_sentNotes.setObjectName(_fromUtf8("pushButton_2"))

		self.buttonGroup.addButton(self.button_sentNotes)
		self.verticalLayout.addWidget(self.button_sentNotes)
		self.button_allNotes = QtGui.QPushButton(Form)
		self.button_allNotes.setStyleSheet(note_sidebar.STYLESHIT)
		self.button_allNotes.setCheckable(True)
		self.button_allNotes.setFlat(False)
		self.button_allNotes.setObjectName(_fromUtf8("pushButton_3"))

		self.buttonGroup.addButton(self.button_allNotes)
		self.verticalLayout.addWidget(self.button_allNotes)
		self.verticalLayout_2.addLayout(self.verticalLayout)
		self.checkBox_activeProjectsOnly = QtGui.QCheckBox(Form)
		self.checkBox_activeProjectsOnly.setObjectName(_fromUtf8("checkBox"))
		self.checkBox_activeProjectsOnly.hide()

		self.verticalLayout_2.addWidget(self.checkBox_activeProjectsOnly)
		self.checkBox_showClosedNotes = QtGui.QCheckBox(Form)
		self.checkBox_showClosedNotes.setObjectName(_fromUtf8("checkBox_2"))

		self.verticalLayout_2.addWidget(self.checkBox_showClosedNotes)
		spacerItem = QtGui.QSpacerItem(20, 100, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_2.addItem(spacerItem)

		self.retranslateUi(Form)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(QtGui.QApplication.translate("Form", "Form", None, QtGui.QApplication.UnicodeUTF8))
		self.button_inBox.setText(QtGui.QApplication.translate("Form", "All Reports", None, QtGui.QApplication.UnicodeUTF8))
		self.button_sentNotes.setText(QtGui.QApplication.translate("Form", "My Reports", None, QtGui.QApplication.UnicodeUTF8))
		self.button_allNotes.setText(QtGui.QApplication.translate("Form", "All", None, QtGui.QApplication.UnicodeUTF8))
		self.button_allNotes.hide()
		self.checkBox_activeProjectsOnly.setText(QtGui.QApplication.translate("Form", "Active Projects Only", None, QtGui.QApplication.UnicodeUTF8))
		self.checkBox_showClosedNotes.setText(QtGui.QApplication.translate("Form", "Show Closed Notes", None, QtGui.QApplication.UnicodeUTF8))
		self.checkBox_activeProjectsOnly.setChecked(True)


class SideBar(note_sidebar.SideBar):

	def add_items(self):

		from qshot.qt.widgets.separator import Separator
		layout = QtGui.QVBoxLayout(self)
		self.mainLayout.insertLayout(0, layout)
		#layout1 = QtGui.QHBoxLayout()
		#layout1.setMargin(5)
		#self.f_show_all   = QtGui.QRadioButton('Show All ')
		#self.f_filter     = QtGui.QRadioButton('Restrict to notes:')


		Form = QtGui.QWidget()
		self.gui = Ui_Form()
		self.gui.setupUi(Form)
		layout.addWidget(Form)

		self.gui.button_inBox.clicked.connect(lambda: self.sidebar_filters_changed.emit())
		self.gui.button_sentNotes.clicked.connect(lambda: self.sidebar_filters_changed.emit())
		self.gui.button_allNotes.clicked.connect(lambda: self.sidebar_filters_changed.emit())
		self.gui.checkBox_showClosedNotes.clicked[bool].connect(lambda x: self.sidebar_filters_changed.emit())

		self.iconButton = QtGui.QPushButton()
		self.iconButton.setFlat(True)
		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(("C:/Users/joju/SkyDrive/pipeline/qscripts/qscripts_jj2/qscripts/packages/gui/resources/icons/firebug-large.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.iconButton.setIcon(icon)
		self.iconButton.setIconSize(QtCore.QSize(110,110))
		self.mainLayout.addWidget(self.iconButton)

	def get_filters(self, prnt=1, called_from='?'):
		filters = self.get_standard_filters(called_from)
		if filters.pop('custom_search_filter', None):
			return filters

		filters = {
		    'text_search': self.SEARCH_FIELD_UGLY_HACK.text(),
		    'closed': self.gui.checkBox_showClosedNotes.isChecked(),
		    'active_projects': self.gui.checkBox_activeProjectsOnly.isChecked(),
		    'author': self.gui.button_sentNotes.isChecked(),
		    'tasks':  True,
		    'all': self.gui.button_allNotes.isChecked()
		}

		""" 'author': self.f_author.isChecked(),
			#'recipient': self.f_recipient.isChecked(),
			'tasks': self.f_tasks.isChecked(),
			'closed': self.f_closed.isChecked()}"""

		if prnt:
			print filters
		return filters


if __name__ == '__main__':
	PEKKA = True
	sidebar._demo(SideBar)