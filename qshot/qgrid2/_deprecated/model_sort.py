# DEPRECATED 2018:
class RowStore:
	def createItems():
		# Disabled calls from Store.createItems() to each TreeItem's setData()
		# method. Only sets the same value on Row by column number, althought
		# it is already set by column name. Seriously, this seems to be
		# completely redundant!
		"""
		+---------------------------+-------+-------+--------+
		|                       col |  time | calls |    avg |
		+---------------------------+-------+-------+--------+
		|       Store.createItems 1 | 0.677 |  4044 | 0.0002 |
		|           Data.setRowData | 0.381 |  1010 | 0.0004 |
		|           Row.getRowDataX | 0.093 | 10000 |    0.0 |
		| Data.setRowData-tupleOnly | 0.059 |  1010 | 0.0001 |
		|             init TreeItem | 0.009 |  4044 |    0.0 |
		|       Store.createItems 2 | 0.002 |  4044 |    0.0 |
		+---------------------------+-------+-------+--------+
		for num, key in enumerate(self.columnNames):# include hidden
			# Set data on the item that was just added
			# ie self.rootItems[0].childData = [Data, Data]
			cell = rowObject.rowGet(key) # qgrid.data.Row
			item.setData(num, cell) # qgrid.data.Cell
		if _TIMING:
			_TIMING['Store.createItems 1'][0] += 1
			_TIMING['Store.createItems 1'][1] += time.time()-tm
			tm = time.time()
		"""

	def sort(self, parent, numcol, direction, is_summary_column=False):

		def _sortRows(self, args, colConfig):
			 # NEW SORT
			 #if colConfig.datatype=='str' and not hetattr(colConfigX, 'dataSetter'):
			 #	sortValue =
			 #cell = row.rowGetCell(args['numcol'], eager=True) # fuck this
			 #
			 #if not cell:
			 #	warnings.warn('Sorting on column %s failed' % args['numcol'])
			 #	# notebranch 3 ugly hack - just make note loading work and deal with later
			 #	cell = row.rowGetCell('created_at', eager=True)
			 #
			 #_DEBUG = {'ID': cell._rowSourceData.get('ID'),
			 #          'colName': cell.colName,
			 #          'value': cell.value,
			 #          'value_display': cell.__dict__.get('value_display', '<NOT SET>')}

			 # todo: sort value getter function
			 ##if args['is_summary_column']:
			 ##	if not args['sortConfigRefactoring']:
			 ##		raise Exception('is_summary_column and not sortConfigRefactoring')
			 ##	# task sort TODO: improve this
			 ##	#cell = row.rowGetCell(args['numcol'], eager=True) # fuck this
			 ##	if args['sortConfigRefactoring'].get('taskSort') in (None, 'status'):
			 ##		value = cell.get_sort_value('status', '')
			 ##		PENIS = 1
			 ##	else:
			 ##		value = cell.get_sort_value('assignees', '')
			 ##		PENIS = 2
			 ##else:
			 ##	value = cellDataX.get('value_sort', cellDataX['value'])
			 ##	PENIS = 3

			 # todo: list of ok datatypes, html fields need datatype too
			 #if isinstance(value, basestring):
			 #	# sort strings lowercase
			 #	value = value.lower()
			 #	PENIS = 4
			 #elif value in ([],{},()):
			 #	value = ''
			 #	PENIS = 5
			 #elif isinstance(value, (list, tuple)):
			 #	raise Exception('SORT VALUE IS LIST')
			 #elif isinstance(value, dict):
			 #	if 'FilmStripCell' in str(row[args['numcol']]):
			 #		# breakpoint
			 #		# some kind of goddamn bug here - FilmStripCell.friendly_sort_hack
			 #		# not called yet. At least known to happen when loading MANY versions
			 #		value = row[args['numcol']].friendly_sort_hack()
			 #		PENIS = 6
			 #	else:
			 #		try:
			 #			raise Exception('SORT VALUE IS DICT IS DICT')
			 #		except:
			 #			value = 'faen i helvete'
			 #			PENIS = 7
			 #elif isinstance(value, (dt.date, dt.datetime)):
			 #	# Just convert date and datetime to str - which is a pretty ugly hack,
			 #	# but otherwise we just get problems if mixing date and datetime,
			 #	# or if some of the values are None
			 #	value = str(value)
			 #	PENIS = 8
			 #elif value is None:
			 #	PENIS = 9
			 #	pass
			 #elif not isinstance(value, (type(None), int, long, float)):
			 #	#value = unicode(value)
			 #	raise TypeError('Cannot sort row of type %s' \
			 #                    % str(type(value)).split("'")[1])
			 # /NEW SORT



		# NEW SORT
		#if args['sortConfigRefactoring'] and colConfig['datatype'] not in('task','task2'):
		#	warnings.warn("args['sortConfigRefactoring'] and column['datatype'] not in('task','task2')")

		#if colConfig['datatype'] in('task','task2')\
		#   and args['sortConfigRefactoring'].get('taskSort')=='status':
		#	# TASK STATUS OSRTING IS BROKEN (empty statuses show first)
		#	def taskStatusSort(keys, sortedList, sortedList_None):
		#		"""Sort Task statuses by weight"""
		#		# hacky status sorting
		#		for i, (key, num) in enumerate(keys):
		#			if key in config_tasks.STATUSES.keys():
		#				keys[i] = ((config_tasks.STATUSES[key].weight, key, num))
		#			else:
		#				keys[i] = ((666, key, num))
		#
		#		keys = sorted(keys)
		#		if args['direction'] == Qt.DescendingOrder:
		#			keys.reverse()
		#
		#		for k in keys:
		#			if k[1] in (None, ''):
		#				# push rows with no value to bottom
		#				sortedList_None.append(sortDict[(k[1],k[2])])
		#			else:
		#				sortedList.append(sortDict[(k[1],k[2])])
		#	taskStatusSort(keys, sortedList, sortedList_None)
		#
		#else:
		# /NEW SORT

