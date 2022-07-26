from  __future__ import division	
from __future__ import print_function
import os
from qshot.qsix import unicode
from qshot.qsix import map2
TEST_IMAGE = r"C:\qvisten_pipeline\qshot_deploy-dev\shared\splashscreens\qshot_1.6.4b.png"
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons

from PIL import Image, ImageEnhance
from PIL.ImageQt import ImageQt


# qshot.qt.ui.pillow_test.ui - 340e01e3e777ee7c9912f12d10bf3b3f6dd54865
class Ui_Dialog(object):
	def setupUi(self, Dialog):
		Dialog.setObjectName(("Dialog"))
		Dialog.resize(592, 572)

		self.horizontalLayout_4 = QtGui.QHBoxLayout(Dialog)
		self.horizontalLayout_4.setMargin(0)
		self.horizontalLayout_4.setObjectName(("horizontalLayout_4"))

		self.frame = DroppableFrame(Dialog)
		self.frame.setStyleSheet(("b"))
		self.frame.setFrameShape(QtGui.QFrame.StyledPanel)
		self.frame.setFrameShadow(QtGui.QFrame.Raised)
		self.frame.setObjectName(("frame"))

		self.verticalLayout_3 = QtGui.QVBoxLayout(self.frame)
		self.verticalLayout_3.setObjectName(("verticalLayout_3"))

		self.b_720 = QtGui.QPushButton(self.frame)
		self.b_720.setMinimumSize(QtCore.QSize(512, 277))
		self.b_720.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_720.setText((""))
		self.b_720.setIconSize(QtCore.QSize(521, 277))
		self.b_720.setFlat(True)
		self.b_720.setObjectName(("b_720"))
		self.verticalLayout_3.addWidget(self.b_720)

		self.horizontalLayout_2 = QtGui.QHBoxLayout()
		self.horizontalLayout_2.setObjectName(("horizontalLayout_2"))

		self.verticalLayout = QtGui.QVBoxLayout()
		self.verticalLayout.setContentsMargins(-1, 0, -1, -1)
		self.verticalLayout.setObjectName(("verticalLayout"))

		self.b_320 = QtGui.QPushButton(self.frame)
		self.b_320.setMinimumSize(QtCore.QSize(320, 173))
		self.b_320.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_320.setText((""))
		self.b_320.setIconSize(QtCore.QSize(320, 173))
		self.b_320.setAutoDefault(False)
		self.b_320.setFlat(True)
		self.b_320.setObjectName(("b_320"))
		self.verticalLayout.addWidget(self.b_320)

		spacerItem = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout.addItem(spacerItem)
		self.horizontalLayout_2.addLayout(self.verticalLayout)

		self.verticalLayout_2 = QtGui.QVBoxLayout()
		self.verticalLayout_2.setObjectName(("verticalLayout_2"))

		self.b_240 = QtGui.QPushButton(self.frame)
		self.b_240.setMinimumSize(QtCore.QSize(240, 130))
		self.b_240.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_240.setText((""))
		self.b_240.setIconSize(QtCore.QSize(320, 173))
		self.b_240.setAutoDefault(False)
		self.b_240.setFlat(True)
		self.b_240.setObjectName(("b_240"))
		self.verticalLayout_2.addWidget(self.b_240)

		self.horizontalLayout = QtGui.QHBoxLayout()
		self.horizontalLayout.setObjectName(("horizontalLayout"))

		self.b_128 = QtGui.QPushButton(self.frame)
		self.b_128.setMinimumSize(QtCore.QSize(128, 69))
		self.b_128.setFocusPolicy(QtCore.Qt.NoFocus)
		self.b_128.setText((""))
		self.b_128.setIconSize(QtCore.QSize(128, 69))
		self.b_128.setAutoDefault(False)
		self.b_128.setFlat(True)
		self.b_128.setObjectName(("b_128"))
		self.horizontalLayout.addWidget(self.b_128)

		spacerItem1 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem1)
		self.verticalLayout_2.addLayout(self.horizontalLayout)

		spacerItem2 = QtGui.QSpacerItem(20, 40, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding)
		self.verticalLayout_2.addItem(spacerItem2)
		self.horizontalLayout_2.addLayout(self.verticalLayout_2)
		self.verticalLayout_3.addLayout(self.horizontalLayout_2)

		self.horizontalLayout_3 = QtGui.QHBoxLayout()
		self.horizontalLayout_3.setObjectName(("horizontalLayout_3"))

		self.pushButton = QtGui.QPushButton(self.frame)
		self.pushButton.setFlat(False)
		self.pushButton.setObjectName(("pushButton"))
		self.horizontalLayout_3.addWidget(self.pushButton)

		self.label = QtGui.QLabel(self.frame)
		self.label.setObjectName(("label"))
		self.horizontalLayout_3.addWidget(self.label)

		self.sharpenSlider = QtGui.QSlider(self.frame)
		self.sharpenSlider.setMaximum(250)
		self.sharpenSlider.setProperty("value", 50)
		self.sharpenSlider.setOrientation(QtCore.Qt.Horizontal)
		self.sharpenSlider.setObjectName(("sharpenSlider"))
		self.horizontalLayout_3.addWidget(self.sharpenSlider)

		self.doubleSpinBox = QtGui.QDoubleSpinBox(self.frame)
		self.doubleSpinBox.setMinimumSize(QtCore.QSize(50, 0))
		self.doubleSpinBox.setDecimals(1)
		self.doubleSpinBox.setMaximum(2.5)
		self.doubleSpinBox.setSingleStep(0.1)
		self.doubleSpinBox.setProperty("value", 0.5)
		self.doubleSpinBox.setObjectName(("doubleSpinBox"))
		self.horizontalLayout_3.addWidget(self.doubleSpinBox)
		self.verticalLayout_3.addLayout(self.horizontalLayout_3)

		self.horizontalLayout_5 = QtGui.QHBoxLayout()
		self.horizontalLayout_5.setObjectName(("horizontalLayout_5"))

		self.label_2 = QtGui.QLabel(self.frame)
		self.label_2.setStyleSheet(("color:grey"))
		self.label_2.setObjectName(("label_2"))
		self.horizontalLayout_5.addWidget(self.label_2)
		self.verticalLayout_3.addLayout(self.horizontalLayout_5)
		self.horizontalLayout_4.addWidget(self.frame)
		
		Dialog.setWindowTitle('Qt PIL Demo')
		self.pushButton.setText('Process All')
		self.label.setText('Sharpen')
		self.label_2.setText("Tip: Drag and drop images into this window. Use Cache All to process all versions at once.")


