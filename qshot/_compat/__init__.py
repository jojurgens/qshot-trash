import time
import warnings
import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.lib.helpers as h
import qshot.config as CONFIG

class SavedSettings(object):
	_log = lambda *x: x

	#def __init__(self, parent, sort2016, grouping2016,
	#             defaultGrouping, defaultSorting):
	def __init__(self, parent):
		self.DADDY = parent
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

##		self.appliedDefaultGrouping = 0
##		self.sort2016 = sort2016
##		self.grouping2016 = grouping2016
##		self.defaultGrouping = defaultGrouping
##		self.defaultSorting = defaultSorting

		settings = self.savedSettings()
		self.__dict__.update(settings)

##		if not self.grouping2016 \
##		   and self.defaultGrouping\
##		   and not self.appliedDefaultGrouping:
##			self.grouping2016 = self.defaultGrouping
##		self.appliedDefaultGrouping = 1
##
##		if self.grouping2016 \
##		   and isinstance(self.grouping2016, basestring):
##			self.grouping2016 = [{'column': self.grouping2016,
##				                  'sortGroups': [['x','asc']],
##				                  'sortRows': [['x','asc'], ['y','desc']]}]
##
##		if not self.sort2016 \
##		   and self.defaultSorting\
##		   and not self.appliedDefaultGrouping:
##			self.sort2016 = self.defaultSorting
##
##		if self.sort2016 \
##		   and isinstance(self.sort2016, basestring):
##			self.sort2016 = [{'direction': 0,
##			                  'name': self.sort2016}]
##
##		#self._log('Read settings in %s seconds' % round(time.time()-tm, 3))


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
		if self.DADDY._app_id_REFACTOR_2015:
			settings = QtCore.QSettings(*self.DADDY._app_id_REFACTOR_2015)
		else:
			print '_app_id_REFACTOR_2015 missing'
			settings = QtCore.QSettings(*qshot.__id__)
		settings.beginGroup('views:'+self.DADDY._name)
		return settings

	def savedSettings(self):
		tm = time.time()
		if self.DADDY._name=='TaskNotes/bolla': # incompatibility w 2.4
			settings = {}
		else:
			qsettings = self.qsettings()
			# grouping2017 - get rid of old settings
			settings = dict((k, qsettings.value(k))
			                for k in qsettings.allKeys()
			                if k not in ['grouping2016','grouping_NEW_CONFIG', 'group'])

		settings['columnsHidden']   = h.list_unique(settings.get('columnsHidden', []))
		settings['columnsVisible']  = h.list_unique(settings.get('columnsVisible', []))



# grouping2017 -----------------------------------------------------------------
		settings.setdefault('columnsWidth', {})# grouping2017
		settings.setdefault('grouping2017', {})# grouping2017
		settings.setdefault('autoCollapseGroups', False)# grouping2017

		if not settings.get('task_status_changed_columns'):
			if 'task' in self.DADDY._name.lower():
				for k in ('status_changed','status_changed_by'):
					for settingkey in ('columnOrder','columnsHidden'):
						if settingkey in settings:
							if k in settings[settingkey]:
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
# /end grouping2017 ------------------------------------------------------------

		try:
			page = self.DADDY.APP.page()
			if page and getattr(page, '_NAME', None) == u'elias-Shot' \
			   and self.DADDY._name == 'elias-Assetfile/elias':
				settings['currentView'] = 'gridView'
		except Exception as err:
			warnings.warn(repr(err))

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

# grouping2017 -----------------------------------------------------------------
	def grouping(self):
		return self.get('grouping2017', [])

	def _setGrouping2017(self, grouping2017, caller=''):
		if isinstance(grouping2017, basestring):
			grouping2017 = _makeGroupingConfig(self, grouping2017)
			if caller not in ('gridView.signal','toolbar.menu.sig_setGrouping'):
				warnings.warn('_setGrouping2017 - Unknown calller %s' % caller)
		elif isinstance(grouping2017, dict):
			raise TypeError('grouping2017')

		if not grouping2017:
			self.grouping2017 = None
		elif grouping2017[0]['column'] not in self.DADDY.COLUMNS:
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
		self.grouping2017 = None

