# -*- coding: utf-8-*-
import sys, os
#from qscripts_config import icondir
from qshot.qt import QtCore, QtGui
import qshot.icons2 as qicons

dirname = os.path.dirname
here = dirname(dirname(dirname(dirname(__file__))))
for i, p in enumerate(sys.path):
	if 'qshot' in p and p!=here:
		sys.path[i] = here
		break
if not any(['qshot' in x for x in sys.path]):
	sys.path.append(here)


from qshot.lib.qpath import Path
from qshot.lib.dicts import sdict
from qshot.qt.color import Color2
#import gui as gui

#icon = 'S:/pipeline/qScripts/qScripts_jj/qscripts/packages/qshot/qcut_1_1/qshot/ui/icons/'
iconpath = qicons._ROOT / 'icons/ball'
#qicons._ROOT

def veryVerify(old_value, new_value):
	return iconpath + '/red_16-128/red_128.png'

def image_getter(data, size):
	img = data['value'].replace('jpXg','png')# % size
	return img

def image_groupText_getter(data):
	return Path(data['value']).name

COLUMNS = [{
        'code': 'image',
        'nicename': 'kuk',
        'datatype': 'image',
        'editable': False,
        'width': 100,
        'thumbnail_sizes': [(64,36),(128,72),(320,180)],
        'image_ratio': 1.7777 #16:9
    },{
        'code': 'icon',
        'datatype': 'icon',
        'hoverImage': qicons.balls.yellow,
        'editable': True
    },{
        'code': 'checkbox',
        'datatype': 'bool',
        'iconOn':    r'C:\Users\joju\Documents\_SYNC\qscripts_jj2\qscripts\packages\gui\resources\gui\checkbox_tiny_on.png',
        'iconOff':   r'C:\Users\joju\Documents\_SYNC\qscripts_jj2\qscripts\packages\gui\resources\gui\checkbox_tiny_off.png',
        'editable': True
    },{
        'code': 'num',
        'datatype': 'int',
        'editable': False,
        'min': 10,
        'max': 20,
        'default': 11,
        'backgroundColor': ([(242, 227, 225), (36,50,38)],
                            [(237, 219, 216), (33,45,32)])
    },{
        'code': 'int',
        'datatype': 'int',
        'editable': True,
        'min': 10,
        'max': 20,
        'default': 11,
        'backgroundColor': ([(228, 228, 240), (36,42,51)],
                            [(222, 222, 240), (31,37,44)])
    },{
        'code': 'unicode',
        'datatype': 'text',
        'editable': True,
        'backgroundColor': ([(228,242,225), (50,36,48)],
	                         [(219,237,216), (44,32,45)])
    },{
        'code': 'html',
        'datatype': 'str',
        'editable': True,
        'wordwrap': True,
        'html': True,
        'width': 60,
    },
    {
        'code': 'misc',
        'datatype': 'str',
        'editable': False,
        'backgroundColor': ([(242, 227, 225), (36,50,38)],
                            [(237, 219, 216), (33,45,32)]) # dark row > windows theme / dark theme
    },
    {
        'code': 'progressBar',
        'name': 'ProgressBar',
        'datatype': 'int',
        'delegate': 'ProgressBar',
        'editable': True,
        'backgroundColor': ([(242, 227, 225), (36,50,38)],
                            [(237, 219, 216), (33,45,32)]) # dark row > windows theme / dark theme
    }
]


DATA = [{
        'int': 21,
        'unicode': {'value': u'àáâãä', 'textColor': Color2('darkGreen')},
        'misc': {'font': {'bold': True}, 'value': 'bold'},
        #'txtcolor': {'textColor':'},
    },{
        'int': 12,
        'unicode': {'value': u'àáâãä', 'textColor': Color2('green')},
        'misc': {'font': {'italics': True}, 'value': 'italics'},
    },{
        'int': 15,
        'unicode': u'ìíîï',
        'html': '<form><input type="checkbox" name="vehicle" value="1">I have a bike<form>',
        'misc': {'font': {'bold': True, 'italics': True}, 'value': 'bold/italics'}
    },{
        'int':  2,
        'unicode': u'ðñòóô',
        'misc': {'font': {'strikeOut': True}, 'value': 'strikeOut'}
    },{
        'int':  1,
        'unicode': u'ùúûüýþÿ',
        'misc': {'font': {'pixelSize': 16}, 'value': 'pixelSize'}
    },{
        'int':  3,
        'unicode': u'ßaeoæåöø',
        #'misc': {'value': 'align QVariant', 'align': QtCore.QVariant(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)}},
    },
    {'int':  7.4,  'unicode': u'Æ',     'icon': qicons.balls.blue},
    {'int':  7.5,  'unicode': u'Ø',     'icon': qicons.balls.grey},
    {'int':   88,  'unicode': u'Å',     'icon': qicons.balls.red},
    {'int':    5,  'unicode': u'',        'misc': {'value': 'right',      'align': 'right'}},
    {'int':   36,  'unicode': u'ÀÁÂÃÄ',   'misc': {'value': 'center',     'align': 'center'}},
    {'int':   88,  'unicode': u'ÇÈÉÊË',   'misc': {'value':'darkRed',     'backgroundColor': QtCore.Qt.darkRed}},
    {'int':  -18,  'unicode': u'ÇÈÉÊË',   'misc': {'value':'darkGreen',   'backgroundColor': 'darkGreen'}},
    {'int':  199,  'unicode': u'ÙÚÛÜÝÞŸ'     },
    {'int':  7.3,  'unicode': u'ßAEOÆÅÖØ'     },
    {'int':   -2,  'unicode': u'ø'     },
    {'int':    0,  'unicode': u';',      },
    {'int':   -0,  'unicode': u'.',      },
    {'int':   -1,  'unicode': {'value': 'tuv', 'textColor': Color2('blue')}},
    {'int':  222,  'unicode': {'value': 'xyz', 'textColor': Color2('red')}},
    {'int':  1.6,  'unicode': u'a'     },
    {'int':  1.6,  'unicode': u'A'     },
    {'int':  1.6,  'unicode': u'bb'     },
    {'int':  1.6,  'unicode': u'c'     }
]


