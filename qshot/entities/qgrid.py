from __future__ import division
import time
from qshot import Path
from qshot.qt import QtCore, QtGui, Qt
import qshot.icons2 as qicons
import qshot.qgrid.data as qgrid_data
import qshot.qgrid.delegates as qgrid_delegates
import qshot.qgrid.editors as qgrid_editors
import qshot.qgrid.columns as qgrid_columns
import qshot.config as CONFIG
import qshot.qgrid.config as QGRID_CONFIG2
import qshot.config_tasks as config_tasks
import qshot.gui.menus
import qshot.qt.qthelpers as qth
COLORS = QGRID_CONFIG2.colors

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


		painter.save()

		cell = index.internalPointer().itemData[index.column()]

		if cell['isGroupingRow']:
			return self.paintGroupRow(painter, option, index, cell)

		self.paintBackground(painter, option, index)

		if cell.get('pixmap'):
			painter.drawPixmap((option.rect.left() + 2),
						       option.rect.y()+2, cell['pixmap'])

		if cell._rowSourceData.get('entity_type')=='Note'\
		   and cell._rowSourceData.get('closed'):
			# closed notes textColor hack
			fontColor = QtGui.QColor(155,155,155)
		else:
			fontColor, bacgr = self.getColors(painter, option, index, cell)
			#tGui.QColor(*COLORS['text'][1])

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


class EntityCodeDelegate(qgrid_delegates.BaseDelegate):
	def paint(self, painter, option, index):
##		import qshot.entities.qgrid
##		qshot.entities.qgrid.paint(self, painter, option, index)
##
##def paint(self, painter, option, index):
##	if 1:
		painter.save()

		data = index.internalPointer().itemData[index.column()]
		value = data['value']

		if data['isGroupingRow']:
			return self.paintGroupRow(painter, option, index, data)

		self.paintBackground(painter, option, index)

		font = QtGui.QFont()
		font.setBold(True)
		painter.setFont(font)

		fontColor = QtGui.QColor(*COLORS['text'][1])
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

class StatusColumn(qgrid_columns.Column):
	_defaults = {
		'datatype': 'int', # we'll be sorting by status weight
		'name': 'status',
		'nicename': 'Status',
		'cellClass': 123, # defined below
		'cellDelegateClass': 123, # defined below
		'cellContextMenu': 123, # defined below,
		'showMenuOnDoubleClick': True,
		'width': 25,
		'copyable': False,
		'progressBar': True
	}
	def __init__(self, *args, **kwargs):
		super(StatusColumn, self).__init__(*args, **kwargs)

	def contextmenu(self):
		return None

	def save(self):
		pass


class StatusCell(qgrid_data.Cell):
	_icons = qshot.config_tasks.STATUSES._icons
	_lazy = False
	#pixmaps = {}

	def __init__(self, *args, **kwargs):
		self.pixmap = ''
		super(StatusCell, self).__init__(*args, **kwargs)
		#import qshot.config_tasks
		#st = qshot.config_tasks.STATUSES


	def set_data(self):
		tm = time.time()

		import qshot.scratch
		#reload(qshot.scratch)
		qshot.scratch.StatusCell_set_data(self)

		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data


	def PIXMAP(self, img):
		if img not in self.pixmaps:
			self.pixmaps[img] = QtGui.QPixmap(img)
		return self.pixmaps[img]


class StatusDelegate(qgrid_delegates.BaseDelegate):
	def paint(self, painter, option, index, data=None):
		if qshot.scratch.RELOAD_STATUS_PAINT:
			reload(qshot.scratch)
		qshot.scratch.StatusDelegate__paint(self, painter, option, index, data)



