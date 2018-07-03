__all__ = ['GridPreferences']
import time
import qshot
from qshot.lib import helpers as h
from qshot.qt import QtCore, QtGui

import qshot.loggers2 as lg
_LOG = lg.register_logger('qshot.PREFS.grid')


class GridPreferences(object):
	def __init__(self, parent):
		_LOG.debug("Init GridPreferences for '%s'" % parent.objectName())
		self._grid = parent
		self.objectName = parent.objectName()+'/GridPreferences'
		self.app18 = qshot.connect_app2018(self, parent.appGrid)

		self.setDefaults()
		settings = self.savedSettings()
		self.__dict__.update(settings)

	def __getitem__(self, key):
		return self.__dict__[key]

	def get(self, key, default=qshot.NULL):
		_LOG.nag2(key)
		if key not in self.__dict__:
			if default != qshot.NULL:
				return default
			else:
				raise KeyError(key)
		return self.__dict__[key]

	def setDefaults(self, preserve=None):
		_LOG.debug('')
		if preserve:
			preservedValues = dict((k, getattr(self, k)) for k in preserve)
		self.columnOrder        = None
		self.columnsHidden      = None
		self.columnsHidden      = None
		self.columnsVisible     = None
		self.currentView        = None
		self.grouping2018       = None
		self.defaultGrouping    = None
		self.defaultSorting     = None
		self.sort2016           = None
		self.columnsWidth       = {}
		self.selected           = []
		self.autoCollapseGroups = False
		self.appliedDefaultGrouping = False
		if preserve:
			for k, v in preservedValues.items():
				setattr(self, k, v)

	def getAll(self):
		_LOG.debug('')
		data = dict((k,v) for k, v in self.__dict__.items()
		            if not k.startswith('_') and k not in ('objectName','app18','DADDY'))
		return data

	def qsettings(self):
		qshot.RAISE_HELL('qsettings')
		_LOG.debug('')
		qsettings = QtCore.QSettings(*qshot.__id__)
		qsettings.beginGroup('views:'+self._grid.objectName2018)
		return qsettings

	def savedSettings(self, qsettings=None):
		tm = time.time()
		if not self.app18:
			return {}
		if not self.app18.preferences2018:
			return {}
		settings = self.app18.preferences2018.get(self._grid.objectName(), {})

		# Do some cleanup of saved column values
		settings['columnsHidden']   = h.list_unique(settings.get('columnsHidden', []))
		settings['columnsVisible']  = h.list_unique(settings.get('columnsVisible', []))

		# Apply default grouping - this is only done first time gui is shown
		if not settings.get('grouping2018') \
		   and self._grid.gridConfig['defaultGrouping']\
		   and not settings.get('appliedDefaultGrouping'):
			settings['grouping2018'] = self._grid.gridConfig['defaultGrouping']
		settings['appliedDefaultGrouping'] = True

		self.app18.preferences2018._fix_string_bools(settings)
		_LOG.debug('Read grid settings in %s seconds' % round(time.time()-tm, 3))
		return settings

	def update(self):
		"""Update ``self`` to match current gui state"""
		_LOG.debug('')
		grid = self._grid
		if not grid:
			# Perhaps building this page failed? Not sure if we should keep saving
			# preferences or abort when that happens. Discuss!
			pass
		columnsWidth_current = grid.gridView.getColumnWidths().items()
		columnsWidth_current = dict((k,v) for k,v in columnsWidth_current if v>0)
		columnsWidth_saved = self.columnsWidth
		columnsWidth_saved.update(columnsWidth_current)

		for col in grid.COLUMNS:
			if col.saveWidthMinimum \
		       and columnsWidth_saved.get(col.code, 9999) < col.saveWidthMinimum:
				columnsWidth_saved[col.code] = col.saveWidthMinimum
			if not col.saveWidth:
				columnsWidth_saved.pop(col.code,None)

		currentState = {
		    'currentView':    grid.viewManager.currentViewType,
			'columnsWidth':   columnsWidth_saved,
			'columnsHidden':  [c['name'] for c in grid.COLUMNS.getHidden()],
			'columnsVisible': [c['name'] for c in grid.COLUMNS.getVisible()],
			'columnOrder':    [c['name'] for c in grid.gridView.getColumnOrder()],
			'sort2016':       grid.MODEL.modelSortConfig,
			'grouping2017':  self.get('grouping2017', []),
			'appliedDefaultGrouping': True,
		    'autoCollapseGroups': self.autoCollapseGroups
			}

		try:
			# fixme 2018 Project page - TypeError: int() argument must be a string or a number, not 'NoneType'
			slected = map(int, [x.sourcedata['id'] \
			                    for x in grid.VIEW.getSelected()])
		except ValueError, TypeError:
			# fails on Task statusbox; id = 'ip', 'rej', etc
			slected = [x.sourcedata['id'] for x in grid.VIEW.getSelected()]

		currentState['selected'] = slected
		self.__dict__.update(currentState)
		return currentState
