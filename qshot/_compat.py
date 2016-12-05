import time
import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.lib.helpers as h
import qshot.config as CONFIG

class SavedSettings(object):
	_log = lambda *x: x

	def __init__(self, parent):
		self.DADDY = parent
		for k in ('columnOrder','columnsHidden','columnsHidden',
		          'columnsVisible', 'sort',
		          'grouping2016','sort2016', 'currentView'):
			setattr(self, k, None)
		for k in ('columnsWidth',):
			setattr(self, k, {})
		for k in ('selected',):
			setattr(self, k, [])
		self.appliedDefaultGrouping = 0
		self.savedSettings()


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
		settings = QtCore.QSettings(*qshot.__id__)
		settings.beginGroup(self.DADDY.name)
		return settings

	def savedSettings(self):
		tm = time.time()
		if self.DADDY._name=='TaskNotes/bolla': # incompatibility w 2.4
			settings = {}
		else:
			qsettings = self.qsettings()
			settings = dict((k, qsettings.value(k)) for k in qsettings.allKeys())
			if self.DADDY._name in ('HACK SHIT-Note/HACK SHIT','hakkebakke-Version/hakkebakke')\
			   and '2.6.3 hack' not in settings:
				settings = {}
			if '-Cut/' in self.DADDY._name and '2.6.3 hack' not in settings:
				settings = {}
		# set defaults if first load

		settings['columnsHidden']   = h.list_unique(settings.get('columnsHidden', []))
		settings['columnsVisible']  = h.list_unique(settings.get('columnsVisible', []))

		if self.DADDY.APP.page().projectname=='solan3' \
		   and not settings.get('2.6.3 hide columns hack'):
			for c in ('dialogue','dialogue_english', 'sched_unit', 'sched_date',
					  'task:xsheet','play_out','play_in'):
				if c in settings['columnsVisible']:
					settings['columnsVisible'].pop(settings['columnsVisible'].index(c))
					settings['columnsHidden'].append(c)
		#if self.DADDY._name=='elias-Shot/elias'

		settings['columnsWidth']    = settings.get('columnsWidth', {})
		settings['grouping2016'] = settings.get('grouping2016')
		if not settings['grouping2016'] \
		   and self.DADDY.gridConfig['defaultGrouping']\
		   and not settings.get('appliedDefaultGrouping'):
			settings['grouping2016'] = self.DADDY.gridConfig['defaultGrouping']
		settings['appliedDefaultGrouping'] = 1

		self._log('Read settings in %s seconds' % round(time.time()-tm, 3))
		self.__dict__.update(settings)
		return settings



	def restore(self): #  # deprecate? - well, some guis may need it?
		'''Triggered by _qgrid_menus.MenuView.restoreDefaults'''
		#self.DADDY._log('')
##		print 'settings keys:', map(str, self.DADDY.qsettings().allKeys())
		self.DADDY.qsettings().clear()
		self.DADDY.parent._RESTORED_DEFAULTS = True

		QtGui.QMessageBox.information(self.DADDY.parent.views.centralwidget,
		                              'Restored grid defaults',
		                              'Restart Qshot to see changes',
		                              QtGui.QMessageBox.Ok)

	def grouping(self):
		# 2014-08-16 grouping
		if hasattr(self, '_groupingDictBadaBim'):
			return self._groupingDictBadaBim
		grouping = self.get('grouping2016')
		grouping = self._setGrouingBooba(grouping)