class GroupingStore(object):
	def setupNoGrouping(self):
		if STORE_REFACTOR:
			for item in self.mainStore.items:
				item.parentItem = self.rootItem
			for i, item in enumerate(self.mainStore.items):
				# 2016-01-02 - we DON'T use standard TreeItem.insertChildren method
				self.rootItem.insertItem(item, self.rootItem, position=i)


# -*- coding: utf-8-*-

from qshot.qt import Qt
from qshot.lib.dicts import sdict
import qshot.loggers
import qshot.config_tasks as config_tasks
import qshot.config as qsconfig
import model as qgrid_model
SKIP_QSHOT_CRAP = True
FASTFUCK = False


if 1:
	def setupModelData(self, caller=''):#, data, parent):
		"""
		Initial load:

		*Controller.__init__ > Controller._setupModel >
					Model.__init__ > Model._initModel > Model.setupModelData*

		Subsequent loads: ::

		   Controller.refreshModel > Controller._setupModel >
		                   Model.__init__ > Model._initModel > Model.setupModelData
		"""
		#print caller, '(%s)' % self.modelGroupBy
		caller += 'Grp > setupModelData'
		if not self.DATA:
			return
##		if FASTFUCK:
##			parent = self.rootItem # rootItem is the header row
##			parents = [self.rootItem]
##		columnNames = self.COLUMNS.getColumnNames()
##		if FASTFUCK:
##			assert columnNames == parent.itemData
		all_items = []

		# Make a TreeItem for each entry in data.
		for rowObject in self.DATA:
			# Add a standard row. If grouping is on, this will be child of
			# the last added groupRow
			item = setupModelData_addRow(self, rowObject,
			                             parent=self.rootItem,
##			                             columnNames=columnNames,
			                             isGroupingRow=False,
			                             caller = caller)
			all_items.append(item)
