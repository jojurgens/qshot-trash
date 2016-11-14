import time
import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.lib.helpers as h
import qshot.config as CONFIG

class SavedSettings(object):
	_log = lambda *x: x

	def __init__(self, parent, sort2016, grouping2016,
	             defaultGrouping, defaultSorting):
		self.DADDY = parent
		for k in ('columnOrder','columnsHidden','columnsHidden',
		          'columnsVisible',
		          'currentView'):
			setattr(self, k, None)
		for k in ('columnsWidth',):
			setattr(self, k, {})
		for k in ('selected',):
			setattr(self, k, [])

		self.appliedDefaultGrouping = 0
		self.sort2016 = sort2016
		self.grouping2016 = grouping2016
		self.defaultGrouping = defaultGrouping
		self.defaultSorting = defaultSorting

		settings = self.savedSettings()
		self.__dict__.update(settings)

		if not self.grouping2016 \
		   and self.defaultGrouping\
		   and not self.appliedDefaultGrouping:
			self.grouping2016 = self.defaultGrouping
		self.appliedDefaultGrouping = 1

		if self.grouping2016 \
		   and isinstance(self.grouping2016, basestring):
			self.grouping2016 = [{'column': self.grouping2016,
				                  'sortGroups': [['x','asc']],
				                  'sortRows': [['x','asc'], ['y','desc']]}]

		if not self.sort2016 \
		   and self.defaultSorting\
		   and not self.appliedDefaultGrouping:
			self.sort2016 = self.defaultSorting

		if self.sort2016 \
		   and isinstance(self.sort2016, basestring):
			self.sort2016 = [{'direction': 0,
			                  'name': self.sort2016}]

		#self._log('Read settings in %s seconds' % round(time.time()-tm, 3))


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
			settings = QtCore.QSettings(*self.DADDY._app_id_REFACTOR_2015) #qshot.__id__: ('qshot', '2.3.1b')
		else:
			print '_app_id_REFACTOR_2015 missing'
			settings = QtCore.QSettings(*qshot.__id__)# eg ('qshot', '2.3.1b')
		settings.beginGroup('views:'+self.DADDY._name)
		return settings


	def savedSettings(self):
		tm = time.time()
		if self.DADDY._name=='TaskNotes/bolla': # incompatibility w 2.4
			settings = {}
		else:
			qsettings = self.qsettings()
			settings = dict((k, qsettings.value(k)) for k in qsettings.allKeys())

		settings['columnsHidden']   = h.list_unique(settings.get('columnsHidden', []))
		settings['columnsVisible']  = h.list_unique(settings.get('columnsVisible', []))

		if not settings.get('columnsWidth'):
			settings['columnsWidth'] = {}

		#return {}
		return settings


	def restore(self): #  # deprecate? - well, some guis may need it?
		'''Triggered by _qgrid_menus.MenuView.restoreDefaults'''
		#self.DADDY._log('')
##		print 'settings keys:', map(str, self.DADDY.qsettings().allKeys())
		self.DADDY.qsettings().clear()
		self.DADDY.parent._RESTORED_DEFAULTS = True

		QtGui.QMessageBox.information(self.DADDY.DADDY.views.centralwidget,
		                              'Restored grid defaults',
		                              'Restart Qshot to see changes',
		                              QtGui.QMessageBox.Ok)

	def grouping(self):
		# 2014-08-16 grouping
		if hasattr(self, '_groupingDictBadaBim'):
			return self._groupingDictBadaBim
		grouping = self.get('grouping2016')
		#grouping = self._setGrouingBooba(grouping)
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
			grouping = [{'column': grouping,
			             'sortGroups': [['x','asc']],
			             'sortRows': [['x','asc'], ['y','desc']]}]
		self._groupingDictBadaBim = grouping
		return grouping


	def clearGrouping(self):
		self.grouping2016 = None

	def save(self): # move to qtlib_window
		#self._log('write settings to views:'+self.DADDY._name)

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
		qsettings.setValue('grouping2016',   self.grouping())
		qsettings.setValue('appliedDefaultGrouping', 1)

		try:
			slected = map(int, [x.sourcedata['id'] \
			                    for x in self.DADDY.VIEW.getSelected()])
			qsettings.setValue('selected',       slected)
		except Exception as err:
			print 'Saving grid selection failed:', repr(err)

		qsettings.endGroup()



def setGroupingNEW(self, grouping_NEW_CONFIG, caller):
	grouping_NEW_CONFIG = grouping_NEW_CONFIG or self.savedSettings.grouping()
	caller += 'Ctr.setGroupingNEW > '

	if not self.gridView:
		return
		# 2014-08-16 grouping: This may be called by viewManager during build,
		# at which point view doesnt exist yet
		raise Exception('fuck you')

	if hasattr(self, 'viewManager'):
		if self.viewManager.currentViewType in ('cardView', 'boxView'):
			#raise Exception('booga booger')
			return

	if grouping_NEW_CONFIG == 'turnOffMotherFucker':
		self.savedSettings._setGrouingBooba(False)#'grouping2016'] = None
		self.model().setGrouping(None)
		self.gridView.setGroupingOff2(secretArgument=2383823)
		self.updateView(self.sourceData(), emit_layout_changed=False)

##	elif not grouping_NEW_CONFIG and self.model().modelGroupBy: # huh
##		raise Exception('shitbag')
##		##self.gridConfig['grouping_NEW_CONFIG'] = grouping_NEW_CONFIG
##		##
##		##self.model().setGrouping(None)
##		##self.gridView.setGroupingOff2(secretArgument=2383823)
##		##self.updateView(self.sourceData(), emit_layout_changed=False)

	elif grouping_NEW_CONFIG:
		grouping = self.savedSettings._setGrouingBooba(grouping_NEW_CONFIG)
		self.model().setGrouping(grouping, caller='')
		self.gridView.setGrouping(grouping[0]['column'], secretArgument=2383823)
		self._grouping = grouping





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