import datetime
import datetime as dt
from qshot.qt import QtGui,QtCore,Qt
import qshot.icons2 as qicons
#import qshot.carlos_paint as carlos_paint
from qshot import Path
import carlos_paint
import time

CACHE = Path(__file__).parent / 'shot_cache.pcl'

def get_shots(seqname='', use_cache=False):
	tm = time.time()
	if use_cache and CACHE.exists():
		SHOTS = CACHE.read(pickle=False)
	else:
		from qshot.sql.model import Shot
		from qshot.sql.helpers import execute
		shotdata = Shot.find(Shot.projectname=='solan3',
		                     #Shot.code.like('%001.0'),
		                     joinedload=['assets'])

		SHOTS = _extract_shotdata([s.__dict__ for s in shotdata])

		print 'queries', round(time.time()-tm, 3)
		CACHE.write(SHOTS, pickle=True)

	return SHOTS

def _extract_shotdata(shotdata):
	SHOTS = {}
	for s in shotdata:
		ss = {
		    'code':  s['code'],
		    'id':    s['id'],
		    'moco': s['sm_moco'].replace('\n',' '),
		    'seqname': s['seqname'],
		    'tod':  s['time_of_day'],
		    'shotgroup_id': s['shotgroup_id'],
		    'frames':    s['cut_duration'],
		    #'seconds':   s['seconds'],
		    #'days':      (s['anim_days'], s['sched_light_time'], s['sched_setup_time']),
		    'chars':     [],
		    'sets':      [],
		    #'thumbnail': s['thumbnail'],
		}
		if 'assets' in s:
			ss['chars'] = [(x['shortname'] or x['code']) for x in s['assets'] if x['type'].lower()=='char']
			ss['sets'] =  [(x['shortname'] or x['code']) for x in s['assets'] if x['type'].lower()=='set']

		if s['cut_duration'] and s['sec_per_day']:
			ss['days_total'] = (s['cut_duration'] / 24) / s['sec_per_day']
			if s['sched_light_time']:
				ss['days_total'] += s['sched_light_time']
			if s['sched_setup_time']:
				ss['days_total'] += s['sched_setup_time']
			ss['days_total'] = round(ss['days_total'], 1)
		else:
			ss['days_total'] = 0

		#if s.get('thumbnail') in (None,'','deferred'):
		if s.get('_thumbnail'):
			ss['thumbnail'] = eval(s['_thumbnail'])
		else:
			ss['thumbnail'] = ''

		SHOTS[s['id']] = ss

	_get_shotgroups(SHOTS)
	return sorted(SHOTS.values(), key=lambda x: x['code'])


def _get_shotgroups(SHOTS):
	from qshot.sql.model import Shotgroup
	shotgroups_data = Shotgroup.find(Shotgroup.projectname=='solan3',
                                     joinedload=['shots'])
	SHOTGROUPS = dict((sg.id, [s.id for s in sg.shots])
                      for sg in shotgroups_data)
	for s in SHOTS.values():
		if s['shotgroup_id']:
			s['shotgroup_members'] = SHOTGROUPS[s['shotgroup_id']]
		else:
			s['shotgroup_members'] = []

##SHOTGROUPS = ("SELECT id, COUNT(id) as count FROM shotgroup"
##              " WHERE projectname='solan3' GROUP BY id")
##SHOTGROUPS

class PixMapWithText(QtGui.QWidget):
	def __init__(self, parent, shots, saveImages=False):
		super(PixMapWithText, self).__init__(parent)
		self.shots = shots
		self.currentShot = 0
		self.saveImages = saveImages

	def paintEvent(self, paintEvent):
		#reload(carlos_paint)
		carlos_paint.paintImage(self, paintEvent, self.shots[self.currentShot], False)
##		paintImage(self, paintEvent,
##		           self.shots[self.currentShot],
##		           saveImage = self.saveImages)

	def setShot(self, i):
		self.currentShot = i
		self.repaint()

