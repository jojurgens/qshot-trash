
from qshot.qsix import unicode
from qshot import PACKAGE_ROOT
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text

_translate = tr

utf8 = unicode

utf = unicode

_fromUtf8 = unicode

class Ui_Form(object):

	def __getitem__(self, key):
		return self.__dict__[key]

	def setupUi(self, Form):
		Form.setObjectName(_fromUtf8("Form"))
		Form.resize(318, 618)
		Form.setMaximumSize(QtCore.QSize(16777215, 16777215))

		self.verticalLayout = QtGui.QVBoxLayout(Form)
		self.verticalLayout.setSpacing(10)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.titleLabel = QtGui.QLabel(Form)
		self.titleLabel.setMinimumSize(QtCore.QSize(0, 0))

		font = QtGui.QFont()
		font.setPointSize(10)
		font.setBold(True)
		font.setWeight(75)
		self.titleLabel.setFont(font)
		self.titleLabel.setObjectName(_fromUtf8("titleLabel"))
		self.verticalLayout.addWidget(self.titleLabel)

		self.line = QtGui.QFrame(Form)
		self.line.setMinimumSize(QtCore.QSize(0, 0))
		self.line.setFrameShape(QtGui.QFrame.HLine)
		self.line.setFrameShadow(QtGui.QFrame.Sunken)
		self.line.setObjectName(_fromUtf8("line"))
		self.verticalLayout.addWidget(self.line)

		self.d1_monWidget = QtGui.QWidget(Form)
		self.d1_monWidget.setMinimumSize(QtCore.QSize(0, 55))
		self.d1_monWidget.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.d1_monWidget.setObjectName(_fromUtf8("d1_monWidget"))

		self.verticalLayout_2 = QtGui.QVBoxLayout(self.d1_monWidget)
		self.verticalLayout_2.setMargin(0)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.horizontalLayout_8 = QtGui.QHBoxLayout()
		self.horizontalLayout_8.setObjectName(_fromUtf8("horizontalLayout_8"))

		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_8.addItem(spacerItem)

		self.monStatus = QtGui.QPushButton(self.d1_monWidget)
		self.monStatus.setMaximumSize(QtCore.QSize(20, 20))
		self.monStatus.setFocusPolicy(QtCore.Qt.NoFocus)
		self.monStatus.setText(_fromUtf8(""))
		self.monStatus.setFlat(True)
		self.monStatus.setObjectName(_fromUtf8("monStatus"))
		self.horizontalLayout_8.addWidget(self.monStatus)

		self.monLabel1 = QtGui.QLabel(self.d1_monWidget)
		self.monLabel1.setMinimumSize(QtCore.QSize(0, 0))

		font = QtGui.QFont()
		font.setPointSize(9)
		font.setBold(False)
		font.setWeight(50)
		self.monLabel1.setFont(font)
		self.monLabel1.setStyleSheet(_fromUtf8("color:rgb(180,180,180)"))
		self.monLabel1.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.monLabel1.setObjectName(_fromUtf8("monLabel1"))
		self.horizontalLayout_8.addWidget(self.monLabel1)

		self.monDate = QtGui.QDateEdit(self.d1_monWidget)
		self.monDate.setEnabled(False)
		self.monDate.setObjectName(_fromUtf8("monDate"))
		self.horizontalLayout_8.addWidget(self.monDate)

		self.monLabel2 = QtGui.QLabel(self.d1_monWidget)
		self.monLabel2.setMinimumSize(QtCore.QSize(0, 0))
		self.monLabel2.setStyleSheet(_fromUtf8("color:rgb(150,150,150)"))
		self.monLabel2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.monLabel2.setObjectName(_fromUtf8("monLabel2"))
		self.horizontalLayout_8.addWidget(self.monLabel2)
		self.verticalLayout_2.addLayout(self.horizontalLayout_8)

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.verticalLayout_10 = QtGui.QVBoxLayout()
		self.verticalLayout_10.setSpacing(0)
		self.verticalLayout_10.setObjectName(_fromUtf8("verticalLayout_10"))

		self.monHours = DoubleSpinBox(self.d1_monWidget)
		self.monHours.setMinimumSize(QtCore.QSize(40, 25))
		self.monHours.setMaximumSize(QtCore.QSize(40, 16777215))
		self.monHours.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.monHours.setButtonSymbols(QtGui.QAbstractSpinBox.NoButtons)
		self.monHours.setSuffix(_fromUtf8(""))
		self.monHours.setDecimals(1)
		self.monHours.setMaximum(999999999.0)
		self.monHours.setSingleStep(0.5)
		self.monHours.setObjectName(_fromUtf8("monHours"))
		self.verticalLayout_10.addWidget(self.monHours)

		spacerItem1 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_10.addItem(spacerItem1)
		self.horizontalLayout.addLayout(self.verticalLayout_10)

		self.monComment = AutoResizingTextEdit(self.d1_monWidget)
		self.monComment.setTabChangesFocus(True)
		self.monComment.setObjectName(_fromUtf8("monComment"))
		self.horizontalLayout.addWidget(self.monComment)
		self.verticalLayout_2.addLayout(self.horizontalLayout)
		self.verticalLayout.addWidget(self.d1_monWidget)

		self.d2_tueWidget = QtGui.QWidget(Form)
		self.d2_tueWidget.setMinimumSize(QtCore.QSize(0, 55))
		self.d2_tueWidget.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.d2_tueWidget.setObjectName(_fromUtf8("d2_tueWidget"))

		self.verticalLayout_3 = QtGui.QVBoxLayout(self.d2_tueWidget)
		self.verticalLayout_3.setMargin(0)
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.horizontalLayout_9 = QtGui.QHBoxLayout()
		self.horizontalLayout_9.setObjectName(_fromUtf8("horizontalLayout_9"))

		spacerItem2 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_9.addItem(spacerItem2)

		self.tueStatus = QtGui.QPushButton(self.d2_tueWidget)
		self.tueStatus.setMaximumSize(QtCore.QSize(20, 20))
		self.tueStatus.setFocusPolicy(QtCore.Qt.NoFocus)
		self.tueStatus.setText(_fromUtf8(""))
		self.tueStatus.setFlat(True)
		self.tueStatus.setObjectName(_fromUtf8("tueStatus"))
		self.horizontalLayout_9.addWidget(self.tueStatus)

		self.tueLabel1 = QtGui.QLabel(self.d2_tueWidget)
		self.tueLabel1.setMinimumSize(QtCore.QSize(0, 0))

		font = QtGui.QFont()
		font.setPointSize(9)
		font.setBold(False)
		font.setWeight(50)
		self.tueLabel1.setFont(font)
		self.tueLabel1.setStyleSheet(_fromUtf8("color:rgb(180,180,180)"))
		self.tueLabel1.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.tueLabel1.setObjectName(_fromUtf8("tueLabel1"))
		self.horizontalLayout_9.addWidget(self.tueLabel1)

		self.tueDate = QtGui.QDateEdit(self.d2_tueWidget)
		self.tueDate.setEnabled(False)
		self.tueDate.setObjectName(_fromUtf8("tueDate"))
		self.horizontalLayout_9.addWidget(self.tueDate)

		self.tueLabel2 = QtGui.QLabel(self.d2_tueWidget)
		self.tueLabel2.setMinimumSize(QtCore.QSize(0, 0))
		self.tueLabel2.setStyleSheet(_fromUtf8("color:rgb(150,150,150)"))
		self.tueLabel2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.tueLabel2.setObjectName(_fromUtf8("tueLabel2"))
		self.horizontalLayout_9.addWidget(self.tueLabel2)
		self.verticalLayout_3.addLayout(self.horizontalLayout_9)

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.verticalLayout_11 = QtGui.QVBoxLayout()
		self.verticalLayout_11.setSpacing(0)
		self.verticalLayout_11.setObjectName(_fromUtf8("verticalLayout_11"))

		self.tueHours = DoubleSpinBox(self.d2_tueWidget)
		self.tueHours.setMinimumSize(QtCore.QSize(40, 25))
		self.tueHours.setMaximumSize(QtCore.QSize(40, 16777215))
		self.tueHours.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.tueHours.setButtonSymbols(QtGui.QAbstractSpinBox.NoButtons)
		self.tueHours.setSuffix(_fromUtf8(""))
		self.tueHours.setDecimals(1)
		self.tueHours.setMaximum(999999999.0)
		self.tueHours.setSingleStep(0.5)
		self.tueHours.setObjectName(_fromUtf8("tueHours"))
		self.verticalLayout_11.addWidget(self.tueHours)

		spacerItem3 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_11.addItem(spacerItem3)
		self.horizontalLayout_2.addLayout(self.verticalLayout_11)

		self.tueComment = AutoResizingTextEdit(self.d2_tueWidget)
		self.tueComment.setTabChangesFocus(True)
		self.tueComment.setObjectName(_fromUtf8("tueComment"))
		self.horizontalLayout_2.addWidget(self.tueComment)
		self.verticalLayout_3.addLayout(self.horizontalLayout_2)
		self.verticalLayout.addWidget(self.d2_tueWidget)

		self.d3_wedWidget = QtGui.QWidget(Form)
		self.d3_wedWidget.setMinimumSize(QtCore.QSize(0, 55))
		self.d3_wedWidget.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.d3_wedWidget.setObjectName(_fromUtf8("d3_wedWidget"))

		self.verticalLayout_4 = QtGui.QVBoxLayout(self.d3_wedWidget)
		self.verticalLayout_4.setMargin(0)
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		self.horizontalLayout_10 = QtGui.QHBoxLayout()
		self.horizontalLayout_10.setObjectName(_fromUtf8("horizontalLayout_10"))

		spacerItem4 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_10.addItem(spacerItem4)

		self.wedStatus = QtGui.QPushButton(self.d3_wedWidget)
		self.wedStatus.setMaximumSize(QtCore.QSize(20, 20))
		self.wedStatus.setFocusPolicy(QtCore.Qt.NoFocus)
		self.wedStatus.setText(_fromUtf8(""))
		self.wedStatus.setFlat(True)
		self.wedStatus.setObjectName(_fromUtf8("wedStatus"))
		self.horizontalLayout_10.addWidget(self.wedStatus)

		self.wedLabel1 = QtGui.QLabel(self.d3_wedWidget)
		self.wedLabel1.setMinimumSize(QtCore.QSize(0, 0))

		font = QtGui.QFont()
		font.setPointSize(9)
		font.setBold(False)
		font.setWeight(50)
		self.wedLabel1.setFont(font)
		self.wedLabel1.setStyleSheet(_fromUtf8("color:rgb(180,180,180)"))
		self.wedLabel1.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.wedLabel1.setObjectName(_fromUtf8("wedLabel1"))
		self.horizontalLayout_10.addWidget(self.wedLabel1)

		self.wedDate = QtGui.QDateEdit(self.d3_wedWidget)
		self.wedDate.setEnabled(False)
		self.wedDate.setObjectName(_fromUtf8("wedDate"))
		self.horizontalLayout_10.addWidget(self.wedDate)

		self.wedLabel2 = QtGui.QLabel(self.d3_wedWidget)
		self.wedLabel2.setMinimumSize(QtCore.QSize(0, 0))
		self.wedLabel2.setStyleSheet(_fromUtf8("color:rgb(150,150,150)"))
		self.wedLabel2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.wedLabel2.setObjectName(_fromUtf8("wedLabel2"))
		self.horizontalLayout_10.addWidget(self.wedLabel2)
		self.verticalLayout_4.addLayout(self.horizontalLayout_10)

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.verticalLayout_12 = QtGui.QVBoxLayout()
		self.verticalLayout_12.setSpacing(0)
		self.verticalLayout_12.setObjectName(_fromUtf8("verticalLayout_12"))

		self.wedHours = DoubleSpinBox(self.d3_wedWidget)
		self.wedHours.setMinimumSize(QtCore.QSize(40, 25))
		self.wedHours.setMaximumSize(QtCore.QSize(40, 16777215))
		self.wedHours.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.wedHours.setButtonSymbols(QtGui.QAbstractSpinBox.NoButtons)
		self.wedHours.setSuffix(_fromUtf8(""))
		self.wedHours.setDecimals(1)
		self.wedHours.setMaximum(999999999.0)
		self.wedHours.setSingleStep(0.5)
		self.wedHours.setObjectName(_fromUtf8("wedHours"))
		self.verticalLayout_12.addWidget(self.wedHours)

		spacerItem5 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_12.addItem(spacerItem5)
		self.horizontalLayout_3.addLayout(self.verticalLayout_12)

		self.wedComment = AutoResizingTextEdit(self.d3_wedWidget)
		self.wedComment.setTabChangesFocus(True)
		self.wedComment.setObjectName(_fromUtf8("wedComment"))
		self.horizontalLayout_3.addWidget(self.wedComment)
		self.verticalLayout_4.addLayout(self.horizontalLayout_3)
		self.verticalLayout.addWidget(self.d3_wedWidget)

		self.d4_thuWidget = QtGui.QWidget(Form)
		self.d4_thuWidget.setMinimumSize(QtCore.QSize(0, 55))
		self.d4_thuWidget.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.d4_thuWidget.setObjectName(_fromUtf8("d4_thuWidget"))

		self.verticalLayout_5 = QtGui.QVBoxLayout(self.d4_thuWidget)
		self.verticalLayout_5.setMargin(0)
		self.verticalLayout_5.setObjectName(_fromUtf8("verticalLayout_5"))

		self.horizontalLayout_11 = QtGui.QHBoxLayout()
		self.horizontalLayout_11.setObjectName(_fromUtf8("horizontalLayout_11"))

		spacerItem6 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_11.addItem(spacerItem6)

		self.thuStatus = QtGui.QPushButton(self.d4_thuWidget)
		self.thuStatus.setMaximumSize(QtCore.QSize(20, 20))
		self.thuStatus.setFocusPolicy(QtCore.Qt.NoFocus)
		self.thuStatus.setText(_fromUtf8(""))
		self.thuStatus.setFlat(True)
		self.thuStatus.setObjectName(_fromUtf8("thuStatus"))
		self.horizontalLayout_11.addWidget(self.thuStatus)

		self.thuLabel1 = QtGui.QLabel(self.d4_thuWidget)
		self.thuLabel1.setMinimumSize(QtCore.QSize(0, 0))

		font = QtGui.QFont()
		font.setPointSize(9)
		font.setBold(False)
		font.setWeight(50)
		self.thuLabel1.setFont(font)
		self.thuLabel1.setStyleSheet(_fromUtf8("color:rgb(180,180,180)"))
		self.thuLabel1.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.thuLabel1.setObjectName(_fromUtf8("thuLabel1"))
		self.horizontalLayout_11.addWidget(self.thuLabel1)

		self.thuDate = QtGui.QDateEdit(self.d4_thuWidget)
		self.thuDate.setEnabled(False)
		self.thuDate.setObjectName(_fromUtf8("thuDate"))
		self.horizontalLayout_11.addWidget(self.thuDate)

		self.thuLabel2 = QtGui.QLabel(self.d4_thuWidget)
		self.thuLabel2.setMinimumSize(QtCore.QSize(0, 0))
		self.thuLabel2.setStyleSheet(_fromUtf8("color:rgb(150,150,150)"))
		self.thuLabel2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.thuLabel2.setObjectName(_fromUtf8("thuLabel2"))
		self.horizontalLayout_11.addWidget(self.thuLabel2)
		self.verticalLayout_5.addLayout(self.horizontalLayout_11)

		self.horizontalLayout_4 = QtGui.QHBoxLayout()
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.verticalLayout_13 = QtGui.QVBoxLayout()
		self.verticalLayout_13.setSpacing(0)
		self.verticalLayout_13.setObjectName(_fromUtf8("verticalLayout_13"))

		self.thuHours = DoubleSpinBox(self.d4_thuWidget)
		self.thuHours.setMinimumSize(QtCore.QSize(40, 25))
		self.thuHours.setMaximumSize(QtCore.QSize(40, 16777215))
		self.thuHours.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.thuHours.setButtonSymbols(QtGui.QAbstractSpinBox.NoButtons)
		self.thuHours.setSuffix(_fromUtf8(""))
		self.thuHours.setDecimals(1)
		self.thuHours.setMaximum(999999999.0)
		self.thuHours.setSingleStep(0.5)
		self.thuHours.setObjectName(_fromUtf8("thuHours"))
		self.verticalLayout_13.addWidget(self.thuHours)

		spacerItem7 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_13.addItem(spacerItem7)
		self.horizontalLayout_4.addLayout(self.verticalLayout_13)

		self.thuComment = AutoResizingTextEdit(self.d4_thuWidget)
		self.thuComment.setTabChangesFocus(True)
		self.thuComment.setObjectName(_fromUtf8("thuComment"))
		self.horizontalLayout_4.addWidget(self.thuComment)
		self.verticalLayout_5.addLayout(self.horizontalLayout_4)
		self.verticalLayout.addWidget(self.d4_thuWidget)

		self.d5_friWidget = QtGui.QWidget(Form)
		self.d5_friWidget.setMinimumSize(QtCore.QSize(0, 55))
		self.d5_friWidget.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.d5_friWidget.setObjectName(_fromUtf8("d5_friWidget"))

		self.verticalLayout_6 = QtGui.QVBoxLayout(self.d5_friWidget)
		self.verticalLayout_6.setMargin(0)
		self.verticalLayout_6.setObjectName(_fromUtf8("verticalLayout_6"))

		self.horizontalLayout_12 = QtGui.QHBoxLayout()
		self.horizontalLayout_12.setObjectName(_fromUtf8("horizontalLayout_12"))

		spacerItem8 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_12.addItem(spacerItem8)

		self.friStatus = QtGui.QPushButton(self.d5_friWidget)
		self.friStatus.setMaximumSize(QtCore.QSize(20, 20))
		self.friStatus.setFocusPolicy(QtCore.Qt.NoFocus)
		self.friStatus.setText(_fromUtf8(""))
		self.friStatus.setFlat(True)
		self.friStatus.setObjectName(_fromUtf8("friStatus"))
		self.horizontalLayout_12.addWidget(self.friStatus)

		self.friLabel1 = QtGui.QLabel(self.d5_friWidget)
		self.friLabel1.setMinimumSize(QtCore.QSize(0, 0))

		font = QtGui.QFont()
		font.setPointSize(9)
		font.setBold(False)
		font.setWeight(50)
		self.friLabel1.setFont(font)
		self.friLabel1.setStyleSheet(_fromUtf8("color:rgb(180,180,180)"))
		self.friLabel1.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.friLabel1.setObjectName(_fromUtf8("friLabel1"))
		self.horizontalLayout_12.addWidget(self.friLabel1)

		self.friDate = QtGui.QDateEdit(self.d5_friWidget)
		self.friDate.setEnabled(False)
		self.friDate.setObjectName(_fromUtf8("friDate"))
		self.horizontalLayout_12.addWidget(self.friDate)

		self.friLabel2 = QtGui.QLabel(self.d5_friWidget)
		self.friLabel2.setMinimumSize(QtCore.QSize(0, 0))
		self.friLabel2.setStyleSheet(_fromUtf8("color:rgb(150,150,150)"))
		self.friLabel2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.friLabel2.setObjectName(_fromUtf8("friLabel2"))
		self.horizontalLayout_12.addWidget(self.friLabel2)
		self.verticalLayout_6.addLayout(self.horizontalLayout_12)

		self.horizontalLayout_5 = QtGui.QHBoxLayout()
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		self.verticalLayout_14 = QtGui.QVBoxLayout()
		self.verticalLayout_14.setSpacing(0)
		self.verticalLayout_14.setObjectName(_fromUtf8("verticalLayout_14"))

		self.friHours = DoubleSpinBox(self.d5_friWidget)
		self.friHours.setMinimumSize(QtCore.QSize(40, 25))
		self.friHours.setMaximumSize(QtCore.QSize(40, 16777215))
		self.friHours.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.friHours.setButtonSymbols(QtGui.QAbstractSpinBox.NoButtons)
		self.friHours.setSuffix(_fromUtf8(""))
		self.friHours.setDecimals(1)
		self.friHours.setMaximum(999999999.0)
		self.friHours.setSingleStep(0.5)
		self.friHours.setObjectName(_fromUtf8("friHours"))
		self.verticalLayout_14.addWidget(self.friHours)

		spacerItem9 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_14.addItem(spacerItem9)
		self.horizontalLayout_5.addLayout(self.verticalLayout_14)

		self.friComment = AutoResizingTextEdit(self.d5_friWidget)
		self.friComment.setTabChangesFocus(True)
		self.friComment.setObjectName(_fromUtf8("friComment"))
		self.horizontalLayout_5.addWidget(self.friComment)
		self.verticalLayout_6.addLayout(self.horizontalLayout_5)
		self.verticalLayout.addWidget(self.d5_friWidget)

		self.d6_satWidget = QtGui.QWidget(Form)
		self.d6_satWidget.setMinimumSize(QtCore.QSize(0, 55))
		self.d6_satWidget.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.d6_satWidget.setObjectName(_fromUtf8("d6_satWidget"))

		self.verticalLayout_7 = QtGui.QVBoxLayout(self.d6_satWidget)
		self.verticalLayout_7.setMargin(0)
		self.verticalLayout_7.setObjectName(_fromUtf8("verticalLayout_7"))

		self.horizontalLayout_13 = QtGui.QHBoxLayout()
		self.horizontalLayout_13.setObjectName(_fromUtf8("horizontalLayout_13"))

		spacerItem10 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_13.addItem(spacerItem10)

		self.satStatus = QtGui.QPushButton(self.d6_satWidget)
		self.satStatus.setMaximumSize(QtCore.QSize(20, 20))
		self.satStatus.setFocusPolicy(QtCore.Qt.NoFocus)
		self.satStatus.setText(_fromUtf8(""))
		self.satStatus.setFlat(True)
		self.satStatus.setObjectName(_fromUtf8("satStatus"))
		self.horizontalLayout_13.addWidget(self.satStatus)

		self.satLabel1 = QtGui.QLabel(self.d6_satWidget)
		self.satLabel1.setMinimumSize(QtCore.QSize(0, 0))

		font = QtGui.QFont()
		font.setPointSize(9)
		font.setBold(False)
		font.setWeight(50)
		self.satLabel1.setFont(font)
		self.satLabel1.setStyleSheet(_fromUtf8("color:rgb(180,180,180)"))
		self.satLabel1.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.satLabel1.setObjectName(_fromUtf8("satLabel1"))
		self.horizontalLayout_13.addWidget(self.satLabel1)

		self.satDate = QtGui.QDateEdit(self.d6_satWidget)
		self.satDate.setEnabled(False)
		self.satDate.setObjectName(_fromUtf8("satDate"))
		self.horizontalLayout_13.addWidget(self.satDate)

		self.satLabel2 = QtGui.QLabel(self.d6_satWidget)
		self.satLabel2.setMinimumSize(QtCore.QSize(0, 0))
		self.satLabel2.setStyleSheet(_fromUtf8("color:rgb(150,150,150)"))
		self.satLabel2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.satLabel2.setObjectName(_fromUtf8("satLabel2"))
		self.horizontalLayout_13.addWidget(self.satLabel2)
		self.verticalLayout_7.addLayout(self.horizontalLayout_13)

		self.horizontalLayout_6 = QtGui.QHBoxLayout()
		self.horizontalLayout_6.setObjectName(_fromUtf8("horizontalLayout_6"))

		self.verticalLayout_15 = QtGui.QVBoxLayout()
		self.verticalLayout_15.setSpacing(0)
		self.verticalLayout_15.setObjectName(_fromUtf8("verticalLayout_15"))

		self.satHours = DoubleSpinBox(self.d6_satWidget)
		self.satHours.setMinimumSize(QtCore.QSize(40, 25))
		self.satHours.setMaximumSize(QtCore.QSize(40, 16777215))
		self.satHours.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.satHours.setButtonSymbols(QtGui.QAbstractSpinBox.NoButtons)
		self.satHours.setSuffix(_fromUtf8(""))
		self.satHours.setDecimals(1)
		self.satHours.setMaximum(999999999.0)
		self.satHours.setSingleStep(0.5)
		self.satHours.setObjectName(_fromUtf8("satHours"))
		self.verticalLayout_15.addWidget(self.satHours)

		spacerItem11 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_15.addItem(spacerItem11)
		self.horizontalLayout_6.addLayout(self.verticalLayout_15)

		self.satComment = AutoResizingTextEdit(self.d6_satWidget)
		self.satComment.setTabChangesFocus(True)
		self.satComment.setObjectName(_fromUtf8("satComment"))
		self.horizontalLayout_6.addWidget(self.satComment)
		self.verticalLayout_7.addLayout(self.horizontalLayout_6)
		self.verticalLayout.addWidget(self.d6_satWidget)

		self.d7_sunWidget = QtGui.QWidget(Form)
		self.d7_sunWidget.setMinimumSize(QtCore.QSize(0, 55))
		self.d7_sunWidget.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.d7_sunWidget.setObjectName(_fromUtf8("d7_sunWidget"))

		self.verticalLayout_8 = QtGui.QVBoxLayout(self.d7_sunWidget)
		self.verticalLayout_8.setMargin(0)
		self.verticalLayout_8.setObjectName(_fromUtf8("verticalLayout_8"))

		self.horizontalLayout_14 = QtGui.QHBoxLayout()
		self.horizontalLayout_14.setObjectName(_fromUtf8("horizontalLayout_14"))

		spacerItem12 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_14.addItem(spacerItem12)

		self.sunStatus = QtGui.QPushButton(self.d7_sunWidget)
		self.sunStatus.setMaximumSize(QtCore.QSize(20, 20))
		self.sunStatus.setFocusPolicy(QtCore.Qt.NoFocus)
		self.sunStatus.setText(_fromUtf8(""))
		self.sunStatus.setFlat(True)
		self.sunStatus.setObjectName(_fromUtf8("sunStatus"))
		self.horizontalLayout_14.addWidget(self.sunStatus)

		self.sunLabel1 = QtGui.QLabel(self.d7_sunWidget)
		self.sunLabel1.setMinimumSize(QtCore.QSize(0, 0))

		font = QtGui.QFont()
		font.setPointSize(9)
		font.setBold(False)
		font.setWeight(50)
		self.sunLabel1.setFont(font)
		self.sunLabel1.setStyleSheet(_fromUtf8("color:rgb(180,180,180)"))
		self.sunLabel1.setAlignment(QtCore.Qt.AlignLeading|QtCore.Qt.AlignLeft|QtCore.Qt.AlignVCenter)
		self.sunLabel1.setObjectName(_fromUtf8("sunLabel1"))
		self.horizontalLayout_14.addWidget(self.sunLabel1)

		self.sunDate = QtGui.QDateEdit(self.d7_sunWidget)
		self.sunDate.setEnabled(False)
		self.sunDate.setObjectName(_fromUtf8("sunDate"))
		self.horizontalLayout_14.addWidget(self.sunDate)

		self.sunLabel2 = QtGui.QLabel(self.d7_sunWidget)
		self.sunLabel2.setMinimumSize(QtCore.QSize(0, 0))
		self.sunLabel2.setStyleSheet(_fromUtf8("color:rgb(150,150,150)"))
		self.sunLabel2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.sunLabel2.setObjectName(_fromUtf8("sunLabel2"))
		self.horizontalLayout_14.addWidget(self.sunLabel2)
		self.verticalLayout_8.addLayout(self.horizontalLayout_14)

		self.horizontalLayout_7 = QtGui.QHBoxLayout()
		self.horizontalLayout_7.setObjectName(_fromUtf8("horizontalLayout_7"))

		self.verticalLayout_16 = QtGui.QVBoxLayout()
		self.verticalLayout_16.setSpacing(0)
		self.verticalLayout_16.setObjectName(_fromUtf8("verticalLayout_16"))

		self.sunHours = DoubleSpinBox(self.d7_sunWidget)
		self.sunHours.setMinimumSize(QtCore.QSize(40, 25))
		self.sunHours.setMaximumSize(QtCore.QSize(40, 16777215))
		self.sunHours.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.sunHours.setButtonSymbols(QtGui.QAbstractSpinBox.NoButtons)
		self.sunHours.setSuffix(_fromUtf8(""))
		self.sunHours.setDecimals(1)
		self.sunHours.setMaximum(999999999.0)
		self.sunHours.setSingleStep(0.5)
		self.sunHours.setObjectName(_fromUtf8("sunHours"))
		self.verticalLayout_16.addWidget(self.sunHours)

		spacerItem13 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_16.addItem(spacerItem13)
		self.horizontalLayout_7.addLayout(self.verticalLayout_16)

		self.sunComment = AutoResizingTextEdit(self.d7_sunWidget)
		self.sunComment.setTabChangesFocus(True)
		self.sunComment.setObjectName(_fromUtf8("sunComment"))
		self.horizontalLayout_7.addWidget(self.sunComment)
		self.verticalLayout_8.addLayout(self.horizontalLayout_7)
		self.verticalLayout.addWidget(self.d7_sunWidget)

		spacerItem14 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout.addItem(spacerItem14)

		spacerItem15 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout.addItem(spacerItem15)

		spacerItem16 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout.addItem(spacerItem16)

		spacerItem17 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout.addItem(spacerItem17)

		spacerItem18 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout.addItem(spacerItem18)

		spacerItem19 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout.addItem(spacerItem19)

		spacerItem20 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout.addItem(spacerItem20)

		spacerItem21 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout.addItem(spacerItem21)

		spacerItem22 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout.addItem(spacerItem22)

		self.retranslateUi(Form)
		QtCore.QMetaObject.connectSlotsByName(Form)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.titleLabel.setText(_translate("Form", "Activity", None))
		self.monLabel1.setText(_translate("Form", "Monday", None))
		self.monLabel2.setText(_translate("Form", "May 35", None))
		self.tueLabel1.setText(_translate("Form", "Tuesday", None))
		self.tueLabel2.setText(_translate("Form", "May 35", None))
		self.wedLabel1.setText(_translate("Form", "Wednesday", None))
		self.wedLabel2.setText(_translate("Form", "May 35", None))
		self.thuLabel1.setText(_translate("Form", "Thursday", None))
		self.thuLabel2.setText(_translate("Form", "May 35", None))
		self.friLabel1.setText(_translate("Form", "Friday", None))
		self.friLabel2.setText(_translate("Form", "May 35", None))
		self.satLabel1.setText(_translate("Form", "Saturday", None))
		self.satLabel2.setText(_translate("Form", "May 35", None))
		self.sunLabel1.setText(_translate("Form", "Sunday", None))
		self.sunLabel2.setText(_translate("Form", "May 35", None))

from qshot.gui.form.form_widgets import DoubleSpinBox
from qshot.qt.widgets.auto_resizing_text_edit import AutoResizingTextEdit
import qshot.gui.ui.icons.qrc

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

