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
	    'editable':   True
	}

    def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		name = rowDataX['name']
		entry = {
	        'value':   name,#.replace('_',' '),
	        'display': '<font color=lightgreen>%s</font>' % name,
	        'sort':   name,
	        'pixmap': None,
	        'hello':   'w30idw0'}

		if qshot.api.slate._is_default_name(name):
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
		return fontColor, bgColor



class VersionMasterDelegate(qgrid_delegates.CheckBoxDelegate):
    _icons = {}
    # custom icon disabled
    def paint(self, painter, option, index):
	itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)

	step = (rowDataX['step'] \
			if rowDataX['master'] else 'none')
	if step not in self._icons:
	    self._icons[step] = self._get_master_icon(step)
	cellDataX['display'] = self._icons[step]

	# DONT Call CheckboxDelegate.paint, call that class' parent's paint method
	qgrid_delegates.ImageDelegate.paint(self, painter, option, index,
						    self._icons[step] )

    def _get_master_icon(self, step):
	if step in ('','none',None):
	    icon = qicons.gui.transparent
	elif step in ('light','render'):
	    icon = qicons.gui.checkbox_12_blue
	elif step == 'comp':
	    icon = qicons.gui.checkbox_12_green
	else:
	    icon = qicons.gui.checkbox_12_grey
	return icon


def _dataGetter_versionSize(itemX, rowObjectX, colConfigX, rowDataX):
    value = rowDataX[colConfigX.code]
    entry = {'value': value,
		 'sort': value,
		 'display': '',
		 'edit': value}
    if value:
	sizestr = pathstr.size_pretty(None, value)
	entry['display'] = sizestr
	if value < 1048576:
	    entry['group'] = 'Less than 1 mb'
	elif value < 10485760:
	    entry['group'] = '10-100 mb'
	elif value < 104857600:
	    entry['group'] = '10-100 mb'
	elif value < 524288000:
	    entry['group'] = '100-500 mb'
	elif value < 524288000:
	    entry['group'] = '100-500 mb'
	elif value < 1073741824:
	    entry['group'] = '500 mb-1 gb'
	else:
	    entry['group'] = sizestr.split('.')[0]+' gb'
	entry['groupSort'] = value
    return entry


class VersionErrorCell(qgrid_data.Cell):
    def set_data(self):
	tm = time.time()

	data = self._celldata
	self.value = data and data or ''
	self.value_display = ''
	if self.value:
	    self.value_display = self.value_edit = ', '.join(self.value)
	self.value_sort = self.value_display

	self._time = time.time()-tm
	return self.value_display