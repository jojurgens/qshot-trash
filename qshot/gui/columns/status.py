import qshot
from qshot import config_tasks as config_tasks
import qshot.gui.columns.icon_columns as icon_columns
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


class StatusColumn(icon_columns.IconColumn):
	def __init__(self, *args, **kwargs):
		self._defaults = self.statusStepThingsDefaults()
		self._statuses = {}
		super(StatusColumn, self).__init__(*args, **kwargs)

	def statusStepThingsDefaults(self):
		return {
			'datatype': '  int', # we'll be sorting by status weight
			'code':        'status',
			'width':       25,
			'copyable':    False,
			'cellProgressBar': True,
			'cellDelegateClass': icon_columns.IconTextDelegate,
			'cellContextMenu': StatusContextMenu,
			'showMenuOnDoubleClick': True}

	def statusStepThings(self, rowObjectX):
		key = (rowObjectX['entity_type'], rowObjectX['projectname'])
		if key not in self._statuses:
			self._statuses[key] = config_tasks.get_statuses(*key)
		return self._statuses[key]

	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		code = rowDataX[self.code]
		if not code:
			return self._empty

		entry = [x for x in self.statusStepThings(rowDataX) if x.code==code]
		if not entry:
			data = self._empty._shared_state
		else:
			entry = entry[0]
			data = {'value':   entry,
			        'display': entry.name,
			        'group':   entry.name,
			        'sort':    entry.weight,
			        'pixmap':  entry.icon.getQPixmap() if entry.icon else None,
			        'hello':   'asd2qded2'}
		return data


class StepColumn(StatusColumn):
	def __init__(self, *args, **kwargs):
		self._defaults = self.statusStepThingsDefaults()
		super(StatusColumn, self).__init__(*args, **kwargs)

	def statusStepThingsDefaults(self):
		defaults = super(StepColumn, self).statusStepThingsDefaults()
		defaults.update({'code': 'step',
		                 'cellContextMenu': StepContextMenu})
		return defaults

	def statusStepThings(self, rowDataX):
		return config_tasks.get_steps_all().values()


class StatusContextMenu(ViewContextMenu):
	# This is NOT used by TaskSummary and Task status cells - we use
	# task_menu.ViewContextMenu for that
	_log = qshot.loggers.register_logger(
	    qshot.loggers.get_logname(__file__)+'.StatusContextMenu')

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
		self._log.debug('')
		for entry in self.statusStepThings():
			icon = entry.icon
			if icon:
				icon = icon.getQIcon()
			self.makeAction(entry.name,
		                    lambda x, code=entry.code: self._emit(code),
		                    icon)
		self.addSeparator()
		qth.makeAction(self, 'Clear Status',
				       lambda x: self._emit(''))

	def statusStepThings(self):
		return config_tasks.get_statuses(self.firstEntity['entity_type'],
		                                 self.firstEntity['projectname'])

	def _emit(self, status_code):
		self._log.debug('Emit status: %s' % status_code)
		# TODO: Update this to work same way as saving tasks
		# For example:
		#  {'columns': ['status'],
		#   'entities': [{'code': u'crocodile', 'entity_type': 'Asset',
		#                 'id': 8248, 'status': 'ip'}],
		#   'gridSaveTask2018': 'e3od3owk',
		#   'hello': '_TaskSummaryMenu_base-2371',
		#   'step': 'model',
		#   'values': {'status': 'ip'}}
		args = {'column': self.first.kolumnConfig.code,
		        'entities': qshot.entity_hash(self.selectedEntities()),
		        'hello': 3038,
		        'value': status_code}
		self.signal_command.emit('save_multiple_jan2017', args)

class StepContextMenu(StatusContextMenu):
	_log = qshot.loggers.register_logger(
	    qshot.loggers.get_logname(__file__)+'.StepContextMenu')

	def statusStepThings(self):
		entity_type = self.firstEntity['entity_type']
		if entity_type=='Assetfile':
			entity_type = self.firstEntity['link_type']
		return config_tasks.get_steps3(entity_type, self.firstEntity['projectname'])

