__all__ = ['GroupingStore']

import datetime as dt
import warnings
import time

import qshot
from qshot.qt import Qt
from qshot.lib.dicts import sdict
import qshot.loggers2 as loggers2
import qshot.config.tasks as config_tasks
import qshot.config as qsconfig
from config import LOGLEVELS
import model as qgrid_model
import data as qgrid_data
from stuff.group_summary import doGroupColSummary


import qshot._timing as qtm
if qtm.OPTIONS[qtm.QGRID_STORE]:
	_TIMING = qtm.MAIN_TIMING[qtm.QGRID_STORE]
else:
	_TIMING = False

_SKIP_QSHOT_CRAP = True
_LOGNAME = loggers2.getLogName(__file__)

class RowStore(object):
	_log = loggers2.getLogger(_LOGNAME+'.RowStore')
	_log.setLevel(LOGLEVELS['store'])

	def __init__(self, items, displayData, columns, savedSettings):
		"""
		:param items: I think this is supposed to be used when initing child
		              stores - probably not implemented yet.
		:param displayData: ``data.DisplayData`` instance
		:param columns: ``columns.ColumnList``
		"""
		if LOGLEVELS['store.RowStore']:
			self._log.nag('Init RowStore (%s items, %s data rows)'
				            % (len(items) if items is not None else None,
				               len(displayData) if displayData is not None else None))
		self.displayData = displayData
		#self.rootItem = rootItem
		self.columns = columns
		self.columnNames = self.columns.getColumnNames()
		self.savedSettings = savedSettings

		if items:
			self.items = items
		else:
			self.items = self.createItems()
		try:
			self.items_by_id = dict((x.itemRowSourceData['id'], x) for x in self.items)
		except:
			self.items_by_id = 'ERROR'

	def clear(self):
		self._log.debug('')
		self.items[:] = []

##	def __len__(self):
##		return len(self.data)

	def createItems(self):
		self._log.debug('')
		items = [] # create treeItems from displayData
		isGroupingRow = False
		for i, rowObject in enumerate(self.displayData):
			if _TIMING:
				tm = time.time()
			item = qgrid_model.TreeItem(rowObject, displayData=self.displayData,
			                            caller='RowStore.createItems')
			if not hasattr(item, 'parentItem'):
				raise qgrid_model.ModelFuckFail('TreeItem has no attribute parentItem FORFUCKSAKE')
			if _TIMING:
				_TIMING['RowStore.createItems 1'][0] += 1
				_TIMING['RowStore.createItems 1'][1] += time.time()-tm
				tm = time.time()

			item.rowObject = rowObject
			item.isGroupingRow = isGroupingRow
			if isGroupingRow:
				qshot.RAISE_HELL('createItems>isGroupingRow')#item.groupSortValue = groupSortValue

			item.rowObject = rowObject
			item.itemRowSourceData = rowObject._rowSourceData18
			items.append(item)
			if _TIMING:
				_TIMING['RowStore.createItems 2'][0] += 1
				_TIMING['RowStore.createItems 2'][1] += time.time()-tm
		return items

	def sort(self, parent, numcol, direction, is_summary_column=False,
		     sortConfigRefactoring=None):
		if LOGLEVELS['store.sort']:
			self._log.nag2('')
		self.items = SORT(self.columns.get(numcol), self.items, numcol, direction)
	_rowStoreSort = sort

if 1:
	def SORT(colConfig, items, numcol, direction):
		if len(items)==1:
			return items
		args = locals().copy()

		#-----------------------------------------------------------------------
		#colConfig = self.columns.get(numcol)

##		def _sortRows(self, args, colConfig):
##			"""
##			Sort the rows according to the sort value that has been set on each cellData entry."""
		if 1:
