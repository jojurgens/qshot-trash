from  __future__ import division

TEST_IMAGE = r"S:\pipeline\qshot_storage2\attachments\kutoppen\Assetfile\18453\q015.0_s015.7_preview_v001_beauty.4601.png"
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.ui.pillow_test_ui as ui

from PIL import Image, ImageEnhance
from PIL.ImageQt import ImageQt


class TestDialog(QtGui.QDialog, ui.Ui_Dialog):
	def __init__(self, parent=None):
		super(TestDialog, self).__init__(parent)
		self.setupUi(self)
		self.setWindowIcon(qicons.icons.very_happy.QIcon)
		self._factor = 0.5
		self.sharpened = {}
		self.setImage(TEST_IMAGE)

		self.sharpenSlider.valueChanged.connect(self.sliderValueChanged)
		self.frame.setAcceptDrops(True)
		self.frame.receivedDrop.connect(self.setImage)
		#self.pushButton.clicked.connect(self.processAll)

	def sliderValueChanged(self, value):
		rounded = round(value/100, 1)
		print value, rounded
		self.doubleSpinBox.setValue(rounded)
		if value!=self._factor:
			self.sharpen(rounded)

	def sharpen(self, factor=0.5):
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

