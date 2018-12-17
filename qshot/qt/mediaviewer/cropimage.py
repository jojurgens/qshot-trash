from  __future__ import division
import sys

from qshot import Path
from qshot.qt import QtGui, QtCore, Qt
import qshot.thumbnail.config_thumbnail as qthmb
import qshot.thumbnail.create_thumbnail as create_thumbnail

class Cropper(QtGui.QLabel):
	def __init__(self, parent):
		super(Cropper, self).__init__(parent)
		self.rubberBand = None

	def setImage(self, path):
		pixmap = QtGui.QPixmap(path)
		if pixmap.height() > 1000 or pixmap.width() > 1680:
			pixmap = pixmap.scaled(1680, 1000,
                                   Qt.KeepAspectRatio,
                                       Qt.SmoothTransformation)
		self._pixmap = pixmap
		super(Cropper, self).setPixmap(pixmap)

	def mousePressEvent (self, event):
		if self.rubberBand:
			self.rubberBand.hide()
			self.rubberBand.deleteLater()
		self.originQPoint = event.pos()
		self.rubberBand = QtGui.QRubberBand(QtGui.QRubberBand.Rectangle, self)
		self.rubberBand.setGeometry(QtCore.QRect(self.originQPoint, QtCore.QSize()))
		self.rubberBand.show()

	def mouseMoveEvent (self, event):
		rect = QtCore.QRect(self.originQPoint, event.pos())
		click_x, click_y = self.originQPoint.x(), self.originQPoint.y()
		if self._aspectRatio == qthmb.ASPECT_16_9:
			rect = QtCore.QRect(click_x, click_y,
				                event.pos().x()-click_x,
				                ((event.pos().x()-click_x) / 16) * 9)

		elif self._aspectRatio == qthmb.ASPECT_SQUARE:
			rect = QtCore.QRect(click_x, click_y,
				                event.pos().x()-click_x,
			                    event.pos().x()-click_x)

		else:
			rect = QtCore.QRect(click_x, click_y,
				                event.pos().x()-click_x,
			                    event.pos().y()-click_y)

		rect = rect.normalized()
		self.rubberBand.setGeometry(rect)

	def mouseReleaseEvent (self, event):
		self.cropRect = self.rubberBand.geometry()


