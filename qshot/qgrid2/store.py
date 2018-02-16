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
STORE_REFACTOR = qgrid_model.STORE_REFACTOR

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
			item = qgrid_model.TreeItem(rowObject, displayData=self.displayData, secret='93jdk')
			if _TIMING:
				_TIMING['init TreeItem'][0] += 1
				_TIMING['init TreeItem'][1] += time.time()-tm
				tm = time.time()
			item.rowObject = rowObject
			item.isGroupingRow = isGroupingRow
			if isGroupingRow:
				raise qshot.DebugError('createItems>isGroupingRow')#item.groupSortValue = groupSortValue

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
		#-----------------------------------------------------------------------
		#-----------------------------------------------------------------------
		def _sortRows(self, args, colConfig):
			""" First sort the items by adding them to sortDict.
			This is keyed by sortValue and row number"""
##			# parent is RootItem or GroupingItem
##			items = parent.childItems # recurse here
##			assert parent.childItems == self.items
			if len(self.items) == 1:
				#raise Exception('Cant sort just one row')
				return

			sortDict = {}
			PENIS = 0
			for i, item in enumerate(self.items): # i,item = 0, items[0]
				##sortDict[i, i] = item
				##continue
				#if isinstance(item, qgrid_model.GroupItem):
				#	return self.sort(self, parent, numcol, direction
				if qshot.QGRID_ROWS:
					cellDataX = item.rowInfo('cell', colConfig)
				else:
					row = item.rowObject # list of row's Cell instances
					x, x, x, cellDataX = row.getRowDataDeprecated(None, item, colConfig)

				if hasattr(colConfig, 'sortSetter'):
					sortValue = colConfig.sortSetter(args, cellDataX)
				else:
					sortValue = cellDataX.get('value_sort',
					                          cellDataX.get('sort', cellDataX['value']))

				sortDict[sortValue, i] = item
			return sortDict, PENIS
		#-----------------------------------------------------------------------
		#-----------------------------------------------------------------------
		#-----------------------------------------------------------------------


		TM = time.time()
		colConfig = self.columns.get(args['numcol'])
		sortDict, PENIS = _sortRows(self, args, colConfig)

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
		if STORE_REFACTOR:
			self.items = sortedList # refactor
		else:
			args['parent'].childItems = sortedList
		##if len(sortDict)>1000:
		##	print 'SORT DONE', round(time.time()-tm, 3)

class MainRowStore(RowStore):
	pass

class GroupedRowsStore(RowStore):
	pass

class SimpleStore(object):
	def __init__(self, displayData, rootItem, columns, savedSettings, lazy=False):
		"""
		:param displayData: ``data.DisplayData`` instance
		:param rootItem: ``model.RootItem``
		:param modelGroupBy2: For example ``[{'column': u'status', 'sort': 'asc'}]``
		:param columns: ``columns.ColumnList``
		"""
		self.items = []
		self.DATA = displayData
		self.rootItem = rootItem
		self.COLUMNS = columns
		self.mainStore = None
		self.savedSettings = savedSettings
		#self.rows = {}

		if displayData and not lazy:
			self.load()

	def load(self):
		self.mainStore = RowStore(None, self.DATA, self.COLUMNS)

		for i, item in enumerate(self.mainStore.items):
			# 2016-01-02 - we DON'T use standard TreeItem.insertChildren method
			self.rootItem.insertItem(item, self.rootItem, position=i)

	def sort(self, *args, **kwargs):
		if not self.mainStore:
			return
		self.mainStore.sort(*args, **kwargs)
		return True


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
			if STORE_REFACTOR:
				self.rootItem.setStore(self.mainStore)
			else:
				for i, item in enumerate(self.mainStore.items):
					# 2016-01-02 - we DON'T use standard TreeItem.insertChildren method
					self.rootItem.insertItem(item, self.rootItem, position=i)
		else:
			self.setupGrouping()

	def sort(self, parent, numcol, direction, is_summary_column=False,
		     sortConfigRefactoring=None):
		if not self.mainStore:
			raise DepracationCheck('not self.mainStore')
		assert parent is self.rootItem
		if self.modelGroupBy2:
			#for store in self.flatGroupList.storeBangers:
			#	store.sort(*args, **kwargs)
			self._sortGroupChildren(parent, numcol, direction, is_summary_column, sortConfigRefactoring)
		else:
			#raise Exception('sldklskdlskdlskdlkd')
			assert self.mainStore.items == parent.childItems
			self.mainStore.sort(parent, numcol, direction, is_summary_column, sortConfigRefactoring)
		return True

	def _sortGroupChildren(self, parent, numcol, direction, is_summary_column, sortConfigRefactoring):
		items = parent.childItems
		for it in items:
			it._store.sort(parent, numcol, direction, is_summary_column)

	def setupGrouping(self, caller='GroupingStore'):