class StatusContextMenu(qshot.gui.menus.ViewContextMenu):
	set_status = QtCore.pyqtSignal(unicode, list, unicode)
	#column_config = StatusColumn()

	__debug = qshot.loggers.register_logger('StatusContextMenu').debug

	def add_items_first(self):
		pass

	def add_items_last(self):
		self.addSeparator()
		self.makeAction('Show History',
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
		#self.set_status.emit(ids, status_code)
		ids = [e.sourcedata['id'] for e in self.selected]

		self.signal_command.emit('save_multiple', {'colname': self.first.columnConfig.code,
				                                   'ids': ids,
				                                   'value':status_code})


StatusColumn._defaults['cellClass'] = StatusCell
StatusColumn._defaults['cellDelegateClass'] = StatusDelegate
StatusColumn._defaults['cellContextMenu'] = StatusContextMenu


# ==============================================================================

class IntCell(qgrid_data.Cell):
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


class HideZeroCell(qgrid_data.Cell):
	"""Dont't display anything if value is zero or less"""
	_lazy = True
	def set_data(self):
		tm = time.time()
		self.value = self._rowSourceData.get(self._columnConfig.code)
		self.value_sort = str(self.value)
		if self.value in (666, -1, 0, '', None):
			self.value_display = ''
			self.value_grouping = 'None'
		else:
			self.value_display = self.value_grouping = str(self.value)
		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data


# ------------------------------------------------------------------------------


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


class TimeCodeCell(IntCell): # downported from 3.0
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


class PathCell(qshot.qgrid.data.Cell):
	def set_data(self):
		from qshot.projectpaths.resolve_path import expand_basepath
		self.value_display = self.value_sort = self.value_group = self.value
		if not getattr(self._columnConfig, 'isFileName', None):
			self.value_edit = expand_basepath(self._rowSourceData['project']['path_root'],
				                              self.value)

	def validate(self, value):
		if getattr(self._columnConfig, 'isFileName', None):
			return True, value, ''
		from qshot.projectpaths.resolve_path import _normpath
		project_root = _normpath(self._rowSourceData['project']['path_root'])
		path = _normpath(value).replace(project_root+'/', '')
		return True, path, ''

class PathContextMenu(qshot.gui.menus.ViewContextMenu):

	def __init__(self, *args, **kwargs):
		super(PathContextMenu, self).__init__(*args, **kwargs)
		self._changePathsAction = None

	def add_items_first(self):
		self.makeAction('Open Folder', self.openFolder, icon=qicons.folder_open)
		super(PathContextMenu, self).add_items_first()

	def add_items(self):
		super(PathContextMenu, self).add_items()
		self.makeAction('Search/replace paths', self.changePaths)


	def openFolder(self):
		from qshot.projectpaths.resolve_path import expand_basepath
		key = self.first.columnConfig.code
		entities = self.selectedEntities()
		project_root = entities[0]['project']['path_root']
		paths = []
		files = []
		for x in self.selectedEntities():
			p = Path(expand_basepath(project_root, x[key]))
			if p.exists():
				if p.isfile():
					files.append(p)
				else:
					paths.append(p)
		paths = set(paths)
		for p in paths:
			p.startfile()
		if len(files)==1:
			files[0].selectfile()
		elif files:
			for p in [x.parent for x in files]:
				p.startfile()

	def changePaths(self):
		app = qshot._get_app_from_parent(self)
		if not self._changePathsAction:
			from qshot.gui.widgets.filepath_widgets import ChangePathsAction
			entities = self.selectedEntities()
			self.changePathsAction = \
			    ChangePathsAction(app, self.first.sourcedata['entity_type'],
			                      self.first.columnConfig.code,
			                      getEntitiesFunction=self.selectedEntities)
		self.changePathsAction.showGui(self)



class PathColumn(qgrid_columns.Column):
	_defaults = {
		'datatype': 'str',
	    'editable': True,
		#'cellDelegateClass': PathDelegate,
		'cellClass': PathCell,
		'cellContextMenu': PathContextMenu,
	    'showTooltip': True,
	    'wordwrap': True,
	}


class AnimDaysCell(qshot.qgrid.data.Cell):

	def set_data(self):
		tm = time.time()
		rowdata = self._rowSourceData
		if rowdata['cut_duration'] and rowdata['sec_per_day']:
			self.value = (rowdata['cut_duration'] / 24) / rowdata['sec_per_day']
			self.value_display = self.value_grouping = '%s d' % round(self.value, 1)
			self.value_sort = self.value
		else:
			self.value_display = self.value_grouping = self.value = self.value_sort = ''

		self._cellTime = time.time()-tm

	def clear(self):
		for k in ('value','value_display','value_sort'):
			self.__dict__.pop(k,None)
