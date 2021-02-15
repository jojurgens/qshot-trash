import time
import datetime as dt
import qshot
from qshot import constants as c
from qshot.qt import QtGui, QtCore, Qt
from qshot.lib.qpath import pathstr
from qshot.qt.color import Color2
import qshot.icons2 as qicons
import qshot.entities.version.summary as summary
import qshot.qgrid2.data as qgrid_data
import qshot.qgrid2.delegates as qgrid_delegates
import qshot.qgrid2.columns as qgrid_columns
import qshot.api.slate

_COLORS = {
    'grey': Color2('grey'),
    'red': Color2('grey'),
    'yellow': Color2('yellow')
}

import qshot.loggers2
_LOGNAME = qshot.loggers2.getLogName(__file__)
NAG = qshot.config.debug2.ANNOYING_LOGGING['Version.cell']

class SlateNameColumn(qgrid_columns.Column):
    _defaults = {
	    'datatype':   'str',
	    'code':       'name',
	    'nicename':   'Shots',
	    'html':       True,
	    'wordwrap':   True,
	    'editable':   False
	}

    def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		name = rowDataX['name']
		entry = {
	        'value':   name,#.replace('_',' '),
	        'display': '<font color=lightgreen>%s</font>' % name,
	        'sort':   name,
	        'pixmap': None,
	        'hello':   'w30idw0'}

		tokens = []
		seqs = [x for x in name[1:].split('/q') if x]
		for seq in seqs:
			seqname = seq[:5]
			shots = seq[6:].split(' ')
			seqshots = ('<font color=lightgreen>q%s</font>_<font color=yellow>%s</font>'
		                % (seqname, ' '.join(shots)))
			tokens.append(seqshots)
		entry['display'] = (' / '.join(tokens))
		return entry

class CountDelegate(qgrid_delegates.BaseDelegate):
	def __init__(self, *args, **kwargs):
		super(CountDelegate, self).__init__(*args, **kwargs)

		self._colors = {
		    'darkGrey': QtGui.QColor('darkgrey'),
		    #'orange':   QtGui.QColor('orange'),
		    'lightblue':   QtGui.QColor('lightblue'),
		    'black':    QtGui.QColor(1,1,1),
		    'yellow':   QtGui.QColor('yellow'),
		    'red':      QtGui.QColor('red'),
		    'orange':   QtGui.QColor('orange'),
		    'grey200':  QtGui.QColor(200,200,200),
		}
	def getColors2019(self, painter, option, index, columnConfig,
                     itemX=None, colConfigX=None, rowDataX=None, cellDataX=None):

		fontColor, bgColor = qgrid_delegates.BaseDelegate.getColors2019(
		    self, painter, option, index, columnConfig, itemX, colConfigX, rowDataX, cellDataX)

		if colConfigX.code=='code' and rowDataX['code'].startswith('z'):
			return self._colors['red'], bgColor

		value = rowDataX['shotcount']
		if colConfigX.code=='shotcount':
			if not value:
				return  self._colors['darkGrey'], bgColor
			elif value==1:
				return  self._colors['darkGrey'], bgColor
			else:
				return  self._colors['orange'], bgColor
		else:
			if value and value > 1:
				return  self._colors['yellow'], bgColor
			elif value==1:
				return  self._colors['lightblue'], bgColor
			else:
				return  self._colors['darkGrey'], bgColor

		return fontColor, bgColor