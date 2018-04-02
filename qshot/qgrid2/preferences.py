import time
import warnings

import qshot
from qshot import config as CONFIG
from qshot._compat import _makeGroupingConfig
from qshot.gui import main_config as sdiksjdiwjisjdo9wjd
from qshot.lib import helpers as h
from qshot.qt import QtCore, QtGui


class GridPreferences(object):
	_log = lambda *x: x

	#def __init__(self, parent, sort2016, grouping2016,
	#             defaultGrouping, defaultSorting):
	def __init__(self, parent):
		self._grid = parent
		self.objectName = parent.objectName()+'/GridPreferences'
		self.app18 = qshot.connect_app2018(self, parent.appGrid)

		self.setDefaults()
		settings = self.savedSettings()
		self.__dict__.update(settings)


	def setDefaults(self):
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

		settings = self.savedSettings()


# Restore columns to default. Almost works, but deal with later
##		savedColumnConfigVersion = settings.get('columnConfigVersion', 0) or 0
##		if columnConfigVersion and savedColumnConfigVersion < columnConfigVersion:
##			# Columns have changed - discard saved settings
##			for k in ['columnOrder', 'columnsHidden', 'columnsHidden', 'columnsVisible']:
##				settings.pop(k, None)
##				# Someone somwhere is still reading qsettings rather than this object
##				qsettings.remove(k)
##		settings['columnConfigVersion'] = columnConfigVersion
##		qsettings.setValue('columnConfigVersion', columnConfigVersion)
		self.__dict__.update(settings)


	def __getitem__(self, key):
		return self.__dict__[key]

	def get(self, key, default=qshot.NULL):
		if key not in self.__dict__:
			if default != qshot.NULL:
				return default
			else:
				raise KeyError(key)
		return self.__dict__[key]

	def getAll(self):
		data = dict((k,v) for k, v in self.__dict__.items()
		            if not k.startswith('_') and k not in ('objectName','app18','DADDY'))
		return data

	def qsettings(self):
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
##		qsettings = qsettings or self.qsettings()
##
##		# grouping2017 - get rid of old settings
##		settings = dict((k, qsettings.value(k))
##	                    for k in qsettings.allKeys()
##	                    if k not in ['grouping2016','grouping_NEW_CONFIG', 'group'])

		# Do some cleanup of saved column values
		settings['columnsHidden']   = h.list_unique(settings.get('columnsHidden', []))
		settings['columnsVisible']  = h.list_unique(settings.get('columnsVisible', []))

