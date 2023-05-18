"""
This code is very hard to understand, though it works quite well. Good luck!
"""
from __future__ import print_function, absolute_import

__all__ = ['GroupingStore']

import datetime as dt
import time

import qshot
from qshot.qt import Qt
from qshot.lib.dicts import sdict
from qshot import loggers
import qshot.config.tasks as config_tasks
import qshot.config as qsconfig

from . config import LOGLEVELS
from . import model as qgrid_model
from . import data as qgrid_data
from . stuff.group_summary import doGroupColSummary
from . config import CRASHY

if qshot.TYPE_CHECKING:
	from qshot import qgrid2 as qgrid

import qshot.core._timing as qtm
if qtm.OPTIONS[qtm.QGRID_STORE]:
	_TIMING = qtm.MAIN_TIMING[qtm.QGRID_STORE]
else:
	_TIMING = False
_LOADLOG = loggers.getLogger('qshot.qgrid_loading')

_SKIP_QSHOT_CRAP = True
_DEADLINE_BATCH_SORT = 1

if qshot._PY3:
	# Annoying change to Python 3 sorting - can no longer compare various types
	# against None. This just breaks a lot of code that has worked for 10 years,
	# but so be it
	from functools import total_ordering

	@total_ordering
	class MinType(object):
		def __le__(self, other):
			return True
		def __eq__(self, other):
			return (self is other)
	_nothingAtAll = MinType()

class RowStore(object):
	_log = loggers.getLogger('qshot.qgrid.store.RowStore')
	_log.setLevel(LOGLEVELS['qshot.qgrid.store'])

	def __init__(self,
				 items, # type: list[qgrid.TreeItem] | None
				 displayData, # type: qgrid.DisplayData
				 columns,  # type: dict[qgrid.Column]
				 savedSettings # type: qgrid.GridPreferences
				 ):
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
		self.columns = columns
		#self.columnNames = self.columns.getColumnNames()
		#self.savedSettings = savedSettings

		if items:
			self.items = items # type: list[qgrid.TreeItem]
		elif self.displayData:
			self.items = self.createItems() # type: list[qgrid.TreeItem]