##			if len(self.items) == 1:
##				qshot.RAISE_HELL('Shouldnt have made it here!')

			sortDict = {}
			for i, item in enumerate(items):
				if isinstance(item, qgrid_model.GroupItem):
					raise qshot.exc.DebugError('item is GroupItem')
				##	return self.sort(self, item, numcol, direction)

				if _TIMING:
					tm = time.time()

				# Call getRowData directly, rather than going through item.rowInfo
				item.rowInfo # ide navigation
				x = item.rowObject.getRowData(None, item, colConfig, caller='Store.sort')
				cellDataX = x[-1]

				if _TIMING:
					_TIMING['RowStore.sort > getRowData'][0] += 1
					_TIMING['RowStore.sort > getRowData'][1] += time.time()-tm

				if hasattr(colConfig, 'sortSetter'):
					sortValue = colConfig.sortSetter(args, cellDataX)
				elif 'sort' in cellDataX:
					sortValue = cellDataX['sort']
				else:
					sortValue = cellDataX['display']

				sortDict[sortValue, i] = item
				# Moved a lot of deprecated sorting code to qgrid2\_deprecated\model_sort.py
##			return sortDict, 0
		#-----------------------------------------------------------------------

##		tm = time.time()
##		colConfig = self.columns.get(numcol)
##		if _TIMING:
##			tm = time.time()
##		sortDict, xxx = _sortRows(self, args, colConfig)
##		if _TIMING:
##			_TIMING['RowStore.sort'][0] += 1
##			_TIMING['RowStore.sort'][1] += time.time()-tm

		##if len(sortDict)>1000:
		##	print 'SORT %i ROWS in %s sec' % (len(sortDict), round(time.time()-tm, 3))

		keys = sorted(sortDict.keys())

		if colConfig.datatype=='bool':
			if direction == Qt.AscendingOrder:
				# Put True first
				keys.reverse()
		elif direction == Qt.DescendingOrder:
			keys.reverse()

		"""Rearrange sorted rows so that rows where the sortValue is None or '' are shown last."""
		sortedList = []
		sortedList_None = []

		for k in keys:
			if k[0] in (None, ''):
				# push rows with value to bottom
				sortedList_None.append(sortDict[k])
			else:
				sortedList.append(sortDict[k])

		sortedList.extend(sortedList_None)

		#-----------------------------------------------------------------------
		# Overwrite the args['parent']'s existing childItems with the sorted list
		#args['parent'].childItems = self # refactor hack
		#self.items = sortedList # refactor
		return sortedList

class MainRowStore(RowStore):
	pass


class GroupingStore(object):
	_log = loggers2.getLogger(_LOGNAME+'.GroupingStore')
	_logTime = loggers2.getLogger(_LOGNAME+'.GroupingStore-time')
	_log.setLevel(LOGLEVELS['store'])
	_logTime.setLevel(LOGLEVELS['store'])

	def __init__(self, displayData, rootItem, modelGroupBy2, columns, savedSettings, lazy=False):
		"""
		:param displayData: ``data.DisplayData`` instance
		:param rootItem: ``model.RootItem``
		:param modelGroupBy2: For example ``[{'column': u'status', 'sort': 'asc'}]``
		:param columns: ``columns.ColumnList``
		"""
		msg = ('Init GroupingStore (%i rows)'
		       % len(displayData) if displayData is not None else None)
		self._log.info(msg)

		self.DATA = displayData
		self.rootItem = rootItem
		self.modelGroupBy2 = modelGroupBy2
		self.COLUMNS = columns
		self.mainStore = None
		self.savedSettings = savedSettings
		self.rows = {}

		if displayData and not lazy:
			self.load()