##		entity_type = self.mainStore.items[0].sourceData()['entity_type']
		parents = [self.rootItem]
		self.flatGroupList = _FlatGroupList(self.mainStore.items, self.modelGroupBy2, self.COLUMNS)

		topGroups = [g for g in self.flatGroupList.groups.values() if g['groupLevel']==0]
		for group in topGroups:#[g for g in groups.values()]:# if g['groupLevel']==0]:
			self._make_groupItems_and_add_children(group, self.rootItem, caller)


	def _make_groupItems_and_add_children(self, groupEntry, parentItem, caller):
		ARGS = dict(groupKey        = groupEntry['key'],
				    groupValue      = groupEntry['value'],
				    groupSortValue  = 'code',# implement this
				    count           = len(groupEntry['children']),
				    columnNames     = self.COLUMNS.getColumnNames(),
				    parents         = parentItem,
				    caller          = caller + ' > _make_groupItems_and_add_children',
				    childItems      = groupEntry['children'].values(),
				    groupLevel      = groupEntry['groupLevel'])

		# Wing debugging removed from here - _x_parentItem_ = [str(getattr(parentItem,'groupLevel','x'))
		groupItem = self.setupModelData_addGroupRow(**ARGS)
		parentItem.appendChild(groupItem)
		groupItem.setParent(parentItem)

		if groupEntry['hasChildGroups']:
			for group2 in groupEntry['children'].values():
				recursedGroupItem = \
					self._make_groupItems_and_add_children(group2,
								                           parentItem=groupItem,
								                           caller='_make_groupItems_and_add_children recurse >')
		else:
			# 2016-08-27 - old sorting her, totally broken so deprecated
##			##-			print id(groupItem), [c.get('task:comp').value['status'] for c in groupEntry['children'].values()]
##			children = groupEntry['children'].values()
##			try:
##				children_sorted = sorted(children, key = lambda c: c.getSortValue('code'))
##			except:
##				#print '_make_groupItems_and_add_children: sort fail'
##				children_sorted = children
##
##			#children_sorted = [children[0].getSortValue('code'])
##			for c in children_sorted: # sort here?
##				groupItem.appendChild(c)# = groupEntry['children'].values()

			if STORE_REFACTOR:
				store_hack = GroupedRowsStore(groupEntry['children'].values(), None,
								              self.COLUMNS, self.savedSettings)
				self.flatGroupList.storeBangers.append(store_hack)
				groupItem.setStore(store_hack)
			else:
				groupItem.childItems = groupEntry['children'].values()

			for c in groupItem.childItems: # store_hack.items
				c.groupLevel = groupItem.groupLevel + 1
				if not STORE_REFACTOR:
					c.setParent(groupItem)

	def setupModelData_addGroupRow(self,
		                           groupKey,
		                           groupValue,
		                           groupSortValue,
		                           count,
		                           columnNames,
		                           parents,
		                           childItems,
		                           groupLevel,
		                           caller):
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
			entitiesInGroup = [x.itemRowSourceData for x in childItems]
			groupSummaryData = compat.doGroupColSummary(columnNames, entitiesInGroup)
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
		item = qgrid_model.GroupItem(groupRowObject,
				                     isGroupingRow=True,
				                     groupLevel=groupLevel,
				                     secret='93jdk')
		item.groupSortValue = groupSortValue
		item.groupKey = groupKey
		item.rowObject = groupRowObject
		self.rows[groupKey] = item
		# Make subsequent rows children of the group row
		parent = item
		return parent