##	def wheelEvent(self, event):
##		mouseDirection = ('down','up')[event.delta()>0]
##		if mouseDirection=='down':
##			self.currentShot += 1
##		else:
##			self.currentShot -= 1
##		self.repaint()
##		print self.currentShot





def paintImage(self, paintEvent, shot, saveImage=False):
	if shot['thumbnail']:
		pth = shot['thumbnail']['thumbnail_path'] % 320
	else:
		pth = ''

	pixmap = QtGui.QPixmap(pth)
##		rect = paintEvent.rect()
##		imageRect = QtCore.QRectF(0,0,320,180)
##
##		painter = QtGui.QPainter()
##
##		#painter.begin( self )
##		painter.drawPixmap(0, 0, pixmap)
##
##		painter.drawText(
##		    QtCore.QRect(0,180,320,666), Qt.AlignLeft|Qt.AlignTop, 'kuk')
##		painter.end()

	img = QtGui.QImage(320, 250, QtGui.QImage.Format_ARGB32_Premultiplied)
	painter = QtGui.QPainter()
	painter.begin(img)
	painter.setRenderHint( painter.Antialiasing )
	painter.drawPixmap(0, 0, pixmap)

	# white rect under image
	painter.setPen(QtGui.QPen('white'))
	painter.fillRect(0,180,320,75, QtGui.QColor('white'))

	font = QtGui.QFont('Arial')
	font.setPointSize(11)
	font.setBold(True)
	painter.setFont(font)

	LINE1_Y = 190
	LINE2_Y = LINE1_Y + 25


	# SEQ COLOR STRIPE
	seqname = shot['code']
	painter.fillRect(0,180,320,5, seqColor(shot['code'][:6]))

	# SHOTNAME
	painter.setPen(QtGui.QPen(shotColor(shot['tod'])))
	painter.drawText(
	    QtCore.QRect(10,LINE1_Y,320,17), Qt.AlignLeft|Qt.AlignBottom, shot['code'])


	font.setBold(False)
	font.setPointSize(9)
	painter.setFont(font)
	painter.setPen(QtGui.QPen(QtGui.QColor('grey')))

	# MOCO
	painter.drawText(
	    QtCore.QRect(120,LINE1_Y,320,17), Qt.AlignLeft|Qt.AlignBottom, shot['moco'])

	# FRAMES/DAYS
	painter.setPen(QtGui.QPen(QtGui.QColor('black')))
	painter.drawText(
	    QtCore.QRect(0,LINE1_Y,310,17), Qt.AlignRight|Qt.AlignBottom, '%i fr - %sd' \
	    % (shot['frames'],shot['days_total']))

	# ASSETS
	painter.setPen(QtGui.QPen(QtGui.QColor('black')))
	font.setPointSize(9)
	painter.setFont(font)
	if shot['sets']:
		assets = shot['sets'][0] + ' - ' + ','.join(shot['chars'])
	else:
		assets = '     - ' + ','.join(shot['chars'])
	painter.drawText(
	    QtCore.QRect(10,LINE2_Y,260,50), Qt.AlignLeft|Qt.AlignTop, assets)

	# SHOTGROUPS
	if shot['shotgroup_id']:
		text = '%s/%s' % (shot['shotgroup_id'], len(shot['shotgroup_members']))
		painter.drawText(
		    QtCore.QRect(0,LINE2_Y,310,100), Qt.AlignRight|Qt.AlignTop, text)


	painter.end()
	if saveImage:
		pth = r'C:/qvisten_pipeline/qshot_thumbnail/' + shot['code']+'.png'
		img.save(pth)
	painter.begin(self)
	pixmap = QtGui.QPixmap(img)
	painter.drawPixmap(0, 0, pixmap)
	painter.end()