#balls = ['%s/%s.png' % (iconpath, x) for x in 'blue green yellow'.split(' ')]
from random import randint
for i,d in enumerate(DATA):
	#d['link'] = '<a href="x">s001</a><br><a href="x">s002</a><br><a href="x">s003</a><br>'
	d['checkbox'] = (False,True)[randint(0,1)]
	d['misc'] = ('a','b','c','d','e')[randint(0,4)]
	d['progressBar'] = range(1,101)[randint(0,99)]
	d['image']  = qicons.ICONS + 'BigBuckBunny_640.png'
	if not d.get('icon'):
		d['icon'] = qicons.balls.green
	d['html']   = d.get('html', '''<b>Bold</b>,
<em>emphasized</em>,
<b>bold</b>,
<strong>strong</strong>,
<i>italic</i>,
plain,
<font color=red>color</font>,
<font size=+1>larger</font>,
<font size=-1>smaller</font>,
<del>struckthrough</del>,
<code>Computer Code</code>''')

#DATA[5]['image'] = ''


for i, row in enumerate(DATA):
	row.update({
	    'num': i,
	})
	for k in [c['code'] for c in COLUMNS]:
		if k not in row:
			row[k] = None

##from qshot.sql.util.write_csv import write_csv
##write_csv(DATA[0].keys(), [d.values() for d in

# ------------------------------------------------------------------------------

from qshot.qgrid.controller import Controller
#from qshot.qgrid._dependencies.window2

class DemoWindow(QtGui.QMainWindow):
	def __init__(self, parent=None):
		super(DemoWindow, self).__init__(parent)

		self.centralwidget = QtGui.QWidget(self)
		self.verticalLayout = QtGui.QVBoxLayout(self.centralwidget)
		self.setCentralWidget(self.centralwidget)

		self.grid = Controller(
		    name = 'qGrid Demo',
			app_id = ['demo', '1'],
			data = DATA,
			columnConfig = COLUMNS,
		    #globalGridConfig = {'showGridLines': True, 'hoverCells': True}
		)

		self.verticalLayout.addWidget(self.grid.VIEW)
		self.resize(1100, 800)

##app = QtGui.QApplication([])
##window = DemoWindow()
##window.show()
##app.exec_()

def _profile():
	print 'START PROFILINGx'

	# http://code.google.com/appengine/kb/commontasks.html#profiling
	import cProfile, pstats, StringIO


	def profile_main(func):
		# This is the main function for profiling
		# We've renamed our original main() above to real_main()
		prof = cProfile.Profile()
		prof = prof.runctx(func, globals(), locals())
		stats = pstats.Stats(prof)
		stats.sort_stats("time")  # Or cumulative, time
		stats.print_stats(1000)  # 80 = how many to print

	profile_main('DemoWindow2.launch(data=DATA, columns=COLUMNS, dark=False, sysexit=False)')
	raw_input('')


if __name__=='__main__':
	#app = QtGui.QApplication([])
	#from qshot.qgrid._dependencies.window2 import launch, applyScheme, DarkScheme
	#DarkScheme().generateScheme()
	from qshot.qt.launch import launch
	launch(DemoWindow, dark=True)
#	launch(DemoWindow, dark=True)
##	app = QtGui.QApplication([])
##	window = DemoWindow()
##
##	if len(sys.argv)>1 and sys.argv[1] == 'profile':
##		window = DemoWindow()

	#DemoWindow2.launch(data=DATA, columns=COLUMNS, dark=True, decoration=True)
	#sys.exit(app.exec_())