import datetime as dt
import time
from qshot.qt import QtGui, Qt, QtCore
from qshot.qgrid2.controller import Controller
import qshot.lib.debug
import qshot.qt.darkscheme

def _demo(standalone=False):
	dtm = dt.datetime
	if not standalone:
		qapp = QtGui.QApplication([])
	#import qshot.configg.gui
	#qshot.configg.gui.SCHEME = 'light'
	from qshot.gui.datatypes.thumbnail import ImageColumn

	x = None
	_data = [
	    {'group': 'a',  'number':  1,    'date': dtm(2001,1,1), 'code': 'x-e'},
	    {'group': 'a',  'number':  5,    'date': dtm(2012,2,2), 'code': 'x-b'},
	    {'group': 'a',  'number':  1,    'date': dtm(2013,3,3), 'code': 'x-f'},
	    {'group': 'a',  'number':  7,    'date': dtm(2001,1,1), 'code': 'x-j'},
	    {'group': 'b',  'number':  2,    'date': dtm(2012,2,2), 'code': 'x-g'},
	    {'group': 'b',  'number':  8,    'date': dtm(2013,3,3), 'code': 'x-q'},
	    {'group': 'b',  'number':  8,    'date': dtm(2014,4,4), 'code': 'x-i'},
	    {'group': 'b',  'number':  4,    'date': dtm(2001,1,1), 'code': 'x-d'},
	    {'group': 'c',  'number':  3,    'date': dtm(2012,2,2), 'code': 'x-h'},
	    {'group': 'c',  'number':  9,    'date': dtm(2013,3,3), 'code': 'x-c'},

	]
	for i, row in enumerate(_data):
		row['thumbnail'] = r"C:\qvisten_pipeline\qshot-dev\icons\BigBuckBunny_640-1x1.jpg"
		row['number'] = str(row['number'])
		row['date'] = str(row['date'])

	DATA = []
	y = 0
	for i in range(100):
		for d in _data:
			dd = d.copy()
			dd['id'] = str(y)
			for k in list('abcdefghijk'):
				dd[k] = dd['code']
			DATA.append(dd)
			y += 1

	grid = Controller(None,
	                  lazy = False,
	                  name = 'gs2gsdhw',
	                  #grouping_NEW_CONFIG = 'a',
	                  app_id_REFACTOR_2015 = ['gsgsdhw', 'gs2gsdhw'],
	                  columnConfig = [
	                                  {'code': ' ',  'nicename':'...','width':20},
	                                  #ImageColumn(width=30),
	                                  {'code': 'id',     'nicename':'ID', 'width':30},
	                                  {'code': 'group',  'nicename':'Group', 'width':30},
	                                  {'code': 'number', 'nicename':'c:\qvisten_pipeline\qshot-dev\qshot\qgrid2\controller.pyNumber', 'width':30},
	                                  {'code': 'code',   'nicename':'Text'},
	                                  {'code': 'a',   },
	                                  {'code': 'b',   },
	                                  {'code': 'c',   },
	                                  {'code': 'd',   },
	                                  {'code': 'e',   },
	                                  {'code': 'f',   },
	                                  {'code': 'g',   },
	                                  {'code': 'h',   },
	                                  {'code': 'i',   },
	                                  {'code': 'j',   },
	                                  {'code': 'k',   },
	                                  {'code': 'date',   'nicename':'Date'}
	                                  ])
	#grid.setViewLayout('cardView')
	grid.VIEW.closeEvent = lambda x: grid.settingsSave()

	dialog = QtGui.QDialog(None)
	l = QtGui.QVBoxLayout(dialog)
	dialog.setLayout(l)

	butt = QtGui.QPushButton('Reload')
	butt.clicked.connect(lambda: grid.load(DATA))

##	import _ModelTest as m
##	# ModelTest doesnt work w grouping
##	m.ModelTest(grid.model())

	# Set grouping AFTER installing ModelTest
	#grid.setGroupingNEW('group')

	l.addLayout(grid.mainLayout)

	lay2 = QtGui.QHBoxLayout(dialog)

	def printTiming():
		import qshot._timing
		qshot._timing.printTiming2016(None)

	import qshot.qt.qtwidgets as qtw
	import qshot.icons2 as qicons
	timingButton = qtw.PushButton(dialog, '',
                                  clicked = printTiming,
                                  icon = qicons.qshot.shot_retime.QIcon,
                                  tip = 'Timing',
                                  fixedSize = (20,20),
                                  parentLayout = lay2)

	lay2.addWidget(timingButton)
	lay2.addWidget(qshot.lib.debug.build_wing_button(dialog))
	lay2.addWidget(qshot.lib.debug.build_reload_button(dialog))
	lay2.addWidget(butt)
	l.addLayout(lay2)

	qshot.qt.darkscheme.applyScheme(grid.gridView)

	dialog.move(400,100)
	dialog.resize(555,700)

	import qshot.qt.gpl.flickcharm.flickcharm as flickcharm

	charm = flickcharm.FlickCharm()
	charm.activateOn(grid.VIEW)
	grid.VIEW.setVerticalScrollMode(QtGui.QAbstractItemView.ScrollPerPixel)
	dialog.show()

	tm = time.time()
	grid.load(DATA)
	print 'Loaded %i rows in %i sec' % (len(DATA), round(time.time()-tm, 3))

	if not standalone:
		qapp.exec_()

	"""

	grid.VIEW.closeEvent = lambda x: grid.settingsSave()

	widget = QtGui.QWidget(None)
	lay = QtGui.QVBoxLayout(widget)
	lay.addWidget(grid.gridView)

	butt = QtGui.QPushButton('Add Shit')
	lay.addWidget(butt)
	import scratch

	def injectRow(*x):
		reload(scratch)
		scratch.injectRow(grid)
	butt.clicked.connect(injectRow)

	import qshot.qt.darkscheme
	qshot.qt.darkscheme.applyScheme(widget)
	widget.resize(400, 600)
	widget.show()
	"""

