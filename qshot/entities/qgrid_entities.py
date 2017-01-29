from __future__ import division
import time
import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.config as QCONFIG
import qshot.config_tasks as config_tasks
import qshot.gui.menus
import qshot.qt.qthelpers as qth
import qshot.lib.helpers as h
if qshot.QGRID1:
	import qshot.qgrid.data as qgrid_data
	import qshot.qgrid.columns as qgrid_columns
	import qshot.qgrid.delegates as qgrid_delegates
	import qshot.qgrid.config as QGRID_CONFIG2
else:
	import qshot.qgrid2.data as qgrid_data
	import qshot.qgrid2.columns as qgrid_columns
	import qshot.qgrid2.delegates as qgrid_delegates
	import qshot.qgrid2.config as QGRID_CONFIG2

# merge w project.ProjectDelegate
# deprecate identical class in task_cell

class IconTextDelegate(qgrid_delegates.BaseDelegate):
	def paint(self, painter, option, index):

		'''Paints an icon on the left of the text'''
##		if cell._rowSourceData.get('entity_type')=='Task'\
##		   and cell._rowSourceData.get('link_type')=='Shot':
##			font = painter.font()
##			font.setUnderline(True)
##			painter.setFont(font)
		item, cell = self.getData(index)
		if item.isGroupingRow:
			return self.paintGroupRow(painter, option, index)

		painter.save()
		self.paintBackground(painter, option, index, cell._columnConfig)

		if cell.get('pixmap'):
			painter.drawPixmap((option.rect.left() + 2),
			                   option.rect.y()+2, cell['pixmap'])

		if cell._rowSourceData.get('entity_type')=='Note'\
		   and cell._rowSourceData.get('closed'):
			# closed notes textColor hack
			fontColor = QtGui.QColor(188,188,188)
		else:
			fontColor, bacgr = self.getColors2019(painter, option, index, cell._columnConfig)
			#fontColor = QtGui.QColor(*COLORS['text'][1])
		painter.setPen(fontColor.toRgb())

		r = option.rect
		value = cell['value_display']
		if self.columnSingle.code=='project_entity':
			d = cell._rowSourceData
			painter.drawText(r.x() + 22,
			                 r.y() + 2,
			                 r.width() - 6,
			                 r.height() - 2,
			                 Qt.AlignLeft | Qt.AlignTop,
			                 d['link_code'] or '')
			fontColor = QtGui.QColor(155,155,155)
			painter.setPen(fontColor.toRgb())
			painter.drawText(r.x() + 2,
			                 r.y() + 22,
			                 r.width() - 6,
			                 r.height() - 2,
			                 Qt.AlignLeft | Qt.AlignTop,
			                 '(%s)' % d['projectname'])
		else:
			if r.height()<30 and cell['_columnConfig']['code'] in ('start_date','due_date'):
				# cheap hack - dont draw both lines pof text when row height is < 30
				value = value.split('\n')[0]
			if r.width() > 49:#hack
				painter.drawText(r.x() + 22,
					             r.y() + 2,
					             r.width() - 6,
					             r.height() - 2,
					             Qt.AlignLeft | Qt.AlignTop,
					             value)
			elif r.height() > 30 and r.width() > 30:
				painter.drawText(r.x() + 2,
					             r.y() + 20,
					             r.width() - 6,
					             r.height() - 2,
					             Qt.AlignLeft | Qt.AlignTop,
					             value)
		painter.restore()
		self.drawGrid(painter, option, index)