##	@property
##	def childItems(self):
##		if self._store:
##			return self._store.items
##		return []

	def load(self):
		self._log.debug('')
		self.mainStore = MainRowStore(None, self.DATA, self.COLUMNS, self.savedSettings)

		if not self.modelGroupBy2:
			self.rootItem.setStore(self.mainStore)
		else:
			self.setupGrouping()
		_ROOTITEM = self.rootItem # debug
		_ROOTITEM

	def groupStoreSort(self, parent, numcol, direction, is_summary_column=False,
	                   sortConfigRefactoring=None):
		self._log.debug('')
		tm = time.time()
		assert parent is self.rootItem
		if self.modelGroupBy2:
			# Sort group rows on the groupKey. Bit hacky
			groupsOnThisLevelMyGod = self.rootItem._store.items
			sortGroups = sorted(groupsOnThisLevelMyGod,
			                    key=lambda x: x.groupDefinition.groupSortValue)
			self.rootItem._store.items = sortGroups

			##print('Original:\n' + '\n'.join(['%s (groupSort: %s)' % (x, x.groupSortValue)
			##                                for x in groupsOnThisLevelMyGod]))
			##print('Sorted:\n' + '\n'.join(['%s (groupSort: %s)' % (x, x.groupSortValue)
			##                                for x in sortGroups]))

			# Sort the children in each group.
			self._sortGroupChildren(parent, numcol, direction, is_summary_column)
		else:
			assert self.mainStore.items == parent.childItems
			self.mainStore._rowStoreSort(parent, numcol, direction, is_summary_column, sortConfigRefactoring)
		if _TIMING:
			_TIMING['GroupingStore sort'][0] += 1
			_TIMING['GroupingStore sort'][1] += time.time()-tm
			tm = time.time()
		return True

	def _sortGroupChildren(self, parent, numcol, direction, is_summary_column):
		"""Sort the children in each group. """
		self._log.debug('')
		items = parent.childItems
		#if all([isinstance(child, qgrid_model.GroupItem) for child in items]
		for item in parent.childItems: # item = GroupItem
			if item._store:
				if all([isinstance(child, qgrid_model.GroupItem) for child in item.childItems]):
					# Sort group rows on the groupKey. Bit hacky
					sortGroups = sorted(item._store.items, key=lambda x: x.groupKey) # item.childItems
					# note: item._store.items and item.childItems are the same
					item._store.items = sortGroups

					# Now, sort the children of each group
					self._sortGroupChildren(item, numcol, direction, is_summary_column)
				else:
					assert isinstance(item._store, RowStore)
					item._store._rowStoreSort(parent, numcol, direction, is_summary_column)

	def setupGrouping(self, caller='GroupingStore'):
		self._log.info('')
		tm_total = time.time()
##		entity_type = self.mainStore.items[0].sourceData()['entity_type']
		parents = [self.rootItem]
		# flatGroupList contains all groups, including subgroups inside groups, in a single, flat hierarchy
		tm = time.time()
		self.flatGroupList = _FlatGroupList(self.mainStore.items, self.modelGroupBy2, self.COLUMNS)
		self._logTime.info('setupGrouping > setupGrouping {0:.2f} sec'.format(time.time()-tm))

