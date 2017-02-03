import time
import qshot
from qshot import Path
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.qgrid.data as qgrid_data
import qshot.qgrid.columns as qgrid_columns
import qshot.qgrid.delegates as qgrid_delegates
import qshot.gui.menus




class _TempIntCell(qgrid_data.Cell):
	_lazy = True
	def set_data(self):
		tm = time.time()
		#import locale
		#locale.setlocale(locale.LC_ALL, 'en_US')
		self.value = self._rowSourceData.get(self._columnConfig.code)
		self.value_sort = str(self.value)
		if self.value is None:
			self.value_display = ''
		elif self.value > 9999:
			self.value_display = self.value_grouping = "{:,}".format(self.value).replace(',',' ')
		else:
			self.value_display = self.value_grouping = str(self.value)
		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data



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


class TimeCodeCell(_TempIntCell): # downported from 3.0
	def __init__(self, *args, **kwargs):
		super(TimeCodeCell, self).__init__(*args, **kwargs)

	def set_data(self):
		tm = time.time()
		rowdata = self._rowSourceData
		self.value = rowdata[self.colName.replace('_tc', '')]
		if 1:#self._columnConfig.showTimeCode:
			fps = rowdata['project']['fps'] or 24
			from qshot.lib.edl import f2t
			self.value_display = f2t(self.value, fps)
		else:
			super(TimeCodeCell, self).set_data()
		self._cellTime = time.time()-tm


class TimeCodeDelegate(qgrid_delegates.BaseDelegate): # downported from 3.0
	def createEditor(self, parent, option, index):
		item = index.internalPointer()
		self.eeditor = qgrid_editors.TextLineEditor(parent,
		                                            readOnly = not self.editable)
		self.eeditor.setAlignment(
		    QtCore.Qt.AlignLeft|QtCore.Qt.AlignTop|QtCore.Qt.AlignTrailing)
		self.parent().isEditing = True # must be included in all createEditor methods
		return self.eeditor

	def setEditorData(self, editor, index):
		cell = index.internalPointer().getCell(index.column())
		value = cell.value_display
		if value is None: # original db field is NULL
			value = ''
		editor.setValue(value)

	def setModelData(self, spinBox, model, index):
		if self.columnSingle.showTimeCode:
			return
		super(TimeCodeDelegate, self).setModelData(spinBox, model, index)


class TimeCodeColumn(qgrid_columns.Column): # downported from 3.0
	showTimeCode = False
	_defaults = {
		'datatype': 'int',
		#'name': 'current_step',
		#'nicename': 'Current Step',
		'cellClass': TimeCodeCell,
		'cellDelegateClass': TimeCodeDelegate, # defined below
		#'cellContextMenu': 123, # defined below,
		#'showMenuOnDoubleClick': True,
		#'width': 25,
		#'copyable': False,
		#'progressBar': True
	}

	def _customHeaderActions(self, headerMenu):
		from qshot.qt import QtGui, Qt, QtCore
		from qshot.qt.qthelpers import makeAction
		actionGroup = QtGui.QActionGroup(headerMenu, enabled=True)
		makeAction(headerMenu, 'Show Frame Numbers',
				   lambda: self.toggleTimecodeDisplay(headerMenu, False),
				   actionGroup = actionGroup,
				   checkable = True,
				   checked = not self.showTimeCode)
		makeAction(headerMenu, 'Show Timecode',
				   lambda: self.toggleTimecodeDisplay(headerMenu, True),
				   actionGroup = actionGroup,
				   checkable = True,
				   checked = self.showTimeCode)
		headerMenu.addSeparator()

	def toggleTimecodeDisplay(self, headerMenu, state):
		self.__class__.showTimeCode = state
		v = headerMenu.parent().parent()
		v.showPopupMessage('Reload for changes to take effect')
FrameNumberColumn = TimeCodeColumn



class EditSummaryCell(qgrid_data.Cell):
	def set_data(self):
		tm = time.time()
		data = self._rowSourceData
		self.value_grouping = '%s fr' % data['cut_duration']
		self.value_sort = data['edit_in']

