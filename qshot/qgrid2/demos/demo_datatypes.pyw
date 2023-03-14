# -*- coding: utf-8-*-
from __future__ import absolute_import
import sys, os

import _bootstrap
from _bootstrap import Controller

import qshot
from qshot.qt import QtCore, QtGui
import qshot.icons2 as qicons
from qshot import Path
from qshot.lib.dicts import sdict
from qshot.qt.color import Color2

class QgridDemoApp(qshot.core.DemoApplication):
	pass

if __name__=='__main__':
	qapp = QtGui.QApplication([])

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

COLUMNS = [
    {
        'code': 'image',
        'nicename': 'Picture',
        'datatype': 'thumbnail',
        'editable': False,
        'width': 100,
		# unsupported argument: thumbnail_sizes': [(64,36),(128,72),(320,180)],
        'image_ratio': 1.7777 #16:9
    },
    {
        'code': 'icon',
        'datatype': 'icon',
        'hoverImage': qicons.balls.yellow,
        'editable': True
    },{
        'code': 'checkbox',
        'datatype': 'bool',
        # unsupported argument - use custom checBox icons: 'iconOn':    qicons.Icon(r'C:\Users\joju\Documents\_SYNC\qscripts_jj2\qscripts\packages\gui\resources\gui\checkbox_tiny_on.png').QPixmap,
        # unsupported argument - use custom checBox icons:'iconOff':   qicons.Icon(r'C:\Users\joju\Documents\_SYNC\qscripts_jj2\qscripts\packages\gui\resources\gui\checkbox_tiny_off.png').QPixmap,
        'editable': True
    },{
        'code': 'num',
        'datatype': 'int',
        'editable': False,
        # unsupported arguments (should be restored): 'min': 10,
        # unsupported arguments (should be restored): 'max': 20,
        # unsupported arguments (should be restored): 'default': 11,
        'backgroundColor': ([(242, 227, 225), (36,50,38)],
                            [(237, 219, 216), (33,45,32)])
    },{
        'code': 'int',
        'datatype': 'int',
        'editable': True,
        #'min': 10,
        #'max': 20,
        #'default': 11,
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
        'width': 150,
    },
    {
        'code': 'misc',
        'datatype': 'str',
        'editable': False,
        'backgroundColor': ([(242, 227, 225), (36,50,38)],
                            [(237, 219, 216), (33,45,32)]) # dark row > windows theme / dark theme
    },
##    {
##        'code': 'progressBar',
##        'name': 'ProgressBar',
##        'datatype': 'int',
##        'delegate': 'ProgressBar',
##        'editable': True,
##        'backgroundColor': ([(242, 227, 225), (36,50,38)],
##                            [(237, 219, 216), (33,45,32)]) # dark row > windows theme / dark theme
##    }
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
for i, d in enumerate(DATA):
	#d['link'] = '<a href="x">s001</a><br><a href="x">s002</a><br><a href="x">s003</a><br>'
	d['id'] = i
	d['checkbox'] = (False,True)[randint(0,1)]
	d['misc'] = ('a','b','c','d','e')[randint(0,4)]
	d['progressBar'] = range(1,101)[randint(0,99)]
	d['image']  = qicons.ICONS + 'BigBuckBunny_640.png'
	if not d.get('icon'):
		d['icon'] = qicons.balls.green

	d['html']   = d.get('html', ('<b>Bold</b>,'
	                             ' <em>emphasized</em>,'
	                             ' <b>bold</b>,'
	                             ' <strong>strong</strong>,'
	                             ' <i>italic</i>,'
	                             ' plain,'
	                             ' <font color=red>color</font>,'
	                             ' <font size=+1>larger</font>,'
	                             ' <font size=-1>smaller</font>,'
	                             ' <del>struckthrough</del>,'
	                             ' <code>Computer Code</code>'))
	d['_thumbnail'] = str({#'created_at': '594000',
	                       #'ext': u'png',
	                       'filmstrip_frames': 16,
	                       #'filmstrip_gapsize': 11L,
	                       'filmstrip_path': qshot.STORAGE + '/thumbnails/big_buck_bunny/Version/67/08_a-team_001_filmstrip_%i.jpg',
	                       'filmstrip_sizes': '320',
	                       #'moved': True,
	                       #'shot_id': 1757L,
	                       #'source': u'S:/pipeline/qshot_test_projects/big_buck_bunny/output/08_a-team/001/COMP/v003/BBB_08_a-team_001_COMP.%04d.%s',
	                       #'source_in': 1L,
	                       #'source_out': 175L,
	                       #'step': 'comp',
	                       'thumbnail_path': qshot.STORAGE + '/thumbnails/big_buck_bunny/Version/67/08_a-team_001_thumbnail_%i.jpg',
	                       'thumbnail_sizes': [64, 128, 240, 320, 512, 720],
	                       #'thumbnail_sourceframe': 89,
	                       #'time_convert': 7.335,
	                       #'version_id': 1757L
	                       })

#DATA[5]['image'] = ''


for i, row in enumerate(DATA):
	row.update({
	    'num': i,
	})
	for k in [c['code'] for c in COLUMNS]:
		if k not in row:
			row[k] = None

if __name__=='__main__':
	_bootstrap.run_demo('Qgrid-DataTypes', COLUMNS, DATA, size=(650, 800))