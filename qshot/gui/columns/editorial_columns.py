import time
import qshot
from qshot import Path
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.qgrid2.data as qgrid_data
import qshot.qgrid2.columns as qgrid_columns
import qshot.qgrid2.delegates as qgrid_delegates
import qshot.gui.menus




class SecondsCell(qgrid_data.Cell):
	def setCellData(self):
		tm = time.time()
		rowdata = self._rowSourceData
		self.value = rowdata['seconds']
		self.value_display = rowdata['seconds']
		if rowdata['cut_duration']:
			self.value_sort = '%05d' % rowdata['cut_duration']
		else:
			self.value_sort = 'zzzzzz'
		self._cellTime = time.time()-tm


##class TimeCodeCell(IntCell): # downported from 3.0
##	def __init__(self, *args, **kwargs):
##		super(TimeCodeCell, self).__init__(*args, **kwargs)
##
##	def set_data(self):
##		tm = time.time()
##		rowdata = self._rowSourceData
##		self.value = rowdata[self.colName.replace('_tc', '')]
##		if 1:#self._columnConfig.showTimeCode:
##			fps = rowdata['project']['fps'] or 24
##			from qshot.lib.edl import f2t
##			self.value_display = f2t(self.value, fps)
##		else:
##			super(TimeCodeCell, self).set_data()
##		self._cellTime = time.time()-tm


class TimeCodeDelegate(qgrid_delegates.BaseDelegate):
	pass
##	def createEditor(self, parent, option, index):
##		item = index.internalPointer()
##		self.eeditor = qgrid_editors.TextLineEditor(parent,
##		                                            readOnly = not self.editable)
##		self.eeditor.setAlignment(
##		    QtCore.Qt.AlignLeft|QtCore.Qt.AlignTop|QtCore.Qt.AlignTrailing)
##		self.parent().isEditing = True # must be included in all createEditor methods
##		return self.eeditor
##
##	def setEditorData(self, editor, index):
##		cell = index.internalPointer().getCell(index.column())
##		value = cell.value_display
##		if value is None: # original db field is NULL
##			value = ''
##		editor.setValue(value)
##
##	def setModelData(self, spinBox, model, index):
##		if self.columnSingle.showTimeCode:
##			return
##		super(TimeCodeDelegate, self).setModelData(spinBox, model, index)


class TimeCodeColumn(qgrid_columns.Column):
	showTimeCode = False
	_defaults = {
		'datatype': 'int',
		'cellDelegateClass': TimeCodeDelegate,
		'width': 100,
	}
	def __init__(self, *args, **kwargs):
		self.cache = {}
		super(TimeCodeColumn, self).__init__(*args, **kwargs)

	def dataSetter(self, item, rowObject, colConfigX, rowDataX):
		from qshot.lib.edl import f2t
		value = rowDataX[self.code.replace('_tc', '')]
		fps = rowDataX['project']['fps'] or 24
		value = f2t(value, fps)
		entry = {'value': value,
		         'display': value}
		self.cache[rowDataX['id']] = entry
		return entry

##	def customHeaderActions(self, headerMenu):
##		from qshot.qt import QtGui, Qt, QtCore
##		from qshot.qt.qthelpers import makeAction
##		actionGroup = QtGui.QActionGroup(headerMenu, enabled=True)
##		makeAction(headerMenu, 'Show Frame Numbers',
##				   lambda: self.toggleTimecodeDisplay(headerMenu, False),
##				   actionGroup = actionGroup,
##				   checkable = True,
##				   checked = not self.showTimeCode)
##		makeAction(headerMenu, 'Show Timecode',
##				   lambda: self.toggleTimecodeDisplay(headerMenu, True),
##				   actionGroup = actionGroup,
##				   checkable = True,
##				   checked = self.showTimeCode)
##		headerMenu.addSeparator()
##
##	def toggleTimecodeDisplay(self, headerMenu, state):
##		self.__class__.showTimeCode = state
##		v = headerMenu.parent().parent()
##		v.showPopupMessage('Reload for changes to take effect')