##			if 1: # stupid monkey: rowData not set
##				item.ID = u'item %s' % rowData['code'].value # debug
##			#except:
##			#	pass

		if not self.modelGroupBy2:
			# Not grouping; add all items as children of rootItem
			for i, item in enumerate(all_items):
				# 2016-01-02 - we DON'T use standard TreeItem.insertChildren method
				self.rootItem.insertItem(item, self.rootItem, position=i)
		else:
			entity_type = item.sourceData()['entity_type']
			if self.rootItem.childItems:
				self
			parents = [self.rootItem]

			all_groups = {}
			for item in all_items:
				# Fill all_groups with one entry per group, keyed by hierarchy -
				# eg '|project-bunny',  '|project-bunny|type-prop'.
				# each entry contains all its children (both group and items),
				# keyed by their object id
				# Does this suck?
				_createGroupEntry(self, 0, item, all_groups, caller=caller)

			topGroups = [g for g in all_groups.values() if g['groupLevel']==0]
			for group in topGroups:#[g for g in groups.values()]:# if g['groupLevel']==0]:
				_make_groupItems_and_add_children(self, group, self.rootItem, caller)


	def _createGroupEntry(self, level, item, all_groups, parentGroupKey='', caller=''):
		"""
		setupModelData > GROUP_ROWS > _createGroupEntry (recursive)"""
		GROUP_COLNAME = self.modelGroupBy2[level]['column']
		if isinstance(GROUP_COLNAME, dict):
			print 'GROUP_COLNAME is dict'
			GROUP_COLNAME = GROUP_COLNAME['column']
		groupValue, groupSortValue = \
		    _getGroupValue(GROUP_COLNAME, item.rowObject, self)
		groping = self.modelGroupBy2
		hasChildGroups = len(self.modelGroupBy2) > level+1

		key = '%s|%s-%s' % (parentGroupKey, GROUP_COLNAME, groupValue)
		#else:
		#	key = parentGroupKey
		if key not in all_groups:
			all_groups[key] = {
			    #'columnName': GROUP_COLNAME,
			    #'config': self.modelGroupBy2[level],
			    'groupLevel': level,
			    'hasChildGroups': hasChildGroups,
			    'value': groupValue,
			    #'sortValue': groupSortValue,
			    'children': {},
			    'parent': None,
			    'key': key
			}
		if hasChildGroups:
			childKey, entry = _createGroupEntry(self, level+1, item, all_groups,
			                                    parentGroupKey=key,
			                                    caller='_createGroupEntry recurse >')
			all_groups[key]['children'][childKey] = entry
		else:
			all_groups[key]['children'][id(item)] = item

		return key, all_groups[key]


	def _make_groupItems_and_add_children(self, groupEntry, parentItem, caller):
		"""setupModelData > GROUP_ROWS >
		     _make_groupItems_and_add_children (recursive)"""

		"""
		{'children': {
		    u'|seqname-q009.0|task:comp/status-Final':
                               {'groupLevel': 1, 'hasChildGroups': True, 'parent': None,
							   'value': 'Final'
							   'children': {u'|seqname-q009.0|task:comp/status-Final|task:comp/artist-Raymond':
													{'groupLevel': 2, 'hasChildGroups': False, 'parent': None,
													'value': u'Raymond'
													'children': {300893904: <qgrid_model.TreeItem object at 0x11EF46D0>,
																 300893936: <qgrid_model.TreeItem object at 0x11EF46F0>},
													}}
								},
		"""
		ARGS = dict(self = self,
		            groupKey = groupEntry['key'],
		            groupValue = groupEntry['value'],
		            groupSortValue = 'code',#groupEntry['sortValue'],
		            count = len(groupEntry['children']),
		            columnNames = self.COLUMNS.getColumnNames(),
		            parents = parentItem,
		            caller = caller + ' > _make_groupItems_and_add_children',
		            childItems = groupEntry['children'].values(),
		            groupLevel = groupEntry['groupLevel'])

		# Wing debugging
		"""
##-		_x_parentItem_ = [str(getattr(parentItem,'groupLevel','x')),
##-		                  id(parentItem),
##-		                  str(type(parentItem)).split('.')[-1][:-2],
##-		                  str(parentItem.value).split('>')[-1]]
##-		x_group = groupEntry['value'],'-','%i children'%len(groupEntry['children'])
##-		print '-'*80
##-		print _x_parentItem_
##-		print '   ',x_group
##-		print '-'*80"""

		groupItem = setupModelData_addGroupRow(**ARGS)
		parentItem.appendChild(groupItem)
		groupItem.setParent(parentItem)

		if groupEntry['hasChildGroups']:
			for group2 in groupEntry['children'].values():
				recursedGroupItem = \
				    _make_groupItems_and_add_children(self, group2,
				                                      parentItem=groupItem,
				                                      caller='_make_groupItems_and_add_children recurse >')
		else:
##-			print id(groupItem), [c.get('task:comp').value['status'] for c in groupEntry['children'].values()]
			children = groupEntry['children'].values()
			try:
				children_sorted = sorted(children, key = lambda c: c.getSortValue('code'))
			except:
				print '_make_groupItems_and_add_children: sort fail'
				children_sorted = children

			#children_sorted = [children[0].getSortValue('code'])
			for c in children_sorted: # sort here?
				groupItem.appendChild(c)# = groupEntry['children'].values()
			for c in groupItem.childItems:
				c.groupLevel = groupItem.groupLevel + 1
				c.setParent(groupItem)
		self


	def _getGroupValue(GROUP_COLNAME, row, self):
		""" setupModelData > GROUP_ROWS > _createGroupEntry (recursive) > _getGroupValue"""
		if 'task:' in GROUP_COLNAME:
			colName, attr = GROUP_COLNAME.split('/')
			groupValue = row[colName][attr]
			groupSortValue = groupValue
			SET_GROUP_VALUE = 2.12