class DroppableFrame(QtGui.QFrame):
	receivedDrop = QtCore.Signal(str)
	requestResize = QtCore.Signal()
	pasteImage = QtCore.Signal()

	_highlightWhenDragging = True

	def __init__(self, parent=None):
		super(DroppableFrame, self).__init__(parent)
		if self._highlightWhenDragging:
			self.setStyleSheet('border: 1px solid transparent')

	def focusInEvent(self, e):
		self.setStyleSheet('border: 1px solid magenta')
		super(DroppableFrame, self).focusInEvent(e)

	def focusOutEvent(self, e):
		self._nag('')
		self.showDragHighlight(False)
		super(DroppableFrame, self).focusInEvent(e)

	def dragEnterEvent(self, e):
		mime = e.mimeData()
		if mime.hasUrls():
			url = mime.urls()[0].toLocalFile().lower()
			if os.path.splitext(url)[1].lower() in Image.EXTENSION:
				self.showDragHighlight(True)
				e.accept()
		super(self.__class__, self).dragEnterEvent(e)

	def showDragHighlight(self, state):
		if self._highlightWhenDragging:
			if state:
				self.setStyleSheet('DroppableFrame{border: 1px solid rgb(183, 197, 223);}')
			else:
				self.setStyleSheet('DroppableFrame{border: 1px solid transparent}')
			self.repaint()

	def dragLeaveEvent(self, e):
		e.accept()
		self.showDragHighlight(False)
		super(self.__class__, self).dragLeaveEvent(e)

	def dropEvent(self, e):
		mime = e.mimeData()
		if mime.hasUrls():
			urls = map2(unicode, [url.toLocalFile() for url in e.mimeData().urls()])
			for url in urls:
				self.showDragHighlight(False)
				QtGui.QApplication.processEvents()
				self.receivedDrop.emit(url)
		super(self.__class__, self).dropEvent(e)

	def resizeEvent(self, event):
		super(DroppableFrame, self).resizeEvent(event)
		self.requestResize.emit()


class TestDialog(QtGui.QDialog, Ui_Dialog):
	def __init__(self, parent=None):
		super(TestDialog, self).__init__(parent)
		self.setupUi(self)
		self.setWindowIcon(qicons.icons.very_happy.QIcon)
		self._factor = 0.5
		self.sharpened = {}
		if os.path.exists(TEST_IMAGE):
			self.setImage(TEST_IMAGE)
		else:
			self.image = None

		self.sharpenSlider.valueChanged.connect(self.sliderValueChanged)
		self.frame.setAcceptDrops(True)
		self.frame.receivedDrop.connect(self.setImage)
		#self.pushButton.clicked.connect(self.processAll)

	def sliderValueChanged(self, value):
		rounded = round(value/100, 1)
		print(value, rounded)
		self.doubleSpinBox.setValue(rounded)
		if value!=self._factor:
			self.sharpen(rounded)

	def sharpen(self, factor=0.5):
		if not self.image:
			return
		self._factor = factor
		for res in [(128,69),(240,130),(320,173),(720,398),]:
			key = (res,factor)
			if key not in self.sharpened:
				im = self.image.copy()
				if res != (720,398):
					im.thumbnail(res)
				sharpen = ImageEnhance.Sharpness(im)
				img2 = sharpen.enhance(factor)
				self.sharpened[key] = ImageQt(img2)
			pixmap = QtGui.QPixmap.fromImage(self.sharpened[key])
			icon = QtGui.QIcon()
			icon.addPixmap(pixmap)
			butt = self.__dict__['b_%i' % res[0]]
			butt.setIcon(icon)

	def setImage(self, path):
		self.image = Image.open(path)
		self.image.thumbnail((720,398))
		self.sharpened[((720,398), 0)] = self.image

		factor = self._factor
		self.sharpened = {}
		self.sharpen(self._factor)
		self.setCursor(Qt.ArrowCursor)

	#def processAll(self):
	#	self.setCursor(Qt.BusyCursor)
	#	QtGui.QApplication.processEvents() # make BusyCursor is shown
	#	for factor in [round(x * 0.1, 1) for x in range(0, 26)]:
	#		self.sharpen(factor)
	#	self.setCursor(Qt.ArrowCursor)

if __name__ == "__main__":
	qapp = QtGui.QApplication([])
	dialog = TestDialog()
	from qshot.qt.darkscheme import applyScheme
	applyScheme(dialog)
	dialog.sharpen()
	dialog.show()
	qapp.exec_()

