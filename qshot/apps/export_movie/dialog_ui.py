
from qshot import PACKAGE_ROOT
from qshot.qt import QtCore, QtGui
from qshot.qsix import unicode
def tr(x, text, *xxx):
	return text

_translate = tr

utf8 = unicode

utf = unicode

_fromUtf8 = unicode

class Ui_MainWindow(object):

	def __getitem__(self, key):
		return self.__dict__[key]

	def setupUi(self, MainWindow):
		MainWindow.setObjectName(_fromUtf8("MainWindow"))

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8(PACKAGE_ROOT+"/iconslauncher/QuickTime.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		MainWindow.setWindowIcon(icon)

		self.centralwidget = QtGui.QWidget(MainWindow)
		self.centralwidget.setObjectName(_fromUtf8("centralwidget"))

		self.verticalLayout_13 = QtGui.QVBoxLayout(self.centralwidget)
		self.verticalLayout_13.setObjectName(_fromUtf8("verticalLayout_13"))

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setSpacing(6)
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.verticalLayout_2 = QtGui.QVBoxLayout()
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.label = QtGui.QLabel(self.centralwidget)
		self.label.setMinimumSize(QtCore.QSize(40, 0))

		font = QtGui.QFont()
		font.setBold(True)
		font.setWeight(75)
		self.label.setFont(font)
		self.label.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label.setObjectName(_fromUtf8("label"))
		self.verticalLayout_2.addWidget(self.label)

		spacerItem = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_2.addItem(spacerItem)
		self.horizontalLayout.addLayout(self.verticalLayout_2)

		self.verticalLayout = QtGui.QVBoxLayout()
		self.verticalLayout.setContentsMargins(-1, -1, -1, 0)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.plainTextEdit = QtGui.QPlainTextEdit(self.centralwidget)
		self.plainTextEdit.setMaximumSize(QtCore.QSize(16777215, 34))
		self.plainTextEdit.setFocusPolicy(QtCore.Qt.NoFocus)
		self.plainTextEdit.setStyleSheet(_fromUtf8("background-color:#353535; color:rgb(180,180,180)"))
		self.plainTextEdit.setFrameShape(QtGui.QFrame.NoFrame)
		self.plainTextEdit.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.plainTextEdit.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.plainTextEdit.setReadOnly(True)
		self.plainTextEdit.setObjectName(_fromUtf8("plainTextEdit"))
		self.verticalLayout.addWidget(self.plainTextEdit)

		self.w_source = PathWidget(self.centralwidget)
		self.w_source.setMinimumSize(QtCore.QSize(0, 30))
		self.w_source.setObjectName(_fromUtf8("w_source"))
		self.verticalLayout.addWidget(self.w_source)

		spacerItem1 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout.addItem(spacerItem1)
		self.horizontalLayout.addLayout(self.verticalLayout)
		self.verticalLayout_13.addLayout(self.horizontalLayout)

		self.horizontalLayout_4 = QtGui.QHBoxLayout()
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.verticalLayout_7 = QtGui.QVBoxLayout()
		self.verticalLayout_7.setObjectName(_fromUtf8("verticalLayout_7"))

		self.label_6 = QtGui.QLabel(self.centralwidget)
		self.label_6.setMinimumSize(QtCore.QSize(40, 0))

		font = QtGui.QFont()
		font.setBold(True)
		font.setWeight(75)
		self.label_6.setFont(font)
		self.label_6.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_6.setObjectName(_fromUtf8("label_6"))
		self.verticalLayout_7.addWidget(self.label_6)

		spacerItem2 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_7.addItem(spacerItem2)
		self.horizontalLayout_4.addLayout(self.verticalLayout_7)

		self.verticalLayout_8 = QtGui.QVBoxLayout()
		self.verticalLayout_8.setObjectName(_fromUtf8("verticalLayout_8"))

		self.label_7 = QtGui.QLabel(self.centralwidget)

		sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Preferred)
		sizePolicy.setHorizontalStretch(0)
		sizePolicy.setVerticalStretch(0)
		sizePolicy.setHeightForWidth(self.label_7.sizePolicy().hasHeightForWidth())
		self.label_7.setSizePolicy(sizePolicy)
		self.label_7.setFocusPolicy(QtCore.Qt.NoFocus)
		self.label_7.setStyleSheet(_fromUtf8("background-color:#353535; color:rgb(180,180,180)"))
		self.label_7.setObjectName(_fromUtf8("label_7"))
		self.verticalLayout_8.addWidget(self.label_7)

		self.w_outputdir = PathWidget(self.centralwidget)
		self.w_outputdir.setMinimumSize(QtCore.QSize(20, 0))
		self.w_outputdir.setObjectName(_fromUtf8("w_outputdir"))
		self.verticalLayout_8.addWidget(self.w_outputdir)
		self.horizontalLayout_4.addLayout(self.verticalLayout_8)
		self.verticalLayout_13.addLayout(self.horizontalLayout_4)

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.verticalLayout_5 = QtGui.QVBoxLayout()
		self.verticalLayout_5.setObjectName(_fromUtf8("verticalLayout_5"))

		self.label_4 = QtGui.QLabel(self.centralwidget)
		self.label_4.setMinimumSize(QtCore.QSize(40, 0))

		font = QtGui.QFont()
		font.setBold(True)
		font.setWeight(75)
		self.label_4.setFont(font)
		self.label_4.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_4.setObjectName(_fromUtf8("label_4"))
		self.verticalLayout_5.addWidget(self.label_4)

		spacerItem3 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_5.addItem(spacerItem3)
		self.horizontalLayout_3.addLayout(self.verticalLayout_5)

		self.verticalLayout_6 = QtGui.QVBoxLayout()
		self.verticalLayout_6.setSpacing(6)
		self.verticalLayout_6.setObjectName(_fromUtf8("verticalLayout_6"))

		self.label_5 = QtGui.QLabel(self.centralwidget)

		sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Preferred)
		sizePolicy.setHorizontalStretch(0)
		sizePolicy.setVerticalStretch(0)
		sizePolicy.setHeightForWidth(self.label_5.sizePolicy().hasHeightForWidth())
		self.label_5.setSizePolicy(sizePolicy)
		self.label_5.setFocusPolicy(QtCore.Qt.NoFocus)
		self.label_5.setStyleSheet(_fromUtf8("background-color:#353535; color:rgb(180,180,180)"))
		self.label_5.setObjectName(_fromUtf8("label_5"))
		self.verticalLayout_6.addWidget(self.label_5)

		self.w_outputname = QtGui.QLineEdit(self.centralwidget)
		self.w_outputname.setMinimumSize(QtCore.QSize(30, 0))
		self.w_outputname.setObjectName(_fromUtf8("w_outputname"))
		self.verticalLayout_6.addWidget(self.w_outputname)
		self.horizontalLayout_3.addLayout(self.verticalLayout_6)
		self.verticalLayout_13.addLayout(self.horizontalLayout_3)

		self.line = QtGui.QFrame(self.centralwidget)
		self.line.setFrameShape(QtGui.QFrame.HLine)
		self.line.setFrameShadow(QtGui.QFrame.Sunken)
		self.line.setObjectName(_fromUtf8("line"))
		self.verticalLayout_13.addWidget(self.line)

		self.horizontalLayout_7 = QtGui.QHBoxLayout()
		self.horizontalLayout_7.setObjectName(_fromUtf8("horizontalLayout_7"))

		self.verticalLayout_4 = QtGui.QVBoxLayout()
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		self.label_2 = QtGui.QLabel(self.centralwidget)
		self.label_2.setMinimumSize(QtCore.QSize(40, 0))

		font = QtGui.QFont()
		font.setBold(True)
		font.setWeight(75)
		self.label_2.setFont(font)
		self.label_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_2.setObjectName(_fromUtf8("label_2"))
		self.verticalLayout_4.addWidget(self.label_2)

		spacerItem4 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_4.addItem(spacerItem4)
		self.horizontalLayout_7.addLayout(self.verticalLayout_4)

		self.verticalLayout_10 = QtGui.QVBoxLayout()
		self.verticalLayout_10.setObjectName(_fromUtf8("verticalLayout_10"))

		self.plainTextEdit_3 = QtGui.QPlainTextEdit(self.centralwidget)
		self.plainTextEdit_3.setMaximumSize(QtCore.QSize(16777215, 35))
		self.plainTextEdit_3.setFocusPolicy(QtCore.Qt.NoFocus)
		self.plainTextEdit_3.setStyleSheet(_fromUtf8("background-color:#353535; color:rgb(180,180,180)"))
		self.plainTextEdit_3.setFrameShape(QtGui.QFrame.NoFrame)
		self.plainTextEdit_3.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.plainTextEdit_3.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.plainTextEdit_3.setReadOnly(True)
		self.plainTextEdit_3.setObjectName(_fromUtf8("plainTextEdit_3"))
		self.verticalLayout_10.addWidget(self.plainTextEdit_3)

		self.w_audio = PathWidget(self.centralwidget)
		self.w_audio.setMinimumSize(QtCore.QSize(0, 20))
		self.w_audio.setObjectName(_fromUtf8("w_audio"))
		self.verticalLayout_10.addWidget(self.w_audio)
		self.horizontalLayout_7.addLayout(self.verticalLayout_10)
		self.verticalLayout_13.addLayout(self.horizontalLayout_7)

		self.horizontalLayout_6 = QtGui.QHBoxLayout()
		self.horizontalLayout_6.setObjectName(_fromUtf8("horizontalLayout_6"))

		self.verticalLayout_9 = QtGui.QVBoxLayout()
		self.verticalLayout_9.setObjectName(_fromUtf8("verticalLayout_9"))

		self.label_8 = QtGui.QLabel(self.centralwidget)
		self.label_8.setMinimumSize(QtCore.QSize(40, 0))

		font = QtGui.QFont()
		font.setBold(True)
		font.setWeight(75)
		self.label_8.setFont(font)
		self.label_8.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_8.setObjectName(_fromUtf8("label_8"))
		self.verticalLayout_9.addWidget(self.label_8)

		spacerItem5 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_9.addItem(spacerItem5)
		self.horizontalLayout_6.addLayout(self.verticalLayout_9)

		self.verticalLayout_3 = QtGui.QVBoxLayout()
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.plainTextEdit_2 = QtGui.QPlainTextEdit(self.centralwidget)
		self.plainTextEdit_2.setMinimumSize(QtCore.QSize(0, 0))
		self.plainTextEdit_2.setMaximumSize(QtCore.QSize(16777215, 43))
		self.plainTextEdit_2.setFocusPolicy(QtCore.Qt.NoFocus)
		self.plainTextEdit_2.setStyleSheet(_fromUtf8("background-color:#353535; color:rgb(180,180,180)"))
		self.plainTextEdit_2.setFrameShape(QtGui.QFrame.NoFrame)
		self.plainTextEdit_2.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.plainTextEdit_2.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.plainTextEdit_2.setReadOnly(True)
		self.plainTextEdit_2.setObjectName(_fromUtf8("plainTextEdit_2"))
		self.verticalLayout_3.addWidget(self.plainTextEdit_2)

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.w_originalSize = QtGui.QRadioButton(self.centralwidget)
		self.w_originalSize.setFocusPolicy(QtCore.Qt.NoFocus)
		self.w_originalSize.setChecked(True)
		self.w_originalSize.setObjectName(_fromUtf8("w_originalSize"))

		self.buttonGroup = QtGui.QButtonGroup(MainWindow)
		self.buttonGroup.setObjectName(_fromUtf8("buttonGroup"))
		self.buttonGroup.addButton(self.w_originalSize)
		self.horizontalLayout_2.addWidget(self.w_originalSize)

		self.w_enablePixelSize = QtGui.QRadioButton(self.centralwidget)
		self.w_enablePixelSize.setEnabled(True)
		self.w_enablePixelSize.setFocusPolicy(QtCore.Qt.NoFocus)
		self.w_enablePixelSize.setObjectName(_fromUtf8("w_enablePixelSize"))
		self.buttonGroup.addButton(self.w_enablePixelSize)
		self.horizontalLayout_2.addWidget(self.w_enablePixelSize)

		self.widget = QtGui.QWidget(self.centralwidget)
		self.widget.setEnabled(False)
		self.widget.setMaximumSize(QtCore.QSize(117, 16777215))
		self.widget.setObjectName(_fromUtf8("widget"))

		self.horizontalLayout_5 = QtGui.QHBoxLayout(self.widget)
		self.horizontalLayout_5.setMargin(0)
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		self.w_width = QtGui.QLineEdit(self.widget)
		self.w_width.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.w_width.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.w_width.setObjectName(_fromUtf8("w_width"))
		self.horizontalLayout_5.addWidget(self.w_width)

		self.w_height = QtGui.QLineEdit(self.widget)
		self.w_height.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.w_height.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.w_height.setObjectName(_fromUtf8("w_height"))
		self.horizontalLayout_5.addWidget(self.w_height)
		self.horizontalLayout_2.addWidget(self.widget)

		self.w_enableScale = QtGui.QRadioButton(self.centralwidget)
		self.w_enableScale.setEnabled(True)
		self.w_enableScale.setFocusPolicy(QtCore.Qt.NoFocus)
		self.w_enableScale.setChecked(False)
		self.w_enableScale.setObjectName(_fromUtf8("w_enableScale"))
		self.buttonGroup.addButton(self.w_enableScale)
		self.horizontalLayout_2.addWidget(self.w_enableScale)

		self.w_scale = QtGui.QDoubleSpinBox(self.centralwidget)
		self.w_scale.setEnabled(True)
		self.w_scale.setCorrectionMode(QtGui.QAbstractSpinBox.CorrectToNearestValue)
		self.w_scale.setDecimals(1)
		self.w_scale.setMaximum(1.0)
		self.w_scale.setSingleStep(0.1)
		self.w_scale.setProperty("value", 0.5)
		self.w_scale.setObjectName(_fromUtf8("w_scale"))
		self.horizontalLayout_2.addWidget(self.w_scale)

		spacerItem6 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_2.addItem(spacerItem6)
		self.verticalLayout_3.addLayout(self.horizontalLayout_2)
		self.horizontalLayout_6.addLayout(self.verticalLayout_3)
		self.verticalLayout_13.addLayout(self.horizontalLayout_6)

		self.horizontalLayout_8 = QtGui.QHBoxLayout()
		self.horizontalLayout_8.setObjectName(_fromUtf8("horizontalLayout_8"))

		self.verticalLayout_11 = QtGui.QVBoxLayout()
		self.verticalLayout_11.setObjectName(_fromUtf8("verticalLayout_11"))

		self.label_9 = QtGui.QLabel(self.centralwidget)
		self.label_9.setMinimumSize(QtCore.QSize(40, 0))

		font = QtGui.QFont()
		font.setBold(True)
		font.setWeight(75)
		self.label_9.setFont(font)
		self.label_9.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_9.setObjectName(_fromUtf8("label_9"))
		self.verticalLayout_11.addWidget(self.label_9)

		spacerItem7 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_11.addItem(spacerItem7)
		self.horizontalLayout_8.addLayout(self.verticalLayout_11)

		self.verticalLayout_12 = QtGui.QVBoxLayout()
		self.verticalLayout_12.setObjectName(_fromUtf8("verticalLayout_12"))

		self.plainTextEdit_4 = QtGui.QPlainTextEdit(self.centralwidget)
		self.plainTextEdit_4.setMaximumSize(QtCore.QSize(16777215, 35))
		self.plainTextEdit_4.setStyleSheet(_fromUtf8("background-color:#353535; color:rgb(180,180,180)"))
		self.plainTextEdit_4.setFrameShape(QtGui.QFrame.NoFrame)
		self.plainTextEdit_4.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.plainTextEdit_4.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.plainTextEdit_4.setReadOnly(True)
		self.plainTextEdit_4.setObjectName(_fromUtf8("plainTextEdit_4"))
		self.verticalLayout_12.addWidget(self.plainTextEdit_4)

		self.horizontalLayout_9 = QtGui.QHBoxLayout()
		self.horizontalLayout_9.setObjectName(_fromUtf8("horizontalLayout_9"))

		self.w_codec_h264 = QtGui.QRadioButton(self.centralwidget)
		self.w_codec_h264.setFocusPolicy(QtCore.Qt.NoFocus)
		self.w_codec_h264.setCheckable(True)
		self.w_codec_h264.setChecked(True)
		self.w_codec_h264.setObjectName(_fromUtf8("w_codec_h264"))

		self.buttonGroup_2 = QtGui.QButtonGroup(MainWindow)
		self.buttonGroup_2.setObjectName(_fromUtf8("buttonGroup_2"))
		self.buttonGroup_2.addButton(self.w_codec_h264)
		self.horizontalLayout_9.addWidget(self.w_codec_h264)

		self.w_codec_dnxhd = QtGui.QRadioButton(self.centralwidget)
		self.w_codec_dnxhd.setEnabled(False)
		self.w_codec_dnxhd.setFocusPolicy(QtCore.Qt.NoFocus)
		self.w_codec_dnxhd.setChecked(False)
		self.w_codec_dnxhd.setObjectName(_fromUtf8("w_codec_dnxhd"))
		self.buttonGroup_2.addButton(self.w_codec_dnxhd)
		self.horizontalLayout_9.addWidget(self.w_codec_dnxhd)

		spacerItem8 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_9.addItem(spacerItem8)
		self.verticalLayout_12.addLayout(self.horizontalLayout_9)
		self.horizontalLayout_8.addLayout(self.verticalLayout_12)
		self.verticalLayout_13.addLayout(self.horizontalLayout_8)

		self.horizontalLayout_11 = QtGui.QHBoxLayout()
		self.horizontalLayout_11.setObjectName(_fromUtf8("horizontalLayout_11"))

		spacerItem9 = QtGui.QSpacerItem(44, 20, QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_11.addItem(spacerItem9)

		self.label_3 = QtGui.QLabel(self.centralwidget)
		self.label_3.setObjectName(_fromUtf8("label_3"))
		self.horizontalLayout_11.addWidget(self.label_3)

		self.w_fps = QtGui.QSpinBox(self.centralwidget)
		self.w_fps.setMinimum(1)
		self.w_fps.setProperty("value", 24)
		self.w_fps.setObjectName(_fromUtf8("w_fps"))
		self.horizontalLayout_11.addWidget(self.w_fps)

		spacerItem10 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_11.addItem(spacerItem10)
		self.verticalLayout_13.addLayout(self.horizontalLayout_11)

		spacerItem11 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_13.addItem(spacerItem11)

		spacerItem12 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_13.addItem(spacerItem12)

		spacerItem13 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_13.addItem(spacerItem13)

		spacerItem14 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_13.addItem(spacerItem14)

		self.horizontalLayout_10 = QtGui.QHBoxLayout()
		self.horizontalLayout_10.setObjectName(_fromUtf8("horizontalLayout_10"))

		self.stupidLabel = QtGui.QLabel(self.centralwidget)
		self.stupidLabel.setStyleSheet(_fromUtf8("color:grey"))
		self.stupidLabel.setObjectName(_fromUtf8("stupidLabel"))
		self.horizontalLayout_10.addWidget(self.stupidLabel)

		self.buttonBox = QtGui.QDialogButtonBox(self.centralwidget)
		self.buttonBox.setOrientation(QtCore.Qt.Horizontal)
		self.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Cancel|QtGui.QDialogButtonBox.Ok)
		self.buttonBox.setObjectName(_fromUtf8("buttonBox"))
		self.horizontalLayout_10.addWidget(self.buttonBox)
		self.verticalLayout_13.addLayout(self.horizontalLayout_10)
		MainWindow.setCentralWidget(self.centralwidget)

		self.retranslateUi(MainWindow)
		QtCore.QObject.connect(self.w_enablePixelSize, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.w_scale.setDisabled)
		QtCore.QObject.connect(self.w_enablePixelSize, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.widget.setEnabled)
		QtCore.QObject.connect(self.w_originalSize, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.widget.setDisabled)
		QtCore.QObject.connect(self.w_enableScale, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.widget.setDisabled)
		QtCore.QObject.connect(self.w_enableScale, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.w_scale.setEnabled)
		QtCore.QObject.connect(self.w_originalSize, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.w_scale.setDisabled)
		QtCore.QMetaObject.connectSlotsByName(MainWindow)
		MainWindow.setTabOrder(self.plainTextEdit, self.w_outputname)
		MainWindow.setTabOrder(self.w_outputname, self.w_width)
		MainWindow.setTabOrder(self.w_width, self.w_height)
		MainWindow.setTabOrder(self.w_height, self.w_scale)
		MainWindow.setTabOrder(self.w_scale, self.plainTextEdit_2)
		MainWindow.setTabOrder(self.plainTextEdit_2, self.w_enablePixelSize)
		MainWindow.setTabOrder(self.w_enablePixelSize, self.w_originalSize)
		MainWindow.setTabOrder(self.w_originalSize, self.w_enableScale)
		MainWindow.setTabOrder(self.w_enableScale, self.plainTextEdit_3)
		MainWindow.setTabOrder(self.plainTextEdit_3, self.plainTextEdit_4)
		MainWindow.setTabOrder(self.plainTextEdit_4, self.w_codec_h264)
		MainWindow.setTabOrder(self.w_codec_h264, self.w_codec_dnxhd)
		MainWindow.setTabOrder(self.w_codec_dnxhd, self.buttonBox)

	def retranslateUi(self, MainWindow):
		MainWindow.setWindowTitle(_translate("MainWindow", "Export Movie (beta schmeta)", None))
		self.label.setText(_translate("MainWindow", "Source", None))
		self.plainTextEdit.setPlainText(_translate("MainWindow", "Path to image sequence, another mov or .rv session file. Drag and drop an image sequence file, movie or session in the field above - or browse for it.", None))
		self.label_6.setText(_translate("MainWindow", "Output\n"
"Folder", None))
		self.label_7.setText(_translate("MainWindow", "Path to output folder. Drag and drop a folder in the field above, or browse for it", None))
		self.label_4.setText(_translate("MainWindow", "Output\n"
"Name", None))
		self.label_5.setText(_translate("MainWindow", "Name of output movie. Leave blank to use same name as source material.", None))
		self.label_2.setText(_translate("MainWindow", "Audio", None))
		self.plainTextEdit_3.setPlainText(_translate("MainWindow", "Path to audio file that will be added to movie. The audio must have the same start frame as the source material", None))
		self.label_8.setText(_translate("MainWindow", "Size", None))
		self.plainTextEdit_2.setPlainText(_translate("MainWindow", "To resize the output, specify size in pixels or scale. If you set width OR height to a value and leave the other one blank, the movie will be set to that width/height and the other dimension will be set accordingly.", None))
		self.w_originalSize.setText(_translate("MainWindow", "Original", None))
		self.w_enablePixelSize.setText(_translate("MainWindow", "Width/Height", None))
		self.w_enableScale.setText(_translate("MainWindow", "Scale", None))
		self.label_9.setText(_translate("MainWindow", "Codec", None))
		self.plainTextEdit_4.setPlainText(_translate("MainWindow", "Movie compression. H264 gives standard quality. DnxHD gives very high quality, but much larger files that won\'t work in all players", None))
		self.w_codec_h264.setText(_translate("MainWindow", "H264", None))
		self.w_codec_dnxhd.setText(_translate("MainWindow", "DnxHD", None))
		self.label_3.setText(_translate("MainWindow", "FPS", None))
		self.stupidLabel.setText(_translate("MainWindow", "You can have a good time or a QuickTime", None))

from qshot.qt.widgets.pathWidget import PathWidget

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	MainWindow = QtGui.QMainWindow()

	ui = Ui_MainWindow()
	ui.setupUi(MainWindow)
	MainWindow.show()
	sys.exit(app.exec_())