class __EntityCodeDelegate(qgrid_delegates.BaseDelegate):
##	def paint(self, painter, option, index):
##		import qshot.enti ties.qgrid
##		qshot.entit ies.q grid.paint(self, painter, option, index)

	def paint(self, painter, option, index):
		painter.save()
		item = index.internalPointer()
		data = item.itemData[index.column()]

		if qsconfig.FASTGRID \
		   and isinstance(data, qgrid_data.PlaceHolderCell):
			data = item.replacePlaceHolderCell(index.row(), index.column())
		value = data['value']

		if data['isGroupingRow']:
			return self.paintGroupRow(painter, option, index)

		self.paintBackground(painter, option, index, cell)

		font = QtGui.QFont()
		font.setBold(True)
		painter.setFont(font)

		fontColor = self._CACHED_COLORS['fontQColor']
		#fontColor = QtGui.QColor(235,235,235)
		painter.setPen(fontColor.toRgb())

		r = option.rect

		painter.drawText(r.x()+3,
			             r.y() + 2,
			             r.width() - 6,
			             r.height() - 2,
			             Qt.AlignLeft | Qt.AlignTop,
			             data['value_display'])
		painter.restore()
		self.drawGrid(painter, option, index)



##	note_count = {'open_sticky':0, 'open':0, 'open_todo':0,
##	               'open_comment':0, 'closed':0}
##	tasks = data._rowSourceData.get('tasks')
##	if isinstance(tasks, list):
##		for t in tasks:
##			if t['note_count']:
##				for k in ['open_sticky', 'open', 'open_todo', 'open_comment', 'closed']:
##					note_count[k] += t['note_count'][k]
##	if note_count['open']:
##		if note_count['open_todo']:
##			note_icon = qicons.qshot.note_yellow_10.getQPixmap()
##		else:
##			note_icon = qicons.qshot.note_10.getQPixmap()
##		painter.drawPixmap((r.x()+5),
##		                   option.rect.y()+23, note_icon)
##
##		note_count







# ==============================================================================

def __status(): pass



class StatusCell(qgrid_data.Cell):
	_icons = qshot.config_tasks.STATUSES._icons
	_setDataForSorting = False

##
	def __init__(self, *args, **kwargs):
		#self.pixmap = ''
		super(StatusCell, self).__init__(*args, **kwargs)
		#import qshot.config_tasks
		#st = qshot.config_tasks.STATUSES



class StatusDelegate(qgrid_delegates.BaseDelegate):
	def paint(self, painter, option, index):
		if qshot.REFACTOR2019:
			item, colConfig, rowSourceData, cellData, value_display \
			    = self.getCellData2019(index)
		else:
			item, colConfig, rowSourceData, cellData, value_display \
			    = self.getData(index, refac=True)

		#cell = self.getData(index, True)

		if item.isGroupingRow:
			return self.paintGroupRow(painter, option, index)

		self.paintBackground(painter, option, index, colConfig)
		r = option.rect
		x, y, w, h  = r.x(), r.y(), r.width(), r.height()

		DRAW_CENTERED = True
		##if colConfig.progressBar:
		##	colConfig.progressBar
        ##
		### todo; Statuses on  Solan1 takes
		##if QCONFIG.NEW_STYLE_STATUSES\
		##   and cellData['display'] \
		##   and colConfig.progressBar\
		##   and cellData['cellData'].code not in ('rej', 'omt','hld'):
		##	draw_progress_bar(painter, cell, x, y+16, w, 2)

		painter.setPen(self.cachedColors('fontColor'))

		if cellData['pixmap']:
			if w > 30:
				painter.drawPixmap(x+3, y+2, cellData['pixmap'])
				painter.drawText(x + 20,
					             y + 2,
					             w - 6,
					             h - 2,
					             Qt.AlignLeft | Qt.AlignTop,
				                 cellData['display'])
			elif DRAW_CENTERED:
				# narrow column; draw icon centered
				painter.drawPixmap((w - cellData['pixmap'].rect().width()) / 2 + x,
					               y + 3,
					               cellData['pixmap'])
			else:
				painter.drawPixmap(x+2, y+2, cellData['pixmap'])
		else:
			painter.drawText(x + 2,
				             y + 2,
				             w - 6,
				             h - 2,
				             Qt.AlignLeft | Qt.AlignTop,
				             cellData['display'])