##		groupItems = []
		_FLAT_GROUPS = self.flatGroupList.groups # debug

		topGroups = [g for g in self.flatGroupList.groups.values() if g['groupLevel']==0]
		tm = time.time()
		for group in topGroups:#[g for g in groups.values()]:# if g['groupLevel']==0]:
			# SINGLE LEVEL
			"""
			group = {
				'groupLevel': 0,
				'hasChildGroups': False,
				'key': '|type-prop',
				'parent': None,
				'value': 'prop',
				'debug': {'groupSortValue': '3 prop',
						  'groupValue': 'prop',
						  'group_columnName': 'type'},
				'children': {144283464L: "<qshot.qgrid2.model.TreeItem object at 0x0000000008999748>",
						     144283520L: "<qshot.qgrid2.model.TreeItem object at 0x0000000008999780>",
						     144283576L: "<qshot.qgrid2.model.TreeItem object at 0x00000000089997B8>",
						     144283632L: "<qshot.qgrid2.model.TreeItem object at 0x00000000089997F0>"}
			}"""

			# TWO LEVELS
			"""
			group2 = {
				'groupLevel': 0,
				'hasChildGroups': True,
				'key': '|type-prop',
				'parent': None,
				'value': 'prop',
				'debug': {'groupSortValue': '3 prop',
						  'groupValue': 'prop',
						  'group_columnName': 'type',
						  'hello': 'je393j3'},
				'children': {'|type-prop|status-final': {'groupLevel': 1,
						                                  'hasChildGroups': False,
						                                  'key': '|type-prop|status-final',
						                                  'parent': None,
						                                  'value': 'final',
						                                  'debug': {'groupSortValue': 'final',
						                                            'groupValue': 'final',
						                                            'group_columnName': 'status'},
						                                  'children': {145432192L: "<qshot.qgrid2.model.TreeItem object at 0x0000000008AB1E80>"},
						                                  },
						     '|type-prop|status-in progress': {
						                                        'groupLevel': 1,
						                                        'hasChildGroups': False,
						                                        'key': '|type-prop|status-in progress',
						                                        'parent': None,
						                                        'value': 'in progress',
						                                        'debug': {'groupSortValue': 'in progress',
						                                                  'groupValue': 'in progress',
						                                                  'group_columnName': 'status'},
						                                        'children': {145432360L: "<qshot.qgrid2.model.TreeItem object at 0x0000000008AB1F28>"}}}}"""
			if _TIMING:
				tmg = time.time()
			groupItem = self._createGroupItem(group, self.rootItem, caller)
			if _TIMING:
				_TIMING['GroupingStore 1x _createGroupItem total'][0] += 1
				_TIMING['GroupingStore 1x _createGroupItem total'][1] += time.time()-tmg# - _TIMING['GroupingStore._doCreateGroupItem'][1]

		self._logTime.info('setupGrouping > _createGroupItem: {0:.2f} sec'.format(time.time()-tm))
		self._logTime.info('setupGrouping total: {0:.2f} sec'.format(time.time()-tm_total))
		if _TIMING:
			_TIMING['GroupingStore 1z setupGrouping total'] = time.time()-tm_total

	def _createGroupItem(self, groupDefinition, parentItem, caller):
		"""Called by setupGrouping(). Also calls itself recursively when making subGroups."""
		if LOGLEVELS['store._createGroupItem']:
			self._log.nag2('_createGroupItem: %s (%s)' % (groupDefinition, self))
		_KEY = groupDefinition['key']
		_LEVEL = groupDefinition['groupLevel']
		if groupDefinition['hasChildGroups']:
			children = []
			for subGroup in groupDefinition['children'].values():
				children.append(self._createGroupItem(subGroup, None, 'anal'))
		else:
			children = groupDefinition['children'].values()

		##ARGS = dict(
		##    #groupKey        = groupDefinition['key'],
		##    #groupValue      = groupDefinition['value'],
		##    #groupSortValue  = 'FUCK YOU, WHORE',# implement this
		##    #count           = len(groupDefinition['children']),
		##    #columnNames     = self.COLUMNS.getColumnNames(),
		##    #parents         = parentItem,
		##    childItems      = children,
		##    #groupLevel      = groupDefinition['groupLevel'],
		##    groupDefinition = groupDefinition)
        ##
		# Wing debugging removed from here - _x_parentItem_ = [str(getattr(parentItem,'groupLevel','x'))
		if _TIMING:
			tm = time.time()

		groupItem = self._doCreateGroupItem(groupDefinition, children)
		if _TIMING:
			_TIMING['GroupingStore 2d _doCreateGroupItem total'][0] += 1
			_TIMING['GroupingStore 2d _doCreateGroupItem total'][1] += time.time()-tm
			tm = time.time()
		"""
		When making top level groups, that are parented to the rootItem, we will
		have passed rootItem to here and do the row parenting as soon as the
		groupItem is created. For subGroups, we need to create those BEFORE creating
		the parent groupItem (long story), so that the method that *called* the
		method that creates the subgroup must do the partenting after the parent
		groupItem has been created.

		We ought to refactor this so that _doCreateGroupItem doesn't need
		to know about the children, but that will have to wait.

		"""
		if parentItem:
			parentItem.appendChild(groupItem)
			groupItem.setParent(parentItem)
		if groupDefinition['hasChildGroups']:
			for c in children:
				groupItem.appendChild(c)
				c.setParent(groupItem)
		if _TIMING:
			_TIMING['GroupingStore 1a _createGroupItem > setParent'][0] += 1
			_TIMING['GroupingStore 1a _createGroupItem > setParent'][1] += time.time()-tm
			tm = time.time()

		storeHack = RowStore(children, None, self.COLUMNS, self.savedSettings)
		self.flatGroupList.rowStores.append(storeHack)
		groupItem.setStore(storeHack)
		if _TIMING:
			_TIMING['GroupingStore 1b _createGroupItem > init RowStore'][0] += 1
			_TIMING['GroupingStore 1b _createGroupItem > init RowStore'][1] += time.time()-tm
			tm = time.time()

		for c in groupItem.childItems: # storeHack.items
			c.groupLevel = groupItem.groupLevel + 1
		return groupItem

