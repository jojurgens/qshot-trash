# -*- coding: utf-8-*-
"""
The ``secret`` argument is just a hack that helps us quickly search for
occurrences of a method call, and to make sure we don't have calls coming from
places we don't know ahbout"""
import datetime as dt
import warnings
import time
from qshot.qt import Qt
from qshot.lib.dicts import sdict
import qshot.loggers
import qshot._compat as compat
import qshot.config_tasks as config_tasks
import qshot.config as qsconfig
import model as qgrid_model

SKIP_QSHOT_CRAP = True
FASTFUCK = False

_TIMING = None
if qshot._timing.OPTIONS['tx_qgrid.data']:
	_TIMING = qshot._timing.MAIN_TIMING['tx_qgrid.data']

class DepracationCheck(Exception):
	"""If this is raised, it means something is still in use"""

class RowStore(object):
	def __init__(self, items, displayData, columns, savedSettings):
		"""
		:param items: I think this is supposed to be used when initing child
		              stores - probably not implemented yet.
		:param displayData: ``data.DisplayData`` instance
		:param columns: ``columns.ColumnList``
		"""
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
			self.items_by_id = dict((x._sourceData_['id'], x) for x in self.items)
		except:
			self.items_by_id = 'ERROR'

	def clear(self):
		self.items[:] = []

		def __len__(self):
			return len(self.data)


	def createItems(self):
		items = [] # create treeItems from displayData
		isGroupingRow = False
		for i, rowObject in enumerate(self.displayData):
			if _TIMING:
				tm = time.time()
			item = qgrid_model.TreeItem(rowObject, displayData=self.displayData,
			                            caller='RowStore.createItems')
			if _TIMING:
				_TIMING['init TreeItem'][0] += 1
				_TIMING['init TreeItem'][1] += time.time()-tm
				tm = time.time()
			item.rowObject = rowObject
			item.isGroupingRow = isGroupingRow
			if isGroupingRow:
				qshot.RAISE_HELL('createItems>isGroupingRow')#item.groupSortValue = groupSortValue

			item.rowObject = rowObject
			item.itemRowSourceData = rowObject._rowSourceData
			item._sourceData_ = rowObject._rowSourceData
			items.append(item)
			if _TIMING:
				_TIMING['Store.createItems 2'][0] += 1
				_TIMING['Store.createItems 2'][1] += time.time()-tm
		return items


	def sort(self, parent, numcol, direction, is_summary_column=False,
		     sortConfigRefactoring=None):
		if len(self.items)==1:
			return
		args = locals().copy()
		del(args['self'], args['parent'])
		del(numcol, direction, is_summary_column, sortConfigRefactoring)

		#-----------------------------------------------------------------------
		def _sortRows(self, args, colConfig):
			"""
			Sort the rows according to the sort value that has been set on each cellData entry."""
			if len(self.items) == 1:
				qshot.RAISE_HELL('Shouldnt have made it here!')

			sortDict = {}
			for i, item in enumerate(self.items):
				if isinstance(item, qgrid_model.GroupItem):
					qshot.RAISE_HELL('aslkslkd')#return self.sort(self, parent, numcol, direction
				cellDataX = item.rowInfo('cell', colConfig)

				if hasattr(colConfig, 'sortSetter'):
					sortValue = colConfig.sortSetter(args, cellDataX)
				else:
					sortValue = cellDataX['sort']
					#                cellDataX.get('value_sort', cellDataX['value']))

				sortDict[sortValue, i] = item
				# Moved a lot of deprecated sorting code to C:\qvisten_pipeline\qshot-dev\qshot\qgrid2\_deprecated\model_sort.py
			return sortDict, 0
		#-----------------------------------------------------------------------


		TM = time.time()
		colConfig = self.columns.get(args['numcol'])
		sortDict, xxx = _sortRows(self, args, colConfig)

		##if len(sortDict)>1000:
		##	print 'SORT %i ROWS in %s sec' % (len(sortDict), round(time.time()-TM, 3))

		tm = time.time()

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

class MainRowStore(RowStore):
	pass