class StatusContextMenu(qshot.gui.menus.ViewContextMenu):
	set_status = QtCore.pyqtSignal(unicode, list, unicode)
	# TODO 2015-06-07: Several status menus - task_menu.TaskStatusMenu, status.StatusContextMenu, qgrid.StatusContextMenu

	__debug = qshot.loggers.register_logger('StatusContextMenu').debug

	def __init__(self, parent, MEGA):
		self.__debug('')
		super(StatusContextMenu, self).__init__(parent, MEGA)

	def add_items_first(self):
		pass

	def add_items_last(self):
		self.addSeparator()
		self.makeAction('Show History FUCK YEAH',
		                self.SHOW_HISTORY_FUCK_YEAH)
		columnName = self.first.columnConfig.nicename
		self.makeAction('Show History (%s)' % columnName,
		                self.SHOW_HISTORY_FUCK_YEAH_column)

	def add_items(self):
		self.__debug('')
		if self.first.columnConfig.code == 'sm_crop':
			statuses = qshot.config_tasks.get_statuses('sm_crop',
	                                           self.data['projectname'])
		else:
			statuses = qshot.config_tasks.get_statuses(self.data['entity_type'],
			                                           self.data['projectname'])

		for status in statuses:
			icon = status.icon
			if icon:
				icon = icon.getQIcon()
			self.makeAction(status.name,
			                lambda x, status_code=status.code: self.emit_set_status(status_code),
			                icon)
		self.addSeparator()

		qth.makeAction(self, 'Clear Status',
		               lambda x: self.emit_set_status(''))
	setup_menu = add_items

	def emit_set_status(self, status_code):
		self.__debug('emit_set_status %s' % (status_code))
		ids = [e.sourcedata['id'] for e in self.selected]

		self.signal_command.emit('save_multiple', {'colname': self.first.columnConfig.code,
		                                           'ids': ids,
		                                           'value':status_code})



class StatusColumn(qgrid_columns.Column):
	#_icons = qshot.config_tasks.STATUSES._icons
	_defaults = {
		'datatype': 'int', # we'll be sorting by status weight
		'name': 'status',
		'nicename': 'Status',
		#'cellClass': 123, # defined below
		'cellDelegateClass': StatusDelegate,
		'cellContextMenu': StatusContextMenu,
		'showMenuOnDoubleClick': True,
		'width': 25,
		'copyable': False,
		'progressBar': True
	}
	empty = {
	    'value': '',
	    'display': '',
	    'group': 'none',
	    'sort': 'zzzzz',
	    'pixmap': None,}

	def __init__(self, *args, **kwargs):
		super(StatusColumn, self).__init__(*args, **kwargs)

	def dataSetter(self, rowdata):
		tm = time.time()
		status_code = rowdata[self.code]
		if not status_code:
			return self.empty

		##entity_type = rowdata['entity_type']
		##projectname = rowdata['projectname']
		project_statuses = qshot.config_tasks.get_statuses(rowdata['entity_type'],
		                                                   rowdata['projectname'],
		                                                   'StatusCell.setCellData')
		status = [st for st in project_statuses if st.code==status_code]
		if not status:
			return {
				'value': '',
				'display': '',
				'group': 'none',
				'sort': 'zzzzz',
			    'pixmap': None,
			}
		else:
			return {
				'value': status[0],
				'display': status[0].name,
				'group': status[0].name,
				'sort': status[0].weight,
				'pixmap': status[0].icon.getQPixmap() if status[0].icon else None
			}

# ==============================================================================

def __currentStep(): pass




class CurrentStepColumn(qgrid_columns.Column):
	_defaults = {
	    'datatype': 'status',
	    'name': 'current_step',
	    'nicename': 'Current Step',
	    'cellClass': 123, # defined below
	    'cellDelegateClass': 123, # defined below
	    'cellContextMenu': 123, # defined below,
	    'showMenuOnDoubleClick': True,
	    'width': 25,
	    'copyable': False,
	    'progressBar': True
	}
	def __init__(self, *args, **kwargs):
		super(CurrentStepColumn, self).__init__(*args, **kwargs)

	def contextmenu(self):
		return None

	def save(self):
		pass