##		if groupDefinition['hasChildGroups']:
##			for childGroup in groupDefinition['children'].values():
##				childGroup = self._createGroupItem(childGroup,
##				                                                   parentItem=groupItem,
##				                                                   caller='_createGroupItem recurse >')
##
##				childStore = RowStore(groupDefinition['children'].values(), None,
##				                     self.COLUMNS, self.savedSettings)
##				self.flatGroupList.rowStores.append(childStore)
##				childGroup.setStore(childStore)
##				#groupItem._store = storeHack
####		else:
##			# 2016-08-27 - old sorting here, totally broken so deprecated
####			##-			print id(groupItem), [c.get('task:comp').value['status'] for c in groupDefinition['children'].values()]
####			children = groupDefinition['children'].values()
####			try:
####				children_sorted = sorted(children, key = lambda c: c.getSortValue('code'))
####			except:
####				#print '_createGroupItem: sort fail'
####				children_sorted = children
####
####			#children_sorted = [children[0].getSortValue('code'])
####			for c in children_sorted: # sort here?
####				groupItem.appendChild(c)# = groupDefinition['children'].values()

	def _doCreateGroupItem(self, groupDefinition, childItems):
		if LOGLEVELS['store._doCreateGroupItem']:
			self._log.nag('')
		if _TIMING:
			tm = time.time()

		grp = groupDefinition
		GROUP_COLNAME = self.modelGroupBy2[grp['groupLevel']]['column']
		if isinstance(GROUP_COLNAME, dict):
			GROUP_COLNAME = GROUP_COLNAME['column']
		#if _SKIP_QSHOT_CRAP:
		#	frames_seconds, frames, seconds = '', None, None
		#	itemType = 'shitfuckers'
		#else:
		try:
			frames_seconds, frames, seconds = \
		        _groupHeader_calculateLength(self.COLUMNS.getColumnNames(), ROWDATA) # groupColSummary
		except:
			frames_seconds, frames, seconds = '','',''
		itemType = _groupHeader_entity_type(childItems)

		if grp['key'] not in self.rows:
			count = len(grp['children'])
			# create top level node (ie project, when showing project/seq/shot
			if not _SKIP_QSHOT_CRAP and 'task:' in GROUP_COLNAME:
				self._doCreateGroupItem_task(GROUP_COLNAME, self, grp['value'], count, itemType)
			else:
				##groupByname = GROUP_COLNAME.capitalize()
				if 'task:' in GROUP_COLNAME and '/' in GROUP_COLNAME:
					colNiceName = self.COLUMNS.get(GROUP_COLNAME.split('/')[0]).nicename
				else:
					colNiceName = self.COLUMNS.get(GROUP_COLNAME).nicename

				groupText = '%s: <b>%s</b> - %s %s' % (colNiceName, grp['value'], count, itemType)
				del colNiceName
			groupText += frames_seconds
			del(GROUP_COLNAME, frames_seconds, frames, seconds, count, itemType)

			# add the row
			path = [x.split('-')[0] for x in grp['key'].split('|')]
			path = ' @ '.join([x.split('-')[0] for x in grp['key'].split('|') if x])
			tooltip = '<b>%s:</b>: %s' % (path.replace('>','.').replace('@','>'), grp['value'])
			del(path, x)

			if qshot.DEV:
				entitiesInGroup = [x.itemRowSourceData for x in childItems if not x.isGroupingRow]
				groupSummaryData = doGroupColSummary(self.COLUMNS.getColumnNames(),
				                                     entitiesInGroup)
			else:
				try:
					entitiesInGroup = [x.itemRowSourceData for x in childItems if not x.isGroupingRow]
					groupSummaryData = doGroupColSummary(self.COLUMNS.getColumnNames(),
							                             entitiesInGroup)
				except:
					groupSummaryData = {}

			groupCellData = {
				'isGroupingRow': True,
				'groupColSummary': groupSummaryData,
				'name': groupText,
				# mouseMoveEvent expects _columnConfig['datatype'],['singleClick']
				# todo: implement ALL data thats found on normal rows
				'_column': {'datatype': None, 'singleClick':False},
				'value': groupText,
				'value_display': groupText,
				'value_edit': groupText,
			    #'value_sort': grp['groupSortValue'],
				'editable': False,
				'font': {'bold': True},
				'tooltip': tooltip,
				'textColor': None,
				'align': None# _QVariant(Qt.AlignLeft | Qt.AlignVCenter)
			}

		if _TIMING:
			_TIMING['GroupingStore 2a _doCreateGroupItem > fuckshit'][0] += 1
			_TIMING['GroupingStore 2a _doCreateGroupItem > fuckshit'][1] += time.time()-tm

		if _TIMING:
			tm = time.time()
		groupRowObject = qgrid_data.GroupingRow(groupCellData)
		if _TIMING:
			_TIMING['GroupingStore 2b _doCreateGroupItem > init GroupingRow'][0] += 1
			_TIMING['GroupingStore 2b _doCreateGroupItem > init GroupingRow'][1] += time.time()-tm
			tm = time.time()

		args = dict(rowObject = groupRowObject,
		            groupLevel = grp['groupLevel'],
		            groupSortValue = grp.groupSortValue,
		            groupKey = grp['key'],
		            groupDefinition = grp,
		            caller = 'GroupingStore._doCreateGroupItem')
		groupItem = qgrid_model.GroupItem(**args)
		self.rows[grp['key']] = groupItem

		if _TIMING:
			_TIMING['GroupingStore 2c _doCreateGroupItem > init GroupItem'][0] += 1
			_TIMING['GroupingStore 2c _doCreateGroupItem > init GroupItem'][1] += time.time()-tm

		return groupItem


