from qshot.qt import QtCore, QtGui, Qt
import qshot.qgrid.data
import qshot.qgrid.delegates
import qshot.qgrid.config as QGRID_CONFIG2
import qshot.config_tasks as config_tasks
import qshot.gui.menus
COLORS = QGRID_CONFIG2.colors
import qshot.icons as qicons

# merge w project.ProjectDelegate
# decrepate identical class in task_cell

class IconTextDelegate(qshot.qgrid.delegates.BaseDelegate):
	def paint(self, painter, option, index):

		'''Paints an icon on the left of the text'''
##		if data._rowSourceData.get('entity_type')=='Task'\
##		   and data._rowSourceData.get('link_type')=='Shot':
##			font = painter.font()
##			font.setUnderline(True)
##			painter.setFont(font)


		painter.save()

		data = index.internalPointer().itemData[index.column()]

		if data['isGroupingRow']:
			return self.paintGroupRow(painter, option, index, data)

		self.paintBackground(painter, option, index)

		if data.get('pixmap'):
			painter.drawPixmap((option.rect.left() + 2),
			                   option.rect.y()+2, data['pixmap'])

		if data._rowSourceData.get('entity_type')=='Note'\
		   and data._rowSourceData.get('closed'):
			# closed notes textColor hack
			fontColor = QtGui.QColor(155,155,155)
		else:
			fontColor = QtGui.QColor(*COLORS['text'][1])

		painter.setPen(fontColor.toRgb())

		r = option.rect
		value = data['value_display']
		if self.columnSingle.code=='project_entity':
			d = data._rowSourceData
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
			if r.height()<30 and data['_columnConfig']['code'] in ('start_date','due_date'):
				# cheap hack - dont draw both lines pof text when row height is < 30
				value = value.split('\n')[0]
			if r.width() > 50:#hack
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


class EntityCodeDelegate(qshot.qgrid.delegates.BaseDelegate):
	def paint(self, painter, option, index):
		import qshot.entities.qgrid
		reload(qshot.entities.qgrid)
		qshot.entities.qgrid.paint(self, painter, option, index)

def paint(self, painter, option, index):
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



	painter.restore()
	self.drawGrid(painter, option, index)


# ==============================================================================

def __status(): pass

class StatusColumn(qshot.qgrid.columns.Column):
	_defaults = {
	    'datatype': 'status',
	    'name': 'status',
	    'nicename': 'Status',
	    'cellClass': 123, # defined below
	    'cellDelegateClass': 123, # defined below
	    'cellContextMenu': 123 # defined below
	}

	def contextmenu(self):
		return None

	def save(self):
		pass


class StatusCell(qshot.qgrid.data.Cell):
	_icons = qshot.config_tasks.STATUSES._icons
	#pixmaps = {}

	def __init__(self, *args, **kwargs):
		super(StatusCell, self).__init__(*args, **kwargs)
		import qshot.config_tasks
		st = qshot.config_tasks.STATUSES


	def set_data(self):
		data = self._celldata
		if not data:
			return
		self.value = data
		if isinstance(data, basestring):
			status = data
		else:
			status = data.get('status', data.get('status_list', data.get('sg_status_list')))

		status_icon, status_text = self.get_icon(status)
		self.value = data
		self.value_display = status_icon and status_icon or status_text


	def get_icon(self, status):
		if not status:
			self.url = ''
			return '',''

		status_icon = ''
		img = self._icons.get(status)
		if img:
			status_icon = '<img src="file:///%s">' % img
			self.pixmap = self.PIXMAP(img)
			self.url = 'file:///' + unicode(img)
		else:
			self.pixmap = ''

		status_nicename = ''
		if status not in qshot.config_tasks.STATUSES:
			if status.lower() in qshot.config_tasks.STATUSES:
				status_nicename = qshot.config_tasks.STATUSES[status.lower()].name
			else:
				status_nicename = status
		else:
			status_nicename = qshot.config_tasks.STATUSES.get(status).name

		return status_icon, status_nicename


	def PIXMAP(self, img):
		if img not in self.pixmaps:
			self.pixmaps[img] = QtGui.QPixmap(img)
		return self.pixmaps[img]


class StatusDelegate(qshot.qgrid.delegates.BaseDelegate):
	def paint(self, painter, option, index, data=None, pth=''):
		'''Derived from ``camelot.view.controls.delegates.imagedelegate``'''
		data = data or index.internalPointer().itemData[index.column()]

		if data['isGroupingRow']:
			return self.paintGroupRow(painter, option, index, data)
		self.paintBackground(painter, option, index)

		if data['pixmap']:
			painter.drawPixmap((option.rect.width() - data['pixmap'].rect().width()) / 2 + option.rect.x(),
				               option.rect.y() + 3, data['pixmap'])

		if data['pixmap']:
			painter.drawPixmap((option.rect.width() - data['pixmap'].rect().width()) / 2 + option.rect.x(),
				               option.rect.y() + 3, data['pixmap'])


class StatusContextMenu(qshot.gui.menus.ViewContextMenu):
	set_status = QtCore.pyqtSignal(unicode, list, unicode)
	#column_config = StatusColumn()

	__debug = qshot.loggers.register_logger('StatusContextMenu').debug

	def __init__(self, parent, position, selected, columnConfig):
		self.__debug('')
		super(StatusContextMenu, self).__init__(parent, position)


	def setup_menu(self):
		self.__debug('')
		projectname = self.data['projectname']
		statuses = qshot.config_tasks.get_statuses('Shot', projectname, self.step)

		for status in statuses:
			self.makeAction(status.name + ' (%s)' % status.code,
			                lambda x, status_code=status.code: self.emit_set_status(ids, status_code),
			                status.icon.getQIcon())

	def emit_set_status(self, ids, status_code):
		self.__debug('emit_set_status %s - %s' % (ids, status_code))
		self.set_status.emit(ids, status_code)


StatusColumn._defaults['cellClass'] = StatusCell
StatusColumn._defaults['cellDelegateClass'] = StatusDelegate
StatusColumn._defaults['cellContextMenu'] = StatusContextMenu


# ==============================================================================