class CurrentStepCell(qgrid_data.Cell):
	_icons = qshot.config_tasks.STATUSES._icons

	def setCellData(self):
		tm = time.time()

		import qshot.scratch
		#reload(qshot.scratch)
		try:
			qshot.scratch.CurrentStepCell_setCellData(self)
		except:
			self.value = None
			self.value_display = 'goddamn error 397387'

		self._cellTime = time.time()-tm


class CurrentStepDelegate(qgrid_delegates.BaseDelegate):
	def paint(self, painter, option, index, data=None):
		if qshot.scratch.RELOAD_CURRENTSTEP_PAINT:
			reload(qshot.scratch)
		qshot.scratch.CurrentStepDelegate__paint(self, painter, option, index)



class CurrentContextMenu(qshot.gui.menus.ViewContextMenu):
	set_status = QtCore.pyqtSignal(unicode, list, unicode)
	#column_config = StatusColumn()

	__debug = qshot.loggers.register_logger('CurrentContextMenu').debug

	def add_items_first(self):
		pass
	def add_items_last(self):
		pass

	def add_items(self):
		self.__debug('')
		statuses = qshot.config_tasks.get_statuses(self.data['entity_type'],
		                                           self.data['projectname'])

		for status in statuses:
			icon = status.icon
			if icon:
				icon = icon.getQIcon()
			self.makeAction(status.name,
			                lambda x, status_code=status.code: self.emit_set_status(status_code),
			                icon)
		self.addSeparator()

		qth.makeAction(self, 'Clear Status',
		               lambda x: self.emit_set_status(''))
	setup_menu = add_items

	def emit_set_status(self, status_code):
		self.__debug('emit_set_status %s' % (status_code))
		#self.set_status.emit(ids, status_code)
		ids = [e.sourcedata['id'] for e in self.selected]

		self.signal_command.emit('save_multiple', {'colname': 'status',
		                                           'ids': ids,
		                                           'value':status_code})


CurrentStepColumn._defaults['cellClass'] = CurrentStepCell
CurrentStepColumn._defaults['cellDelegateClass'] = CurrentStepDelegate
CurrentStepColumn._defaults['cellContextMenu'] = CurrentContextMenu


# ==============================================================================

def __shit(): pass

class IntCell(qgrid_data.Cell):
	_lazy = True
	def setCellData(self):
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
		self._cellTime = time.time()-tm
		return self.value_display



class HideZeroCell(qgrid_data.Cell):
	"""Dont't display anything if value is zero or less"""

	def setCellData(self):
		tm = time.time()
		self.value = self._rowSourceData.get(self._columnConfig.code)
		self.value_sort = str(self.value)
		if self.value in (666, -1, 0, '', None):
			self.value_display = ''
			self.value_grouping = 'None'
		else:
			self.value_display = self.value_grouping = str(self.value)
		self._cellTime = time.time()-tm



class DateCell(qgrid_data.Cell):
	_icons = qshot.config_tasks.STATUSES._icons

	def setCellData(self):
		tm = time.time()
		self.value = self._rowSourceData.get(self._columnConfig.code)
		if self.value:
			datestr = self.value.strftime('%d %B')
			self.value_display = datestr
		else:
			self.value_display = ''

		self._cellTime = time.time()-tm


# ------------------------------------------------------------------------------