class GroupDefinition(sdict):
	def __init__(self, **data):
		super(GroupDefinition, self).__init__(**data)

	def __repr__(self):
		address = str(hex(id(self)).upper().replace('X', 'x'))[0:-1]
		return "<GroupDefinition '%s' at %s>" % (self.key, address)


class _FlatGroupList(object):
	"""Contains all groups, including subgroups inside groups, in a single, flat hierarchy"""
	_log = loggers2.getLogger(_LOGNAME+'._FlatGroupList')
	_log.setLevel(LOGLEVELS['store'])

	def __init__(self, items, modelGroupBy2, columns):
		self._log.debug('')
		#self._items = items
		self._modelGroupBy2 = modelGroupBy2
		self._columns = columns
		self.groups = {}
		self.rowStores = []
		self.timing = {}

		for item in items:
			self._createGroupEntry(0, item, '')

	def _createGroupEntry(self, level, item, parentGroupKey):
		"""
		Fill `self.groups` with one entry per group, keyed by hierarchy -
		eg '|project-bunny',  '|project-bunny|type-prop'.
		each entry contains all its children (both group and items),
		keyed by their object id

		eg:

		  {'|group-a': {'children': {96610896: <model.TreeItem object at 0x05C22A50>,
									 96610928: <model.TreeItem object at 0x05C22A70>,
									 ...},
						'groupLevel': 0,
						'hasChildGroups': False,
						'key': '|group-a',
						'parent': None,
						'value': 'a'},
		  '|group-b': {'children': {96611024: <model.TreeItem object at 0x05C22AD0>,
								    ...},
					   'groupLevel': 0,
					   'hasChildGroups': False,
					   'key': '|group-b',
					   'parent': None,
					   'value': 'b'},}
		"""

		if LOGLEVELS['store._createGroupEntry']:
			self._log.nag2('')
		if _TIMING:
			tm = tm_total = time.time()
		#for item in self._items:
		if 1:
			GROUP_COLNAME = self._modelGroupBy2[level]['column']
			if isinstance(GROUP_COLNAME, dict):
				qshot.RAISE_HELL('GROUP_COLNAME is dict')
				GROUP_COLNAME = GROUP_COLNAME['column']

			groupValue, groupSortValue = \
				self.getGroupValue(GROUP_COLNAME, item)
			if _TIMING:
				_TIMING['_FlatGroupList.getGroupValue'][0] += 1
				_TIMING['_FlatGroupList.getGroupValue'][1] += time.time()-tm
				tm = time.time()

			hasChildGroups = len(self._modelGroupBy2) > level+1

			key = '%s|%s-%s' % (parentGroupKey, GROUP_COLNAME, groupValue)
			if key not in self.groups:
				self.groups[key] = GroupDefinition(**{
					'groupLevel': level,
					'hasChildGroups': hasChildGroups,
					'value': groupValue,
				    'groupSortValue': groupSortValue,
					'children': {},
					'parent': None,
					'key': key,
					'debug': {
				        'hello': 'je393j3',
				        'group_columnName': GROUP_COLNAME,
				        'groupValue':groupValue,
				        'groupSortValue': groupSortValue}
				})
			if _TIMING:
				_TIMING['GroupDefinition'][0] += 1
				_TIMING['GroupDefinition'][1] += time.time()-tm
				tm = time.time()

			if hasChildGroups:
				childKey, entry = self._createGroupEntry(level+1, item,
				                                         parentGroupKey=key)
				if _TIMING:
					_TIMING['_FlatGroupList._createGroupEntry'][0] += 1
					_TIMING['_FlatGroupList._createGroupEntry'][1] += time.time()-tm

				self.groups[key]['children'][childKey] = entry
			else:
				self.groups[key]['children'][id(item)] = item

		return key, self.groups[key]


	def getGroupValue(self, GROUP_COLNAME, item):
		""" setupModelData > GROUP_ROWS > _createGroupEntry (recursive) > getGroupValue"""
		if LOGLEVELS['store._createGroupEntry']:
			self._log.nag2('')
		isinstance(item, qgrid_model.TreeItem)
		if 'task:' in GROUP_COLNAME:
			colName, attr = GROUP_COLNAME.split('/')
			groupValue = row.rowGetCell(colName, eager=True)[attr]
			"""
			colConfig = self._columns[colName]
			rowDataX = item.rowInfo('row', colConfig)
			if '_tasks' not in rowDataX:
				groupValue = '[[DefeRRedLoAd]]'
				groupSortValue = '0'
				SET_GROUP_VALUE = 2.12
			else:
				tasks = [x for x in rowDataX['_tasks'] if x['step']==colConfig.step]
				if tasks:
					assert len(tasks)==1
					if attr=='artist':
						groupValue = tasks[0]['usernames']
					else:
						groupValue = tasks[0][attr]
				else:
					groupValue = '[[NoNe]]'
			"""
			groupSortValue = groupValue
			SET_GROUP_VALUE = 2.12
		else:
			colConfig = self._columns[GROUP_COLNAME]
			if _TIMING:
				tm = time.time()