class _FlatGroupList(object):
	def __init__(self, items, modelGroupBy2, columns):
		#self._items = items
		self._modelGroupBy2 = modelGroupBy2
		self._columns = columns
		self.groups = {}
		self.storeBangers = []

		for item in items:
			self._createGroupEntry(0, item, '')

	def _createGroupEntry(self, level, item, parentGroupKey):
		#for item in self._items:
		if 1:
			# Fill `self.groups` with one entry per group, keyed by hierarchy -
			# eg '|project-bunny',  '|project-bunny|type-prop'.
			# each entry contains all its children (both group and items),
			# keyed by their object id

			# eg:
			#
			# {'|group-a': {'children': {96610896: <model.TreeItem object at 0x05C22A50>,
			#                            96610928: <model.TreeItem object at 0x05C22A70>,
			# 						     ...},
			# 			    'groupLevel': 0,
			# 			    'hasChildGroups': False,
			# 			    'key': '|group-a',
			# 			    'parent': None,
			# 			    'value': 'a'},
			#  '|group-b': {'children': {96611024: <model.TreeItem object at 0x05C22AD0>,
			#                            ...},
			#               'groupLevel': 0,
			#               'hasChildGroups': False,
			#               'key': '|group-b',
			#               'parent': None,
			#               'value': 'b'},}
			#
			"""
			setupModelData > GROUP_ROWS > _flatGroupList_createEntry (recursive)"""
			GROUP_COLNAME = self._modelGroupBy2[level]['column']
			if isinstance(GROUP_COLNAME, dict):
				warnings.warn('GROUP_COLNAME is dict')
				GROUP_COLNAME = GROUP_COLNAME['column']

			groupValue, groupSortValue = \
				self.getGroupValue(GROUP_COLNAME, item)

			groping = self._modelGroupBy2
			hasChildGroups = len(self._modelGroupBy2) > level+1

			key = '%s|%s-%s' % (parentGroupKey, GROUP_COLNAME, groupValue)
			#else:
			#	key = parentGroupKey
			if key not in self.groups:
				self.groups[key] = {
					#'columnName': GROUP_COLNAME,
					#'config': self._modelGroupBy2[level],
					'groupLevel': level,
					'hasChildGroups': hasChildGroups,
					'value': groupValue,
					#'sortValue': groupSortValue,
					'children': {},
					'parent': None,
					'key': key,
					'debug': {'hello': 'je393j3',
							  'group_columnName': GROUP_COLNAME,
							  'groupValue':groupValue,
							  'groupSortValue': groupSortValue

							  }
				}
			if hasChildGroups:
				childKey, entry = self._flatGroupList_createEntry(level+1, item, self.groups,
								                                  parentGroupKey=key,
								                                  caller='_flatGroupList_createEntry recurse >')
				self.groups[key]['children'][childKey] = entry
			else:
				self.groups[key]['children'][id(item)] = item


	def getGroupValue(self, GROUP_COLNAME, item):
		""" setupModelData > GROUP_ROWS > _flatGroupList_createEntry (recursive) > getGroupValue"""
		row = item.rowObject
		if 'task:' in GROUP_COLNAME:
			colName, attr = GROUP_COLNAME.split('/')
			groupValue = row.rowGetCell(colName, eager=True)[attr]
			groupSortValue = groupValue
			SET_GROUP_VALUE = 2.12
		else:
			colConfig = self._columns[GROUP_COLNAME]

			# Lazy cell may not have been been evaluated yet. Eager load it if needed.
			if qshot.QGRID_ROWS:
				cellDataX = item.rowInfo('cell', colConfig)# colConfig)
			else:
				itemX, colConfigX, rowDataX, cellDataX = row.getRowDataDeprecated(None, item, colConfig)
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
			groupValue = 'none'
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