# /end grouping2017 ------------------------------------------------------------

##	def grouping(self):
##		# 2014-08-16 grouping
##		if hasattr(self, '_groupingDictBadaBim'):
##			return self._groupingDictBadaBim
##		grouping = self.get('grouping2016')
##		#grouping = self._setGrouingBooba(grouping)
##		if not grouping:
##			grouping = self.DADDY.gridConfig['grouping2016']
##			if not grouping and not self.appliedDefaultGrouping:
##				grouping = self.DADDY.gridConfig['defaultGrouping']
##				self.appliedDefaultGrouping = 1
##		if grouping:
##			self._setGrouingBooba(grouping)
##		if not grouping:
##			grouping = self._setGrouingBooba(self.DADDY.args.get('grouping2016'))
##		return grouping
##	def _setGrouingBooba(self, grouping):
##		grouping = grouping or None
##		if grouping and isinstance(grouping, basestring):
##			grouping = [{'column': grouping,
##			             'sortGroups': [['x','asc']],
##			             'sortRows': [['x','asc'], ['y','desc']]}]
##		self._groupingDictBadaBim = grouping
##		return grouping

	def save(self): # move to qtlib_window
		#self._log('write settings to views:'+self.DADDY._name)

		if hasattr(self, '_RESTORED_DEFAULTS'):
			# The user has just restored defaults, so don't write the
			# current settings over again.
			self._log('Cancel settingsSave')
			return

		qsettings = self.qsettings()

##		if SAVE_HEADER_STATE:
##			qsettings.setValue('headerState', self.DADDY.gridView.header().saveState())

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

		qsettings.setValue('currentView',    self.DADDY.viewManager.currentViewType),
		qsettings.setValue('columnsWidth',   columnsWidth_saved)
		qsettings.setValue('columnsHidden',  [c['name'] for c in self.DADDY.COLUMNS.getHidden()])
		qsettings.setValue('columnsVisible', [c['name'] for c in self.DADDY.COLUMNS.getVisible()])
		qsettings.setValue('columnOrder',    [c['name'] for c in self.DADDY.gridView.getColumnOrder()])
		qsettings.setValue('sort2016',       self.DADDY.MODEL.modelSortConfig)
		qsettings.setValue('grouping2017',   self.grouping())
		qsettings.setValue('appliedDefaultGrouping', 1)

		# grouping2017
		# Some grid had string ids - which shouldnt be allowed. Dont Remember where
		##slected = [x.sourcedata['id'] for x in self.DADDY.VIEW.getSelected()]
		##if all([isinstance(x, (int,long)) for x in slected]):
		##	slected = map(int, slected)
		##	qsettings.setValue('selected', slected)
		try:
			slected = map(int, [x.sourcedata['id'] \
			                    for x in self.DADDY.VIEW.getSelected()])
		except ValueError, TypeError:
			# fails on Task statusbox; id = 'ip', 'rej', etc
			slected = [x.sourcedata['id'] for x in self.DADDY.VIEW.getSelected()]


		qsettings.setValue('selected', slected)
		# end grouping2017

		#qsettings.setValue('forceRestoreSettings', {['Task','status_changed']: '2.7.7',
		#                                            ['Task','status_changed_by']: '2.7.7'})

		qsettings.endGroup()


# grouping2017 -----------------------------------------------------------------
def setGroupingNEW(self, grouping2017, caller):
	if grouping2017 == [{'column': u'false', 'groupSort': [], 'rowSort': []}]:
		# some bug with preference saving
		warnings.warn('Saved grouping has wrongness in it')
		return
	#caller += 'Ctr.setGroupingNEW > '
	if not self.gridView:
		# This may be called by viewManager while gui is being built, at which point
		# view doesnt exist yet
		return
	if self.viewManager.currentViewType in ('cardView', 'boxView'):
		return

	if grouping2017 == 'turnOffMotherFucker':
		self.savedSettings._setGrouping2017(False)
		self.MODEL.setGrouping(None)
		self.gridView.setGroupingOff2(secretArgument=2383823)
		self.updateView(self.sourceData(), emit_layout_changed=False)

	elif not grouping2017 and self.MODEL.GROUPING_2015: # huh
		raise Exception('shitbag')

	elif grouping2017:
		grouping2017 = self.savedSettings._setGrouping2017(grouping2017, caller)
		if grouping2017:
			self.MODEL.setGrouping(grouping2017, caller='')
			self.gridView.setGrouping(grouping2017, secretArgument=2383823)
			if self.savedSettings.autoCollapseGroups:
				self.gridView.collapseAll()