##		try:
##			self.items_by_id = dict((x.itemRowSourceData['id'], x) for x in self.items)
##		except:
##			qshot.RAISE_HELL('Row data missing id column')

	def clear(self):
		self._log.debug('')
		self.items[:] = []

	def createItems(self):
		self._log.debug('')
		items = [] # create treeItems from displayData
		##isGroupingRow = False
		for i, rowObject in enumerate(self.displayData):
			if _TIMING:
				tm = time.time()
			item = qgrid_model.TreeItem(
				rowObject, displayData=self.displayData, caller='RowStore.createItems'
			)
			if not hasattr(item, 'parentItem'):
				raise qgrid_model.ModelFuckFail('TreeItem has no attribute parentItem FORFUCKSAKE')
			if _TIMING:
				_TIMING['RowStore.createItems 1'][0] += 1
				_TIMING['RowStore.createItems 1'][1] += time.time()-tm
				tm = time.time()

			item.rowObject = rowObject
			item.isGroupingRow = False
			item.itemRowSourceData = rowObject._rowSourceData18
			items.append(item)

			if qgrid_config.SUBCHILDREN_TEST:
				self._subChildrenTest(item, rowObject)
			if _TIMING:
				_TIMING['RowStore.createItems 2'][0] += 1
				_TIMING['RowStore.createItems 2'][1] += time.time()-tm

		return items # type: list[grid.TreeItem]

	def _subChildrenTest(self,
						 item,     # type: qgrid_model.TreeItem
						 rowObject # type: qgrid_data.RowDataX
						 ):
		_typecheck(item, qgrid_model.TreeItem)
		_typecheck(rowObject, qgrid_data.RowDataX)

		item.subChildren = []
		for i in range(3):
			data = rowObject._rowSourceData18.copy()
			for k, v in data.items():
				if isinstance(v, str):
					data[k] = 'x: ' + v
			extraRow = qgrid_data.RowDataX(data, rowObject._rowColumnConfig18)

			piss = qgrid_model.SubItemTest(extraRow,
										   displayData=self.displayData,
										   caller='Row'+'Store.createItems')
			piss.parentItem = item
			item.subChildren.append(piss)

	def _rowStoreSort(self, parent, numcol, direction, is_summary_column=False,
					  sortConfigRefactoring=None):
		"""
		Sort the rows according to the sort value that has been set on each cellData entry."""
		if LOGLEVELS['store.sort']:
			self._log.nag2('')
		# Moved a lot of deprecated sorting code to qgrid\_deprecated\model_sort.py (since deleted)
		if len(self.items)==1:
			##qshot.RAISE_HELL('Shouldnt have made it here!')
			return self.items

		colConfig = self.columns.get(numcol)

		if _TIMING:
			tm_total = time.time()

		sortDict = {}
		for i, item in enumerate(self.items):
			if isinstance(item, qgrid_model.GroupItem):
				raise qshot.exc.DebugError('item is GroupItem')

			if _TIMING:
				tm = time.time()

			# Call getRowData directly, rather than going through item.rowInfo
			x = item.rowObject.getRowData(None, item, colConfig)
			cellDataX = x[-1] # item, colConfigX, rowDataX, cellDataX

			if _TIMING:
				_TIMING['RowStore.sort > getRowData'][0] += 1
				_TIMING['RowStore.sort > getRowData'][1] += time.time()-tm

			if hasattr(colConfig, 'sortSetter'):
				sortValue = colConfig.sortSetter(cellDataX)
			elif 'sort' in cellDataX:
				#qshot.RAISE_HELL('Gonna rename this arg')
				sortValue = cellDataX['sort']
			elif 'sortValue' in cellDataX:
				sortValue = cellDataX['sortValue']
			else:
				if colConfig.datatype in ('float', 'int'):
					sortValue = cellDataX['value'] or 0
				else:
					sortValue = cellDataX['display']
			sortDict[sortValue, i] = item

		if _TIMING:
			_TIMING['RowStore.sort'][0] += 1
			_TIMING['RowStore.sort'][1] += time.time()-tm_total

			if len(sortDict)>1000:
				print('SORT %i ROWS in %s sec'
					  % (len(sortDict), round(time.time()-tm_total, 3)))

		try:
			keys = sorted(sortDict.keys())
		except:
			# Bug in Py3 because of silly zzzZZZzzz hack
			# TYPEEROR (732, 1), ('zzzZZZzzz', 2)
			qshot._PY3_ERRORS.append('sortDict.keys()')
			keys = list(sortDict.keys())

		if colConfig.datatype=='bool':
			if direction == Qt.AscendingOrder:
				# Put True first
				keys.reverse()
		elif direction == Qt.DescendingOrder:
			keys.reverse()

		# Rearrange sorted rows so that rows where the sortValue
		# is None or '' are shown last. May want to have a user setting for this.
		sortedList = []
		sortedList_None = []
		for k in keys:
			if k[0] in (None, '', 'zzzZZZzzz'):
				sortedList_None.append(sortDict[k])
			else:
				sortedList.append(sortDict[k])
		sortedList.extend(sortedList_None)
		self.items = sortedList

class MainRowStore(RowStore):
	pass

class NoGroupingStore(RowStore):
	def __init__(self, *args, **kwargs):
		if not CRASHY.separateFlatAndGroupStore:
			raise Exception('not separateFlatAndGroupStore')
		super(NoGroupingStore, self).__init__(*args, **kwargs)
		if not getattr(self, 'items', None):
			self.items = []
		self.mainStore = self
		if CRASHY.clearItems:
			self.allItems = []

	def noGroupStoreSort(self, parent, numcol, direction, is_summary_column=False,
	                   sortConfigRefactoring=None):
		args = {k: v for k, v in locals().copy().items() if k != 'self'}
		assert self.mainStore.items == parent.childItems
		self._rowStoreSort(**args)