##		self.value = dict(
##		    cut    = '%s - %s' % (data['cut_in'].value_display,
##		                          data['cut_out'].value_display),
##		    cut_tc = '%s - %s' % (data['cut_in_tc'].value_display,
##		                          data['cut_out_tc'].value_display),
##		    edit   = '%s - %s' % (data['edit_in'].value_display,
##		                          data['edit_out'].value_display),
##		    edit_tc= '%s - %s' % (data['edit_in_tc'].value_display,
##		                          data['edit_out_tc'].value_display),
##		    lenght = '%s fr - %s' % (data['cut_duration'].value_display,
##		                             data['seconds'].value_display))
##		self.value_edit = (
##		    '%s - %s' % (data['cut_in'].value_display,
##					     data['cut_out'].value_display) +\
##		    '\n%s - %s' % (data['cut_in_tc'].value_display,
##					       data['cut_out_tc'].value_display) +\
##		    '\n%s - %s' % (data['edit_in'].value_display,
##					       data['edit_out'].value_display) +\
##		    '\n%s - %s' % (data['edit_in_tc'].value_display,
##					       data['edit_out_tc'].value_display) +\
##		    '\n%s fr - %s' % (data['cut_duration'].value_display,
##		                             data['seconds'].value_display))

class EditSummaryDelegate(qgrid_delegates.BaseDelegate):
	def __init__(self, *args, **kwargs):
		super(EditSummaryDelegate, self).__init__(*args, **kwargs)
		self._pens = {
		    'orange': QtGui.QPen(QtGui.QColor('orange')),
		    'green':QtGui.QPen(QtGui.QColor('#99ff99')),
		    'blue':QtGui.QPen(QtGui.QColor('lightBlue'))}

	def paint(self, painter, option, index):
		r = option.rect
		item   = index.internalPointer()
		cell   = item.itemData[index.column()]
		data   = item.itemDataDict
		cut    = '%s - %s' % (data['cut_in'].value_display,
		                      data['cut_out'].value_display)
		cut_tc = '%s - %s' % (data['cut_in_tc'].value_display,
		                      data['cut_out_tc'].value_display)
		edit   = '%s - %s' % (data['edit_in'].value_display,
		                      data['edit_out'].value_display)
		edit_tc= '%s - %s' % (data['edit_in_tc'].value_display,
		                      data['edit_out_tc'].value_display)
		lenght = '%s fr - %s' % (data['cut_duration'].value_display,
		                         data['seconds'].value_display)

		self.paintBackground(painter, option, index, cell)

		x, y, h = r.x()+3, r.y()+2, r.height()
		w = r.width()-7
		lineHeight = 20
		heightOffset = 0
		align = Qt.AlignRight | Qt.AlignTop

		painter.setPen(self._pens['green'])
		painter.drawText(x, y+heightOffset, w, lineHeight, align, cut)

		if h > heightOffset + 27:
			heightOffset += 20
			painter.setPen(self._pens['blue'])
			painter.drawText(x, y+heightOffset, w, lineHeight, align, edit)

		if h > heightOffset + 27:
			heightOffset += 20
			painter.setPen(self._pens['orange'])
			painter.drawText(x, y+heightOffset, w, lineHeight, align, lenght)

		if h > heightOffset + 32:
			heightOffset += 25
			painter.setPen(self._pens['green'])
			painter.drawText(x, y+heightOffset, w, lineHeight, align, cut_tc)

			if h > heightOffset + 27:
				heightOffset += 20
				painter.setPen(self._pens['blue'])
				painter.drawText(x, y+heightOffset, w, lineHeight, align, edit_tc)

		painter.setPen(self._pens['green'])


	def setEditorData(self, editor, index):
		data = index.internalPointer().itemDataDict
		value = (
		    'Cut: %s - %s'   % (data['cut_in'].value_display,
		                   data['cut_out'].value_display) +\
		    '\nEdit: %s - %s' % (data['edit_in'].value_display,
					       data['edit_out'].value_display) +\
		    '\nCut TC: %s - %s' % (data['cut_in_tc'].value_display,
					       data['cut_out_tc'].value_display) +\
		    '\nEdit TC: %s - %s' % (data['edit_in_tc'].value_display,
		                           data['edit_out_tc'].value_display) +\
		    '\n%s fr - %s' % (data['cut_duration'].value_display,
		                             data['seconds'].value_display))
		editor.setValue(value)