class CropDialog(QtGui.QDialog):
	croppedImage = QtCore.Signal(unicode, list)

	def __init__(self, parent,
	             showAspectRatioOptions=False,
	             aspectRatio='16:9',):
		super(CropDialog, self).__init__(parent)
		self._showAspectRatioOptions = showAspectRatioOptions
		self._aspectRatio = aspectRatio
		self.setupUi(self)
		self.aspectRatioWidget.setVisible(self._showAspectRatioOptions)
		self.cropper._aspectRatio = aspectRatio

	def setImage(self, path):
		self._image = path
		self.cropper.setImage(path)

	def accept(self):
		rect = self.cropper.cropRect
		cropQPixmap = self.cropper.pixmap().copy(rect)
		orig = Path(self._image)

		cropfile = Path('{0}--crop-1{1}'.format(*orig.splitext()))
		i = 2
		while cropfile.exists():
			cropfile = Path('{0}--crop-1{num}{1}'. format(num=i, *orig.splitext()))
			i += 1
		cropQPixmap.save(cropfile)
		self.croppedImage.emit(cropfile, [rect.x(),rect.y(),rect.width(),rect.height()])
		super(CropDialog, self).accept()



	def setupUi(self, Dialog):
		Dialog.setObjectName(("Dialog"))
		#Dialog.resize(400, 300)

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(("C:/qvisten_pipeline/qshot/icons/icons/actions/crop.png")), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		Dialog.setWindowIcon(icon)

		self.verticalLayout = QtGui.QVBoxLayout(Dialog)
		self.verticalLayout.setObjectName(("verticalLayout"))
		self.cropper = Cropper(self)
		self.verticalLayout.addWidget(self.cropper)

		self.aspectRatioWidget = QtGui.QWidget(Dialog)
		self.aspectRatioWidget.setObjectName(("aspectRatioWidget"))

		self.horizontalLayout = QtGui.QHBoxLayout(self.aspectRatioWidget)
		self.horizontalLayout.setObjectName(("horizontalLayout"))

		spacerItem = QtGui.QSpacerItem(143, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem)

		self.aspect_label = QtGui.QLabel(self.aspectRatioWidget)
		self.aspect_label.setEnabled(True)
		self.aspect_label.setObjectName(("aspect_label"))
		self.horizontalLayout.addWidget(self.aspect_label)

		self.aspect_free = QtGui.QRadioButton(self.aspectRatioWidget)
		self.aspect_free.setEnabled(True)
		self.aspect_free.setObjectName(("aspect_free"))
		self.horizontalLayout.addWidget(self.aspect_free)

		self.aspect_1_1 = QtGui.QRadioButton(self.aspectRatioWidget)
		self.aspect_1_1.setEnabled(True)
		self.aspect_1_1.setObjectName(("aspect_1_1"))
		self.horizontalLayout.addWidget(self.aspect_1_1)

		self.aspect_16_9 = QtGui.QRadioButton(self.aspectRatioWidget)
		self.aspect_16_9.setEnabled(True)
		self.aspect_16_9.setChecked(True)
		self.aspect_16_9.setObjectName(("aspect_16_9"))
		self.horizontalLayout.addWidget(self.aspect_16_9)
		self.verticalLayout.addWidget(self.aspectRatioWidget)

		self.buttonBox = QtGui.QDialogButtonBox(Dialog)
		self.buttonBox.setOrientation(QtCore.Qt.Horizontal)
		self.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Cancel|QtGui.QDialogButtonBox.Ok)
		self.buttonBox.setObjectName(("buttonBox"))
		self.verticalLayout.addWidget(self.buttonBox)

		Dialog.setWindowTitle("Cropper")
		self.aspect_label.setText("Aspect Ratio:")
		self.aspect_free.setText("Free")
		self.aspect_1_1.setText("1:1")
		self.aspect_16_9.setText("16:9")

		self.buttonBox.accepted.connect(self.accept)
		self.buttonBox.rejected.connect(self.reject)

def cropThumbnail(parent, entity, guiCallback):
	if not entity['thumbnail'] or not entity['thumbnail'].get('thumbnail_source'):
		raise Exception('Could not find any thumbnail data')

	aspect = qthmb.entity_aspect_ratio(entity['entity_type'])
	dialog = CropDialog(parent, aspectRatio=aspect)
	thumb = entity['thumbnail']['thumbnail_source']
	dialog.setImage(thumb)
	dialog.croppedImage.connect(lambda *x: _cropThumbnailCallback(entity, guiCallback, *x))
	dialog.exec_()

def _cropThumbnailCallback(entity, guiCallback, path, coords):
	aspect = qthmb.entity_aspect_ratio(entity['entity_type'])
	thumbnail = entity['thumbnail'] = entity['thumbnail']

	w,h = 320,320
	if aspect==qthmb.ASPECT_16_9:
		w, h = 320, 180
	else:
		w, h = 320, 320

	create_thumbnail.convert_image(path, thumbnail['thumbnail_path'],
	                               fit = aspect,
	                               #target_width = w,
	                               #target_height = h)
	                               )
	import qshot
	from qshot.api._base import resolve
	entity = resolve(entity['entity_type'], entity['id'])
	thumbnail['thumbnail_crop'] = coords
	thumbnail['thumbnail_sizes'] = [(w,h)]
	entity._thumbnail = unicode(thumbnail)
	entity.commit()
	guiCallback(entity.id, thumbnail)

if __name__ == '__main__':
	myQApplication = QtGui.QApplication([])
	dialog = CropDialog(None)
	dialog.setImage(r"C:/Users/Jo/Documents/Newsbin/__PIX/nud/EchoBravo_2009-06-21_FUSE-THAIS-by-RYLSK/EB_Fuse_Thais_high_0070.jpg")
	dialog.show()
	sys.exit(myQApplication.exec_())