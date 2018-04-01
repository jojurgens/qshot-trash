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
		self.DADDY = parent
		self.app18 = qshot.connect_app2018(self, parent.appGrid,
		                                   parent.objectName()+'/GridPreferences')
		for k, default in (['columnOrder',    None],
		                   ['columnsHidden',  None],
		                   ['columnsHidden',  None],
		                   ['columnsVisible', None],
		                   ['currentView',    None],
		                   ['grouping2017',   None],
		                   ['defaultGrouping',None],
		                   ['defaultSorting',None],
		                   ['sort2016',       None],
		                   ['columnsWidth',   {}],
		                   ['selected',       []],
		                   ['appliedDefaultGrouping', 0]):
			setattr(self, k, default)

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

	def qsettings(self):
		qsettings = QtCore.QSettings(*qshot.__id__)
		qsettings.beginGroup('views:'+self.DADDY.objectName2018)
		return qsettings

	def savedSettings(self, qsettings=None):
		tm = time.time()
		if not self.app18:
			return {}

		qsettings = qsettings or self.qsettings()

		# grouping2017 - get rid of old settings
		settings = dict((k, qsettings.value(k))
	                    for k in qsettings.allKeys()
	                    if k not in ['grouping2016','grouping_NEW_CONFIG', 'group'])

		settings['columnsHidden']   = h.list_unique(settings.get('columnsHidden', []))
		settings['columnsVisible']  = h.list_unique(settings.get('columnsVisible', []))

		settings.setdefault('columnsWidth', {})# grouping2017
		settings.setdefault('grouping2017', {})# grouping2017
		settings.setdefault('autoCollapseGroups', False)# grouping2017

		if not settings.get('task_status_changed_columns'):
			if 'task' in self.DADDY.objectName2018.lower():
				for k in ('status_changed','status_changed_by'):
					for settingkey in ('columnOrder','columnsHidden'):
						if settingkey in settings:
							if settings[settingkey] and k in settings[settingkey]:
								settings[settingkey].pop(settings[settingkey].index(k))
			settings['columnsVisible'].extend(['status_changed','status_changed_by'])

		if not settings.get('grouping2017') \
		   and self.DADDY.gridConfig['defaultGrouping']\
		   and not settings.get('appliedDefaultGrouping'):
			settings['grouping2017'] = self.DADDY.gridConfig['defaultGrouping']
		settings['appliedDefaultGrouping'] = 1

		if settings['grouping2017'] \
		   and isinstance(settings['grouping2017'], basestring):
			settings['grouping2017'] = _makeGroupingConfig(self, settings['grouping2017'])
		# /end grouping

		sdiksjdiwjisjdo9wjd._fix_string_bools(settings)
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
		columnsWidth_current = dict((k,v) for k,v in columnsWidth_current if v>0)
		columnsWidth_saved = self.columnsWidth
		columnsWidth_saved.update(columnsWidth_current)

		for col in self.DADDY.COLUMNS:
			if col.saveWidthMinimum \
		       and columnsWidth_saved.get(col.code, 9999)<col.saveWidthMinimum:
				columnsWidth_saved[col.code] = col.saveWidthMinimum
			if not col.saveWidth:
				columnsWidth_saved.pop(col.code,None)

		saveSettings = {
		    'currentView':    self.DADDY.viewManager.currentViewType,
			'columnsWidth':   columnsWidth_saved,
			'columnsHidden':  [c['name'] for c in self.DADDY.COLUMNS.getHidden()],
			'columnsVisible': [c['name'] for c in self.DADDY.COLUMNS.getVisible()],
			'columnOrder':    [c['name'] for c in self.DADDY.gridView.getColumnOrder()],
			'sort2016':       self.DADDY.MODEL.modelSortConfig,
			'grouping2017':  self.get('grouping2017', []),
			'appliedDefaultGrouping': 1,
		    'autoCollapseGroups': self.autoCollapseGroups
			}

		try:
			# fixme 2018 Project page - TypeError: int() argument must be a string or a number, not 'NoneType'
			slected = map(int, [x.sourcedata['id'] \
			                    for x in self.DADDY.VIEW.getSelected()])
		except ValueError, TypeError:
			# fails on Task statusbox; id = 'ip', 'rej', etc
			slected = [x.sourcedata['id'] for x in self.DADDY.VIEW.getSelected()]

		saveSettings['selected'] = slected

		for k, v in self.__dict__.items():
			if k in ('appx','DADDY','defaultSorting','defaultGrouping'):
				continue
			if k not in saveSettings:
				print 'qgrid.settings.GridPreferences: Not saving %s' % k
			else:
				qsettings.setValue(k, v)

		settings1 = dict((k, qsettings.value(k))
			                for k in qsettings.allKeys()
			                if k not in ['grouping2016','grouping_NEW_CONFIG', 'group'])
		qsettings.endGroup()
		settings2 = dict((k, qsettings.value(k))
			                for k in qsettings.allKeys()
			                if k not in ['grouping2016','grouping_NEW_CONFIG', 'group'])