##			cellDataX = item.rowInfo('cell', colConfig)

			# Call getRowData directly, rather than going through item.rowInfo
			item.rowInfo # ide navigation
			x = item.rowObject.getRowData(None, item, colConfig,
			                                  caller='Store.getGroupValue')
			cellDataX = x[-1]

			if _TIMING:
				_TIMING['getGroupValue > getRowData'][0] += 1
				_TIMING['getGroupValue > getRowData'][1] += time.time()-tm


			groupValue = cellDataX.get('group', cellDataX['display'])

##			if colConfig.datatype == 'datetime':
##				groupValue = groupValue.split(' ')[0]
##				SET_GROUP_VALUE = 5.1
##			if groupValue:
##				groupValue = groupValue.lower()
##				SET_GROUP_VALUE = 5.2

			# get the value to sort current group level by
			groupSortValue = cellDataX.get('groupSort', cellDataX.get('sort'))  or groupValue
			if colConfig.datatype == 'int':
				if groupSortValue:
					try:
						groupSortValue = '%20d' % int(groupSortValue)
					except:
						print 'groupSortValue int fail'
				else:
					groupSortValue = 'zzzzzzz'

		if not groupValue:
			groupValue = 'None'
			SET_GROUP_VALUE = 7
		return groupValue, groupSortValue