def __editorial(): pass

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

	def dataSetter(self, rowdata):
		from qshot.lib.edl import f2t
		value = rowdata[self.code.replace('_tc', '')]
		fps = rowdata['project']['fps'] or 24
		value = f2t(value, fps)
		entry = {'value': value,
		         'display': value}
		self.cache[rowdata['id']] = entry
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
		if qshot.REFACTOR2019:
			item, colConfig, rowSourceData, value, x \
			    = self.getCellData2019(index)
			value_display = value['display']
		else:
			item, colConfig, rowSourceData, value, value_display \
			    = self.getData(index, refac=True)
		r = option.rect

		self.paintBackground(painter, option, index, colConfig)

		x, y, h = r.x()+3, r.y()+2, r.height()
		w = r.width() - 7
		lineHeight = 20
		heightOffset = 0
		align = Qt.AlignRight | Qt.AlignTop

		painter.setPen(self._pens['green'])
		painter.drawText(x, y+heightOffset, w, lineHeight, align, value_display['cut'])

		if h > heightOffset + 27:
			heightOffset += 20
			painter.setPen(self._pens['blue'])
			painter.drawText(x, y+heightOffset, w, lineHeight, align, value_display['edit'])

		if h > heightOffset + 27:
			heightOffset += 20
			painter.setPen(self._pens['orange'])
			painter.drawText(x, y+heightOffset, w, lineHeight, align, value_display['length'])

		if h > heightOffset + 32:
			heightOffset += 25
			painter.setPen(self._pens['green'])
			painter.drawText(x, y+heightOffset, w, lineHeight, align, value_display['cut_tc'])

			if h > heightOffset + 27:
				heightOffset += 20
				painter.setPen(self._pens['blue'])
				painter.drawText(x, y+heightOffset, w, lineHeight, align, value_display['edit_tc'])

		painter.setPen(self._pens['green'])

##	def setEditorData(self, editor, index):
##		if qshot.REFACTOR2019:
##			item, colConfig, rowSourceData, value, value_display \
##			    = self.getCellData2019(index)
##		else:
##			item, colConfig, rowSourceData, value, value_display \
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

	def dataSetter(self, data):
		tm = time.time()

		fps = data['project']['fps'] or 24
		from qshot.lib.edl import f2t

		values = {
		    'cut_in':      data['cut_in'],
		    'cut_out':     data['cut_out'],
		    'cut_in_tc':   f2t(data['cut_in'], fps),
		    'cut_out_tc':  f2t(data['cut_out'], fps),
		    'edit_in':     data['edit_in'],
		    'edit_out':    data['edit_out'],
		    'edit_in_tc':  f2t(data['edit_in'], fps),
		    'edit_out_tc': f2t(data['edit_out'], fps),
		    'cut_duration': data['cut_duration'],
		    'seconds': data['seconds']}

		entry = {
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
		return entry


def __moreshit(): pass

class PathColumn(qgrid_columns.Column):
	_defaults = {
		'datatype': 'str',
		#'name': 'status',
		#'nicename': 'Status',
		#'cellClass': 123, # defined below
		#'cellDelegateClass': 123, # defined below
		'cellContextMenu': 123, # defined below,
		'showMenuOnDoubleClick': True,
		#'width': 25,
		'copyable': False,
		#'progressBar': True
	}
	def __init__(self, *args, **kwargs):
		super(PathColumn, self).__init__(*args, **kwargs)

	def contextmenu(self):
		return None

	def save(self):
		pass


class AnimDaysCell(qgrid_data.Cell):

	def set_data(self):
		tm = time.time()
		rowdata = self._rowSourceData
		self.value = (rowdata['cut_duration'] / 24) / rowdata['sec_per_day']
		self.value_display = self.value_grouping = '%s d' % round(self.value, 1)
		self.value_sort = self.value
		self._cellTime = time.time()-tm




class __ListOfThings(qgrid_data.Cell):

	def setCellData(self):
		tm = time.time()
		super(ListOfThings, self).setCellData()

		#self.value = self._rowSourceData.get(self._columnConfig.code)
		#self.value = sourcedata
		if self.value:
			#self.value_sort = str(self.value)
			self.value_display = ', '.join([x.strip() for x in self.value.split('\n') if x])
			self.value_edit = self.value_display +', '
		else:
			#self.value_sort = 'zzzzzz'
			self.value_edit = self.value_display = ''

		self.value_edit = self.value_display
		self._cellTime = time.time()-tm

	def validate(self, value):
		if value:
			value = '\n'.join([x.strip() for x in value.split(',') if x])
		return True, value, ''