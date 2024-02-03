from __future__ import division
from qshot.qsix import basestring
import qshot
from qshot import qgrid
from qshot import loggers
import qshot.config.tasks as config_tasks
import qshot.gui.columns.icon_columns as icon_columns
from qshot.gui.menus import ViewContextMenu
from qshot.qt import Qt, qthelpers as qth
"""
class StatusDelegate(qgrid.delegates.BaseDelegate):
	def paint(self, painter, option, index):
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)

		if itemX.isGroupingRow:
			return self.paintGroupRow(painter, option, index)

		self.paintBackground(painter, option, index, colConfigX)
		r = option.rect
		x, y, w, h  = r.x(), r.y(), r.width(), r.height()

		DRAW_CENTERED = True
		painter.setPen(self.cachedColors('cachedColors_fontColor'))

		if cellDataX['pixmap']:
			if w > 50:
				painter.drawPixmap(x+3, y+2, cellDataX['pixmap'])
				painter.drawText(x + 20,
								 y + 2,
								 w - 6,
								 h - 2,
								 Qt.AlignLeft | Qt.AlignTop,
								 cellDataX['display'])
			elif DRAW_CENTERED:
				# narrow column; draw icon centered
				painter.drawPixmap((w - cellDataX['pixmap'].rect().width()) // 2 + x,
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

"""
class StatusColumn(qgrid.columns.Column):
	def __init__(self, *args, **kwargs):
		self._defaults = self.statusStepThingsDefaults()

		if kwargs.get('editable') is False:
			# Only using this to display the icon, for example on TaskWorkPivot page
			self._defaults['cellContextMenu'] = None

		self._entries_by_code = {st.code: st for st in config_tasks.get_all_statuses()}
		self._entries_by_name = {st.name: st for st in config_tasks.get_all_statuses()}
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
			'showMenuOnDoubleClick': True
		}

	def statusStepThings(self, rowObjectX):
		#qshot.RAISE_HELL('statusStepThings')
		key = (rowObjectX['entity_type'], rowObjectX['projectname'])
		if key not in self._entries_by_code:
			self._entries_by_code[key] = config_tasks.get_statuses(*key)
		return self._entries_by_code[key]

	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
		status = rowDataX[self.code]
		if not status:
			return self._empty
		if isinstance(status, basestring):
			status_name = status
			status = self._entries_by_code.get(status, self._entries_by_name.get(status))
		else:
			status_name = status.code

		if not status:
			# unknown status
			data = {
				'value':   status_name,
				'display': status_name,
				'group':   status_name,
				'sort':    '0',
				'pixmap':  None,
				'offsetText': False,
				'hello':   '2w30u30'
			}
		else:
			data = {
				'value':   status,
				'display': status.name,
				'group':   status.name,
				'sort':    status.weight,
				'pixmap':  status.icon.QPixmap,
				'hello':   'asd2qded2'
			}
		return data


class StatusColumn2(StatusColumn):
	def __init__(self, *args, **kwargs):
		self._entries_by_code = {st.code: st for st in config_tasks.get_all_statuses()}
		self._entries_by_name = {st.name: st for st in config_tasks.get_all_statuses()}
		qgrid.columns.Column.__init__(
			self,
			datatype = kwargs.pop('datatype', 'int'),
			code = kwargs.pop('code', 'status'),
			width = kwargs.pop('width', 25),
			copyable = kwargs.pop('copyable', False),
			cellProgressBar = kwargs.pop('cellProgressBar', True),
			cellDelegateClass = kwargs.pop('cellDelegateClass', icon_columns.IconTextDelegate),
			cellContextMenu = kwargs.pop('cellContextMenu', StatusContextMenu),
			showMenuOnDoubleClick = kwargs.pop('showMenuOnDoubleClick', True),
			*args, **kwargs
		)


class StepColumn(StatusColumn):
	def __init__(self, *args, **kwargs):
		self._defaults = self.statusStepThingsDefaults()
		super(StepColumn, self).__init__(*args, **kwargs)

	def statusStepThingsDefaults(self):
		defaults = super(StepColumn, self).statusStepThingsDefaults()
		defaults.update({
			'code': 'step',
			'cellContextMenu': StepContextMenu
		})
		return defaults

	def statusStepThings(self, rowDataX):
		return list(config_tasks.get_steps_all().values())


class StatusContextMenu(ViewContextMenu):
	# This is NOT used by TaskSummary and Task status cells - we use
	# task_menu.ViewContextMenu for that
	_log = loggers.getLogger(__name__+'.StatusContextMenu')

	def add_items_first(self):
		pass

	def add_items_last(self):
		self.addSeparator()
		self.makeAction('Show History', self.showHistoryWindow)
		columnName = self.first.kolumnConfig.nicename
		self.makeAction('Show History (%s)' % columnName,
				        self.showColumnHistoryWindow)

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
		return config_tasks.get_statuses(
			self.firstEntity['entity_type'],
			self.firstEntity.get('projectname', '')
		)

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
		args = {
			'column': self.first.kolumnConfig.code,
			'entities': qshot._entity_hash(self.selectedEntities()),
			'hello': 3038,
			'value': status_code
		}
		self.signal_command.emit('save_multiple_jan2017', args)

class StepContextMenu(StatusContextMenu):
	_log = loggers.getLogger(__name__+'.StepContextMenu')

	def statusStepThings(self):
		entity_type = self.firstEntity['entity_type']
		if entity_type=='Assetfile':
			entity_type = self.firstEntity['link_type']
		return config_tasks.get_steps(entity_type, self.firstEntity['projectname'])


class StatusContextMenu2(StatusContextMenu):
	REFACTOR_MENUS_2022 = True

	# Similar to the above, but takes entity_type argument, rather than just using the
	# entity type of the selected row. This is necessary in order to show statuses for
	# different type - for example Task or Version statuses on a PlayList row

	def __init__(self, parent, column, entities, entity_type='', **kwargs):
		self._entity_type_override_goddamnit = entity_type
		super(StatusContextMenu2, self).__init__(parent)

	def statusStepThings(self):
		return config_tasks.get_statuses(self._entity_type_override_goddamnit, self.firstEntity['projectname'])