##		settings.setdefault('columnsWidth', {})# grouping2017
##		settings.setdefault('grouping2018', {})# grouping2017
##		settings.setdefault('autoCollapseGroups', False)# grouping2017

		# Don't remember what this is:
		##if not settings.get('task_status_changed_columns'):
		##	if 'task' in self._grid.objectName2018.lower():
		##		for k in ('status_changed','status_changed_by'):
		##			for settingkey in ('columnOrder','columnsHidden'):
		##				if settingkey in settings:
		##					if settings[settingkey] and k in settings[settingkey]:
		##						settings[settingkey].pop(settings[settingkey].index(k))
		##	settings['columnsVisible'].extend(['status_changed','status_changed_by'])

		# Apply default grouping - this is only done first time gui is shown
		if not settings.get('grouping2018') \
		   and self._grid.gridConfig['defaultGrouping']\
		   and not settings.get('appliedDefaultGrouping'):
			settings['grouping2018'] = self._grid.gridConfig['defaultGrouping']
		settings['appliedDefaultGrouping'] = True

		#if settings['grouping2017'] \
		#   and isinstance(settings['grouping2017'], basestring):
		#	settings['grouping2017'] = _makeGroupingConfig(self, settings['grouping2017'])
		## /end grouping

		self.app18.preferences2018._fix_string_bools(settings)
		self._log('Read settings in %s seconds' % round(time.time()-tm, 3))
		return settings

	def restore(self):
		#  Deprecate? Some guis may need it?
		# Triggered by _qgrid_menus.MenuView.restoreDefaults'''
		self.DADDY.qsettings().clear()
		self.DADDY.parent._RESTORED_DEFAULTS = True

		QtGui.QMessageBox.information(self.DADDY.DADDY.views.centralwidget,
		                              'Restored grid defaults',
		                              'Restart Qshot to see changes',
		                              QtGui.QMessageBox.Ok)


	def grouping(self):
		return self.get('grouping2017', [])

	def _setGrouping2017(self, grouping2017, caller=''):
		if CONFIG.GROUP_REFACTOR_2018:
			qshot.RAISE_HELL('this shouldnt be called when GROUP_REFACTOR_2018 is True')
		if grouping2017 is False:
			self.grouping2017 = None
			return
		if isinstance(grouping2017, basestring):
			grouping2017 = _makeGroupingConfig(self, grouping2017)
			if caller not in ('gridView.signal','toolbar.menu.sig_setGrouping', 'setTaskGrouping'):
				warnings.warn('_setGrouping2017 - Unknown calller %s' % caller)
		elif isinstance(grouping2017, dict):
			raise TypeError('grouping2017')

		groupCol = grouping2017[0]['column']
		if not grouping2017:
			self.grouping2017 = None
		elif groupCol not in self.DADDY.COLUMNS:
			if groupCol.startswith('task:') and '/' in groupCol:
				if groupCol.split('/')[0] not in self.DADDY.COLUMNS:
					warnings.warn("Trying to group by none existing key: '%s'" % grouping2017[0]['column'])
					grouping2017 = None
					self.grouping2017 = grouping2017
				else:
					self.grouping2017 = grouping2017
			else:
				# Stupid bugfix which should be fixed upstairs:
				# Group column does not exist. This usually happens when a column has
				# been removed from the columnCOnfig, but it is specified as group column
				# in saved settings. Just cancel grouping and move on.
				warnings.warn("Trying to group by none existing key: '%s'" % grouping2017[0]['column'])
				grouping2017 = None
				self.grouping2017 = grouping2017
		else:
			self.grouping2017 = grouping2017
		return self.grouping2017


	def clearGrouping(self):
		if CONFIG.GROUP_REFACTOR_2018:
			qshot.RAISE_HELL('this shouldnt be called when GROUP_REFACTOR_2018 is True')
		self.grouping2017 = None


	def setAutoCollapseGroups(self, state=None):
		"""Sets auto collapse, or toggles existing value if `state` is None"""
		# Cheap fix, should be implemented through signals on the controller/view
		if state is None:
			state = not self.autoCollapseGroups
		self.autoCollapseGroups = state
		if self.autoCollapseGroups:
			self.DADDY.VIEW.collapseAll()


	def saveGridSettings(self): # move to qtlib_window
		#self._log('write settings to views:'+self.DADDY.objectName2018)

		if hasattr(self, '_RESTORED_DEFAULTS'):
			# The user has just restored defaults, so don't write the
			# current settings over again.
			self._log('Cancel settingsSave')
			return

		qsettings = self.qsettings()

		columnsWidth_current = self.DADDY.gridView.getColumnWidths().items()
	def update(self):
		"""Update ``self`` to match current gui state"""
		grid = self._grid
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

##		for k, v in self.__dict__.items():
##			if k in ('appx','DADDY','defaultSorting','defaultGrouping'):
##				continue
##			if k not in currentState:
##				print 'qgrid.settings.GridPreferences: Not saving %s' % k
##			else:
##				qsettings.setValue(k, v)
##
##		settings1 = dict((k, qsettings.value(k))
##			                for k in qsettings.allKeys()
##			                if k not in ['grouping2016','grouping_NEW_CONFIG', 'group'])
##		qsettings.endGroup()
##		settings2 = dict((k, qsettings.value(k))
##			                for k in qsettings.allKeys()
##			                if k not in ['grouping2016','grouping_NEW_CONFIG', 'group'])



