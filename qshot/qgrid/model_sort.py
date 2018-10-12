# -*- coding: utf-8-*-
import warnings
from qshot.qt import Qt
from qshot.lib.dicts import sdict
import qshot.loggers
import qshot.config_tasks as config_tasks
import qshot._shameful_hacks as shame
import qshot._compat as compat

GROUPING_REFACTOR = False
FASTGRID = True
if 1:
	def setupModelData(self, caller=''):#, data, parent):
		"""
		Initial load: ::

		   Controller.__init__ > Controller._setupModel >
		                   Model.__init__ > Model._initModel > Model.setupModelData

		Subsequent loads: ::

		   Controller.refreshModel > Controller._setupModel >
		                   Model.__init__ > Model._initModel > Model.setupModelData
		"""
		#print caller, '(%s)' % self.modelGroupBy
		if not self.DATA:
			return

		parent = self.rootItem # rootItem is the header row
		parents = [self.rootItem]
		columnNames = self.COLUMNS.getColumnNames()
		assert columnNames == parent.itemData

		groupedRows = {}
		SET_GROUP_VALUE = 0 # debug
		if self.modelGroupBy and isinstance(self.modelGroupBy, basestring):
			if self.modelGroupBy.split('/')[0] not in self.COLUMNS:
				# this may happen if a column has been removed or renamed since last time
				self.modelGroupBy = None

		if self.modelGroupBy:
			# 2014-08-16 grouping
			if isinstance(self.modelGroupBy, basestring):
				raise TypeError("isinstance(self.modelGroupBy, basestring)") # grouping2017

			GROUP_COLNAME = self.modelGroupBy[0]['column'] # grouping2017

			for i, row in enumerate(self.DATA):
##				try: print 'a', i, row.code.value, '-', row.cut_duration.value
##				except: pass
				#  TASK GROUPING
				if 'task:' in GROUP_COLNAME:
					groupValue, groupSortValue, SET_GROUP_VALUE =\
					    _getGroupValues_groupingByTask(row, GROUP_COLNAME)

				else:
					# OTHER GROUPING
					colConfig = self.COLUMNS[GROUP_COLNAME]

					# fastgrid
					# Lazy cell may not have been been evaluated yet. Eager load it if needed.
					groupCell = row.rowGetCell(self.modelGroupBy, eager=True)

					groupValue = groupCell.get('value_grouping') or groupCell.value_display

					if groupValue == '[e413-x2]':
						raise Exception('[e413-x2]')

##					if colConfig.datatype == 'datetime':
##						groupValue = groupValue.split(' ')[0]
##						SET_GROUP_VALUE = 5.1
					SET_GROUP_VALUE = 5.2

					if 'value_group_sort' in row[GROUP_COLNAME]:
						groupSortValue = row[GROUP_COLNAME].value_group_sort
					else:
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