##-			_getGroupValues_groupingByTask(row, GROUP_COLNAME)

		else:
			# OTHER GROUPING
			colConfig = self.COLUMNS[GROUP_COLNAME]


			# Lazy cell may not have been been evaluated yet. Eager load it if needed.
			groupCell = row.rowGetCell(GROUP_COLNAME, eager=True)

			groupValue = (groupCell.get('value_grouping')\
			              or groupCell.value_display)

			if groupValue == '[e413-x2]':
				row.replacePlaceHolderCell(GROUP_COLNAME)
				raise Exception('[e413-x2]')

			if colConfig.datatype == 'datetime':
				groupValue = groupValue.split(' ')[0]
				SET_GROUP_VALUE = 5.1
			groupValue = groupValue.lower()
			SET_GROUP_VALUE = 5.2
			# get the value to sort current group level by
			groupSortValue = row[GROUP_COLNAME].get('value_sort')  or groupValue
			if colConfig.datatype == 'int':
				if groupSortValue:
					try:
						groupSortValue = '%09d' % int(groupSortValue)
					except:
						print 'groupSortValue int fail'
				else:
					groupSortValue = 'zzzzzzz'

		if not groupValue:
			groupValue = 'none'
			SET_GROUP_VALUE = 7
		return groupValue, groupSortValue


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
		"""setupModelData > GROUP_ROWS >
		     _make_groupItems_and_add_children (recursive) >
			 setupModelData_addGroupRow """
		GROUP_COLNAME = self.modelGroupBy2[groupLevel]['column']
		if isinstance(GROUP_COLNAME, dict):
			GROUP_COLNAME = GROUP_COLNAME['column']
		if SKIP_QSHOT_CRAP:
			frames_seconds = ''
			itemType = 'things'
		else:
			frames_seconds = _groupHeader_calculateLength(columnNames, childItems)
			itemType = _groupHeader_entity_type(childItems)

		if groupKey not in self.rows:
			# create top level node (ie project, when showing project/seq/shot
			if not SKIP_QSHOT_CRAP and 'task:' in GROUP_COLNAME:
				setupModelData_addGroupRow_task(GROUP_COLNAME, self, groupValue, count, itemType)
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
			groupCellData = {
		            'isGroupingRow': True,
		            'name': groupText,
			        # mouseMoveEvent expects _columnConfig['datatype'],['singleClick']
			        # todo: implement ALL data thats found on normal rows
			        '_column': {'datatype': None, 'singleClick':False},
		            'value': groupText,
		            'value_display': groupText,
		            'value_edit': groupText,
##-			        'value_sort': groupSortValue,
		            'editable': False,
		            'font': {'bold': True},
		            'tooltip': '<b>%s:</b>: %s' % (path, groupValue),
		            'textColor': None,
		            'align': None# _QVariant(Qt.AlignLeft | Qt.AlignVCenter)
		    }
		# grouping orig
		"""
##-			rowData = {}
##-
##-			for col in columnNames:
##-				rowData[col] = groupCellData
##-
##-			import qgrid_model as qgrid_model
##-			item = qgrid_model.GroupItem(rowData,
##-			                       columnNames=columnNames,
##-			                       isGroupingRow=True,
##-			                       groupLevel=groupLevel)
##-			item.groupSortValue = groupSortValue
##-			item.groupKey = groupKey
##-
##-			self.rows[groupKey] = item"""

		import data
		groupRowObject = data.GroupingRow(groupCellData)# fastgrid
		#rowData = dict((col, groupCellData) for col in columnNames)
		"""
##-			else:
##-				rowData = {}
##-				for col in columnNames:
##-					rowData[col] = groupCellData
##-
##-			if FASTGRID:
##-				""item = self.setupModelData_addRow(
##-			                        rowData = groupRow,
##-			                        parent = parents[-1],
##-			                        columnNames = columnNames,
##-			                        isGroupingRow = True,
##-				                    groupSortValue = groupSortValue)""
##-
##-			else:"""
		item = qgrid_model.GroupItem(groupRowObject,
	                           isGroupingRow=True,
	                           groupLevel=groupLevel)
		item.groupSortValue = groupSortValue
		item.groupKey = groupKey
		item.rowObject = groupRowObject
		self.rows[groupKey] = item
		# Make subsequent rows children of the group row
		parent = item
		return parent


	def setupModelData_addRow(self, rowObject, parent,
	                          isGroupingRow=False, groupSortValue='', caller=''):#, key):
		'''Called by setupModelData. Called with data dict for row and parent
		TreeNode. Data may be string (if grouping row) or dict.'''
		item = qgrid_model.TreeItem(rowObject, displayData=self.DATA)
##-		parent.insertChildren(item, parent, )
##-		child = parent.lastChild()
##-		assert child is item
		item.rowObject = rowObject # fastgrid

		columnNames = self.COLUMNS.getColumnNames()
		for num, key in enumerate(columnNames):# include hidden
			# Set data on the item that was just added
			# ie self.rootItems[0].childData = [Data, Data]
			cell = rowObject.rowGet(key) # qgrid.data.Row
			item.setData(num, cell) # qgrid.data.Cell

		item.isGroupingRow = isGroupingRow
		if isGroupingRow:
			item.groupSortValue = groupSortValue

		# fastgrid
		item.rowObject = rowObject
		item.itemRowSourceData = rowObject._rowSourceData
		item._sourceData_ = rowObject._rowSourceData
		# /fastgrid
		return item


if __name__=='__main__':
	from model import _demo
	_demo()
