from __future__ import print_function
import datetime
import datetime as dt
from qshot import Path
from qshot.core import extract_thumbnail
from qshot.qt import QtGui,QtCore,Qt
import qshot.icons2 as qicons
#import qshot.carlos_paint as carlos_paint
import carlos_paint
import time

_CACHE = Path(__file__).parent / 'shot_cache.pcl'
_USE_CACHE = False

def get_shots(seqname='', use_cache=_USE_CACHE):
	tm = time.time()
	if use_cache and _CACHE.exists():
		SHOTS = _CACHE.read(pickle=True)
	else:
		from qshot.sql.model import Shot
		shotdata = Shot.find(Shot.projectname=='solan3',
		                     #Shot.code.like('q001.0%'),
		                     joinedload=['assets'])

		SHOTS = _extract_shotdata([s.__dict__ for s in shotdata])
		SHOTS = sorted(SHOTS, key=lambda x: x['code'])
		print('queries', round(time.time()-tm, 3))
		_CACHE.write(SHOTS, pickle=True)

	return SHOTS

def _extract_shotdata(shotdata):
	SHOTS = {}
	for s in shotdata:
		ss = {
		    'code':    s['code'],
		    'id':      s['id'],
		    'moco':    (s['sm_moco'] or '').replace('\n',' '),
		    'seqname': s['seqname'],
		    'tod':     s['time_of_day'],
		    'frames':  s['cut_duration'],
		    'chars':   [],
		    'sets':    [],
		    'custom_light': s.get('sm_custom_light') or '',
		    'shotgroup_id': s['shotgroup_id'],
		}
		if 'assets' in s:
			ss['chars'] = [(x['shortname'] or x['code']) for x in s['assets'] if x['type'].lower()=='char']
			ss['sets'] =  [(x['shortname'] or x['code']) for x in s['assets'] if x['type'].lower()=='set']

		if s['cut_duration'] and s['sec_per_day']:
			ss['days_total'] = (s['cut_duration'] / 24) / s['sec_per_day']
			# Deprecated columns - Carlos never used them
			ss['days_total'] += s.get('sched_light_time', 0.3)
			ss['days_total'] += s.get('sched_setup_time', 0.3)
			ss['days_total'] = round(ss['days_total'], 1)
		else:
			ss['days_total'] = 0

		if s.get('_thumbnail'):
			ss['thumbnail'] = extract_thumbnail(s)
		else:
			ss['thumbnail'] = ''

		SHOTS[s['id']] = ss

	#_get_shotgroups(SHOTS)
	return sorted(SHOTS.values(), key=lambda x: x['code'])


##def _get_shotgroups(SHOTS):
##	from qshot.sql.model import Shotgroup
##	shotgroups_data = Shotgroup.find(Shotgroup.projectname=='solan3',
##                                     joinedload=['shots'])
##	SHOTGROUPS = dict((sg.id, [s.id for s in sg.shots])
##                      for sg in shotgroups_data)
##	for s in SHOTS.values():
##		if s['shotgroup_id'] \
##		   and s['shotgroup_id'] in s.get('shotgroup_members',{}):
##			s['shotgroup_members'] = SHOTGROUPS[s['shotgroup_id']]
##		else:
##			s['shotgroup_members'] = []


class PixMapWithText(QtGui.QWidget):
	def __init__(self, parent, shots, saveImages=False):
		super(PixMapWithText, self).__init__(parent)
		self.shots = shots
		self.currentShot = 0
		self.saveImages = saveImages
		self.setFixedHeight(carlos_paint.TOTAL_HEIGHT)

	def paintEvent(self, paintEvent):
		carlos_paint.paintImage(self, paintEvent,
		                        self.shots[self.currentShot], self.saveImages)

	def setShot(self, i):
		self.currentShot = i
		self.repaint()

	def wheelEvent(self, event):
		mouseDirection = ('down','up')[event.delta()>0]
		if mouseDirection=='down':
			self.currentShot += 1
		else:
			self.currentShot -= 1
		self.repaint()


class CarlosDialog(QtGui.QDialog):
	def __init__(self, parent, shots, saveImages=False):

		super(CarlosDialog, self).__init__(parent)

		self.setWindowTitle("Carlos' Window")
		self.setWindowIcon(qicons.icons.very_happy.QIcon)
		self.resize(345,300)

##		exitAction = QtGui.QAction('Refresh Cache', self)
##		exitAction.triggered.connect(self.refreshCache)

##		menubar = self.menuBar()
##		fileMenu = menubar.addMenu('&File')
##		fileMenu.addAction(exitAction)

		if not shots:
			self.setCursor(Qt.BusyCursor)
			self.show()
			shots = get_shots(ids=shots)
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
		_CACHE.remove()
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
##		_CACHE.remove()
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
	from qshot.api._base import resolve_entities_by_id
	shots = resolve_entities_by_id('Shot',shots, joinedload=['assets'])

	shots = _extract_shotdata([s.__dict__ for s in shots])
	widget = CarlosDialog(parent, shots, saveImages=True)
	widget.show()
	for i in range(widget.slider.maximum()+1):
		widget.slider.setValue(i)
		widget.pixWidget.setShot(i)
		QtGui.QApplication.processEvents()
	Path('C:/qvisten_pipeline/qshot_thumbnail').startfile()
	return widget


if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = CarlosDialog(None, None)
	widget.show()
	app.exec_()