def _makeGroupingConfig(self, grouping2017):
	if isinstance(grouping2017, (list,tuple)):
		return grouping2017
	elif isinstance(grouping2017, basestring):
		return [{'column': grouping2017,
		         'groupSort': [],
		         'rowSort': []}]
	else:
		raise TypeError('grouping2017')
# end grouping2017 -------------------------------------------------------------




@qshot.swallow
def doGroupColSummary(columnNames, ROWDATA):
	result = {}
	if len(ROWDATA) < 2:
		return {}
	sourcedata = ROWDATA[0]
	if 'percent_frames' in columnNames:
		import qshot.apps.taskstatus.gui as taskstatus
		return taskstatus._gridGroupColSummary(columnNames, ROWDATA, columnList=None)

	if 'cpu_hours' in columnNames:#sourcedata['entity_type']=='Render':
		if 'cpu_avg' in ROWDATA:
			result['cpu_avg']   = [x['cpu_avg'].value for x in ROWDATA if x['cpu_avg'].value]
			result['cpu_avg']   = int(sum(result['cpu_avg']) / len(result['cpu_avg']))

		result['peak']   = [x['peak'].value for x in ROWDATA if x['peak'].value]
		if result['peak']:
			result['peak']   = max(result['peak'])
		else:
			result['peak'] = ''

		result['cpu_use']   = [x['cpu_use'].value for x in ROWDATA if x['cpu_use'].value]
		if result['cpu_use']:
			result['cpu_use']   = max(result['cpu_use'])
		else:
			result['cpu_use'] = ''

		result['work_avg']  = [x['work_avg'].value  for x in ROWDATA if x['work_avg'].value]
		if result['work_avg']:
			result['work_avg']  = int(sum(result['work_avg']) / len(result['work_avg']))
		else:
			result['work_avg'] = ''

		result['cpu_hours'] = [x['cpu_hours'].value for x in ROWDATA if x['cpu_hours'].value]
		if result['cpu_hours']:
			result['cpu_hours'] = int(sum(result['cpu_hours']))
		else:
			result['cpu_hours'] = ''

		result['complete']    = int(sum([x['complete'].value    for x in ROWDATA if x['complete'].value]))
		if not result['complete']:
			result['complete'] = ''

		return result

	if 'projectname' not in sourcedata:
		# TaskStatus is missing expected columns
		return {}

	if sourcedata['entity_type']=='Take' and sourcedata['projectname']=='knerten4':
		result = [t['lens'].value_display.split(' ')[-1] for t in ROWDATA]
		result = {'lens': ', '.join(sorted(set(result)))}
		return result
	# this is too hard. assets are lazy
	if sourcedata['entity_type']=='Shot'\
	   and sourcedata['projectname'].startswith('solan')\
	   and 'SoSu' in ROWDATA:
		result = dict((x,0) for x in CONFIG.SOLAN3_PUPPET_COUNT)
		for k in CONFIG.SOLAN3_PUPPET_COUNT:
			result[k] = len([k for row in ROWDATA if row[k].value])
			if not result[k]:
				result[k] = ''

	if sourcedata['entity_type']=='Shot':
		sum_columns = ['anim_days','sched_setup_time','sched_light_time']
		result.update(dict((x,0) for x in sum_columns))
		for k in sum_columns:
			if k in ROWDATA[0]:
				result[k] = round(sum([row[k].value for row in ROWDATA if row[k].value]),1)