##				groupValue += ' [%s]' % groupSortValue
				groupedRows.setdefault((groupValue, groupSortValue), [])
				groupedRows[(groupValue, groupSortValue)].append(row)

				#__debug_print_1(groupedRows, i)

			for key, rows in groupedRows.items():
				groupValue, groupSortValue = key

				# special hakkebakke hack have heh
				if self.modelGroupBy=='parent_step':
					groupValue = '%s: %s' % (rows[0]['code'].value\
					                         .replace('_'+rows[0]['step'].value, ''),
					                         groupValue)


				parent = self.setupModelData_addGroupRow(groupValue, groupSortValue,
				                                         len(rows), columnNames, parents, ROWDATA=rows)
				for row in rows:
					self.setupModelData_addRow(rowData = row,
					                           parent = parent,
					                           columnNames = columnNames,
					                           isGroupingRow=False)


			#__debug_print_2(self, i)

		else:
			for row in self.DATA:
				# Add a standard row. If grouping is on, this will be child of the last added groupRow
				child = self.setupModelData_addRow(rowData = row,
				                                   parent = parent,
				                                   columnNames = columnNames,
				                                   isGroupingRow=False)


	def setupModelData_addGroupRow(self, groupValue, groupSortValue, count,
	                               columnNames, parents, ROWDATA):
		if isinstance(self.modelGroupBy, basestring):
			raise TypeError("isinstance(self.modelGroupBy, basestring)")  # grouping2017
		GROUP_COLNAME = self.modelGroupBy[0]['column'] # grouping2017

		frames_seconds, frames, seconds = _groupHeader_calculateLength(columnNames, ROWDATA) # groupColSummary

		itemType = _groupHeader_entity_type(ROWDATA)
		if groupValue not in self.rows:
			# create top level node (ie project, when showing project/seq/shot
			if 'task:' in GROUP_COLNAME:
				step, what = GROUP_COLNAME.split(':')[1].split('/')
				try:
					icon = self.COLUMNS['task:'+step]['headerIcon'].path
				except:
					icon = None
					pass
				status_icon = ''
				if what=='status':
					import qshot.config_tasks
					# BUG 2015-02-24 - oh what the hell
					if groupValue=='Omit':
						st_icon_path = qshot.config_tasks.STATUSES.get('omt').icon
					else:
						st_icon_path = qshot.config_tasks.STATUSES.get(groupValue).icon
					if st_icon_path:
						status_icon = '<img src="%s"> ' % st_icon_path

				groupText = icon and ('<img src="%s"> '%icon) or ''
				groupText += '%(step)s %(what)s: %(status_icon)s<b>%(value)s</b> - %(count)s %(type)s' \
				    % {'status_icon': status_icon,
				       'step': step.capitalize(),
				       'what': what.capitalize(),
				       'value': groupValue,
				       'count': count,
				       'type': itemType}
			else:
				groupByname = GROUP_COLNAME.capitalize()
				colNiceName = self.COLUMNS.get(GROUP_COLNAME).nicename

				groupText = '%s: <b>%s</b> - %s %s' % (colNiceName, groupValue, count, itemType)
			groupText += frames_seconds

			# add the row
			groupColSummary = {
			            'cut_duration': frames,
			            'seconds': seconds,
			        }
			summaryData = shame.doGroupColSummary(columnNames, ROWDATA, self.COLUMNS)
			groupColSummary.update(summaryData)
			groupCellData = {
		            'isGroupingRow': True,
			        'groupColSummary': groupColSummary,
		            'name': groupText,
			        # mouseMoveEvent expects _columnConfig['datatype'],['singleClick']
			        # todo: implement ALL data thats found on normal rows
			        '_column': {'datatype': None, 'singleClick':False},
		            'value': groupText,
		            'value_display': groupText,
		            'value_edit': groupText,
##			        'value_sort': groupSortValue,
		            'editable': False,
		            'font': {'bold': True},
##		            'image': r'S:\pipeline\qScripts\qScripts_jj\qscripts\packages\gui\resources\icons\stuff\stuff2\tango_resultset_next.png',
		            'tooltip': groupText,
##		            'backgroundColor': [(QtGui.QBrush(QGRID_CONFIG.namedColors['lightGray']),QtGui.QBrush(QGRID_CONFIG.namedColors['darkGray'])),
##		                                (QtGui.QBrush(QGRID_CONFIG.namedColors['lightGray']),QtGui.QBrush(QGRID_CONFIG.namedColors['darkGray']))],
		            'textColor': None,
		            'align': None# _QVariant(Qt.AlignLeft | Qt.AlignVCenter)
		    }
			if FASTGRID:
				import data
				groupRow = data.GroupingRow(groupCellData)# fastgrid
			else:
				rowData = {}
				for col in columnNames:
					rowData[col] = groupCellData

			if FASTGRID:
				item = self.setupModelData_addRow(
			                        rowData = groupRow,
			                        parent = parents[-1],
			                        columnNames = columnNames,
			                        isGroupingRow = True,
				                    groupSortValue = groupSortValue)

				self.rows[groupValue] = item
			else:
				import model
				item = model.GroupItem(rowData,
				                       columnNames=columnNames,
				                       isGroupingRow=True,
				                       groupLevel=groupLevel)
				item.groupSortValue = groupSortValue
				item.groupKey = groupKey

				self.rows[groupKey] = item


		if FASTGRID:
			# Make subsequent rows children of the group row
			parent = self.rows[groupValue]
		else:
			parent = self.rows[groupKey]
		return parent

	def setupModelData_addRow(self, rowObject, parent, columnNames,
	                          isGroupingRow, groupSortValue):#, key):
		'''Called by setupModelData. Called with data dict for row and parent
		TreeNode. Data may be string (if grouping row) or dict.'''

##		if qshot.loggers.annoying_logging['Model.setupModelData_addRow']:
##			self.__nag(self._call_counter['setupModelData_addRow'])
##			self._call_counter['setupModelData_addRow'] += 1
##		len_treeItem     = rowObject and len(rowObject) or 0
##		len_columnNames = columnNames and len(columnNames) or 0
##		self.log2(a='rowObject<len: %s>, parent=%s, columnNames<len:%s>, isGroupingRow=%s' % (len_treeItem, parent, len_columnNames, isGroupingRow))

