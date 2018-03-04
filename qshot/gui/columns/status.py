# CRLF
import qshot
from qshot import config_tasks as config_tasks
from qshot.gui.columns.icon_columns import IconColumn
from qshot.gui.menus import ViewContextMenu, QtCore
from qshot.qgrid2 import delegates as qgrid_delegates
from qshot.qt import Qt, qthelpers as qth

class StatusDelegate(qgrid_delegates.BaseDelegate):
	def paint(self, painter, option, index):
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)

		if itemX.isGroupingRow:
			return self.paintGroupRow(painter, option, index)

		self.paintBackground(painter, option, index, colConfigX)
		r = option.rect
		x, y, w, h  = r.x(), r.y(), r.width(), r.height()

		DRAW_CENTERED = True
		##if colConfigX.cellProgressBar:
		##	colConfigX.cellProgressBar
	##
		### todo; Statuses on  Solan1 takes
		##if QCONFIG.NEW_STYLE_STATUSES\
		##   and cellDataX['display'] \
		##   and colConfigX.cellProgressBar\
		##   and cellDataX['cellDataX'].code not in ('rej', 'omt','hld'):
		##	draw_progress_bar(painter, cell, x, y+16, w, 2)

		painter.setPen(self.cachedColors('fontColor'))

		if cellDataX['pixmap']:
			if w > 30:
				painter.drawPixmap(x+3, y+2, cellDataX['pixmap'])
				painter.drawText(x + 20,
								 y + 2,
								 w - 6,
								 h - 2,
								 Qt.AlignLeft | Qt.AlignTop,
								 cellDataX['display'])
			elif DRAW_CENTERED:
				# narrow column; draw icon centered
				painter.drawPixmap((w - cellDataX['pixmap'].rect().width()) / 2 + x,
								   y + 3,
								   cellDataX['pixmap'])
			else:
				painter.drawPixmap(x+2, y+2, cellDataX['pixmap'])
		else:
			painter.drawText(x + 2,
						     y + 2,
						     w - 6,
						     h - 2,
						     Qt.AlignLeft | Qt.AlignTop,
						     cellDataX['display'])


class StatusColumn(IconColumn):

	def __init__(self, *args, **kwargs):
		self._defaults = self.defaults()
		super(StatusColumn, self).__init__(*args, **kwargs)

	def defaults(self):
		return {
			'datatype': '  int', # we'll be sorting by status weight
			'name':        'status',
			'nicename':    'Status',
			'width':       25,
			'copyable':    False,
			'cellProgressBar': True,
			'cellDelegateClass': StatusDelegate,
			'cellContextMenu': StatusContextMenu,
			'showMenuOnDoubleClick': True}


	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		status_code = rowDataX[self.code]
		if not status_code:
			return self._empty

		statuses = config_tasks.get_statuses(rowDataX['entity_type'],
		                                     rowDataX['projectname'])
		status = [st for st in statuses if st.code==status_code]
		if not status:
			entry = {'value': '',
			         'display': '',
			         'group': 'none',
			         'sort': 'zzzzz',
			         'pixmap': None,
			         'hello':   '142t1341tf'}
		else:
			#icon = self._iconCache
			entry = {'value':   status[0],
			         'display': status[0].name,
			         'group':   status[0].name,
			         'sort':    status[0].weight,
			         'pixmap':  status[0].icon.getQPixmap() if status[0].icon else None,
			         'hello':   '42651t14t14t3'}
		return entry


class StatusContextMenu(ViewContextMenu):
	# This is NOT used by TaskSummary and Task status cells - we use
	# task_menu.ViewContextMenu for that
	set_status = QtCore.pyqtSignal(unicode, list, unicode)
	__debug = qshot.loggers.register_logger('StatusContextMenu').debug

	def add_items_first(self):
		pass

	def add_items_last(self):
		self.addSeparator()
		self.makeAction('Show History',
				        self.SHOW_HISTORY_FUCK_YEAH)
		columnName = self.first.kolumnConfig.nicename
		self.makeAction('Show History (%s)' % columnName,
				        self.SHOW_HISTORY_FUCK_YEAH_column)

	def add_items(self):
		self.__debug('')
		statuses = config_tasks.get_statuses(self.data['entity_type'],
		                                     self.data['projectname'])

		for status in statuses:
			icon = status.icon
			if icon:
				icon = icon.getQIcon()
			self.makeAction(status.name,
						    lambda x, status_code=status.code: self._emit(status_code),
						    icon)
		self.addSeparator()

		qth.makeAction(self, 'Clear Status',
				       lambda x: self._emit(''))
	setup_menu = add_items

	def _emit(self, status_code):
		# TODO: Update this to work same way as saving tasks
		# For example:
		##  {'columns': ['status'],
		##   'entities': [{'code': u'crocodile', 'entity_type': 'Asset',
		##                 'id': 8248, 'status': 'ip'}],
		##   'gridSaveTask2018': 'e3od3owk',
		##   'hello': '_TaskSummaryMenu_base-2371',
		##   'step': 'model',
		##   'values': {'status': 'ip'}}

		self.__debug('emit_set_status %s' % (status_code))
		args = {'column': self.first.kolumnConfig.code,
		        'entities': [x['_HASH'] for x in self.selectedEntities()],
		        'hello': 3038,
		        'value': status_code}
		self.signal_command.emit('save_multiple_jan2017', args)
