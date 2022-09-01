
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

class Ui_MainWindow(object):

	def __getitem__(self, key):
		return self.__dict__[key]

	def setupUi(self, MainWindow):
		MainWindow.setObjectName(_fromUtf8("MainWindow"))
		MainWindow.setContextMenuPolicy(QtCore.Qt.DefaultContextMenu)

		self.centralwidget = QtGui.QWidget(MainWindow)
		self.centralwidget.setObjectName(_fromUtf8("centralwidget"))

		self.horizontalLayout_9 = QtGui.QHBoxLayout(self.centralwidget)
		self.horizontalLayout_9.setObjectName(_fromUtf8("horizontalLayout_9"))

		self.verticalLayout_9 = QtGui.QVBoxLayout()
		self.verticalLayout_9.setObjectName(_fromUtf8("verticalLayout_9"))

		self.view_parentFrame = QtGui.QFrame(self.centralwidget)
		self.view_parentFrame.setFrameShape(QtGui.QFrame.StyledPanel)
		self.view_parentFrame.setFrameShadow(QtGui.QFrame.Plain)
		self.view_parentFrame.setObjectName(_fromUtf8("view_parentFrame"))

		self.verticalLayout_6 = QtGui.QVBoxLayout(self.view_parentFrame)
		self.verticalLayout_6.setContentsMargins(-1, 5, -1, -1)
		self.verticalLayout_6.setSpacing(0)
		self.verticalLayout_6.setObjectName(_fromUtf8("verticalLayout_6"))
		self.verticalLayout_9.addWidget(self.view_parentFrame)

		self.groupBox_scan_folders_options = QtGui.QGroupBox(self.centralwidget)
		self.groupBox_scan_folders_options.setMinimumSize(QtCore.QSize(0, 80))
		self.groupBox_scan_folders_options.setMaximumSize(QtCore.QSize(16777215, 227))
		self.groupBox_scan_folders_options.setObjectName(_fromUtf8("groupBox_scan_folders_options"))

		self.verticalLayout_11 = QtGui.QVBoxLayout(self.groupBox_scan_folders_options)
		self.verticalLayout_11.setObjectName(_fromUtf8("verticalLayout_11"))

		self.horizontalLayout_6 = QtGui.QHBoxLayout()
		self.horizontalLayout_6.setObjectName(_fromUtf8("horizontalLayout_6"))

		self.f_scan_all = QtGui.QRadioButton(self.groupBox_scan_folders_options)
		self.f_scan_all.setChecked(False)
		self.f_scan_all.setObjectName(_fromUtf8("f_scan_all"))
		self.horizontalLayout_6.addWidget(self.f_scan_all)

		self.f_use_proxy = QtGui.QRadioButton(self.groupBox_scan_folders_options)
		self.f_use_proxy.setChecked(True)
		self.f_use_proxy.setObjectName(_fromUtf8("f_use_proxy"))
		self.horizontalLayout_6.addWidget(self.f_use_proxy)

		self.f_scan_fullres = QtGui.QRadioButton(self.groupBox_scan_folders_options)
		self.f_scan_fullres.setObjectName(_fromUtf8("f_scan_fullres"))
		self.horizontalLayout_6.addWidget(self.f_scan_fullres)

		self.f_scan_proxy = QtGui.QRadioButton(self.groupBox_scan_folders_options)
		self.f_scan_proxy.setChecked(False)
		self.f_scan_proxy.setObjectName(_fromUtf8("f_scan_proxy"))
		self.horizontalLayout_6.addWidget(self.f_scan_proxy)

		self.f_scan_movies = QtGui.QCheckBox(self.groupBox_scan_folders_options)
		self.f_scan_movies.setChecked(True)
		self.f_scan_movies.setObjectName(_fromUtf8("f_scan_movies"))
		self.horizontalLayout_6.addWidget(self.f_scan_movies)

		spacerItem = QtGui.QSpacerItem(13, 20, QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_6.addItem(spacerItem)

		self.label_8 = QtGui.QLabel(self.groupBox_scan_folders_options)
		self.label_8.setObjectName(_fromUtf8("label_8"))
		self.horizontalLayout_6.addWidget(self.label_8)

		self.f_minimum_length = QtGui.QSpinBox(self.groupBox_scan_folders_options)
		self.f_minimum_length.setMaximumSize(QtCore.QSize(45, 16777215))
		self.f_minimum_length.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.f_minimum_length.setMinimum(2)
		self.f_minimum_length.setMaximum(99999999)
		self.f_minimum_length.setProperty("value", 24)
		self.f_minimum_length.setObjectName(_fromUtf8("f_minimum_length"))
		self.horizontalLayout_6.addWidget(self.f_minimum_length)

		spacerItem1 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_6.addItem(spacerItem1)

		self.button_clear = QtGui.QPushButton(self.groupBox_scan_folders_options)
		self.button_clear.setMinimumSize(QtCore.QSize(0, 0))
		self.button_clear.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.button_clear.setObjectName(_fromUtf8("button_clear"))
		self.horizontalLayout_6.addWidget(self.button_clear)

		self.button_refresh = QtGui.QPushButton(self.groupBox_scan_folders_options)
		self.button_refresh.setObjectName(_fromUtf8("button_refresh"))
		self.horizontalLayout_6.addWidget(self.button_refresh)
		self.verticalLayout_11.addLayout(self.horizontalLayout_6)
		self.verticalLayout_9.addWidget(self.groupBox_scan_folders_options)
		self.horizontalLayout_9.addLayout(self.verticalLayout_9)

		self.verticalLayout_12 = QtGui.QVBoxLayout()
		self.verticalLayout_12.setObjectName(_fromUtf8("verticalLayout_12"))

		self.scrollArea = QtGui.QScrollArea(self.centralwidget)
		self.scrollArea.setMinimumSize(QtCore.QSize(294, 0))
		self.scrollArea.setMaximumSize(QtCore.QSize(294, 16777215))
		self.scrollArea.setFrameShape(QtGui.QFrame.NoFrame)
		self.scrollArea.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.scrollArea.setWidgetResizable(True)
		self.scrollArea.setObjectName(_fromUtf8("scrollArea"))

		self.scrollAreaWidgetContents = QtGui.QWidget()
		self.scrollAreaWidgetContents.setGeometry(QtCore.QRect(0, 0, 294, 625))
		self.scrollAreaWidgetContents.setObjectName(_fromUtf8("scrollAreaWidgetContents"))

		self.verticalLayout_10 = QtGui.QVBoxLayout(self.scrollAreaWidgetContents)
		self.verticalLayout_10.setMargin(0)
		self.verticalLayout_10.setObjectName(_fromUtf8("verticalLayout_10"))

		self.frame = QtGui.QFrame(self.scrollAreaWidgetContents)
		self.frame.setMaximumSize(QtCore.QSize(16777215, 75))
		self.frame.setFrameShape(QtGui.QFrame.NoFrame)
		self.frame.setFrameShadow(QtGui.QFrame.Raised)
		self.frame.setObjectName(_fromUtf8("frame"))

		self.verticalLayout_4 = QtGui.QVBoxLayout(self.frame)
		self.verticalLayout_4.setObjectName(_fromUtf8("verticalLayout_4"))

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(_fromUtf8("horizontalLayout_2"))
		self.verticalLayout_4.addLayout(self.horizontalLayout_2)

		self.horizontalLayout_10 = QtGui.QHBoxLayout()
		self.horizontalLayout_10.setObjectName(_fromUtf8("horizontalLayout_10"))

		spacerItem2 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_10.addItem(spacerItem2)

		self.label = QtGui.QLabel(self.frame)
		self.label.setStyleSheet(_fromUtf8("color: rgb(176, 176, 176);"))
		self.label.setObjectName(_fromUtf8("label"))
		self.horizontalLayout_10.addWidget(self.label)
		self.verticalLayout_4.addLayout(self.horizontalLayout_10)
		self.verticalLayout_10.addWidget(self.frame)

		spacerItem3 = QtGui.QSpacerItem(20, 0, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_10.addItem(spacerItem3)

		self.groupBox_outputSeqShot = QtGui.QGroupBox(self.scrollAreaWidgetContents)

		sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Preferred, QtGui.QSizePolicy.Fixed)
		sizePolicy.setHorizontalStretch(0)
		sizePolicy.setVerticalStretch(0)
		sizePolicy.setHeightForWidth(self.groupBox_outputSeqShot.sizePolicy().hasHeightForWidth())
		self.groupBox_outputSeqShot.setSizePolicy(sizePolicy)
		self.groupBox_outputSeqShot.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.groupBox_outputSeqShot.setObjectName(_fromUtf8("groupBox_outputSeqShot"))

		self.horizontalLayout_12 = QtGui.QHBoxLayout(self.groupBox_outputSeqShot)
		self.horizontalLayout_12.setObjectName(_fromUtf8("horizontalLayout_12"))

		self.f_individual_files = QtGui.QRadioButton(self.groupBox_outputSeqShot)
		self.f_individual_files.setChecked(True)
		self.f_individual_files.setObjectName(_fromUtf8("f_individual_files"))

		self.buttonGroup_2 = QtGui.QButtonGroup(MainWindow)
		self.buttonGroup_2.setObjectName(_fromUtf8("buttonGroup_2"))
		self.buttonGroup_2.addButton(self.f_individual_files)
		self.horizontalLayout_12.addWidget(self.f_individual_files)

		self.f_single_file = QtGui.QRadioButton(self.groupBox_outputSeqShot)
		self.f_single_file.setChecked(False)
		self.f_single_file.setObjectName(_fromUtf8("f_single_file"))
		self.buttonGroup_2.addButton(self.f_single_file)
		self.horizontalLayout_12.addWidget(self.f_single_file)

		spacerItem4 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_12.addItem(spacerItem4)
		self.verticalLayout_10.addWidget(self.groupBox_outputSeqShot)

		self.groupBox_outputWhere = QtGui.QGroupBox(self.scrollAreaWidgetContents)

		sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Preferred, QtGui.QSizePolicy.Preferred)
		sizePolicy.setHorizontalStretch(0)
		sizePolicy.setVerticalStretch(0)
		sizePolicy.setHeightForWidth(self.groupBox_outputWhere.sizePolicy().hasHeightForWidth())
		self.groupBox_outputWhere.setSizePolicy(sizePolicy)
		self.groupBox_outputWhere.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.groupBox_outputWhere.setObjectName(_fromUtf8("groupBox_outputWhere"))

		self.verticalLayout_2 = QtGui.QVBoxLayout(self.groupBox_outputWhere)
		self.verticalLayout_2.setObjectName(_fromUtf8("verticalLayout_2"))

		self.horizontalLayout_13 = QtGui.QHBoxLayout()
		self.horizontalLayout_13.setObjectName(_fromUtf8("horizontalLayout_13"))

		self.verticalLayout_7 = QtGui.QVBoxLayout()
		self.verticalLayout_7.setObjectName(_fromUtf8("verticalLayout_7"))

		self.f_output_default = QtGui.QRadioButton(self.groupBox_outputWhere)
		self.f_output_default.setMinimumSize(QtCore.QSize(108, 0))
		self.f_output_default.setChecked(True)
		self.f_output_default.setObjectName(_fromUtf8("f_output_default"))
		self.verticalLayout_7.addWidget(self.f_output_default)

		self.f_output_dailies = QtGui.QRadioButton(self.groupBox_outputWhere)
		self.f_output_dailies.setObjectName(_fromUtf8("f_output_dailies"))
		self.verticalLayout_7.addWidget(self.f_output_dailies)

		self.f_output_custom = QtGui.QRadioButton(self.groupBox_outputWhere)
		self.f_output_custom.setEnabled(True)
		self.f_output_custom.setObjectName(_fromUtf8("f_output_custom"))
		self.verticalLayout_7.addWidget(self.f_output_custom)

		self.label_3 = QtGui.QLabel(self.groupBox_outputWhere)
		self.label_3.setEnabled(True)
		self.label_3.setMinimumSize(QtCore.QSize(103, 0))
		self.label_3.setMaximumSize(QtCore.QSize(120, 16777215))
		self.label_3.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_3.setObjectName(_fromUtf8("label_3"))
		self.verticalLayout_7.addWidget(self.label_3)

		self.label_4 = QtGui.QLabel(self.groupBox_outputWhere)
		self.label_4.setEnabled(True)
		self.label_4.setMinimumSize(QtCore.QSize(103, 0))
		self.label_4.setMaximumSize(QtCore.QSize(120, 16777215))
		self.label_4.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_4.setObjectName(_fromUtf8("label_4"))
		self.verticalLayout_7.addWidget(self.label_4)
		self.horizontalLayout_13.addLayout(self.verticalLayout_7)

		self.verticalLayout_8 = QtGui.QVBoxLayout()
		self.verticalLayout_8.setObjectName(_fromUtf8("verticalLayout_8"))

		self.f_output_same = QtGui.QRadioButton(self.groupBox_outputWhere)
		self.f_output_same.setMinimumSize(QtCore.QSize(108, 0))
		self.f_output_same.setObjectName(_fromUtf8("f_output_same"))
		self.verticalLayout_8.addWidget(self.f_output_same)

		self.f_output_parent = QtGui.QRadioButton(self.groupBox_outputWhere)
		self.f_output_parent.setObjectName(_fromUtf8("f_output_parent"))
		self.verticalLayout_8.addWidget(self.f_output_parent)

		self.f_output_common = QtGui.QRadioButton(self.groupBox_outputWhere)
		self.f_output_common.setMinimumSize(QtCore.QSize(108, 0))
		self.f_output_common.setObjectName(_fromUtf8("f_output_common"))
		self.verticalLayout_8.addWidget(self.f_output_common)

		self.f_prefix = QtGui.QLineEdit(self.groupBox_outputWhere)
		self.f_prefix.setEnabled(True)
		self.f_prefix.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.f_prefix.setObjectName(_fromUtf8("f_prefix"))
		self.verticalLayout_8.addWidget(self.f_prefix)

		self.f_subdir = QtGui.QLineEdit(self.groupBox_outputWhere)
		self.f_subdir.setEnabled(True)
		self.f_subdir.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.f_subdir.setObjectName(_fromUtf8("f_subdir"))
		self.verticalLayout_8.addWidget(self.f_subdir)
		self.horizontalLayout_13.addLayout(self.verticalLayout_8)
		self.verticalLayout_2.addLayout(self.horizontalLayout_13)

		self.f_prefix_parentdir = QtGui.QCheckBox(self.groupBox_outputWhere)
		self.f_prefix_parentdir.setObjectName(_fromUtf8("f_prefix_parentdir"))
		self.verticalLayout_2.addWidget(self.f_prefix_parentdir)

		self.widget_outputDir = QtGui.QWidget(self.groupBox_outputWhere)
		self.widget_outputDir.setEnabled(False)
		self.widget_outputDir.setObjectName(_fromUtf8("widget_outputDir"))

		self.verticalLayout_15 = QtGui.QVBoxLayout(self.widget_outputDir)
		self.verticalLayout_15.setContentsMargins(0, 9, 0, -1)
		self.verticalLayout_15.setObjectName(_fromUtf8("verticalLayout_15"))

		self.label_12 = QtGui.QLabel(self.widget_outputDir)
		self.label_12.setObjectName(_fromUtf8("label_12"))
		self.verticalLayout_15.addWidget(self.label_12)
		self.verticalLayout_2.addWidget(self.widget_outputDir)

		self.groupBox_sequenceOutput = QtGui.QGroupBox(self.groupBox_outputWhere)
		self.groupBox_sequenceOutput.setEnabled(False)
		self.groupBox_sequenceOutput.setMinimumSize(QtCore.QSize(0, 0))
		self.groupBox_sequenceOutput.setObjectName(_fromUtf8("groupBox_sequenceOutput"))

		self.verticalLayout_13 = QtGui.QVBoxLayout(self.groupBox_sequenceOutput)
		self.verticalLayout_13.setObjectName(_fromUtf8("verticalLayout_13"))

		self.label_2 = QtGui.QLabel(self.groupBox_sequenceOutput)
		self.label_2.setObjectName(_fromUtf8("label_2"))
		self.verticalLayout_13.addWidget(self.label_2)

		self.sequence_pathWidget_daddy = QtGui.QWidget(self.groupBox_sequenceOutput)
		self.sequence_pathWidget_daddy.setObjectName(_fromUtf8("sequence_pathWidget_daddy"))
		self.verticalLayout_13.addWidget(self.sequence_pathWidget_daddy)

		self.label_6 = QtGui.QLabel(self.groupBox_sequenceOutput)
		self.label_6.setObjectName(_fromUtf8("label_6"))
		self.verticalLayout_13.addWidget(self.label_6)

		self.horizontalLayout_11 = QtGui.QHBoxLayout()
		self.horizontalLayout_11.setObjectName(_fromUtf8("horizontalLayout_11"))

		self.f_sequence_filename = QtGui.QLineEdit(self.groupBox_sequenceOutput)
		self.f_sequence_filename.setEnabled(False)
		self.f_sequence_filename.setObjectName(_fromUtf8("f_sequence_filename"))
		self.horizontalLayout_11.addWidget(self.f_sequence_filename)

		self.sequence_refresh = QtGui.QPushButton(self.groupBox_sequenceOutput)
		self.sequence_refresh.setObjectName(_fromUtf8("sequence_refresh"))
		self.horizontalLayout_11.addWidget(self.sequence_refresh)
		self.verticalLayout_13.addLayout(self.horizontalLayout_11)
		self.verticalLayout_2.addWidget(self.groupBox_sequenceOutput)
		self.verticalLayout_10.addWidget(self.groupBox_outputWhere)

		self.horizontalLayout_14 = QtGui.QHBoxLayout()
		self.horizontalLayout_14.setObjectName(_fromUtf8("horizontalLayout_14"))

		self.groupBox_movieSettings = QtGui.QGroupBox(self.scrollAreaWidgetContents)
		self.groupBox_movieSettings.setEnabled(True)
		self.groupBox_movieSettings.setMinimumSize(QtCore.QSize(1, 153))
		self.groupBox_movieSettings.setMaximumSize(QtCore.QSize(16777215, 16777215))
		self.groupBox_movieSettings.setObjectName(_fromUtf8("groupBox_movieSettings"))

		self.verticalLayout_17 = QtGui.QVBoxLayout(self.groupBox_movieSettings)
		self.verticalLayout_17.setObjectName(_fromUtf8("verticalLayout_17"))

		self.horizontalLayout_21 = QtGui.QHBoxLayout()
		self.horizontalLayout_21.setObjectName(_fromUtf8("horizontalLayout_21"))

		self.label_15 = QtGui.QLabel(self.groupBox_movieSettings)
		self.label_15.setObjectName(_fromUtf8("label_15"))
		self.horizontalLayout_21.addWidget(self.label_15)

		self.f_export_movie = QtGui.QRadioButton(self.groupBox_movieSettings)
		self.f_export_movie.setChecked(True)
		self.f_export_movie.setObjectName(_fromUtf8("f_export_movie"))
		self.horizontalLayout_21.addWidget(self.f_export_movie)

		self.f_export_imseq = QtGui.QRadioButton(self.groupBox_movieSettings)
		self.f_export_imseq.setEnabled(False)
		self.f_export_imseq.setObjectName(_fromUtf8("f_export_imseq"))
		self.horizontalLayout_21.addWidget(self.f_export_imseq)

		self.f_image_format = QtGui.QComboBox(self.groupBox_movieSettings)
		self.f_image_format.setEnabled(False)
		self.f_image_format.setEditable(False)
		self.f_image_format.setObjectName(_fromUtf8("f_image_format"))
		self.f_image_format.addItem(_fromUtf8(""))
		self.f_image_format.addItem(_fromUtf8(""))
		self.f_image_format.addItem(_fromUtf8(""))
		self.f_image_format.addItem(_fromUtf8(""))
		self.f_image_format.addItem(_fromUtf8(""))
		self.horizontalLayout_21.addWidget(self.f_image_format)
		self.verticalLayout_17.addLayout(self.horizontalLayout_21)

		self.line = QtGui.QFrame(self.groupBox_movieSettings)
		self.line.setFrameShape(QtGui.QFrame.HLine)
		self.line.setFrameShadow(QtGui.QFrame.Sunken)
		self.line.setObjectName(_fromUtf8("line"))
		self.verticalLayout_17.addWidget(self.line)

		self.horizontalLayout_16 = QtGui.QHBoxLayout()
		self.horizontalLayout_16.setObjectName(_fromUtf8("horizontalLayout_16"))

		self.verticalLayout = QtGui.QVBoxLayout()
		self.verticalLayout.setObjectName(_fromUtf8("verticalLayout"))

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(_fromUtf8("horizontalLayout_3"))

		self.label_9 = QtGui.QLabel(self.groupBox_movieSettings)
		self.label_9.setEnabled(True)
		self.label_9.setMinimumSize(QtCore.QSize(40, 0))
		self.label_9.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_9.setObjectName(_fromUtf8("label_9"))
		self.horizontalLayout_3.addWidget(self.label_9)

		self.f_rv_outfps = QtGui.QSpinBox(self.groupBox_movieSettings)
		self.f_rv_outfps.setEnabled(True)
		self.f_rv_outfps.setMinimumSize(QtCore.QSize(80, 0))
		self.f_rv_outfps.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.f_rv_outfps.setMinimum(24)
		self.f_rv_outfps.setMaximum(30)
		self.f_rv_outfps.setProperty("value", 24)
		self.f_rv_outfps.setObjectName(_fromUtf8("f_rv_outfps"))
		self.horizontalLayout_3.addWidget(self.f_rv_outfps)
		self.verticalLayout.addLayout(self.horizontalLayout_3)

		self.horizontalLayout_4 = QtGui.QHBoxLayout()
		self.horizontalLayout_4.setObjectName(_fromUtf8("horizontalLayout_4"))

		self.label_10 = QtGui.QLabel(self.groupBox_movieSettings)
		self.label_10.setEnabled(True)
		self.label_10.setMinimumSize(QtCore.QSize(40, 0))
		self.label_10.setWhatsThis(_fromUtf8(""))
		self.label_10.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_10.setObjectName(_fromUtf8("label_10"))
		self.horizontalLayout_4.addWidget(self.label_10)

		self.f_rv_quality = QtGui.QDoubleSpinBox(self.groupBox_movieSettings)
		self.f_rv_quality.setEnabled(True)
		self.f_rv_quality.setMinimumSize(QtCore.QSize(80, 0))
		self.f_rv_quality.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.f_rv_quality.setDecimals(1)
		self.f_rv_quality.setMinimum(0.8)
		self.f_rv_quality.setMaximum(1.0)
		self.f_rv_quality.setSingleStep(0.1)
		self.f_rv_quality.setProperty("value", 0.8)
		self.f_rv_quality.setObjectName(_fromUtf8("f_rv_quality"))
		self.horizontalLayout_4.addWidget(self.f_rv_quality)
		self.verticalLayout.addLayout(self.horizontalLayout_4)

		self.horizontalLayout_7 = QtGui.QHBoxLayout()
		self.horizontalLayout_7.setObjectName(_fromUtf8("horizontalLayout_7"))

		self.label_7 = QtGui.QLabel(self.groupBox_movieSettings)
		self.label_7.setEnabled(True)
		self.label_7.setMinimumSize(QtCore.QSize(40, 0))
		self.label_7.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_7.setObjectName(_fromUtf8("label_7"))
		self.horizontalLayout_7.addWidget(self.label_7)

		self.f_rv_outgamma = QtGui.QDoubleSpinBox(self.groupBox_movieSettings)
		self.f_rv_outgamma.setEnabled(True)
		self.f_rv_outgamma.setMinimumSize(QtCore.QSize(80, 0))
		self.f_rv_outgamma.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.f_rv_outgamma.setDecimals(1)
		self.f_rv_outgamma.setMinimum(0.1)
		self.f_rv_outgamma.setMaximum(3.0)
		self.f_rv_outgamma.setSingleStep(0.1)
		self.f_rv_outgamma.setProperty("value", 0.8)
		self.f_rv_outgamma.setObjectName(_fromUtf8("f_rv_outgamma"))
		self.horizontalLayout_7.addWidget(self.f_rv_outgamma)
		self.verticalLayout.addLayout(self.horizontalLayout_7)
		self.horizontalLayout_16.addLayout(self.verticalLayout)

		self.verticalLayout_3 = QtGui.QVBoxLayout()
		self.verticalLayout_3.setObjectName(_fromUtf8("verticalLayout_3"))

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(_fromUtf8("horizontalLayout"))

		self.label_5 = QtGui.QLabel(self.groupBox_movieSettings)
		self.label_5.setEnabled(True)
		self.label_5.setMinimumSize(QtCore.QSize(42, 0))
		self.label_5.setMaximumSize(QtCore.QSize(20, 16777215))
		self.label_5.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_5.setObjectName(_fromUtf8("label_5"))
		self.horizontalLayout.addWidget(self.label_5)

		self.f_rv_max_size = QtGui.QComboBox(self.groupBox_movieSettings)
		self.f_rv_max_size.setEnabled(True)
		self.f_rv_max_size.setMinimumSize(QtCore.QSize(0, 0))
		self.f_rv_max_size.setObjectName(_fromUtf8("f_rv_max_size"))
		self.f_rv_max_size.addItem(_fromUtf8(""))
		self.f_rv_max_size.addItem(_fromUtf8(""))
		self.f_rv_max_size.addItem(_fromUtf8(""))
		self.f_rv_max_size.addItem(_fromUtf8(""))
		self.f_rv_max_size.setItemText(3, _fromUtf8(""))
		self.horizontalLayout.addWidget(self.f_rv_max_size)
		self.verticalLayout_3.addLayout(self.horizontalLayout)

		self.horizontalLayout_5 = QtGui.QHBoxLayout()
		self.horizontalLayout_5.setObjectName(_fromUtf8("horizontalLayout_5"))

		self.label_11 = QtGui.QLabel(self.groupBox_movieSettings)
		self.label_11.setEnabled(True)
		self.label_11.setMinimumSize(QtCore.QSize(0, 0))
		self.label_11.setWhatsThis(_fromUtf8(""))
		self.label_11.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label_11.setObjectName(_fromUtf8("label_11"))
		self.horizontalLayout_5.addWidget(self.label_11)

		self.f_rv_rthreads = QtGui.QSpinBox(self.groupBox_movieSettings)
		self.f_rv_rthreads.setEnabled(True)
		self.f_rv_rthreads.setMinimumSize(QtCore.QSize(84, 0))
		self.f_rv_rthreads.setWhatsThis(_fromUtf8(""))
		self.f_rv_rthreads.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.f_rv_rthreads.setMinimum(1)
		self.f_rv_rthreads.setProperty("value", 8)
		self.f_rv_rthreads.setObjectName(_fromUtf8("f_rv_rthreads"))
		self.horizontalLayout_5.addWidget(self.f_rv_rthreads)
		self.verticalLayout_3.addLayout(self.horizontalLayout_5)

		self.button_restore_rvio_settings = QtGui.QPushButton(self.groupBox_movieSettings)
		self.button_restore_rvio_settings.setEnabled(True)
		self.button_restore_rvio_settings.setObjectName(_fromUtf8("button_restore_rvio_settings"))
		self.verticalLayout_3.addWidget(self.button_restore_rvio_settings)
		self.horizontalLayout_16.addLayout(self.verticalLayout_3)
		self.verticalLayout_17.addLayout(self.horizontalLayout_16)
		self.horizontalLayout_14.addWidget(self.groupBox_movieSettings)
		self.verticalLayout_10.addLayout(self.horizontalLayout_14)
		self.scrollArea.setWidget(self.scrollAreaWidgetContents)
		self.verticalLayout_12.addWidget(self.scrollArea)

		self.groupBox_commands = QtGui.QGroupBox(self.centralwidget)
		self.groupBox_commands.setMaximumSize(QtCore.QSize(300, 666996))
		self.groupBox_commands.setTitle(_fromUtf8(""))
		self.groupBox_commands.setObjectName(_fromUtf8("groupBox_commands"))

		self.verticalLayout_5 = QtGui.QVBoxLayout(self.groupBox_commands)
		self.verticalLayout_5.setObjectName(_fromUtf8("verticalLayout_5"))

		self.horizontalLayout_15 = QtGui.QHBoxLayout()
		self.horizontalLayout_15.setObjectName(_fromUtf8("horizontalLayout_15"))

		spacerItem5 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout_15.addItem(spacerItem5)

		self.f_submit_qube = QtGui.QCheckBox(self.groupBox_commands)
		self.f_submit_qube.setChecked(True)
		self.f_submit_qube.setObjectName(_fromUtf8("f_submit_qube"))
		self.horizontalLayout_15.addWidget(self.f_submit_qube)
		self.verticalLayout_5.addLayout(self.horizontalLayout_15)

		self.horizontalLayout_8 = QtGui.QHBoxLayout()
		self.horizontalLayout_8.setObjectName(_fromUtf8("horizontalLayout_8"))

		self.button_exportSelected = QtGui.QPushButton(self.groupBox_commands)
		self.button_exportSelected.setMinimumSize(QtCore.QSize(0, 30))
		self.button_exportSelected.setMaximumSize(QtCore.QSize(16777215, 16777215))

		font = QtGui.QFont()
		font.setBold(True)
		font.setWeight(75)
		self.button_exportSelected.setFont(font)
		self.button_exportSelected.setObjectName(_fromUtf8("button_exportSelected"))
		self.horizontalLayout_8.addWidget(self.button_exportSelected)

		self.button_exportAll = QtGui.QPushButton(self.groupBox_commands)
		self.button_exportAll.setMinimumSize(QtCore.QSize(0, 30))
		self.button_exportAll.setMaximumSize(QtCore.QSize(16777215, 16777215))

		font = QtGui.QFont()
		font.setBold(True)
		font.setWeight(75)
		self.button_exportAll.setFont(font)
		self.button_exportAll.setDefault(True)
		self.button_exportAll.setObjectName(_fromUtf8("button_exportAll"))
		self.horizontalLayout_8.addWidget(self.button_exportAll)
		self.verticalLayout_5.addLayout(self.horizontalLayout_8)
		self.verticalLayout_12.addWidget(self.groupBox_commands)
		self.horizontalLayout_9.addLayout(self.verticalLayout_12)
		MainWindow.setCentralWidget(self.centralwidget)

		self.statusbar = QtGui.QStatusBar(MainWindow)
		self.statusbar.setObjectName(_fromUtf8("statusbar"))
		MainWindow.setStatusBar(self.statusbar)

		self.action_settings_restore = QtGui.QAction(MainWindow)
		self.action_settings_restore.setObjectName(_fromUtf8("action_settings_restore"))

		self.retranslateUi(MainWindow)
		self.f_rv_max_size.setCurrentIndex(0)
		QtCore.QObject.connect(self.f_output_default, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.widget_outputDir.setDisabled)
		QtCore.QObject.connect(self.f_output_dailies, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.widget_outputDir.setDisabled)
		QtCore.QObject.connect(self.f_output_custom, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.widget_outputDir.setEnabled)
		QtCore.QObject.connect(self.f_output_same, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.widget_outputDir.setDisabled)
		QtCore.QObject.connect(self.f_output_parent, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.widget_outputDir.setDisabled)
		QtCore.QObject.connect(self.f_output_common, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.widget_outputDir.setDisabled)
		QtCore.QObject.connect(self.f_individual_files, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.groupBox_sequenceOutput.setDisabled)
		QtCore.QObject.connect(self.f_single_file, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.groupBox_sequenceOutput.setEnabled)
		QtCore.QObject.connect(self.f_export_movie, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.f_image_format.setDisabled)
		QtCore.QObject.connect(self.f_export_imseq, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.f_image_format.setEnabled)
		QtCore.QObject.connect(self.f_export_movie, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.f_rv_outfps.setEnabled)
		QtCore.QObject.connect(self.f_export_imseq, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.f_rv_outfps.setDisabled)
		QtCore.QObject.connect(self.f_export_movie, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.label_9.setEnabled)
		QtCore.QObject.connect(self.f_export_movie, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.label_10.setEnabled)
		QtCore.QObject.connect(self.f_export_imseq, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.f_rv_quality.setDisabled)
		QtCore.QObject.connect(self.f_export_imseq, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.f_rv_quality.setDisabled)
		QtCore.QObject.connect(self.f_export_imseq, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.label_10.setDisabled)
		QtCore.QObject.connect(self.f_export_imseq, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.label_9.setDisabled)
		QtCore.QObject.connect(self.f_export_movie, QtCore.SIGNAL(_fromUtf8("clicked(bool)")), self.f_rv_quality.setEnabled)
		QtCore.QMetaObject.connectSlotsByName(MainWindow)
		MainWindow.setTabOrder(self.f_rv_outfps, self.f_rv_quality)
		MainWindow.setTabOrder(self.f_rv_quality, self.f_rv_rthreads)
		MainWindow.setTabOrder(self.f_rv_rthreads, self.f_rv_outgamma)

	def retranslateUi(self, MainWindow):
		MainWindow.setWindowTitle(_translate("MainWindow", "Rvio Export", None))
		self.groupBox_scan_folders_options.setTitle(_translate("MainWindow", "Scan Folders", None))
		self.f_scan_all.setText(_translate("MainWindow", "All", None))
		self.f_use_proxy.setToolTip(_translate("MainWindow", "Use proxy version if both fullres and proxy exist", None))
		self.f_use_proxy.setStatusTip(_translate("MainWindow", "Use proxy version if both fullres and proxy exist", None))
		self.f_use_proxy.setText(_translate("MainWindow", "Merge", None))
		self.f_scan_fullres.setText(_translate("MainWindow", "Exr/Dpx", None))
		self.f_scan_proxy.setText(_translate("MainWindow", "Jpeg/Png", None))
		self.f_scan_movies.setText(_translate("MainWindow", "Movies", None))
		self.label_8.setToolTip(_translate("MainWindow", "Minimum length of detected image sequences", None))
		self.label_8.setStatusTip(_translate("MainWindow", "Minimum length of detected image sequences", None))
		self.label_8.setText(_translate("MainWindow", "Minimum Length:", None))
		self.f_minimum_length.setToolTip(_translate("MainWindow", "Minimum length of detected image sequences", None))
		self.f_minimum_length.setStatusTip(_translate("MainWindow", "Minimum length of detected image sequences", None))
		self.button_clear.setText(_translate("MainWindow", "Clear", None))
		self.button_refresh.setText(_translate("MainWindow", "Refresh", None))
		self.label.setText(_translate("MainWindow", "You can have a good time or a QuickTime", None))
		self.groupBox_outputSeqShot.setTitle(_translate("MainWindow", "Movie", None))
		self.f_individual_files.setToolTip(_translate("MainWindow", "Dance for me, you monkey", None))
		self.f_individual_files.setStatusTip(_translate("MainWindow", "Dance for me, you monkey", None))
		self.f_individual_files.setText(_translate("MainWindow", "Export as Individual Files", None))
		self.f_single_file.setText(_translate("MainWindow", "Export as Single File", None))
		self.groupBox_outputWhere.setTitle(_translate("MainWindow", "Output Paths", None))
		self.f_output_default.setText(_translate("MainWindow", "Project Default", None))
		self.f_output_dailies.setText(_translate("MainWindow", "Dailies Folder", None))
		self.f_output_custom.setText(_translate("MainWindow", "Custom", None))
		self.label_3.setText(_translate("MainWindow", "FileName Prefix", None))
		self.label_4.setText(_translate("MainWindow", "SubFolder", None))
		self.f_output_same.setText(_translate("MainWindow", "Same Folder", None))
		self.f_output_parent.setText(_translate("MainWindow", "Parent Folder", None))
		self.f_output_common.setText(_translate("MainWindow", "Common Parent", None))
		self.f_prefix_parentdir.setText(_translate("MainWindow", "Add Parent Folder\'s Name  to File Name", None))
		self.label_12.setText(_translate("MainWindow", "Custom Output Folder:", None))
		self.groupBox_sequenceOutput.setTitle(_translate("MainWindow", "Sequence Output", None))
		self.label_2.setText(_translate("MainWindow", "Output Folder:", None))
		self.label_6.setText(_translate("MainWindow", "File Name:", None))
		self.sequence_refresh.setText(_translate("MainWindow", "Refresh", None))
		self.groupBox_movieSettings.setTitle(_translate("MainWindow", "Output Settings", None))
		self.label_15.setText(_translate("MainWindow", "Format:", None))
		self.f_export_movie.setText(_translate("MainWindow", "Movie", None))
		self.f_export_imseq.setText(_translate("MainWindow", "Image Sequence", None))
		self.f_image_format.setItemText(0, _translate("MainWindow", "jpeg", None))
		self.f_image_format.setItemText(1, _translate("MainWindow", "png", None))
		self.f_image_format.setItemText(2, _translate("MainWindow", "exr", None))
		self.f_image_format.setItemText(3, _translate("MainWindow", "dpx", None))
		self.f_image_format.setItemText(4, _translate("MainWindow", "tif", None))
		self.label_9.setToolTip(_translate("MainWindow", "Movie frame rate", None))
		self.label_9.setStatusTip(_translate("MainWindow", "Movie frame rate", None))
		self.label_9.setText(_translate("MainWindow", "FPS", None))
		self.f_rv_outfps.setToolTip(_translate("MainWindow", "Movie frame rate", None))
		self.f_rv_outfps.setStatusTip(_translate("MainWindow", "Movie frame rate", None))
		self.label_10.setToolTip(_translate("MainWindow", "Compression quality. Maximum is 1.", None))
		self.label_10.setStatusTip(_translate("MainWindow", "Compression quality. Maximum is 1.", None))
		self.label_10.setText(_translate("MainWindow", "Quality", None))
		self.f_rv_quality.setToolTip(_translate("MainWindow", "Compression Quality.", None))
		self.f_rv_quality.setStatusTip(_translate("MainWindow", "Compression quality. Maximum is 1.", None))
		self.f_rv_quality.setWhatsThis(_translate("MainWindow", "Compression quality. Maximum is 1.", None))
		self.label_7.setToolTip(_translate("MainWindow", "Setting to between 0.8 and 2.2 may make movie look less crappy", None))
		self.label_7.setStatusTip(_translate("MainWindow", "Setting to between 0.8 and 2.2 may make movie look less crappy", None))
		self.label_7.setText(_translate("MainWindow", "Gamma", None))
		self.f_rv_outgamma.setToolTip(_translate("MainWindow", "Setting to between 0.8 and 2.2 may make movie look less crappy", None))
		self.f_rv_outgamma.setStatusTip(_translate("MainWindow", "Setting to between 0.8 and 2.2 may make movie look less crappy", None))
		self.label_5.setText(_translate("MainWindow", "Max Size", None))
		self.f_rv_max_size.setToolTip(_translate("MainWindow", "If image sequence is larger than this setting, the image will be scaled (while preserving aspect ratio) to fit within this limit.  \n"
"1920x1080 is 16:9; while 1920x1200 is 16:10 - equivalent to most 24 inch monitors", None))
		self.f_rv_max_size.setStatusTip(_translate("MainWindow", "If image sequence is larger than this setting, the image will be scaled (while preserving aspect ratio) to fit within this limit", None))
		self.f_rv_max_size.setItemText(0, _translate("MainWindow", "1920x1080", None))
		self.f_rv_max_size.setItemText(1, _translate("MainWindow", "1920x1200", None))
		self.f_rv_max_size.setItemText(2, _translate("MainWindow", "1280x720", None))
		self.label_11.setToolTip(_translate("MainWindow", "Number of CPU cores to use for rendering. Set to one less than what your computer has.", None))
		self.label_11.setStatusTip(_translate("MainWindow", "Number of CPU cores to use for rendering. Set to one less than what your computer has.", None))
		self.label_11.setText(_translate("MainWindow", "Threads", None))
		self.f_rv_rthreads.setToolTip(_translate("MainWindow", "Number of CPU cores to use for rendering. Set to one less than what your computer has.", None))
		self.f_rv_rthreads.setStatusTip(_translate("MainWindow", "Number of CPU cores to use for rendering. Set to one less than what your computer has.", None))
		self.button_restore_rvio_settings.setText(_translate("MainWindow", "Restore Defaults", None))
		self.f_submit_qube.setText(_translate("MainWindow", "Submit to Qube", None))
		self.button_exportSelected.setText(_translate("MainWindow", " Export Selected ", None))
		self.button_exportAll.setText(_translate("MainWindow", "Export All", None))
		self.action_settings_restore.setText(_translate("MainWindow", "Restore Default Settings", None))


if __name__ == "__main__":
	import sys

	app = QtGui.QApplication(sys.argv)

	MainWindow = QtGui.QMainWindow()

	ui = Ui_MainWindow()
	ui.setupUi(MainWindow)
	MainWindow.show()
	sys.exit(app.exec_())