class CarlosDialog(QtGui.QDialog):
	def __init__(self, parent, shots, saveImages=False):

		super(CarlosDialog, self).__init__(parent)

		self.setWindowTitle("Carlos' Window")
		self.setWindowIcon(qicons.icons.very_happy.QIcon)
		self.resize(345,310)

##		exitAction = QtGui.QAction('Refresh Cache', self)
##		exitAction.triggered.connect(self.refreshCache)

##		menubar = self.menuBar()
##		fileMenu = menubar.addMenu('&File')
##		fileMenu.addAction(exitAction)

		if not shots:
			self.setCursor(Qt.BusyCursor)
			self.show()
			shots = get_shots()
			self.setCursor(Qt.ArrowCursor)

		self.pixWidget = PixMapWithText(self, shots, saveImages)
		self.slider = QtGui.QSlider(Qt.Horizontal, self)
		self.slider.setRange(0, len(shots)-1)
		self.slider.sliderMoved.connect(lambda i: self.pixWidget.setShot(i))

		#centralWidget = QtGui.QWidget(self)
		lay = QtGui.QVBoxLayout(self)
		self.setLayout(lay)
		lay.addWidget(self.pixWidget)
		lay.addWidget(self.slider)
		#centralWidget.setLayout(lay)

	def refreshCache(self, *x):
		CACHE.remove()
		self.setCursor(Qt.BusyCursor)
		self.setEnabled(False)
		QtGui.QApplication.processEvents()
		self.pixWidget.shots = get_shots()
		self.setEnabled(True)
		self.setCursor(Qt.ArrowCursor)
		#Path(__file__).startfile()
		#QtGui.qApp.quit()


#class CarlosDialog(QtGui.QDialog)
##
##class CarlosWindow(QtGui.QMainWindow):
##	def __init__(self, parent, shots):
##
##		super(CarlosWindow, self).__init__(parent)
##
##		self.setWindowTitle("Carlos' Window")
##		self.setWindowIcon(qicons.icons.very_happy.QIcon)
##		self.resize(345,310)
##
##		exitAction = QtGui.QAction('Refresh Cache', self)
##		exitAction.triggered.connect(self.refreshCache)
##
##		menubar = self.menuBar()
##		fileMenu = menubar.addMenu('&File')
##		fileMenu.addAction(exitAction)
##
##		if not shots:
##			self.setCursor(Qt.BusyCursor)
##			self.show()
##			shots = get_shots()
##			self.setCursor(Qt.ArrowCursor)
##
##		self.pixWidget = PixMapWithText(self, shots)
##		self.slider = QtGui.QSlider(Qt.Horizontal, self)
##		self.slider.setRange(0, len(shots)-1)
##		self.slider.sliderMoved.connect(lambda i: self.pixWidget.setShot(i))
##
##		centralWidget = QtGui.QWidget(self)
##		self.setCentralWidget(centralWidget)
##		lay = QtGui.QVBoxLayout(centralWidget)
##		lay.addWidget(self.pixWidget)
##		lay.addWidget(self.slider)
##		centralWidget.setLayout(lay)
##
##	def refreshCache(self, *x):
##		CACHE.remove()
##		self.setCursor(Qt.BusyCursor)
##		self.setEnabled(False)
##		QtGui.QApplication.processEvents()
##		self.pixWidget.shots = get_shots()
##		self.setEnabled(True)
##		self.setCursor(Qt.ArrowCursor)
##		#Path(__file__).startfile()
##		#QtGui.qApp.quit()


def _showInQshot(parent, shots):
	Path('C:/qvisten_pipeline/qshot_thumbnail').mkdir()
	shots = _extract_shotdata(shots)
	widget = CarlosDialog(parent, shots, saveImages=True)
	widget.show()
	for i in range(widget.slider.maximum()+1):
		widget.slider.setValue(i)
		widget.pixWidget.setShot(i)
		QtGui.QApplication.processEvents()

	return widget


if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = CarlosDialog(None, None)
	widget.show()
	app.exec_()