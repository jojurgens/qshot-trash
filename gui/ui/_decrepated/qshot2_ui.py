# -*- coding: utf-8 -*-

# Form implementation generated from reading ui file 'qshot2.ui'
#
# Created: Fri Aug 10 15:48:16 2012
#      by: qt UI code generator 4.8.3
#
# WARNING! All changes made in this file will be lost!

from qshot.qt import QtCore, QtGui

try:
	utf = QtCore.QString.fromUtf8
except AttributeError:
	utf = lambda s: s

tr = QtGui.QApplication.translate
utf8 = QtGui.QApplication.UnicodeUTF8


class Ui_MainWindow(object):
	def setupUi(self, MainWindow):

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(utf("../../../aiOnline/image/multimedia-icon.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		MainWindow.setWindowIcon(icon)
		self.centralwidget = QtGui.QWidget(MainWindow)

		self.verticalLayout_7 = QtGui.QVBoxLayout(self.centralwidget)

		self.horizontalLayout_5 = QtGui.QHBoxLayout()
		self.horizontalLayout_5.setSpacing(0)

		self.STUPID_BUTTON = QtGui.QPushButton(self.centralwidget)
		self.STUPID_BUTTON.setMaximumSize(QtCore.QSize(14, 16777215))
		self.STUPID_BUTTON.setFlat(True)

		self.horizontalLayout_5.addWidget(self.STUPID_BUTTON)
		self.verticalLayout_7.addLayout(self.horizontalLayout_5)
		self.dirScan_groupBox = QtGui.QGroupBox(self.centralwidget)
		self.dirScan_groupBox.setMaximumSize(QtCore.QSize(16777215, 46))

		self.horizontalLayout_2 = QtGui.QHBoxLayout(self.dirScan_groupBox)
		self.horizontalLayout_2.setContentsMargins(-1, 0, -1, 9)

		self.fileScan_scrollArea = QtGui.QScrollArea(self.dirScan_groupBox)
		self.fileScan_scrollArea.setMaximumSize(QtCore.QSize(16777215, 28))
		self.fileScan_scrollArea.setFrameShape(QtGui.QFrame.NoFrame)
		self.fileScan_scrollArea.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.fileScan_scrollArea.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.fileScan_scrollArea.setWidgetResizable(True)

		self.scrollAreaWidgetContents_4 = QtGui.QWidget()
		self.scrollAreaWidgetContents_4.setGeometry(QtCore.QRect(0, 0, 872, 23))

		self.horizontalLayout = QtGui.QHBoxLayout(self.scrollAreaWidgetContents_4)
		self.horizontalLayout.setSpacing(5)
		self.horizontalLayout.setContentsMargins(5, 0, 0, 0)

		self.dirScan_high = QtGui.QCheckBox(self.scrollAreaWidgetContents_4)

		self.horizontalLayout.addWidget(self.dirScan_high)
		self.dirScan_low = QtGui.QCheckBox(self.scrollAreaWidgetContents_4)
		self.dirScan_low.setChecked(True)

		self.horizontalLayout.addWidget(self.dirScan_low)
		self.filScan_movie = QtGui.QCheckBox(self.scrollAreaWidgetContents_4)

		self.horizontalLayout.addWidget(self.filScan_movie)
		self.line = QtGui.QFrame(self.scrollAreaWidgetContents_4)
		self.line.setFrameShape(QtGui.QFrame.VLine)
		self.line.setFrameShadow(QtGui.QFrame.Sunken)

		self.horizontalLayout.addWidget(self.line)
		self.label_2 = QtGui.QLabel(self.scrollAreaWidgetContents_4)

		self.horizontalLayout.addWidget(self.label_2)
		self.dirScan_treshold = QtGui.QSpinBox(self.scrollAreaWidgetContents_4)
		self.dirScan_treshold.setButtonSymbols(QtGui.QAbstractSpinBox.NoButtons)
		self.dirScan_treshold.setMinimum(1)
		self.dirScan_treshold.setProperty(utf("value"), 5)

		self.horizontalLayout.addWidget(self.dirScan_treshold)
		spacerItem = QtGui.QSpacerItem(110, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem)
		self.dirScan_stop = QtGui.QPushButton(self.scrollAreaWidgetContents_4)

		self.horizontalLayout.addWidget(self.dirScan_stop)
		self.dirScan_refresh = QtGui.QPushButton(self.scrollAreaWidgetContents_4)

		self.horizontalLayout.addWidget(self.dirScan_refresh)
		self.dirScan_clear = QtGui.QPushButton(self.scrollAreaWidgetContents_4)

		self.horizontalLayout.addWidget(self.dirScan_clear)
		self.fileScan_scrollArea.setWidget(self.scrollAreaWidgetContents_4)
		self.horizontalLayout_2.addWidget(self.fileScan_scrollArea)
		self.verticalLayout_7.addWidget(self.dirScan_groupBox)
		MainWindow.setCentralWidget(self.centralwidget)
		self.statusbar = QtGui.QStatusBar(MainWindow)

		MainWindow.setStatusBar(self.statusbar)
		self.menubar = QtGui.QMenuBar(MainWindow)
		self.menubar.setGeometry(QtCore.QRect(0, 0, 910, 22))

		self.menuPlayback = QtGui.QMenu(self.menubar)
		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(utf("S:/pipeline/qScripts/qScripts_jj/qscripts/packages/gui/resources/fileicons/drive_network_dark.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.menuPlayback.setIcon(icon1)

		MainWindow.setMenuBar(self.menubar)
		self.action_playback_server = QtGui.QAction(MainWindow)
		self.action_playback_server.setCheckable(True)
		self.action_playback_server.setChecked(False)
		self.action_playback_server.setIcon(icon1)

		self.action_playback_local = QtGui.QAction(MainWindow)
		self.action_playback_local.setCheckable(True)
		icon2 = QtGui.QIcon()
		icon2.addPixmap(QtGui.QPixmap(utf("S:/pipeline/qScripts/qScripts_jj/qscripts/packages/gui/resources/fileicons/drive_system_dark.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.action_playback_local.setIcon(icon2)

		self.action_playback_sync_all = QtGui.QAction(MainWindow)
		self.action_playback_sync_all.setEnabled(True)
		icon3 = QtGui.QIcon()
		icon3.addPixmap(QtGui.QPixmap(utf("S:/pipeline/qScripts/qScripts_jj/qscripts/packages/gui/resources/icons/actions/sync.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.action_playback_sync_all.setIcon(icon3)

		self.action_playback_sync_seq = QtGui.QAction(MainWindow)
		self.action_playback_sync_seq.setEnabled(True)
		self.action_playback_sync_seq.setIcon(icon3)

		self.action_check_renders_all = QtGui.QAction(MainWindow)
		icon4 = QtGui.QIcon()
		icon4.addPixmap(QtGui.QPixmap(utf("S:/pipeline/qScripts/qScripts_jj/qscripts/packages/gui/resources/icons/firebug_16.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		self.action_check_renders_all.setIcon(icon4)

		self.action_check_renders_seq = QtGui.QAction(MainWindow)
		self.action_check_renders_seq.setIcon(icon4)

		self.menuPlayback.addAction(self.action_playback_server)
		self.menuPlayback.addAction(self.action_playback_local)
		self.menuPlayback.addSeparator()
		self.menuPlayback.addAction(self.action_check_renders_all)
		self.menuPlayback.addAction(self.action_check_renders_seq)
		self.menuPlayback.addSeparator()
		self.menuPlayback.addAction(self.action_playback_sync_all)
		self.menuPlayback.addAction(self.action_playback_sync_seq)
		self.menubar.addAction(self.menuPlayback.menuAction())

		self.retranslateUi(MainWindow)
		QtCore.QObject.connect(self.action_playback_local, QtCore.SIGNAL(utf("toggled(bool)")), self.action_playback_server.toggle)
		QtCore.QMetaObject.connectSlotsByName(MainWindow)

	def retranslateUi(self, MainWindow):
		MainWindow.setWindowTitle(tr("MainWindow", "Tree Model/View", None, utf8))
		self.STUPID_BUTTON.setText(tr("MainWindow", "<", None, utf8))
		self.dirScan_groupBox.setTitle(tr("MainWindow", "Folder Scan", None, utf8))
		self.dirScan_high.setToolTip(tr("MainWindow", "Find exr/dpx image sequences", None, utf8))
		self.dirScan_high.setStatusTip(tr("MainWindow", "Find exr/dpx image sequences", None, utf8))
		self.dirScan_high.setText(tr("MainWindow", "High", None, utf8))
		self.dirScan_low.setToolTip(tr("MainWindow", "Find jpg, png, tga, tif image sequences", None, utf8))
		self.dirScan_low.setStatusTip(tr("MainWindow", "Find jpg, png, tga, tif image sequences", None, utf8))
		self.dirScan_low.setText(tr("MainWindow", "Low", None, utf8))
		self.filScan_movie.setToolTip(tr("MainWindow", "Find mov and mp4", None, utf8))
		self.filScan_movie.setStatusTip(tr("MainWindow", "Find mov and mp4", None, utf8))
		self.filScan_movie.setText(tr("MainWindow", "Video", None, utf8))
		self.label_2.setToolTip(tr("MainWindow", "Minimum length of image sequence", None, utf8))
		self.label_2.setStatusTip(tr("MainWindow", "Minimum length of image sequence", None, utf8))
		self.label_2.setText(tr("MainWindow", "Treshold", None, utf8))
		self.dirScan_treshold.setToolTip(tr("MainWindow", "Minimum length of image sequence", None, utf8))
		self.dirScan_treshold.setStatusTip(tr("MainWindow", "Minimum length of image sequence", None, utf8))
		self.dirScan_stop.setToolTip(tr("MainWindow", "Stop scanning", None, utf8))
		self.dirScan_stop.setStatusTip(tr("MainWindow", "Stop scanning", None, utf8))
		self.dirScan_stop.setText(tr("MainWindow", "Stop", None, utf8))
		self.dirScan_refresh.setToolTip(tr("MainWindow", "Rescan folders", None, utf8))
		self.dirScan_refresh.setStatusTip(tr("MainWindow", "Rescan folders", None, utf8))
		self.dirScan_refresh.setText(tr("MainWindow", "Refresh", None, utf8))
		self.dirScan_clear.setToolTip(tr("MainWindow", "Clear list", None, utf8))
		self.dirScan_clear.setStatusTip(tr("MainWindow", "Clear list", None, utf8))
		self.dirScan_clear.setText(tr("MainWindow", "Clear", None, utf8))
		self.menuPlayback.setTitle(tr("MainWindow", "Playback", None, utf8))
		self.action_playback_server.setText(tr("MainWindow", "Play Footage from Server", None, utf8))
		self.action_playback_local.setText(tr("MainWindow", "Play Footage from Local Mirror", None, utf8))
		self.action_playback_sync_all.setText(tr("MainWindow", "Sync All Footage to Local", None, utf8))
		self.action_playback_sync_seq.setText(tr("MainWindow", "Sync Current Seq to Local", None, utf8))
		self.action_check_renders_all.setText(tr("MainWindow", "Check Renders (all)", None, utf8))
		self.action_check_renders_seq.setText(tr("MainWindow", "Check Renders (currents seq)", None, utf8))


if __name__ == "__main__":
	import sys
	app = QtGui.QApplication(sys.argv)
	app.setStyle("Plastique")
	MainWindow = QtGui.QMainWindow()
	ui = Ui_MainWindow()
	ui.setupUi(MainWindow)
	MainWindow.show()
	sys.exit(app.exec_())