##	elif sourcedata['entity_type']=='Asset':# and sourcedata['projectname'].startswith('solan'):
##		shot_count = 0
##		for row in ROWDATA:
##			if row.shot_count.value:
##				shot_count += int(row.shot_count.value.split(' ')[0])
##		if shot_count:
##			result['shot_count'] = str(shot_count)
##
####		if sourcedata['projectname'].startswith('solan3'):
####			seqColumns = [x.code for x in columnList if x.columnGroup=='Sequences']
####			#result = dict((x,0) for x in CONFIG.SOLAN3_PUPPET_COUNT)
####			for k in seqColumns:
####				result[k] = len([k for row in ROWDATA if row[k].value])
####				if not result[k]:
####					result[k] = ''
####		if result:
####			result

	elif sourcedata['entity_type']=='Shot'\
	   and sourcedata['project']['technique']=='Stop Motion' \
	   and sourcedata.get('assets') not in (None,'deferred_assets'):
		#assets = dict((x['type'].lower(),[]) for x in sourcedata['assets'])
		assets_by_type = {}
		for row in ROWDATA:
			for x in row['assets'].value:
				assets_by_type.setdefault(x['type'].lower(),[])
				assets_by_type[x['type'].lower()].append(x['code'])
		if any([x for x in assets_by_type.values()]):
			result['assets'] = '%i pup, %i prp, %i set' % (len(set(assets_by_type.get('char',[]))),
		                                                   len(set(assets_by_type.get('prop', []))),
		                                                   len(set(assets_by_type.get('set', []))))

	elif 'bid_days' in columnNames:
		for k in ('bid_days','days_adjust','worked','remaining'):
			result[k] = sum([x[k].value for x in ROWDATA if x[k ].value])
			result[k] = round(result[k], 1)
	return result


def model_doGroupColSummary(columnNames, ROWDATA):
	result = {}
	if len(ROWDATA) < 2:
		return {}
	sourcedata = ROWDATA[0]['id']._rowSourceData
	# this is too hard. aassets are lazy
	if sourcedata['entity_type']=='Shot' and sourcedata['projectname']=='solan3':
		result = dict((x,0) for x in CONFIG.SOLAN3_PUPPET_COUNT)
		for k in result.keys():
			result[k] = len([k for row in ROWDATA if row[k].value])
			if not result[k]:
				result[k] = ''
	elif 'bid_days' in columnNames:
		for k in ('bid_days','days_adjust','worked','remaining'):
			result[k] = sum([x[k].value for x in ROWDATA if x[k ].value])
			result[k] = round(result[k], 1)
	return result


def delegate_paintGroupSummary(self, index, painter):
	view = self.parent()
	header = view.header()
	item = index.internalPointer()
	scrollOffset = view.horizontalScrollBar().value()

	for col, sumValue in item.itemData[0]['groupColSummary'].items():
		colNum = view.CONTROLLER.COLUMNS.getColNum(col, errors='ignore')
		if colNum is not None:
			offset_x = header.sectionViewportPosition(colNum)-16+scrollOffset
			rect = QtCore.QRect(offset_x, 5,
		                        header.sectionSize(colNum)-3, 20)

			pen = QtGui.QPen(QtGui.QColor('grey')) # light if light theme
			pen.setWidthF(0.6)
			painter.setPen(pen)
			# text = '%ix%i %i' % (rect.x(),rect.y(),rect.width())
			if view.CONTROLLER.COLUMNS.get(col).columnGroup=='Puppets':
				painter.drawText(rect, Qt.AlignCenter | Qt.AlignTop, str(sumValue))
			else:
				painter.drawText(rect, Qt.AlignRight | Qt.AlignTop, str(sumValue))



def grid_onCollapse(self, index):
	onExpandCollapse(self)

def grid_onExpand(self, index):
	onExpandCollapse(self)

def onExpandCollapse(self):
	#for i, index in enumerate(self.getIndexes()):
	#	if index.isValid():
	#		print i, self.isExpanded(index)
	indexes = self.model().persistentIndexList()
	collapsedGroups = {}
	for i, index in enumerate(indexes):
		if index.isValid():
			if not self.isExpanded(index):
				item = index.internalPointer()
				if item.isGroupingRow:
					print 'onExpandCollapse: collapsed:', item.groupKey, item.groupSortValue