##		if not grouping:
##			grouping = self.DADDY.gridConfig['grouping2016']
##			if not grouping and not self.appliedDefaultGrouping:
##				grouping = self.DADDY.gridConfig['defaultGrouping']
##				self.appliedDefaultGrouping = 1
##		if grouping:
##			self._setGrouingBooba(grouping)
##		if not grouping:
##			grouping = self._setGrouingBooba(self.DADDY.args.get('grouping2016'))
		return grouping


	def _setGrouingBooba(self, grouping):
		grouping = grouping or None
		if grouping and isinstance(grouping, basestring):
			grouping = {
			    'columns': [grouping],
			    'sortGroups': [['x','asc']],
			    'sortRows': [['x','asc'], ['y','desc']]}
		self._groupingDictBadaBim = grouping
		return grouping


	def clearGrouping(self):
		self.grouping2016 = None

	def save(self): # move to qtlib_window
		self._log('write settings to views:'+self.DADDY.name)

		if hasattr(self, '_RESTORED_DEFAULTS'):
			# The user has just restored defaults, so don't write the
			# current settings over again.
			self._log('Cancel settingsSave')
			return

		qsettings = self.qsettings()

		#if SAVE_HEADER_STATE:
		#	qsettings.setValue('headerState', self.DADDY.gridView.header().saveState())
		#else:
		columnsWidth_current = self.DADDY.gridView.getColumnWidths().items()
		columnsWidth_current = dict((k,v) for k,v in columnsWidth_current if v>0)
		columnsWidth_saved = self.DADDY.savedSettings.get('columnsWidth', {})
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
		qsettings.setValue('grouping2016',   self.grouping())
		qsettings.setValue('appliedDefaultGrouping', 1)

		try:
			slected = [x.sourcedata['id'] for x in self.DADDY.VIEW.getSelected()]
			if all([isinstance(x, (int,long)) for x in slected]):
				slected = map(int, slected)
				qsettings.setValue('selected',       slected)
		except Exception as err:
			print 'Saving grid selection failed:', repr(err)

		if self.DADDY._name=='HACK SHIT-Note/HACK SHIT':
			qsettings.setValue('2.6.2 hack', 'fuck you')

		if self.DADDY._name in ('HACK SHIT-Note/HACK SHIT','hakkebakke-Version/hakkebakke')\
		   or '-Cut/' in self.DADDY._name:
			qsettings.setValue('2.6.3 hack', 'fuck you')
		qsettings.endGroup()



def setGroupingNEW(self, grouping_NEW_CONFIG, caller):
	caller += 'Ctr.setGroupingNEW > '
	if not self.gridView:
		return
##		if not self.gridView:
##			# 2014-08-16 grouping: This may be called by viewManager during build,
##			# at which point view doesnt exist yet
##			return
	if self.viewManager.currentViewType in ('cardView', 'boxView'):
		return

	if grouping_NEW_CONFIG == 'turnOffMotherFucker':
		self.savedSettings._setGrouingBooba(False)#'grouping2016'] = None
		self.model().setGrouping(None)
		self.gridView.setGroupingOff2(secretArgument=2383823)
		self.updateView(self.sourceData(), emit_layout_changed=False)

	elif not grouping_NEW_CONFIG and self.model().modelGroupBy: # huh
		raise Exception('shitbag')
		##self.gridConfig['grouping_NEW_CONFIG'] = grouping_NEW_CONFIG
		##
		##self.model().setGrouping(None)
		##self.gridView.setGroupingOff2(secretArgument=2383823)
		##self.updateView(self.sourceData(), emit_layout_changed=False)

	elif grouping_NEW_CONFIG:
		##if isinstance(grouping_NEW_CONFIG, basestring):
		##	grouping_NEW_CONFIG = {
		##	    'columns': [grouping_NEW_CONFIG],
		##	    'sortGroups': [['a','asc']],
		##	    'sortRows': [['a','asc'], ['b','desc']]
		##	}
		##	self.gridConfig['grouping_NEW_CONFIG'] = grouping_NEW_CONFIG
		grouping = self.savedSettings._setGrouingBooba(grouping_NEW_CONFIG)
		self.model().setGrouping(grouping['columns'][0], caller='')
		self.gridView.setGrouping(grouping['columns'][0], secretArgument=2383823)
		self._grouping = grouping




def doGroupColSummary(columnNames, ROWDATA, columnList=None):
	result = {}
	if len(ROWDATA) < 2:
		return {}
	sourcedata = ROWDATA[0]['id']._rowSourceData
	if 'projectname' not in sourcedata:
		# TaskStatus is missing expected columns
		return {}

	# this is too hard. assets are lazy
	if sourcedata['entity_type']=='Shot' and sourcedata['projectname'].startswith('solan'):
		result = dict((x,0) for x in CONFIG.SOLAN3_PUPPET_COUNT)
		for k in CONFIG.SOLAN3_PUPPET_COUNT:
			result[k] = len([k for row in ROWDATA if row[k].value])
			if not result[k]:
				result[k] = ''
		if result:
			result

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
					print 'collapsed:', item.groupSortValue