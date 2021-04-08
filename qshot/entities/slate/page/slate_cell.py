import time
import datetime as dt

import qshot
from qshot import qgrid
from qshot import constants as c
from qshot.qt import QtGui, QtCore, Qt
from qshot.lib.qpath import pathstr
import qshot.qt.style.colors as clr
import qshot.icons2 as qicons
import qshot.api.slate

from qshot import loggers
NAG = qshot.config.debug2.ANNOYING_LOGGING['Version.cell']

class SlateNameColumn(qgrid.columns.Column):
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

class CountDelegate(qgrid.delegates.BaseDelegate):
	def __init__(self, *args, **kwargs):
		super(CountDelegate, self).__init__(*args, **kwargs)
		clr.slateColumns.count.init()

		#self._colors = {
		#    'darkGrey': clr.slateColumns.count.grey.QColor,
		#    'orange':   clr.slateColumns.count.orange.QColor,
		#    'lightblue':clr.slateColumns.count.blue.QColor,
		#    'yellow':   clr.slateColumns.count.yellow.QColor,
		#    'orange':   clr.slateColumns.count.orange.QColor,
		#}
	def getColors2019(self, painter, option, index, columnConfig,
                     itemX=None, colConfigX=None, rowDataX=None, cellDataX=None):

		fontColor, bgColor = qgrid.delegates.BaseDelegate.getColors2019(
		    self, painter, option, index, columnConfig, itemX, colConfigX, rowDataX, cellDataX)

		value = rowDataX['shotcount']
		colors = clr.slateColumns.count
		if colConfigX.code=='shotcount':
			if not value:
				return  colors.countDefault._qcolor, bgColor
			elif value==1:
				return  colors.countDefault._qcolor, bgColor
			else:
				return  colors.countMultiple._qcolor, bgColor
		else:
			if value and value > 1:
				return  colors.codeMultiple._qcolor, bgColor
			elif value==1:
				return  colors.codeSingle._qcolor, bgColor
			else:
				return  self._colors['darkGrey'], bgColor

		return fontColor, bgColor