class GroupingStore(object):
	_log = loggers.getLogger('qshot.qgrid.store.GroupingStore')
	_logTime = loggers.getLogger('qshot.qgrid.store.GroupingStore-time')
	_log.setLevel(LOGLEVELS['qshot.qgrid.store'])
	_logTime.setLevel(LOGLEVELS['qshot.qgrid.store'])

	def __init__(self, displayData, rootItem, modelGroupBy2, columns, savedSettings, lazy=False):
		"""
		:param displayData: ``data.DisplayData`` instance
		:param rootItem: ``model.RootItem``
		:param modelGroupBy2: For example ``[{'column': u'status', 'sort': 'asc'}]``
		:param columns: ``columns.ColumnList``
		"""
		msg = ('Init GroupingStore (%i rows)'
		       % len(displayData) if displayData is not None else None)
		self._log.debug(msg)

		self.DATA = displayData
		self.rootItem = rootItem
		self.modelGroupBy2 = modelGroupBy2
		self.COLUMNS = columns
		self.mainStore = None
		self.savedSettings = savedSettings
		self.rows = {}
		if CRASHY.clearItems:
			self.allItems = [self.rootItem]
		if displayData and not lazy:
			self.load(caller='Store.init')

	def load(self, caller=''):
		self._log.debug('')
		self.mainStore = MainRowStore(None, self.DATA, self.COLUMNS, self.savedSettings)
		if CRASHY.clearItems:
			self.allItems.extend(self.mainStore.items)

		if not self.modelGroupBy2:
			if CRASHY.separateFlatAndGroupStore:
				raise Exception('separateFlatAndGroupStore')
			# No grouping, so just use this mainStore for all rows.
			# This should probably be done upstairs by Model.setupModelData
			self.rootItem.setStore(self.mainStore)
		else:
			self.setupGrouping(caller=caller+' > Store.load')

	def groupStoreSort(self, parent, numcol, direction, is_summary_column=False,
	                   sortConfigRefactoring=None, caller=''):
		_LOADLOG.info('Store.groupStoreSort called by '+ caller)
		# also called by flat grids
		self._log.debug('')
		tm = time.time()

		assert parent is self.rootItem
		if self.modelGroupBy2:
			# Sort group rows on the groupKey. Bit hacky
			groupsOnThisLevelMyGod = self.rootItem._store.items
			if self._overrideGroupStoreSort(parent, numcol, direction,
											is_summary_column, sortConfigRefactoring):
				pass
			else:
				# Getting a py3 sort error here
				#  [{'column': 'status', 'groupSort': [], 'rowSort': [], 'collapse': False}]
				#  ['zzzzz', 1, 3, 6]
				#[group.groupDefinition.groupSortValue for group in groupsOnThisLevelMyGod]
				if qshot._PY3:
					if 'group.groupDefinition.groupSortValue' not in qshot._PY3_ERRORS:
						qshot._PY3_ERRORS.append('group.groupDefinition.groupSortValue')
					sortGroups = sorted(groupsOnThisLevelMyGod,
										key=lambda group: str(group.groupDefinition.groupSortValue))
				else:
					sortGroups = sorted(groupsOnThisLevelMyGod,
										key=lambda group: group.groupDefinition.groupSortValue) # groupsOnThisLevelMyGod[0].groupDefinition.groupSortValue
				self.rootItem._store.items = sortGroups

			# Sort the children in each group.
			self._sortGroupChildren(parent, numcol, direction, is_summary_column)
		else:
			if CRASHY.separateFlatAndGroupStore:
				raise Exception('separateFlatAndGroupStore')
			assert self.mainStore.items == parent.childItems
			self.mainStore._rowStoreSort(parent, numcol, direction, is_summary_column, sortConfigRefactoring)

		if _TIMING:
			_TIMING['GroupingStore sort'][0] += 1
			_TIMING['GroupingStore sort'][1] += time.time()-tm
			tm = time.time()
		return True

	def _overrideGroupStoreSort(self, parent, numcol, direction,
							  is_summary_column, sortConfigRefactoring):
		pass

	def _sortGroupChildren(self, parent, numcol, direction, is_summary_column):
		"""Sort the children in each group. Not used by flat grids"""
		_LOADLOG.debug('')
		items = parent.childItems # type: list[qgrid.GroupItem]

		for item in parent.childItems:
			if item._store:
				if all([isinstance(child, qgrid_model.GroupItem)
						for child in item.childItems]):
					if self._overrideGroupChildrenSort(item, parent, numcol,
													   direction, is_summary_column):
						pass
					else:
						# Sort group rows on the groupKey. Bit hacky
						sortGroups = sorted(item._store.items, key=lambda x: x.groupKey) # item.childItems
						item._store.items = sortGroups # note: item._store.items and item.childItems are the same

					# Now, sort the children of each group
					self._sortGroupChildren(item, numcol, direction, is_summary_column)

				elif len(item._store.items) > 1:
					isinstance(item._store, RowStore)
					item._store._rowStoreSort(parent, numcol, direction, is_summary_column)

	def _overrideGroupChildrenSort(self, item, parent, numcol, direction, is_summary_column):
		pass

	def _overrideGroupChildrenSort(self, item, parent, numcol, direction, is_summary_column):
		pass

	def setupGrouping(self, caller='GroupingStore'):
		_LOADLOG.info('Store.setupGrouping called by %s' % caller)
		tm_total = time.time()
		parents = [self.rootItem]
		tm = time.time()
		# flatGroupList contains all groups, including subgroups inside groups,
		# in a single, flat hierarchy
		self.flatGroupList = _FlatGroupList(self.mainStore.items, self.modelGroupBy2, self.COLUMNS)
		self._logTime.debug('setupGrouping > setupGrouping {0:.2f} sec'.format(time.time()-tm))

		topGroups = [g for g in self.flatGroupList.groups.values()
					 if g['groupLevel']==0]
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
				'children': {144283464L: "<qshot.qgrid.model.TreeItem object at 0x0000000008999748>",
						     144283520L: "<qshot.qgrid.model.TreeItem object at 0x0000000008999780>",
						     144283576L: "<qshot.qgrid.model.TreeItem object at 0x00000000089997B8>",
						     144283632L: "<qshot.qgrid.model.TreeItem object at 0x00000000089997F0>"}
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
				'children': {'|type-prop|status-final': {
				                'groupLevel': 1,
								'hasChildGroups': False,
								'key': '|type-prop|status-final',
								'parent': None,
								'value': 'final',
								'debug': {'groupSortValue': 'final',
										  'groupValue': 'final',
										  'group_columnName': 'status'},
								'children': {145432192L: "<qshot.qgrid.model.TreeItem object at 0x0000000008AB1E80>"},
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
									'children': {145432360L: "<qshot.qgrid.model.TreeItem object at 0x0000000008AB1F28>"}}}}"""
			if _TIMING:
				tmg = time.time()
			groupItem = self._createGroupItem(group, self.rootItem, caller)
			if _TIMING:
				_TIMING['GroupingStore 1x _createGroupItem total'][0] += 1
				_TIMING['GroupingStore 1x _createGroupItem total'][1] += time.time()-tmg

		self._logTime.debug('setupGrouping > _createGroupItem: {0:.2f} sec'.format(time.time()-tm))
		self._logTime.debug('setupGrouping total: {0:.2f} sec'.format(time.time()-tm_total))
		if _TIMING:
			_TIMING['GroupingStore 1z setupGrouping total'] = time.time()-tm_total

	"""
