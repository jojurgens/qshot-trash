import datetime as dt
from qshot.qt import QtGui,QtCore,Qt
import qshot.icons2 as qicons
#import qshot.carlospaint as carlospaint
from qshot import Path
import time

CACHE = Path(__file__).parent / 'shot_cache.pcl'

def get_shots(seqname='', use_cache=True):
	tm = time.time()
	if use_cache and CACHE.exists():
		SHOTS2 = CACHE.read(pickle=True)
	else:
		from qshot.sql.model import Shot, Shotgroup
		from qshot.sql.helpers import execute
		shotdata = Shot.find(Shot.projectname=='solan3',
		                     joinedload=['assets'])

		shotgroups_data = Shotgroup.find(Shotgroup.projectname=='solan3',
		                                 joinedload=['shots'])
		SHOTGROUPS = dict((sg.id, [s.id for s in sg.shots])
		                  for sg in shotgroups_data)

		SHOTS = {}
		for s in shotdata:
			SHOTS[s.id] = {
			    'code': s.code,
			    'id': s.id,
			    'moco': s.sm_moco.replace('\n',' '),
			    'seqname': s.seqname,
			    'tod':  s.time_of_day,
			    'shotgroup_id': s.shotgroup_id,
			    'frames':    s.cut_duration,
			    'seconds':   s.seconds,
			    'days':      (s.anim_days, s.sched_light_time, s.sched_light_time),
			    'chars':     [(x.shortname or x.code) for x in s.assets if x.type.lower()=='char'],
			    'sets':      [(x.shortname or x.code) for x in s.assets if x.type.lower()=='set'],
			    'thumbnail': s.thumbnail,
			}

		for s in SHOTS.values():
			if s['shotgroup_id']:
				s['shotgroup_members'] = SHOTGROUPS[s['shotgroup_id']]
			else:
				s['shotgroup_members'] = []

		print 'queries', round(time.time()-tm, 3)
		SHOTS2 = sorted(SHOTS.values(), key=lambda x: x['code'])
		CACHE.write(SHOTS2, pickle=True)
	return SHOTS2

##SHOTGROUPS = ("SELECT id, COUNT(id) as count FROM shotgroup"
##              " WHERE projectname='solan3' GROUP BY id")
##SHOTGROUPS

class PixMapWithText(QtGui.QWidget):
	def __init__(self, parent, shots):
		super(PixMapWithText, self).__init__(parent)
		self.shots = shots
		self.currentShot = 0

	def paintEvent(self, paintEvent):
		##reload(carlospaint)
		##carlospaint.paintImage(self, paintEvent,
		paintImage(self, paintEvent,
		           self.shots[self.currentShot])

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


import datetime as dt
from qshot.qt import QtGui,QtCore,Qt
import qshot.qt.color3 as color3
import qshot.gui.pages.details_config_solan3 as config_solan3

def seqColor(seq):
	colorName = config_solan3.SEQ_COLORS.get(seq)
	if colorName:
		return color3.Color2(color3.namedColors[colorName]).qcolor
	else:
		return QtGui.QColor('white')
	return color

def shotColor(tod):
	tod = tod.lower()
	if tod.startswith('morning'):
		return color3.Color2(color3.namedColors['sky_blue_deep']).qcolor
	if tod.startswith('night'):
		return color3.Color2(color3.namedColors['midnight_blue']).qcolor
	if tod.startswith('sundown'):
		return color3.Color2(color3.namedColors['purple_medium']).qcolor
	return color3.Color2(color3.namedColors['gold']).qcolor

def paintImage(self, paintEvent, shot):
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
	days = round(sum(shot['days']), 1)
	painter.drawText(
	    QtCore.QRect(0,LINE1_Y,310,17), Qt.AlignRight|Qt.AlignBottom, '%i fr - %sd' % (shot['frames'],days))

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


	#painter.save()
	#painter.restore()

	painter.setPen(QtGui.QPen('black'))

	painter.drawText(
	    QtCore.QRect(0,250,320,50), Qt.AlignLeft|Qt.AlignTop,
	    dt.datetime.now().strftime('%Y-%m-%d_%H.%M.%S'))



	painter.end()
	img.save(r'S:\pipeline\qshot_storage2\%s.png')
	#         % dt.datetime.now().strftime('%Y-%m-%d_%H.%M.%S'))
	painter.begin(self)
	pixmap = QtGui.QPixmap(img)
	painter.drawPixmap(0, 0, pixmap)
	painter.end()



class CarlosWindow(QtGui.QMainWindow):
	def __init__(self, parent, shots):

		super(CarlosWindow, self).__init__(parent)

		self.setWindowTitle("Carlos' Window")
		self.setWindowIcon(qicons.icons.very_happy.QIcon)
		self.resize(345,310)

		exitAction = QtGui.QAction('Refresh Cache', self)
		exitAction.triggered.connect(self.refreshCache)

		menubar = self.menuBar()
		fileMenu = menubar.addMenu('&File')
		fileMenu.addAction(exitAction)

		if not shots:
			self.setCursor(Qt.BusyCursor)
			self.show()
			shots = get_shots()
			self.setCursor(Qt.ArrowCursor)

		self.pixWidget = PixMapWithText(self, shots)
		self.slider = QtGui.QSlider(Qt.Horizontal, self)
		self.slider.setRange(0, len(shots)-1)
		self.slider.sliderMoved.connect(lambda i: self.pixWidget.setShot(i))

		centralWidget = QtGui.QWidget(self)
		self.setCentralWidget(centralWidget)
		lay = QtGui.QVBoxLayout(centralWidget)
		lay.addWidget(self.pixWidget)
		lay.addWidget(self.slider)
		centralWidget.setLayout(lay)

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



if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = CarlosWindow(None, None)
	widget.show()
	app.exec_()