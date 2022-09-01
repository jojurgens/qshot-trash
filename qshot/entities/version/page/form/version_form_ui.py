
from qshot.qsix import unicode
from qshot import PACKAGE_ROOT
from qshot.qt import QtCore, QtGui
from qshot.qsix import unicode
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
		Form.resize(436, 914)

		self.verticalLayout_3 = QtGui.QVBoxLayout(Form)
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.verticalLayout_12 = QtGui.QVBoxLayout()
		self.verticalLayout_12.setObjectName(_fromUtf8("verticalLayout_12"))

		self.titleLabel = QtGui.QLabel(Form)
		self.titleLabel.setMaximumSize(QtCore.QSize(16777215, 19))

		font = QtGui.QFont()
		font.setPointSize(12)
		font.setBold(True)
		font.setWeight(75)
		self.titleLabel.setFont(font)
		self.titleLabel.setObjectName(_fromUtf8("titleLabel"))
		self.verticalLayout_12.addWidget(self.titleLabel)

		self.messageBox = QtGui.QWidget(Form)
		self.messageBox.setMinimumSize(QtCore.QSize(0, 26))
		self.messageBox.setMaximumSize(QtCore.QSize(16777215, 26))
		self.messageBox.setStyleSheet(_fromUtf8("background-color: rgb(255, 255, 127);"))
		self.messageBox.setObjectName(_fromUtf8("messageBox"))

		self.horizontalLayout_20 = QtGui.QHBoxLayout(self.messageBox)
		self.horizontalLayout_20.setContentsMargins(-1, 0, -1, 0)
		self.horizontalLayout_20.setObjectName(_fromUtf8("horizontalLayout_20"))

		self.messageLabel = QtGui.QLabel(self.messageBox)
		self.messageLabel.setStyleSheet(_fromUtf8("color:black"))
		self.messageLabel.setObjectName(_fromUtf8("messageLabel"))
		self.horizontalLayout_20.addWidget(self.messageLabel)

		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_20.addItem(spacerItem)

		self.undoButton = QtGui.QPushButton(self.messageBox)
		self.undoButton.setMaximumSize(QtCore.QSize(44, 25))
		self.undoButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.undoButton.setStyleSheet(_fromUtf8("color:black"))

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(_fromUtf8("../../../../../icons/icons/actions/undo_grey_16.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.undoButton.setIcon(icon)
		self.undoButton.setIconSize(QtCore.QSize(12, 12))
		self.undoButton.setFlat(True)
		self.undoButton.setObjectName(_fromUtf8("undoButton"))
		self.horizontalLayout_20.addWidget(self.undoButton)

		self.hideMessageButton = QtGui.QPushButton(self.messageBox)
		self.hideMessageButton.setMaximumSize(QtCore.QSize(19, 25))
		self.hideMessageButton.setFocusPolicy(QtCore.Qt.NoFocus)
		self.hideMessageButton.setStyleSheet(_fromUtf8("color:black"))
		self.hideMessageButton.setFlat(True)
		self.hideMessageButton.setObjectName(_fromUtf8("hideMessageButton"))
		self.horizontalLayout_20.addWidget(self.hideMessageButton)
		self.verticalLayout_12.addWidget(self.messageBox)

		self.scrollArea = QtGui.QScrollArea(Form)
		self.scrollArea.setFocusPolicy(QtCore.Qt.NoFocus)
		self.scrollArea.setWidgetResizable(True)
		self.scrollArea.setObjectName(_fromUtf8("scrollArea"))

		self.scrollAreaWidgetContents = QtGui.QWidget()
		self.scrollAreaWidgetContents.setGeometry(QtCore.QRect(0, 0, 426, 820))
		self.scrollAreaWidgetContents.setObjectName(_fromUtf8("scrollAreaWidgetContents"))

		self.verticalLayout_9 = QtGui.QVBoxLayout(self.scrollAreaWidgetContents)
		self.verticalLayout_9.setObjectName(_fromUtf8("verticalLayout_9"))

		self.groupBox = QtGui.QGroupBox(self.scrollAreaWidgetContents)
		self.groupBox.setObjectName(_fromUtf8("groupBox"))

		self.verticalLayout_8 = QtGui.QVBoxLayout(self.groupBox)
		self.verticalLayout_8.setObjectName(_fromUtf8("verticalLayout_8"))

		self.formLayout_2 = QtGui.QFormLayout()
		self.formLayout_2.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout_2.setObjectName(_fromUtf8("formLayout_2"))

		self.xlb_3 = QtGui.QLabel(self.groupBox)
		self.xlb_3.setMinimumSize(QtCore.QSize(75, 0))
		self.xlb_3.setMaximumSize(QtCore.QSize(75, 16777215))
		self.xlb_3.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.xlb_3.setObjectName(_fromUtf8("xlb_3"))
		self.formLayout_2.setWidget(0, QtGui.QFormLayout.LabelRole, self.xlb_3)

		self.w_code = LineEdit(self.groupBox)
		self.w_code.setObjectName(_fromUtf8("w_code"))
		self.formLayout_2.setWidget(0, QtGui.QFormLayout.FieldRole, self.w_code)

		self.nameLabel = QtGui.QLabel(self.groupBox)
		self.nameLabel.setMinimumSize(QtCore.QSize(75, 0))
		self.nameLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.nameLabel.setObjectName(_fromUtf8("nameLabel"))
		self.formLayout_2.setWidget(1, QtGui.QFormLayout.LabelRole, self.nameLabel)

		self.w_name = QtGui.QLineEdit(self.groupBox)
		self.w_name.setObjectName(_fromUtf8("w_name"))
		self.formLayout_2.setWidget(1, QtGui.QFormLayout.FieldRole, self.w_name)

		self.xlb_11 = QtGui.QLabel(self.groupBox)
		self.xlb_11.setMinimumSize(QtCore.QSize(75, 0))
		self.xlb_11.setMaximumSize(QtCore.QSize(75, 16777215))
		self.xlb_11.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.xlb_11.setObjectName(_fromUtf8("xlb_11"))
		self.formLayout_2.setWidget(2, QtGui.QFormLayout.LabelRole, self.xlb_11)

		self.w_seqname = LineEdit(self.groupBox)
		self.w_seqname.setObjectName(_fromUtf8("w_seqname"))
		self.formLayout_2.setWidget(2, QtGui.QFormLayout.FieldRole, self.w_seqname)

		self.displayNNameLabel = QtGui.QLabel(self.groupBox)
		self.displayNNameLabel.setMinimumSize(QtCore.QSize(75, 0))
		self.displayNNameLabel.setMaximumSize(QtCore.QSize(75, 16777215))
		self.displayNNameLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.displayNNameLabel.setObjectName(_fromUtf8("displayNNameLabel"))
		self.formLayout_2.setWidget(3, QtGui.QFormLayout.LabelRole, self.displayNNameLabel)

		self.w_shotname = LineEdit(self.groupBox)
		self.w_shotname.setObjectName(_fromUtf8("w_shotname"))
		self.formLayout_2.setWidget(3, QtGui.QFormLayout.FieldRole, self.w_shotname)

		self.l_code = QtGui.QLabel(self.groupBox)
		self.l_code.setMinimumSize(QtCore.QSize(75, 0))
		self.l_code.setMaximumSize(QtCore.QSize(75, 16777215))
		self.l_code.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_code.setObjectName(_fromUtf8("l_code"))
		self.formLayout_2.setWidget(4, QtGui.QFormLayout.LabelRole, self.l_code)

		self.w_step = LineEdit(self.groupBox)
		self.w_step.setObjectName(_fromUtf8("w_step"))
		self.formLayout_2.setWidget(4, QtGui.QFormLayout.FieldRole, self.w_step)

		self.layerLabel = QtGui.QLabel(self.groupBox)
		self.layerLabel.setMinimumSize(QtCore.QSize(75, 0))
		self.layerLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.layerLabel.setObjectName(_fromUtf8("layerLabel"))
		self.formLayout_2.setWidget(6, QtGui.QFormLayout.LabelRole, self.layerLabel)

		self.w_layer = QtGui.QLineEdit(self.groupBox)
		self.w_layer.setObjectName(_fromUtf8("w_layer"))
		self.formLayout_2.setWidget(6, QtGui.QFormLayout.FieldRole, self.w_layer)
		self.verticalLayout_8.addLayout(self.formLayout_2)

		self.horizontalLayout_18 = QtGui.QHBoxLayout()
		self.horizontalLayout_18.setObjectName(_fromUtf8("horizontalLayout_18"))

		self.verticalLayout_16 = QtGui.QVBoxLayout()
		self.verticalLayout_16.setObjectName(_fromUtf8("verticalLayout_16"))

		self.l_shortname_12 = QtGui.QLabel(self.groupBox)
		self.l_shortname_12.setMinimumSize(QtCore.QSize(75, 0))
		self.l_shortname_12.setMaximumSize(QtCore.QSize(75, 16777215))
		self.l_shortname_12.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_shortname_12.setObjectName(_fromUtf8("l_shortname_12"))
		self.verticalLayout_16.addWidget(self.l_shortname_12)

		spacerItem1 = QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_16.addItem(spacerItem1)
		self.horizontalLayout_18.addLayout(self.verticalLayout_16)

		self.w_path = QtGui.QPlainTextEdit(self.groupBox)
		self.w_path.setMaximumSize(QtCore.QSize(16777215, 50))
		self.w_path.setPlainText(_fromUtf8(""))
		self.w_path.setObjectName(_fromUtf8("w_path"))
		self.horizontalLayout_18.addWidget(self.w_path)
		self.verticalLayout_8.addLayout(self.horizontalLayout_18)
		self.verticalLayout_9.addWidget(self.groupBox)

		self.tabWidget = QtGui.QTabWidget(self.scrollAreaWidgetContents)
		self.tabWidget.setObjectName(_fromUtf8("tabWidget"))

		self.tab = QtGui.QWidget()
		self.tab.setObjectName(_fromUtf8("tab"))

		self.verticalLayout_4 = QtGui.QVBoxLayout(self.tab)
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		self.groupBox_3 = QtGui.QGroupBox(self.tab)
		self.groupBox_3.setObjectName(_fromUtf8("groupBox_3"))

		self.verticalLayout_2 = QtGui.QVBoxLayout(self.groupBox_3)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.horizontalLayout_12 = QtGui.QHBoxLayout()
		self.horizontalLayout_12.setObjectName(_fromUtf8("horizontalLayout_12"))

		self.l_shortname_3 = QtGui.QLabel(self.groupBox_3)
		self.l_shortname_3.setMinimumSize(QtCore.QSize(75, 0))
		self.l_shortname_3.setMaximumSize(QtCore.QSize(75, 16777215))
		self.l_shortname_3.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_shortname_3.setObjectName(_fromUtf8("l_shortname_3"))
		self.horizontalLayout_12.addWidget(self.l_shortname_3)

		self.w_source_in = QtGui.QSpinBox(self.groupBox_3)
		self.w_source_in.setMinimumSize(QtCore.QSize(54, 0))
		self.w_source_in.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.w_source_in.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.w_source_in.setReadOnly(False)
		self.w_source_in.setButtonSymbols(QtGui.QAbstractSpinBox.NoButtons)
		self.w_source_in.setMinimum(-999999)
		self.w_source_in.setMaximum(99999999)
		self.w_source_in.setObjectName(_fromUtf8("w_source_in"))
		self.horizontalLayout_12.addWidget(self.w_source_in)

		self.l_shortname_4 = QtGui.QLabel(self.groupBox_3)
		self.l_shortname_4.setMinimumSize(QtCore.QSize(20, 0))
		self.l_shortname_4.setMaximumSize(QtCore.QSize(50, 16777215))
		self.l_shortname_4.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_shortname_4.setObjectName(_fromUtf8("l_shortname_4"))
		self.horizontalLayout_12.addWidget(self.l_shortname_4)

		self.w_source_out = QtGui.QSpinBox(self.groupBox_3)
		self.w_source_out.setMinimumSize(QtCore.QSize(54, 0))
		self.w_source_out.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.w_source_out.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.w_source_out.setReadOnly(False)
		self.w_source_out.setButtonSymbols(QtGui.QAbstractSpinBox.NoButtons)
		self.w_source_out.setMinimum(-999999)
		self.w_source_out.setMaximum(99999999)
		self.w_source_out.setObjectName(_fromUtf8("w_source_out"))
		self.horizontalLayout_12.addWidget(self.w_source_out)
		self.verticalLayout_2.addLayout(self.horizontalLayout_12)

		self.horizontalLayout_13 = QtGui.QHBoxLayout()
		self.horizontalLayout_13.setObjectName(_fromUtf8("horizontalLayout_13"))

		self.l_shortname_6 = QtGui.QLabel(self.groupBox_3)
		self.l_shortname_6.setMinimumSize(QtCore.QSize(75, 0))
		self.l_shortname_6.setMaximumSize(QtCore.QSize(75, 16777215))
		self.l_shortname_6.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_shortname_6.setObjectName(_fromUtf8("l_shortname_6"))
		self.horizontalLayout_13.addWidget(self.l_shortname_6)

		self.w_head_2 = QtGui.QSpinBox(self.groupBox_3)
		self.w_head_2.setMinimumSize(QtCore.QSize(54, 0))
		self.w_head_2.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.w_head_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.w_head_2.setReadOnly(False)
		self.w_head_2.setButtonSymbols(QtGui.QAbstractSpinBox.NoButtons)
		self.w_head_2.setMinimum(-999999)
		self.w_head_2.setMaximum(99999999)
		self.w_head_2.setObjectName(_fromUtf8("w_head_2"))
		self.horizontalLayout_13.addWidget(self.w_head_2)

		self.l_shortname_7 = QtGui.QLabel(self.groupBox_3)
		self.l_shortname_7.setMinimumSize(QtCore.QSize(20, 0))
		self.l_shortname_7.setMaximumSize(QtCore.QSize(50, 16777215))
		self.l_shortname_7.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_shortname_7.setObjectName(_fromUtf8("l_shortname_7"))
		self.horizontalLayout_13.addWidget(self.l_shortname_7)

		self.w_tail = QtGui.QSpinBox(self.groupBox_3)
		self.w_tail.setMinimumSize(QtCore.QSize(54, 0))
		self.w_tail.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.w_tail.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.w_tail.setReadOnly(False)
		self.w_tail.setButtonSymbols(QtGui.QAbstractSpinBox.NoButtons)
		self.w_tail.setMinimum(-999999)
		self.w_tail.setMaximum(99999999)
		self.w_tail.setObjectName(_fromUtf8("w_tail"))
		self.horizontalLayout_13.addWidget(self.w_tail)
		self.verticalLayout_2.addLayout(self.horizontalLayout_13)

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.l_shortname_5 = QtGui.QLabel(self.groupBox_3)
		self.l_shortname_5.setMinimumSize(QtCore.QSize(75, 0))
		self.l_shortname_5.setMaximumSize(QtCore.QSize(75, 16777215))
		self.l_shortname_5.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_shortname_5.setObjectName(_fromUtf8("l_shortname_5"))
		self.horizontalLayout.addWidget(self.l_shortname_5)

		self.w_length = QtGui.QSpinBox(self.groupBox_3)
		self.w_length.setMinimumSize(QtCore.QSize(54, 0))
		self.w_length.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.w_length.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.w_length.setReadOnly(False)
		self.w_length.setButtonSymbols(QtGui.QAbstractSpinBox.NoButtons)
		self.w_length.setMinimum(-999999)
		self.w_length.setMaximum(99999999)
		self.w_length.setObjectName(_fromUtf8("w_length"))
		self.horizontalLayout.addWidget(self.w_length)

		self.w_rotate = QtGui.QCheckBox(self.groupBox_3)
		self.w_rotate.setObjectName(_fromUtf8("w_rotate"))
		self.horizontalLayout.addWidget(self.w_rotate)

		self.label = QtGui.QLabel(self.groupBox_3)
		self.label.setMinimumSize(QtCore.QSize(30, 0))
		self.label.setMaximumSize(QtCore.QSize(53, 16777215))
		self.label.setText(_fromUtf8(""))
		self.label.setObjectName(_fromUtf8("label"))
		self.horizontalLayout.addWidget(self.label)

		self.l_shortname_11 = QtGui.QLabel(self.groupBox_3)
		self.l_shortname_11.setMinimumSize(QtCore.QSize(63, 0))
		self.l_shortname_11.setMaximumSize(QtCore.QSize(50, 16777215))
		self.l_shortname_11.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_shortname_11.setObjectName(_fromUtf8("l_shortname_11"))
		self.horizontalLayout.addWidget(self.l_shortname_11)

		self.w_audio_offset = QtGui.QSpinBox(self.groupBox_3)
		self.w_audio_offset.setMinimumSize(QtCore.QSize(54, 0))
		self.w_audio_offset.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.w_audio_offset.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.w_audio_offset.setReadOnly(False)
		self.w_audio_offset.setButtonSymbols(QtGui.QAbstractSpinBox.NoButtons)
		self.w_audio_offset.setMinimum(-999999)
		self.w_audio_offset.setMaximum(99999999)
		self.w_audio_offset.setObjectName(_fromUtf8("w_audio_offset"))
		self.horizontalLayout.addWidget(self.w_audio_offset)
		self.verticalLayout_2.addLayout(self.horizontalLayout)

		self.horizontalLayout_16 = QtGui.QHBoxLayout()
		self.horizontalLayout_16.setObjectName(_fromUtf8("horizontalLayout_16"))

		self.verticalLayout_14 = QtGui.QVBoxLayout()
		self.verticalLayout_14.setObjectName(_fromUtf8("verticalLayout_14"))

		self.l_shortname_10 = QtGui.QLabel(self.groupBox_3)
		self.l_shortname_10.setMinimumSize(QtCore.QSize(75, 0))
		self.l_shortname_10.setMaximumSize(QtCore.QSize(75, 16777215))
		self.l_shortname_10.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_shortname_10.setObjectName(_fromUtf8("l_shortname_10"))
		self.verticalLayout_14.addWidget(self.l_shortname_10)

		spacerItem2 = QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_14.addItem(spacerItem2)
		self.horizontalLayout_16.addLayout(self.verticalLayout_14)

		self.w_audio = QtGui.QPlainTextEdit(self.groupBox_3)
		self.w_audio.setMaximumSize(QtCore.QSize(16777215, 37))
		self.w_audio.setObjectName(_fromUtf8("w_audio"))
		self.horizontalLayout_16.addWidget(self.w_audio)
		self.verticalLayout_2.addLayout(self.horizontalLayout_16)
		self.verticalLayout_4.addWidget(self.groupBox_3)

		self.groupBox_2 = QtGui.QGroupBox(self.tab)
		self.groupBox_2.setObjectName(_fromUtf8("groupBox_2"))

		self.verticalLayout = QtGui.QVBoxLayout(self.groupBox_2)
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.formLayout_3 = QtGui.QFormLayout()
		self.formLayout_3.setFieldGrowthPolicy(QtGui.QFormLayout.AllNonFixedFieldsGrow)
		self.formLayout_3.setObjectName(_fromUtf8("formLayout_3"))

		self.moviePathLabel = QtGui.QLabel(self.groupBox_2)
		self.moviePathLabel.setObjectName(_fromUtf8("moviePathLabel"))
		self.formLayout_3.setWidget(0, QtGui.QFormLayout.LabelRole, self.moviePathLabel)

		self.w_path_movie = QtGui.QLineEdit(self.groupBox_2)
		self.w_path_movie.setObjectName(_fromUtf8("w_path_movie"))
		self.formLayout_3.setWidget(0, QtGui.QFormLayout.FieldRole, self.w_path_movie)

		self.movieDateLabel = QtGui.QLabel(self.groupBox_2)
		self.movieDateLabel.setObjectName(_fromUtf8("movieDateLabel"))
		self.formLayout_3.setWidget(1, QtGui.QFormLayout.LabelRole, self.movieDateLabel)

		self.w_movie_date = QtGui.QDateTimeEdit(self.groupBox_2)
		self.w_movie_date.setButtonSymbols(QtGui.QAbstractSpinBox.NoButtons)
		self.w_movie_date.setObjectName(_fromUtf8("w_movie_date"))
		self.formLayout_3.setWidget(1, QtGui.QFormLayout.FieldRole, self.w_movie_date)

		self.horizontalLayout_9 = QtGui.QHBoxLayout()
		self.horizontalLayout_9.setObjectName(_fromUtf8("horizontalLayout_9"))

		self.w_has_h264 = QtGui.QCheckBox(self.groupBox_2)
		self.w_has_h264.setMinimumSize(QtCore.QSize(57, 0))
		self.w_has_h264.setObjectName(_fromUtf8("w_has_h264"))
		self.horizontalLayout_9.addWidget(self.w_has_h264)

		self.w_date_h264 = QtGui.QDateTimeEdit(self.groupBox_2)
		self.w_date_h264.setObjectName(_fromUtf8("w_date_h264"))
		self.horizontalLayout_9.addWidget(self.w_date_h264)

		spacerItem3 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_9.addItem(spacerItem3)
		self.formLayout_3.setLayout(3, QtGui.QFormLayout.FieldRole, self.horizontalLayout_9)

		self.horizontalLayout_4 = QtGui.QHBoxLayout()
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.w_has_dnxhd = QtGui.QCheckBox(self.groupBox_2)
		self.w_has_dnxhd.setObjectName(_fromUtf8("w_has_dnxhd"))
		self.horizontalLayout_4.addWidget(self.w_has_dnxhd)

		self.w_date_dnxhd = QtGui.QDateTimeEdit(self.groupBox_2)
		self.w_date_dnxhd.setObjectName(_fromUtf8("w_date_dnxhd"))
		self.horizontalLayout_4.addWidget(self.w_date_dnxhd)

		spacerItem4 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_4.addItem(spacerItem4)
		self.formLayout_3.setLayout(2, QtGui.QFormLayout.FieldRole, self.horizontalLayout_4)
		self.verticalLayout.addLayout(self.formLayout_3)
		self.verticalLayout_4.addWidget(self.groupBox_2)

		self.groupBox_4 = QtGui.QGroupBox(self.tab)
		self.groupBox_4.setObjectName(_fromUtf8("groupBox_4"))

		self.verticalLayout_7 = QtGui.QVBoxLayout(self.groupBox_4)
		self.verticalLayout_7.setObjectName(_fromUtf8("verticalLayout_7"))

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))

		self.l_shortname = QtGui.QLabel(self.groupBox_4)
		self.l_shortname.setMinimumSize(QtCore.QSize(75, 0))
		self.l_shortname.setMaximumSize(QtCore.QSize(75, 16777215))
		self.l_shortname.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_shortname.setObjectName(_fromUtf8("l_shortname"))
		self.horizontalLayout_2.addWidget(self.l_shortname)

		self.w_oldest = QtGui.QDateTimeEdit(self.groupBox_4)
		self.w_oldest.setButtonSymbols(QtGui.QAbstractSpinBox.NoButtons)
		self.w_oldest.setObjectName(_fromUtf8("w_oldest"))
		self.horizontalLayout_2.addWidget(self.w_oldest)
		self.verticalLayout_7.addLayout(self.horizontalLayout_2)

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.xlb_2 = QtGui.QLabel(self.groupBox_4)
		self.xlb_2.setMinimumSize(QtCore.QSize(75, 0))
		self.xlb_2.setMaximumSize(QtCore.QSize(75, 16777215))
		self.xlb_2.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.xlb_2.setObjectName(_fromUtf8("xlb_2"))
		self.horizontalLayout_3.addWidget(self.xlb_2)

		self.w_newest = QtGui.QDateTimeEdit(self.groupBox_4)
		self.w_newest.setButtonSymbols(QtGui.QAbstractSpinBox.NoButtons)
		self.w_newest.setObjectName(_fromUtf8("w_newest"))
		self.horizontalLayout_3.addWidget(self.w_newest)
		self.verticalLayout_7.addLayout(self.horizontalLayout_3)

		self.horizontalLayout_14 = QtGui.QHBoxLayout()
		self.horizontalLayout_14.setObjectName(_fromUtf8("horizontalLayout_14"))

		self.verticalLayout_11 = QtGui.QVBoxLayout()
		self.verticalLayout_11.setObjectName(_fromUtf8("verticalLayout_11"))

		self.l_shortname_8 = QtGui.QLabel(self.groupBox_4)
		self.l_shortname_8.setMinimumSize(QtCore.QSize(75, 0))
		self.l_shortname_8.setMaximumSize(QtCore.QSize(75, 16777215))
		self.l_shortname_8.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_shortname_8.setObjectName(_fromUtf8("l_shortname_8"))
		self.verticalLayout_11.addWidget(self.l_shortname_8)

		spacerItem5 = QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_11.addItem(spacerItem5)
		self.horizontalLayout_14.addLayout(self.verticalLayout_11)

		self.w__render_passes = QtGui.QPlainTextEdit(self.groupBox_4)
		self.w__render_passes.setMaximumSize(QtCore.QSize(16777215, 37))
		self.w__render_passes.setObjectName(_fromUtf8("w__render_passes"))
		self.horizontalLayout_14.addWidget(self.w__render_passes)
		self.verticalLayout_7.addLayout(self.horizontalLayout_14)

		self.horizontalLayout_15 = QtGui.QHBoxLayout()
		self.horizontalLayout_15.setObjectName(_fromUtf8("horizontalLayout_15"))

		self.verticalLayout_13 = QtGui.QVBoxLayout()
		self.verticalLayout_13.setObjectName(_fromUtf8("verticalLayout_13"))

		self.l_shortname_9 = QtGui.QLabel(self.groupBox_4)
		self.l_shortname_9.setMinimumSize(QtCore.QSize(75, 0))
		self.l_shortname_9.setMaximumSize(QtCore.QSize(75, 16777215))
		self.l_shortname_9.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.l_shortname_9.setObjectName(_fromUtf8("l_shortname_9"))
		self.verticalLayout_13.addWidget(self.l_shortname_9)

		spacerItem6 = QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_13.addItem(spacerItem6)
		self.horizontalLayout_15.addLayout(self.verticalLayout_13)

		self.w__filetypes = QtGui.QPlainTextEdit(self.groupBox_4)
		self.w__filetypes.setMaximumSize(QtCore.QSize(16777215, 37))
		self.w__filetypes.setObjectName(_fromUtf8("w__filetypes"))
		self.horizontalLayout_15.addWidget(self.w__filetypes)
		self.verticalLayout_7.addLayout(self.horizontalLayout_15)
		self.verticalLayout_4.addWidget(self.groupBox_4)

		spacerItem7 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_4.addItem(spacerItem7)

		spacerItem8 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_4.addItem(spacerItem8)

		spacerItem9 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_4.addItem(spacerItem9)

		spacerItem10 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_4.addItem(spacerItem10)
		self.tabWidget.addTab(self.tab, _fromUtf8(""))

		self.tab_2 = QtGui.QWidget()
		self.tab_2.setObjectName(_fromUtf8("tab_2"))

		self.verticalLayout_5 = QtGui.QVBoxLayout(self.tab_2)
		self.verticalLayout_5.setObjectName(_fromUtf8("verticalLayout_5"))

		self.w__metadata = QtGui.QTextEdit(self.tab_2)
		self.w__metadata.setMinimumSize(QtCore.QSize(0, 300))
		self.w__metadata.setLineWrapMode(QtGui.QTextEdit.NoWrap)
		self.w__metadata.setObjectName(_fromUtf8("w__metadata"))
		self.verticalLayout_5.addWidget(self.w__metadata)
		self.tabWidget.addTab(self.tab_2, _fromUtf8(""))
		self.verticalLayout_9.addWidget(self.tabWidget)
		self.scrollArea.setWidget(self.scrollAreaWidgetContents)
		self.verticalLayout_12.addWidget(self.scrollArea)
		self.verticalLayout_3.addLayout(self.verticalLayout_12)

		self.retranslateUi(Form)
		self.tabWidget.setCurrentIndex(0)
		QtCore.QMetaObject.connectSlotsByName(Form)
		Form.setTabOrder(self.w_code, self.w_seqname)
		Form.setTabOrder(self.w_seqname, self.w_shotname)
		Form.setTabOrder(self.w_shotname, self.w_step)
		Form.setTabOrder(self.w_step, self.scrollArea)

	def retranslateUi(self, Form):
		Form.setWindowTitle(_translate("Form", "Form", None))
		self.titleLabel.setText(_translate("Form", "Version", None))
		self.messageLabel.setText(_translate("Form", "Message", None))
		self.undoButton.setText(_translate("Form", "Undo", None))
		self.hideMessageButton.setText(_translate("Form", "x", None))
		self.groupBox.setTitle(_translate("Form", "Main", None))
		self.xlb_3.setText(_translate("Form", "Code", None))
		self.nameLabel.setText(_translate("Form", "Name", None))
		self.xlb_11.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.xlb_11.setText(_translate("Form", "Seq", None))
		self.w_seqname.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.displayNNameLabel.setText(_translate("Form", "Shot", None))
		self.l_code.setText(_translate("Form", "Step", None))
		self.layerLabel.setText(_translate("Form", "Layer", None))
		self.l_shortname_12.setText(_translate("Form", "Path", None))
		self.groupBox_3.setTitle(_translate("Form", "Editorial", None))
		self.l_shortname_3.setText(_translate("Form", "Source In", None))
		self.l_shortname_4.setText(_translate("Form", "Out", None))
		self.l_shortname_6.setText(_translate("Form", "Head", None))
		self.l_shortname_7.setText(_translate("Form", "Tail", None))
		self.l_shortname_5.setText(_translate("Form", "Length", None))
		self.w_rotate.setText(_translate("Form", "Rotate", None))
		self.l_shortname_11.setText(_translate("Form", "Audio Ofset", None))
		self.l_shortname_10.setText(_translate("Form", "Audio", None))
		self.groupBox_2.setTitle(_translate("Form", "Movie", None))
		self.moviePathLabel.setText(_translate("Form", "Movie Path", None))
		self.movieDateLabel.setText(_translate("Form", "Movie Date", None))
		self.w_has_h264.setText(_translate("Form", "H264", None))
		self.w_has_dnxhd.setText(_translate("Form", "DnxHD", None))
		self.groupBox_4.setTitle(_translate("Form", "Files", None))
		self.l_shortname.setText(_translate("Form", "Oldest", None))
		self.xlb_2.setWhatsThis(_translate("Form", "single_entity_save", None))
		self.xlb_2.setText(_translate("Form", "Newest", None))
		self.l_shortname_8.setText(_translate("Form", "Render Passes", None))
		self.l_shortname_9.setText(_translate("Form", "FileTypes", None))
		self.tabWidget.setTabText(self.tabWidget.indexOf(self.tab), _translate("Form", " Info  ", None))
		self.w__metadata.setHtml(_translate("Form", "<!DOCTYPE HTML PUBLIC \"-//W3C//DTD HTML 4.0//EN\" \"http://www.w3.org/TR/REC-html40/strict.dtd\">\n"
"<html><head><meta name=\"qrichtext\" content=\"1\" /><style type=\"text/css\">\n"
"p, li { white-space: pre-wrap; }\n"
"</style></head><body style=\" font-family:\'MS Shell Dlg 2\'; font-size:8.25pt; font-weight:400; font-style:normal;\">\n"
"<table border=\"0\" style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px;\" cellspacing=\"2\" cellpadding=\"0\">\n"
"<tr>\n"
"<td width=\"15\" style=\" vertical-align:top;\">\n"
"<p align=\"right\" style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt; font-weight:600;\">maya_version: </span></p></td>\n"
"<td>\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\">2020.0 </span></p></td></tr>\n"
"<tr>\n"
"<td style=\" vertical-align:top;\">\n"
"<p align=\"right\" style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt; font-weight:600;\">audio_attrs: </span></p></td>\n"
"<td>\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\">(0.0, 55.0, 48000) </span></p></td></tr>\n"
"<tr>\n"
"<td style=\" vertical-align:top;\">\n"
"<p align=\"right\" style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt; font-weight:600;\">camera: </span></p></td>\n"
"<td>\n"
"<table border=\"0\" style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px;\" cellspacing=\"2\" cellpadding=\"0\">\n"
"<tr>\n"
"<td width=\"15\" style=\" vertical-align:top;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt; font-weight:600;\">focalLength: </span></p></td>\n"
"<td>\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\">18.65 </span></p></td></tr>\n"
"<tr>\n"
"<td style=\" vertical-align:top;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt; font-weight:600;\">filmFit: </span></p></td>\n"
"<td>\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\">0 </span></p></td></tr>\n"
"<tr>\n"
"<td style=\" vertical-align:top;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt; font-weight:600;\">horizontalFilmAperture: </span></p></td>\n"
"<td>\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\">0.878 </span></p></td></tr>\n"
"<tr>\n"
"<td style=\" vertical-align:top;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt; font-weight:600;\">overscan: </span></p></td>\n"
"<td>\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\">1.0 </span></p></td></tr>\n"
"<tr>\n"
"<td style=\" vertical-align:top;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt; font-weight:600;\">verticalFilmAperture: </span></p></td>\n"
"<td>\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\">0.585 </span></p></td></tr></table></td></tr>\n"
"<tr>\n"
"<td style=\" vertical-align:top;\">\n"
"<p align=\"right\" style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt; font-weight:600;\">qshot_version: </span></p></td>\n"
"<td>\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\">3.5_alpha28b </span></p></td></tr>\n"
"<tr>\n"
"<td style=\" vertical-align:top;\">\n"
"<p align=\"right\" style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt; font-weight:600;\">width/height: </span></p></td>\n"
"<td>\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\">1536/643 </span></p></td></tr>\n"
"<tr>\n"
"<td style=\" vertical-align:top;\">\n"
"<p align=\"right\" style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt; font-weight:600;\">maya_scene: </span></p></td>\n"
"<td>\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\">N:/kardemommeby/feature/footage/q065.7/anim/q065.7_s056tos065_anim.ma </span></p></td></tr>\n"
"<tr>\n"
"<td style=\" vertical-align:top;\">\n"
"<p align=\"right\" style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt; font-weight:600;\">blast: </span></p></td>\n"
"<td>\n"
"<table border=\"0\" style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px;\" cellspacing=\"2\" cellpadding=\"0\">\n"
"<tr>\n"
"<td width=\"15\" style=\" vertical-align:top;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt; font-weight:600;\">username: </span></p></td>\n"
"<td>\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\">david.beer </span></p></td></tr>\n"
"<tr>\n"
"<td style=\" vertical-align:top;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt; font-weight:600;\">started: </span></p></td>\n"
"<td>\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\">2021-03-24 08:32:18 </span></p></td></tr>\n"
"<tr>\n"
"<td style=\" vertical-align:top;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt; font-weight:600;\">machine: </span></p></td>\n"
"<td>\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\">STASJON115 </span></p></td></tr>\n"
"<tr>\n"
"<td style=\" vertical-align:top;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt; font-weight:600;\">codec: </span></p></td>\n"
"<td>\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\">Photo - JPEG </span></p></td></tr>\n"
"<tr>\n"
"<td style=\" vertical-align:top;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt; font-weight:600;\">time: </span></p></td>\n"
"<td>\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\">25.91 </span></p></td></tr>\n"
"<tr>\n"
"<td style=\" vertical-align:top;\">\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt; font-weight:600;\">quality: </span></p></td>\n"
"<td>\n"
"<p style=\" margin-top:0px; margin-bottom:0px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;\"><span style=\" font-size:8pt;\">100 </span></p></td></tr></table></td></tr></table></body></html>", None))
		self.tabWidget.setTabText(self.tabWidget.indexOf(self.tab_2), _translate("Form", " MetaData  ", None))

from qshot.gui.form.form_widgets import LineEdit

if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	Form = QtGui.QWidget()

	ui = Ui_Form()
	ui.setupUi(Form)
	Form.show()
	sys.exit(app.exec_())