##			if all([isinstance(it, qgrid_model.GroupItem) for it in item._store.items[0]]):
##
##
##				if


##		for rootChild in self.rootItem._store.items:
		#groupsByLevel = {}
		## FIXME: self.flatGroupList.groups contains groupDefinitions, not groupItems
		##        should we store those somewhere else well?
		#for group in self.flatGroupList.groups.values():
		#	level = group.groupLevel
		#	groupsByLevel.setdefault(level, [])
		#	groupsByLevel[level].append(group)
		#for groupsInLevel in groupsByLevel.values():
		#	if '|Batch-' in groupsInLevel[0].key:
		#		group
		#

	"""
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
			children = list(groupDefinition['children'].values())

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

		storeHack = RowStore(items=children, displayData=None,
							 columns=self.COLUMNS, savedSettings=self.savedSettings)
		if CRASHY.clearItems:
			self.allItems.extend(children)
		self.flatGroupList.rowStores.append(storeHack)
		groupItem.setStore(storeHack)
		if _TIMING:
			_TIMING['GroupingStore 1b _createGroupItem > init RowStore'][0] += 1
			_TIMING['GroupingStore 1b _createGroupItem > init RowStore'][1] += time.time()-tm
			tm = time.time()

		for c in groupItem.childItems: # storeHack.items
			c.groupLevel = groupItem.groupLevel + 1
		return groupItem

	"""