##class SimpleStore(object):
##	def __init__(self, displayData, rootItem, columns, savedSettings, lazy=False):
##		"""
##		:param displayData: ``data.DisplayData`` instance
##		:param rootItem: ``model.RootItem``
##		:param modelGroupBy2: For example ``[{'column': u'status', 'sort': 'asc'}]``
##		:param columns: ``columns.ColumnList``
##		"""
##		self.items = []
##		self.DATA = displayData
##		self.rootItem = rootItem
##		self.COLUMNS = columns
##		self.mainStore = None
##		self.savedSettings = savedSettings
##		#self.rows = {}
##
##		if displayData and not lazy:
##			self.load()
##
##	def load(self):
##		self.mainStore = RowStore(None, self.DATA, self.COLUMNS)
##
##		for i, item in enumerate(self.mainStore.items):
##			# We DON'T use standard TreeItem.insertChildren method
##			self.rootItem.insertItem(item, self.rootItem, position=i)
##
##	def sort(self, *args, **kwargs):
##		if not self.mainStore:
##			return
##		self.mainStore.sort(*args, **kwargs)
##		return True


class GroupingStore(object):
	def __init__(self, displayData, rootItem, modelGroupBy2, columns, savedSettings, lazy=False):
		"""
		:param displayData: ``data.DisplayData`` instance
		:param rootItem: ``model.RootItem``
		:param modelGroupBy2: For example ``[{'column': u'status', 'sort': 'asc'}]``
		:param columns: ``columns.ColumnList``
		"""
		#self.items = []
		self.DATA = displayData
		self.rootItem = rootItem
		self.modelGroupBy2 = modelGroupBy2
		self.COLUMNS = columns
		self.mainStore = None
		self.savedSettings = savedSettings
		self.rows = {}

		if displayData and not lazy:
			self.load()

	def load(self):
		self.mainStore = MainRowStore(None, self.DATA, self.COLUMNS, self.savedSettings)

		if not self.modelGroupBy2:
			self.rootItem.setStore(self.mainStore)
		else:
			self.setupGrouping()
		_ROOTITEM = self.rootItem # debug
		_ROOTITEM

	def sort(self, parent, numcol, direction, is_summary_column=False,
		     sortConfigRefactoring=None): # called by Mode.sort
		if not self.mainStore:
			raise DepracationCheck('not self.mainStore')
		assert parent is self.rootItem
		if self.modelGroupBy2:
			# Sort the children in each group.
			self._sortGroupChildren(parent, numcol, direction, is_summary_column)
		else:
			assert self.mainStore.items == parent.childItems
			self.mainStore.sort(parent, numcol, direction, is_summary_column, sortConfigRefactoring)
		return True

	def _sortGroupChildren(self, parent, numcol, direction, is_summary_column):
		"""Sort the children in each group. Not recursive, so probably won't work on subgroups, but what do I know"""
		items = parent.childItems
		for it in items: # it = GroupItem
			if it._store:
				isinstance(it._store, RowStore)
				it._store.sort(parent, numcol, direction, is_summary_column)

	def setupGrouping(self, caller='GroupingStore'):