"""


	def _groupHeader_calculateLength(columnNames, ROWDATA):
		frames_seconds, frames, seconds = '', None, None # groupColSummary
		if 'cut_duration' in columnNames:
			try:
				if 'cut_duration' in columnNames:
					frames = 0
					for row in ROWDATA:
						cut_dur = row.cut_duration.value
						if cut_dur:
							frames += cut_dur
				if frames:
					# dearest alvaro
					frames_seconds = ' - %i fr/%s sec'\
				        % (frames, int(frames / 24))
			except:
				pass
		if frames_seconds:
			return frames_seconds, frames, int(frames / 24)
		else:
			return '', None, None
"""

if 1:
	def sort(self, parent, numcol, direction, is_summary_column=False,
		     sortConfigRefactoring=None):
		# direction 0/asc: A-Z, 1/desc: Z-A

		if len(self.items)==1:
			return
		if LOGLEVELS['store.sort']:
			self._log.nag2('')
		args = locals().copy()
		del(args['self'], args['parent'])
		#del(numcol, direction, is_summary_column, sortConfigRefactoring)

		#-----------------------------------------------------------------------
		colConfig = self.columns.get(args['numcol'])

##		def _sortRows(self, args, colConfig):
##			"""
##			Sort the rows according to the sort value that has been set on each cellData entry."""
		if 1:
			if len(self.items) == 1:
				qshot.RAISE_HELL('Shouldnt have made it here!')

			sortDict = {}
			for i, item in enumerate(self.items):
				if isinstance(item, qgrid_model.GroupItem):
					return self.sort(self, item, numcol, direction)

				if _TIMING:
					tm = time.time()

				# Call getRowData directly, rather than going through item.rowInfo
				item.rowInfo # ide navigation
				x = item.rowObject.getRowData(None, item, colConfig, caller='Store.sort')
				cellDataX = x[-1]

				if _TIMING:
					_TIMING['RowStore.sort > getRowData'][0] += 1
					_TIMING['RowStore.sort > getRowData'][1] += time.time()-tm

				if hasattr(colConfig, 'sortSetter'):
					sortValue = colConfig.sortSetter(args, cellDataX)
				elif 'sort' in cellDataX:
					sortValue = cellDataX['sort']
				else:
					sortValue = cellDataX['display']

				sortDict[sortValue, i] = item
				# Moved a lot of deprecated sorting code to qgrid2\_deprecated\model_sort.py
##			return sortDict, 0
		#-----------------------------------------------------------------------

##		tm = time.time()
##		colConfig = self.columns.get(args['numcol'])
##		if _TIMING:
##			tm = time.time()
##		sortDict, xxx = _sortRows(self, args, colConfig)
##		if _TIMING:
##			_TIMING['RowStore.sort'][0] += 1
##			_TIMING['RowStore.sort'][1] += time.time()-tm

		##if len(sortDict)>1000:
		##	print 'SORT %i ROWS in %s sec' % (len(sortDict), round(time.time()-tm, 3))

		keys = sorted(sortDict.keys())

		if colConfig.datatype=='bool':
			if args['direction'] == Qt.AscendingOrder:
				# Put True first
				keys.reverse()
		elif args['direction'] == Qt.DescendingOrder:
			keys.reverse()

		"""Rearrange sorted rows so that rows where the sortValue is None or '' are shown last."""
		sortedList = []
		sortedList_None = []

		for k in keys:
			if k[0] in (None, ''):
				# push rows with value to bottom
				sortedList_None.append(sortDict[k])
			else:
				sortedList.append(sortDict[k])

		sortedList.extend(sortedList_None)

		#-----------------------------------------------------------------------
		# Overwrite the args['parent']'s existing childItems with the sorted list
		#args['parent'].childItems = self # refactor hack
		self.items = sortedList # refactor

def _groupHeader_entity_type(items):
	entity_types = []
	s = ['','s'][len(items)>1]
	#print '_groupHeader_entity_type', len(items)
	for item in items:
		sourcedata = item.sourceData
		if sourcedata.get('entity_type'):
			entity_types.append(sourcedata['entity_type'])
	if len(set(entity_types))==1:
		return entity_types[0].lower()+s
	return 'item'+s