class EditSummaryDelegate(qgrid_delegates.BaseDelegate):
	def __init__(self, *args, **kwargs):
		super(EditSummaryDelegate, self).__init__(*args, **kwargs)
		self._pens = {
		    'orange': QtGui.QPen(QtGui.QColor('orange')),
		    'green':QtGui.QPen(QtGui.QColor('#99ff99')),
		    'blue':QtGui.QPen(QtGui.QColor('lightBlue'))}


	def paint(self, painter, option, index):
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
		data = cellDataX['display']
		r = option.rect

		self.paintBackground(painter, option, index, colConfigX)

		x, y, h = r.x()+3, r.y()+2, r.height()
		w = r.width() - 7
		lineHeight = 20
		heightOffset = 0
		align = Qt.AlignRight | Qt.AlignTop

		painter.setPen(self._pens['green'])
		painter.drawText(x, y+heightOffset, w, lineHeight, align, data['cut'])

		if h > heightOffset + 27:
			heightOffset += 20
			painter.setPen(self._pens['blue'])
			painter.drawText(x, y+heightOffset, w, lineHeight, align, data['edit'])

		if h > heightOffset + 27:
			heightOffset += 20
			painter.setPen(self._pens['orange'])
			painter.drawText(x, y+heightOffset, w, lineHeight, align, data['length'])

		if h > heightOffset + 32:
			heightOffset += 25
			painter.setPen(self._pens['green'])
			painter.drawText(x, y+heightOffset, w, lineHeight, align, data['cut_tc'])

			if h > heightOffset + 27:
				heightOffset += 20
				painter.setPen(self._pens['blue'])
				painter.drawText(x, y+heightOffset, w, lineHeight, align, data['edit_tc'])

		painter.setPen(self._pens['green'])


##	def setEditorData(self, editor, index):
##		if qshot.REFACTOR2019:
##			item, colConfig, rowDataX, value, value_display \
##			    = self.getCellData2019(index)
##		else:
##			item, colConfig, rowDataX, value, value_display \
##			    = self.getData(index, refac=True)
##
##		value = (
##		    'Cut: %s - %s'   % (data['cut_in'].value_display,
##		                   data['cut_out'].value_display) +\
##		    '\nEdit: %s - %s' % (data['edit_in'].value_display,
##					       data['edit_out'].value_display) +\
##		    '\nCut TC: %s - %s' % (data['cut_in_tc'].value_display,
##					       data['cut_out_tc'].value_display) +\
##		    '\nEdit TC: %s - %s' % (data['edit_in_tc'].value_display,
##		                           data['edit_out_tc'].value_display) +\
##		    '\n%s fr - %s' % (data['cut_duration'].value_display,
##		                             data['seconds'].value_display))
##		editor.setValue(value)


class EditSummaryColumn(qgrid_columns.Column):
	_defaults = {'code': 'edit_summary',
	             'cellDelegateClass': EditSummaryDelegate,
	             'width': 150}

	def __init__(self, *args, **kwargs):
		super(EditSummaryColumn, self).__init__(*args, **kwargs)
		self._cache = {}

	def dataSetter(self, item, rowObject, colConfigX, rowDataX):
		tm = time.time()
		d = rowDataX
		from qshot.lib.edl import f2t
		fps = d['project']['fps'] or 24

		values = {
		    'cut_in':      d['cut_in'],
		    'cut_out':     d['cut_out'],
		    'cut_in_tc':   f2t(d['cut_in'], fps),
		    'cut_out_tc':  f2t(d['cut_out'], fps),
		    'edit_in':     d['edit_in'],
		    'edit_out':    d['edit_out'],
		    'edit_in_tc':  f2t(d['edit_in'], fps),
		    'edit_out_tc': f2t(d['edit_out'], fps),
		    'cut_duration': d['cut_duration'],
		    'seconds': d['seconds']}

		cellDataX = {
		    'value': values,
		    'group': '%s fr' % values['cut_duration'],
		    'sort': values['edit_in'],
		    'display': dict(
		        cut     = '%s - %s' % (values['cut_in'],     values['cut_out']),
		        cut_tc  = '%s - %s' % (values['cut_in_tc'],  values['cut_out_tc']),
		        edit    = '%s - %s' % (values['edit_in'],    values['edit_out']),
		        edit_tc = '%s - %s' % (values['edit_in_tc'], values['edit_out_tc']),
		        length  = '%s fr - %s' % (values['cut_duration'], values['seconds'])),
		    'edit': (
		        'Cut: %s - %s'      % (values['cut_in'], values['cut_out']) +\
		        '\nEdit: %s - %s'   % (values['edit_in'], values['edit_out']) +\
		        '\nCut TC:%s - %s'  % (values['cut_in_tc'], values['cut_out_tc']) +\
		        '\nEdit TC:%s - %s' % (values['edit_in_tc'], values['edit_out_tc']) +\
		        '\n%s fr - %s sec'  % (values['cut_duration'], values['seconds']))}
		return cellDataX