##		entity_type = self.mainStore.items[0].sourceData()['entity_type']
		parents = [self.rootItem]
		# flatGroupList contains all groups, including subgroups inside groups, in a single, flat hierarchy
		self.flatGroupList = _FlatGroupList(self.mainStore.items, self.modelGroupBy2, self.COLUMNS)

		_FLAT_GROUPS = self.flatGroupList.groups # debug
		topGroups = [g for g in self.flatGroupList.groups.values() if g['groupLevel']==0]
		for group in topGroups:#[g for g in groups.values()]:# if g['groupLevel']==0]:
			# SINGLE LEVEL
			"""
			group = {
				'groupLevel': 0,
				'hasChildGroups': False,
				'key': '|type-prop',
				'parent': None,
				'value': 'prop',
				'debug': {'groupSortValue': 'prop',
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
				'debug': {'groupSortValue': 'prop',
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
			self._make_groupItems_and_add_children(group, self.rootItem, caller)

	def _make_groupItems_and_add_children(self, groupDefinition, parentItem, caller):
		"""Called by setupGrouping(). Also calls itself recursively when making subGroups."""
		_KEY = groupDefinition['key']
		_LEVEL = groupDefinition['groupLevel']
		if groupDefinition['hasChildGroups']:
			children = []
			for subGroup in groupDefinition['children'].values():
				children.append(self._make_groupItems_and_add_children(subGroup, None, 'anal'))
		else:
			children = groupDefinition['children'].values()

		ARGS = dict(groupKey        = groupDefinition['key'],
				    groupValue      = groupDefinition['value'],
				    groupSortValue  = 'code',# implement this
				    count           = len(groupDefinition['children']),
				    columnNames     = self.COLUMNS.getColumnNames(),
				    #parents         = parentItem,
				    caller          = caller + ' > _make_groupItems_and_add_children',
				    childItems      = children,
				    groupLevel      = groupDefinition['groupLevel'])

		# Wing debugging removed from here - _x_parentItem_ = [str(getattr(parentItem,'groupLevel','x'))
		groupItem = self.setupModelData_addGroupRow(**ARGS)
		"""
		When making top level groups, that are parented to the rootItem, we will
		have passed rootItem to here and do the row parenting as soon as the
		groupItem is created. For subGroups, we need to create those BEFORE creating
		the parent groupItem (long story), so that the method that *called* the
		method that creates the subgroup must do the partenting after the parent
		groupItem has been created.

		We ought to refactor this so that setupModelData_addGroupRow doesn't need
		to know about the children, but that will have to wait.

		"""
		if parentItem:
			parentItem.appendChild(groupItem)
			groupItem.setParent(parentItem)
		if groupDefinition['hasChildGroups']:
			for c in children:
				groupItem.appendChild(c)
				c.setParent(groupItem)

		storeHack = RowStore(children, None, self.COLUMNS, self.savedSettings)
		self.flatGroupList.rowStores.append(storeHack)
		groupItem.setStore(storeHack)

		for c in groupItem.childItems: # storeHack.items
			c.groupLevel = groupItem.groupLevel + 1
		return groupItem

##		if groupDefinition['hasChildGroups']:
##			for childGroup in groupDefinition['children'].values():
##				childGroup = self._make_groupItems_and_add_children(childGroup,
##				                                                   parentItem=groupItem,
##				                                                   caller='_make_groupItems_and_add_children recurse >')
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
####				#print '_make_groupItems_and_add_children: sort fail'
####				children_sorted = children
####
####			#children_sorted = [children[0].getSortValue('code'])
####			for c in children_sorted: # sort here?
####				groupItem.appendChild(c)# = groupDefinition['children'].values()

	def setupModelData_addGroupRow(self,
		                           groupKey,
		                           groupValue,
		                           groupSortValue,
		                           count,
		                           columnNames,
		                           #parents,
		                           childItems,
		                           groupLevel,
		                           caller, **swallow):
		GROUP_COLNAME = self.modelGroupBy2[groupLevel]['column']
		if isinstance(GROUP_COLNAME, dict):
			GROUP_COLNAME = GROUP_COLNAME['column']
		if SKIP_QSHOT_CRAP:
			frames_seconds, frames, seconds = '',None,None
			itemType = 'things'
		else:
			frames_seconds, frames, seconds = _groupHeader_calculateLength(columnNames, ROWDATA) # groupColSummary
			itemType = _groupHeader_entity_type(childItems)

		if groupKey not in self.rows:
			# create top level node (ie project, when showing project/seq/shot
			if not SKIP_QSHOT_CRAP and 'task:' in GROUP_COLNAME:
				self.setupModelData_addGroupRow_task(GROUP_COLNAME, self, groupValue, count, itemType)
			else:
				groupByname = GROUP_COLNAME.capitalize()
				if 'task:' in GROUP_COLNAME and '/' in GROUP_COLNAME:
					colNiceName = self.COLUMNS.get(GROUP_COLNAME.split('/')[0]).nicename
				else:
					colNiceName = self.COLUMNS.get(GROUP_COLNAME).nicename

				groupText = '%s: <b>%s</b> - %s %s' % (colNiceName, groupValue, count, itemType)
			groupText += frames_seconds

			# add the row
			path = groupKey.split('|')
			path = [x.split('-')[0] for x in groupKey.split('|')]
			path = ' @ '.join([x.split('-')[0] for x in groupKey.split('|') if x]).replace('>','.').replace('@','>')

			#groupColSummary = {
			#	'cut_duration': frames,
			#	'seconds': seconds,
			#}
			try:
				entitiesInGroup = [x.itemRowSourceData for x in childItems]
				groupSummaryData = compat.doGroupColSummary(columnNames, entitiesInGroup)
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
				# 'value_sort': groupSortValue,
				'editable': False,
				'font': {'bold': True},
				'tooltip': '<b>%s:</b>: %s' % (path, groupValue),
				'textColor': None,
				'align': None# _QVariant(Qt.AlignLeft | Qt.AlignVCenter)
			}

		import data
		groupRowObject = data.GroupingRow(groupCellData)
		item = qgrid_model.TreeItem.__init__ # ide navigation
		item = qgrid_model.GroupItem(groupRowObject,
				                     isGroupingRow=True,
				                     groupLevel=groupLevel,
				                     caller='GroupingStore.setupModelData_addGroupRow')
		item.groupSortValue = groupSortValue
		item.groupKey = groupKey
		item.rowObject = groupRowObject
		self.rows[groupKey] = item
		# Make subsequent rows children of the group row
		parent = item
		return parent


class GroupDefinition(sdict):
	pass

class _FlatGroupList(object):
	"""Contains all groups, including subgroups inside groups, in a single, flat hierarchy"""
	def __init__(self, items, modelGroupBy2, columns):
		#self._items = items
		self._modelGroupBy2 = modelGroupBy2
		self._columns = columns
		self.groups = {}
		self.rowStores = []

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
		#for item in self._items:
		if 1:
			GROUP_COLNAME = self._modelGroupBy2[level]['column']
			if isinstance(GROUP_COLNAME, dict):
				qshot.RAISE_HELL('GROUP_COLNAME is dict')
				GROUP_COLNAME = GROUP_COLNAME['column']

			groupValue, groupSortValue = \
				self.getGroupValue(GROUP_COLNAME, item)

			hasChildGroups = len(self._modelGroupBy2) > level+1

			key = '%s|%s-%s' % (parentGroupKey, GROUP_COLNAME, groupValue)
			if key not in self.groups:
				self.groups[key] = GroupDefinition(**{
					'groupLevel': level,
					'hasChildGroups': hasChildGroups,
					'value': groupValue,
					'children': {},
					'parent': None,
					'key': key,
					'debug': {
				        'hello': 'je393j3',
				        'group_columnName': GROUP_COLNAME,
				        'groupValue':groupValue,
				        'groupSortValue': groupSortValue}
				})
			if hasChildGroups:
				childKey, entry = self._createGroupEntry(level+1, item,
				                                         parentGroupKey=key)
				self.groups[key]['children'][childKey] = entry
			else:
				self.groups[key]['children'][id(item)] = item

		return key, self.groups[key]


	def getGroupValue(self, GROUP_COLNAME, item):
		""" setupModelData > GROUP_ROWS > _createGroupEntry (recursive) > getGroupValue"""
		row = item.rowObject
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
			cellDataX = item.rowInfo('cell', colConfig)
			groupValue = cellDataX.get('group', cellDataX['display'])

			if colConfig.datatype == 'datetime':
				groupValue = groupValue.split(' ')[0]
				SET_GROUP_VALUE = 5.1
			if groupValue:
				groupValue = groupValue.lower()
				SET_GROUP_VALUE = 5.2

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
			groupValue = 'n*ne'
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


def _groupHeader_entity_type(rows):
	entity_types = []
	s = ['','s'][len(rows)>1]
	#print '_groupHeader_entity_type', len(rows)
	for row in rows:
		sourcedata = row['id']._rowSourceData # ugly bugly - assumes we always have an id row
		if sourcedata.get('entity_type'):
			entity_types.append(sourcedata['entity_type'])
	if len(set(entity_types))==1:
		return entity_types[0].lower()+s
	return 'item'+s

if __name__=='__main__':
	from model import _demo
	_demo()