##		colConfig = None
##		if key:
##			colConfig = self.COLUMNS[key]
		parent.insertChildren(position = parent.childCount(),
				              count = 1,
				              columnCount = self.rootItem.columnCount())
		child = parent.lastChild()
		child.rowObject = rowObject # fastgrid

		for num, key in enumerate(columnNames):# include hidden
			# Set data on the child that was just added
			# ie self.rootItems[0].childData = [Data, Data]
			cell = rowObject.rowGet(key) # qgrid.data.Row
			child.setData(num, cell) # qgrid.data.Cell

		child.isGroupingRow = isGroupingRow
		if isGroupingRow:
			child.groupSortValue = groupSortValue

		if FASTGRID:
			# fastgrid
			child.rowObject = rowObject
			child.itemRowSourceData = rowObject._rowSourceData
			child._sourceData_ = rowObject._rowSourceData
			# /fastgrid
		else:
			child.itemDataDict = rowObject
		# /fastgrid
		return child


	def sortySort(self, items, numcol, direction, is_summary_column):
		sortedItems = {}
		column = self.COLUMNS.get(numcol)

		for i, item in enumerate(items):
			data = item.itemData # list of row's Cell instances
			cell = data[numcol]

			_DEBUG = {'ID': cell._rowSourceData.get('ID'),
				      'colName': cell.colName,
				      'value': cell.value,
				      'value_display': cell.__dict__.get('value_display', '<NOT SET>')}

			# todo: sort value getter function
			if is_summary_column:
				# task sort TODO: improve this
				if not cell.value:
					sortValue = u'zzzzzzXXXzzzzzzzz %s' % cell.sourceData[0].get('code', 'xxx').lower()
				elif self.modelSortConfig.get('taskSort') in (None, 'status'):
					if not cell.value:
						sortValue = 'zzzzzzXXX' % cell.sourceData[0].get('code', 'xxx').lower()
					else:
						sortValue = cell.get_sort_value('status', 'zzzzzz')
				else:
					sortValue = cell.get_sort_value('assignees', 'zzzzzz')
			else:
				sortValue = cell.value_sort

				if column['name'] == 'version_latest' and sortValue is None: # hach hack hack
					sortValue = ''

			# todo: list of ok datatypes, html fields need datatype too
			if isinstance(sortValue, basestring):
				# sort strings lowercase
				sortValue = sortValue.lower() or 'zzzzzz'
			elif sortValue in ([],{},()):
				sortValue = ''
			elif isinstance(sortValue, (list, tuple)):
				warnings.warn('sort value is list')
				pass
			elif isinstance(sortValue, (int, float, long)):
				warnings.warn('sort value is int')
			elif isinstance(sortValue, dict):
				if 'FilmStripCell' in str(cell):
					# breakpoint
					# some kind of goddamn bug here - FilmStripCell.friendly_sort_hack
					# not called yet. At least known to happen when loading MANY versions
					sortValue = cell.friendly_sort_hack()
				else:
					try:
						print '\n\n\n\nERROR: SORT VALUE IS DICT IS DICT\n\n\n\n'
						sortValue = str(sortValue)
					except:
						sortValue = 'faen i helvete'
##			elif isinstance(sortValue, (dt.date, dt.datetime)):
##				pass
##				#sortValue = str(sortValue)  # nononono
			elif sortValue is None:
				pass
			else:
				sortValue = str(sortValue)

			sortedItems[sortValue, i] = item

		keys = sorted(sortedItems.keys())

		if direction == Qt.DescendingOrder:
			keys.reverse()

		sortedList = []
		sortedList_None = []