if __name__=='__main__':
	_demo()


##def _demo(standalone=False):
##	if not standalone:
##		qapp = QtGui.QApplication([])
##	#import qshot.configg.gui
##	#qshot.configg.gui.SCHEME = 'light'
##	from controller import Controller
##	from qshot.gui.datatypes.thumbnail import FilmStripColumn
##	ty,co,sta,nm,ar,ste,et = 'type', 'code', 'status', 'name', 'artist', 'step', 'entity_type'
##	DATA = [
##	    {ty: 'Set',  co: 'Kitchen',       ar: 'Bobby',  sta: 'Final',      ste: 'Design'},
##	    {ty: 'set',  co: 'bedroom',       ar: 'billy',  sta: 'final',      ste: 'fitte'},
##	    {ty: 'Set',  co: 'Office',        ar: 'Billy',  sta: 'Final',      ste: 'Fitte'},
##	    {ty: 'Set',  co: 'PoliceStation', ar: 'Billy',  sta: 'Final',      ste: 'Fitte'},
##	    {ty: 'Set',  co: 'Street',        ar: 'Bobby',  sta: 'InProgress', ste: 'Model'},
##	    {ty: 'Set',  co: 'FireStation',   ar: 'Bobby',  sta: 'InProgress', ste: 'Model'},
##	    {ty: 'set',  co: 'city',          ar: 'billy',  sta: 'Final',      ste: 'Rig'},
##	    {ty: 'Set',  co: 'House',         ar: 'Billy',  sta: 'approved',   ste: ''},
##	    {ty: 'Set',  co: 'CarPark',       ar: 'Bobby',  sta: 'Approved',   ste: ''},
##	    {ty: 'Char', co: 'Bunny',         ar: 'Bobby',  sta: 'Approved',   ste: ''},
##	    {ty: 'Char', co: 'Dog',           ar: 'Bobby',  sta: 'Approved',   ste: ''},
##	    {ty: 'Char', co: 'Horse',         ar: 'Billy',  sta: 'Approved',   ste: ''},
##	    {ty: 'Char', co: 'Flamingo',      ar: 'Billy',  sta: 'Approved',   ste: ''},
##	    {ty: 'Char', co: 'Crow',          ar: 'Billy',  sta: 'Approved',   ste: ''},
##	    {ty: 'Char', co: 'Cat',           ar: 'Billy',  sta: 'Final'   ,   ste: ''},
##	    {ty: 'Char', co: 'Owl',           ar: 'Billy',  sta: 'Final'   ,   ste: ''},
##	    {ty: 'Char', co: 'Bird',          ar: 'Billy',  sta: 'Final'   ,   ste: ''}
##	]
##	for i, row in enumerate(DATA):
##		#row['SORT_FIELD'] = i
##		row['id'] = i
##		row['entity_type'] = 'Drit'
##		row['thumbnail'] = ''
##
##
##	grid = Controller(None,
##		              lazy = False,
##		              name = 'gs2gsdhw',
##	                  #grouping_NEW_CONFIG = 'a',
##		              app_id_REFACTOR_2015 = ['gsgsdhw', 'gs2gsdhw'],
##		              columnConfig = [{'code': ' ',  'nicename':'...'},
##	                                  FilmStripColumn(width=20),
##	                                  {'code': 'id', 'nicename':'ID', 'psrivate':True},
##	                                  {'code': ty,   'nicename':'Type'},
##	                                  {'code': et,   'nicename':'Entity Type'},
##	                                  {'code': co,   'nicename':'Name'},
##	                                  {'code': sta,  'nicename':'Status'},
##	                                  {'code': ar,   'nicename':'Artist'},
##	                                  {'code': ste,  'nicename':'Step'}])
##	grid.load(DATA)
##	#grid.setViewLayout('cardView')
##	grid.VIEW.closeEvent = lambda x: grid.settingsSave()
##
##	dialog = QtGui.QDialog(None)
##	l = QtGui.QVBoxLayout(dialog)
##	dialog.setLayout(l)
##
##	butt = QtGui.QPushButton('Reload')
##	butt.clicked.connect(lambda: grid.load(DATA))
##
##	import _ModelTest as m
##	# ModelTest doesnt work w grouping
##	m.ModelTest(grid.model())
##
##	l.addLayout(grid.mainLayout)
##	l.addWidget(butt)
##
##	import qshot.qt.darkscheme
##	qshot.qt.darkscheme.applyScheme(grid.gridView)
##
##
##	dialog.move(1000,100)
##	dialog.resize(700,600)
##	dialog.show()
##	if not standalone:
##		qapp.exec_()
##
##	"""
##
##	grid.VIEW.closeEvent = lambda x: grid.settingsSave()
##
##	widget = QtGui.QWidget(None)
##	lay = QtGui.QVBoxLayout(widget)
##	lay.addWidget(grid.gridView)
##
##	butt = QtGui.QPushButton('Add Shit')
##	lay.addWidget(butt)
##	import scratch
##
##	def injectRow(*x):
##		reload(scratch)
##		scratch.injectRow(grid)
##	butt.clicked.connect(injectRow)
##
##	import qshot.qt.darkscheme
##	qshot.qt.darkscheme.applyScheme(widget)
##	widget.resize(400, 600)
##	widget.show()
##	"""
##
##if __name__=='__main__':
##	_demo()