if groupDefinition['hasChildGroups']:
##			for childGroup in groupDefinition['children'].values():
##				childGroup = self._createGroupItem(childGroup,
##				                                                   parentItem=groupItem,
##				                                                   caller='_createGroupItem recurse >')
##
##				childStore = RowStore(list(groupDefinition['children'].values()), None,
##				                     self.COLUMNS, self.savedSettings)
##				self.flatGroupList.rowStores.append(childStore)
##				childGroup.setStore(childStore)
##				#groupItem._store = storeHack
####		else:
##			# 2016-08-27 - old sorting here, totally broken so deprecated
####			##-			print id(groupItem), [c.get('task:comp').value['status'] for c in groupDefinition['children'].values()]
####			children = list(groupDefinition['children'].values())
####			try:
####				children_sorted = sorted(children, key = lambda c: c.getSortValue('code'))
####			except:
####				#print '_createGroupItem: sort fail'
####				children_sorted = children
####
####			#children_sorted = [children[0].getSortValue('code'])
####			for c in children_sorted: # sort here?
####				groupItem.appendChild(c)# = list(groupDefinition['children'].values())
	"""
	def _doCreateGroupItem(self, groupDefinition, childItems):
		if LOGLEVELS['store._doCreateGroupItem']: # multi level grouping only?
			self._log.nag('')
		if _TIMING:
			tm = time.time()

		grp = groupDefinition
		GROUP_COLNAME = self.modelGroupBy2[grp['groupLevel']]['column']
		if isinstance(GROUP_COLNAME, dict):
			GROUP_COLNAME = GROUP_COLNAME['column']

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

				if colNiceName=='Project/Activity':
					# fuckit: deal with this later (qlock)
					groupText = '%s (%i entries)' % (grp['value'], count)
				else:
					groupText = '%s: <b>%s</b> - %s %s' % (colNiceName, grp['value'], count, itemType)
				del colNiceName
			groupText += frames_seconds
			del(GROUP_COLNAME, frames_seconds, frames, seconds, count, itemType)

			# add the row
			path = [x.split('-')[0] for x in grp['key'].split('|')]
			path = ' @ '.join([x.split('-')[0] for x in grp['key'].split('|') if x])
			tooltip = '<b>%s:</b>: %s' % (path.replace('>','.').replace('@','>'), grp['value'])
			del path

			if qshot.DEV2022:
				entitiesInGroup = [x.itemRowSourceData for x in childItems if not x.isGroupingRow]
				if entitiesInGroup:
					groupSummaryData = doGroupColSummary(self.COLUMNS.getColumnNames(),
														 entitiesInGroup)
				else:
					groupSummaryData = {}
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

		groupItem = qgrid_model.GroupItem(
			rowObject = groupRowObject,
			groupLevel = grp['groupLevel'],
			groupSortValue = grp.groupSortValue,
			groupKey = grp['key'],
			groupDefinition = grp,
			caller = 'GroupingStore._doCreateGroupItem'
		)

		self.rows[grp['key']] = groupItem
		if CRASHY.clearItems:
			self.allItems.append(groupItem)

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
	_log = loggers.getLogger('qshot.qgrid.store._FlatGroupList')
	_log.setLevel(LOGLEVELS['qshot.qgrid.store'])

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
		# multi level grouping only?
		if LOGLEVELS['store._createGroupEntry']:
			self._log.nag2('')
		if _TIMING:
			tm = tm_total = time.time()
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
		if LOGLEVELS['store._createGroupEntry']:self._log.nag2('')
		# multi level grouping only?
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

			# Call getRowData directly, rather than going through item.rowInfo
			item.rowInfo # ide navigation
			cellDataX = item.rowObject.getRowData(
				None, item, colConfig, caller='Store.getGroupValue'
			)[-1]

			if _TIMING:
				_TIMING['getGroupValue > getRowData'][0] += 1
				_TIMING['getGroupValue > getRowData'][1] += time.time()-tm

			groupValue = (
				cellDataX.get('group')
				or cellDataX.get('groupValue')
				or cellDataX.get('display')
				or cellDataX.get('value')
				or ''
			)

			# get the value to sort current group level by
			groupSortValue = cellDataX.get('groupSort', cellDataX.get('sort')) or groupValue
			if colConfig.datatype == 'int':
				if groupSortValue:
					try:
						groupSortValue = '%20d' % int(groupSortValue)
					except:
						print('groupSortValue int fail')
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

def _groupHeader_entity_type(items):
	entity_types = []
	s = 's' if len(items)>1 else ''
	#print '_groupHeader_entity_type', len(items)
	for item in items:
		sourcedata = item.sourceData
		if sourcedata.get('entity_type'):
			entity_types.append(sourcedata['entity_type'])
	entity_types = list(set(entity_types))

	if entity_types==[qshot.constants.DEADLINE_ENTITY_TYPE]:
		return 'job' + s
	if len(entity_types)==1:
		if entity_types[0] in ('Skattefunn', 'TaskWork', 'QClock', 'TaskWorkPivot'):
			return [' entry', ' entries'][len(items)>1]
		return entity_types[0].lower() + s
	return 'item' + s