##		if column['datatype'] in('task','task2')\
##		   and self.modelSo	tConfig.get('taskSort')=='status':
##			# hacky status sorting
##			for i, (key, num) in enumerate(keys):
##				if key in config_tasks.STATUSES.keys():
##					keys[i] = ((config_tasks.STATUSES[key].weight, key, num))
##				else:
##					keys[i] = ((666, key, num))
##
##			keys = sorted(keys)
##			if direction == Qt.DescendingOrder:
##				keys.reverse()
##
##			for k in keys:
##				if k[1] in (None, ''):
##					# push rows with no value to bottom
##					sortedList_None.append(sortedItems[(k[1],k[2])])
##				else:
##					sortedList.append(sortedItems[(k[1],k[2])])
##
##		else:

		for k in keys:
			if k[0] is None:
				# FIXME: Ugly sort bug on Asset._path_meta when value is None
				warnings.warn('model sort: key is None')
				# This bug SUCKS!
				# ADD ROLLBAR WARNING
				#k = ('sort bug',k[1])
			if isinstance(k[0],(int,long)):
				warnings.warn('sort value is int')
				sortedList.append(sortedItems[k])
			elif (column.datatype not in ('int','id','float')
			      and k[0] and k[0].startswith('zzzzzz')):
				# push rows with no value to bottom
				sortedList_None.append((k, sortedItems[k]))
			else:
				sortedList.append(sortedItems[k])


		# rows with no value in sort column will be shown at the bottom, but sort hose by code
		#sortedList_None = sorted(sortedList_None, key=lambda x: x.itemData[0]._rowSourceData['code'])
		sortedList_None.sort()
		sortedList.extend([x[1] for x in sortedList_None])

		return sortedList

	def _doSort(self, parent, numcol, direction, is_summary_column=False):
		'''Sort a parent.

		Todo: Recursive
		Todo: sort value getter function

		Called when user clicks header
		'''
		# direction 0/asc: A-Z, 1/desc: Z-A

		items = parent.childItems # recurse here
		sortedItems = {}

		sortedList = sortySort(self, items, numcol, direction, is_summary_column)

		# Overwrite the parent's existing childItems with the sorted list
		parent.childItems = sortedList


	def _getGroupValues_groupingByTask(row, GROUP_COLNAME):
		# the step columns are keyed as task:step in the DisplayData
		# The sort setting values are 'task:step/key' - for example 'task:anim/artist'
		#import fnmatch
		#if fnmatch(GROUP_COLNAME, '*:*/*:*'):
		# some stupid bug, think its when calling from grouping submenu
		step, what = GROUP_COLNAME.split(':')[1].split('/')
		cell = row.rowGet('task:'+step)

		if not cell:
			groupValue = 'No Task'
			groupSortValue = 'zzzzzzzzz'
			SET_GROUP_VALUE = 1.1
			return groupValue, groupSortValue, SET_GROUP_VALUE

		task = cell.get
		if isinstance(task, basestring):
			raise TypeError('probably PlaceHolderCell')
		if not task:
			groupValue = 'No Task'
			groupSortValue = 'zzzzzzzzz'
			SET_GROUP_VALUE = 1.2
			return groupValue, groupSortValue, SET_GROUP_VALUE

		if what=='artist':
			groupValue = task['usernames'].split(' ')[0]
			groupSortValue = groupValue
			SET_GROUP_VALUE = 3
		else:
			if what=='status':
				if not task:
					groupValue = '(no task)'
					groupSortValue = '9999999'
					SET_GROUP_VALUE = 4.51
				else:
					from qshot.config_tasks import STATUSES
					status = STATUSES.get(task['status'])
					if status:
						groupValue = status.name
						groupSortValue = '%04d' % status.weight
					else:
						groupValue = task['status']
						if not groupValue:
							groupValue or '(no status)'
						groupSortValue = '8888888'
					SET_GROUP_VALUE = 4.5
			else:
				groupValue = task[what]
				SET_GROUP_VALUE = 4.5
		return groupValue, groupSortValue, SET_GROUP_VALUE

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
##		self.log2()
##		groupValue = entry[self.modelGroupBy].get('value_grouping',
##		                                          entry[self.modelGroupBy].get('value_display'))
##		self.__nag('')
##		colConfig = self.COLUMNS[self.modelGroupBy]
##		if 'type' in self.DATA.data[0]
##		itemType = self.DATA.data[0].get('type', 'item')
##		if not itemType:
##			itemType = self.DATA.data[0].get('entity_type', 'item')
##		itemType = str_plural(itemType)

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

	def __debug_print_1(groupedRows, i):
			try:
				_dibugg__ = {}
				for key, rows in groupedRows.items():
					_dibugg__.setdefault(key, [])
					for row in rows:
						_dibugg__[key].append([i, row.code.value,
						                       row.cut_duration.value])
			except:
				pass

	def __debug_print_2(self, i):
			try:
				_dibugg2__ = {}
				for item1 in self.rootItem.childItems:
					if item1.isGroupingRow:
						key = item1.itemData[0]['value']
						_dibugg2__.setdefault(key, [])
						for item2 in item1.childItems:
							data = item2.rowObject._sourceData # fastgrid
							_dibugg2__[key].append([i, data['code'],
							                        data['cut_duration']])
			except:
				pass