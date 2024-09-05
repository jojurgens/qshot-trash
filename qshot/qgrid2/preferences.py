from __future__ import print_function, absolute_import
from qshot.qsix import map2, unicode

__all__ = ['GridPreferences']
import time
import qshot
from qshot.lib import helpers as h
from qshot import loggers
from . import config as cnf
_LOG = loggers.getLogger('qshot.PREFS.grid')


class GridPreferences(object):
	def __init__(self, parent, qsettingsRefactorHack2024=None):
		_LOG.nag("Init GridPreferences for '%s'" % parent.objectName())
		self._grid = parent
		self.objectName = parent.objectName()+'/GridPreferences'
		self.app18 = qshot.connect_app2018(self, parent.appGrid)
		self._qsettingsRefactorHack2024 = qsettingsRefactorHack2024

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
		_LOG.nag('')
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
		data = dict(
			(k, v) for k, v in self.__dict__.items()
			if not k.startswith('_') and k not in ('objectName','app18','DADDY')
		)
		return data

	def savedSettings(self, qsettings=None):
		tm = time.time()
		if self._qsettingsRefactorHack2024:
			from qshot.qt.QtCore import QSettings
			qsettings = QSettings(*self._qsettingsRefactorHack2024)
			settings = {k: qsettings.value(k) for k in qsettings.allKeys()}
			if 'GRID-DEMO-2024' in settings:
				settings = settings['GRID-DEMO-2024'] # eh...
		else:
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

		# Deb hack
		if hasattr(self.app18.preferences2018, '_fix_string_bools'):
			self.app18.preferences2018._fix_string_bools(settings)
		_LOG.debug('Read grid settings in %s seconds' % round(time.time()-tm, 3))
		return settings

	def update(self):
		"""Update ``GridPreferences`` to match current gui state"""
		_LOG.nag('')
		grid = self._grid
		if not grid:
			# Perhaps building this page failed? Not sure if we should keep saving
			# preferences or abort when that happens. Discuss!
			pass
		columnsWidth_current = list(grid.gridView.getColumnWidths().items())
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
			'grouping2018':   grid.gridGrouping(),
			'appliedDefaultGrouping': True,
		    'autoCollapseGroups': self.autoCollapseGroups
			}
		if cnf.COLUMNS_RESTORE_DEFAULTS:
			columnsVersion = getattr(grid.COLUMNS, '_columnsVersion', None)
			if columnsVersion:
				currentState['columnsVersion'] = columnsVersion

		try:
			# fixme 2018 Project page - TypeError: int() argument must be a string or a number, not 'NoneType'
			slected = map2(int, [x.sourcedata['id'] \
			                    for x in grid.VIEW.getSelected()])
		except (ValueError, TypeError):
			# fails on Task statusbox; id = 'ip', 'rej', etc
			slected = [x.sourcedata['id'] for x in grid.VIEW.getSelected()]

		currentState['selected'] = slected
		self.__dict__.update(currentState)
		return currentState

	def print_(self):
		dct = self.__dict__
		for k in {
			'columnsVersion'
			'currentView',
			'columnsWidth',
			'columnsHidden',
			'columnsVisible',
			'columnOrder',
			'sort2016',
			'grouping2018',
			'appliedDefaultGrouping',
			'autoCollapseGroups',
		}:
			if k in dct:
				value = unicode(self.__dict__[k])
				if len(value) > 175:
					value = value[:150] + '...'
				print('{:<23}{}'.format(k, value))

"""


	def __restoreDefaults(self): # deprecating
		self.__log.info('%s - Apply preferences' % self._logName)
		self._RESTORE_DEFAULTS = True
		self.savedSettings.setDefaults(preserve=['currentView',
		                                         'autoCollapseGroups','selected'])
		#self._loadGrid(self.DATA.gridRows18)
		#self.applyPreferences()
		v = self.VIEW
		visible = [x['code'] for x in self.COLUMNS._initialColumnConfig if not x['hidden']]
		for col, conf in self.COLUMNS._initialColumnConfig.items():
			v.setColumnHidden(conf['hidden'])

		def doIt():
			columnOrder = self.COLUMNS.getColName

			header = self.gridView.header()
			for col in self.COLUMNS:
				header.resizeSection(col.num, col.width)

			for col in self.COLUMNS._initialColumnConfig:
				if col.get('hidden'):
					self.VIEW.hideColumn(col['code'])
				else:
					self.VIEW.showColumn(col['code'])

			for i, col in enumerate(self.COLUMNS._initialColumnConfig):
				logicalIndex = header.logicalIndex(i)
				header.moveSection(logicalIndex,i)

		# This is buggy, but running it several times seems to help. Deal with later
		from qshot.qt import BlockAppSignals
		with BlockAppSignals():
			for i in range2(5):
				doIt()

		if self.gridConfig['defaultGrouping']:
			self.setGroupingNEW(self.gridConfig['defaultGrouping'], 'restorePreferences')
"""