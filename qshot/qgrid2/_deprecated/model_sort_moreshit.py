# -*- coding: utf-8-*-

from qshot.qt import Qt
from qshot.lib.dicts import sdict
import qshot.loggers
import qshot.config_tasks as config_tasks
import qshot.config as qsconfig

if 1:
	def sortySort(self, items, numcol, direction, is_summary_column):
		sortedItems = {}
		column = self.COLUMNS.get(numcol)

		for i, item in enumerate(items):
			data = item.itemData # list of row's Cell instances
			# todo: sort value getter function
			if is_summary_column:
				# task sort TODO: improve this
				if self.modelSortConfig.get('taskSort') in (None, 'status'):
					value = data[numcol].get_sort_value('status', '')
				else:
					value = data[numcol].get_sort_value('assignees', '')
			else:
				value = data[numcol].get('value_sort', data[numcol]['value'])
				#print value, data[numcol]['value'], data[numcol]['value_display']

				if column['name'] == 'version_latest' and value is None: # hach hack hack
					value = ''

			# todo: list of ok datatypes, html fields need datatype too
			if isinstance(value, basestring):
				# sort strings lowercase
				value = value.lower()
			elif value in ([],{},()):
				value = ''
			elif isinstance(value, (list, tuple)):
				print '\n\n\n\nERROR: SORT VALUE IS LIST\n\n\n\n'
				pass
			elif isinstance(value, (int, float, long)):
				pass
			elif isinstance(value, dict):
				if 'FilmStripCell' in str(data[numcol]):
					# breakpoint
					# some kind of goddamn bug here - FilmStripCell.friendly_sort_hack
					# not called yet. At least known to happen when loading MANY versions
					value = data[numcol].friendly_sort_hack()
				else:
					try:
						print '\n\n\n\nERROR: SORT VALUE IS DICT IS DICT\n\n\n\n'
						value = str(value)
					except:
						value = 'faen i helvete'
##			elif isinstance(value, (dt.date, dt.datetime)):
##				pass
##				#value = str(value)  # nononono
			elif value is None:
				pass
			else:
				value = str(value)
##				raise TypeError('Cannot sort data of type %s' %str(type(value)).split("'")[1])
##			if value in ('',None):
##				value = u'ååååååååå'

			sortedItems[value, i] = item

		keys = sorted(sortedItems.keys())

		if direction == Qt.DescendingOrder:
			keys.reverse()

		sortedList = []
		sortedList_None = []

		if column['datatype'] in('task','task2')\
		   and self.modelSortConfig.get('taskSort')=='status':
			# hacky status sorting
			for i, (key, num) in enumerate(keys):
				if key in config_tasks.STATUSES.keys():
					keys[i] = ((config_tasks.STATUSES[key].weight, key, num))
				else:
					keys[i] = ((666, key, num))

			keys = sorted(keys)
			if direction == Qt.DescendingOrder:
				keys.reverse()

			for k in keys:
				if k[1] in (None, ''):
					# push rows with no value to bottom
					sortedList_None.append(sortedItems[(k[1],k[2])])
				else:
					sortedList.append(sortedItems[(k[1],k[2])])

		else:
			for k in keys:
				if k[0] in (None, ''):
					# push rows with value to bottom
					sortedList_None.append(sortedItems[k])
				else:
					sortedList.append(sortedItems[k])

		sortedList.extend(sortedList_None)
		return sortedList


	def _doSort(self, parent, numcol, direction, is_summary_column=False):
		'''Sort a parent.

		Todo: Recursive
		Todo: sort value getter function

		Called when user clicks header
		'''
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
		cell = row.get('task:'+step)

		if not cell:
			groupValue = 'No Task'
			groupSortValue = 'zzzzzzzzz'
			SET_GROUP_VALUE = 1.1
			return groupValue, groupSortValue, SET_GROUP_VALUE

		task = cell.value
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
				from qshot.config_tasks import STATUSES
				status = STATUSES.get(task['status'])
				if status:
					groupValue = status.name
					groupSortValue = '%04d' % status.weight
				else:
					groupValue = task['status']
					if not groupValue:
						groupValue	or '(no status)'
					groupSortValue = '99999999'
				SET_GROUP_VALUE = 4.5
			else:
				groupValue = task[what]
				SET_GROUP_VALUE = 4.5
		return groupValue, groupSortValue, SET_GROUP_VALUE


	def _groupHeader_entity_type(childItems):
		try:
			entity_types = []
			s = ['','s'][len(childItems)>1]
			#print '_groupHeader_entity_type', len(rows)
			for item in childItems:
				row = item.itemDataDict
				sourcedata = row['id']._rowSourceData # ugly bugly - assumes we always have an id row
				if 'entity_type' in sourcedata:
					entity_types.append(sourcedata['entity_type'])
			if len(set(entity_types))==1:
				return entity_types[0].lower()+s
			return 'item'+s
		except:
			return 'group'+s


	def _groupHeader_calculateLength(columnNames, ROWDATA):
			frames_seconds = ''
			if 'cut_duration' in columnNames:
				try:
					if 'cut_duration' in columnNames:
						frames = 0
						for row in ROWDATA:
							cut_dur = row.cut_duration.value
							if cut_dur:
								frames += cut_dur
					if frames:
						frames_seconds = ' - %i fr/%s sec'\
							% (frames, int(frames / 24))
				except:
					pass
			return frames_seconds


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
							data = item2.itemDataDict
							_dibugg2__[key].append([i, data['code'].value,
							                        data['cut_duration'].value])
			except:
				pass

	def setupModelData_addGroupRow_task(GROUP_COLNAME, self, groupValue, count, itemType):
			step, what = GROUP_COLNAME.split(':')[1].split('/')
			icon = self.COLUMNS['task:'+step]['headerIcon'].path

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
			    % {
			        'status_icon': status_icon,
			        'step': step.capitalize(),
			        'what': what.capitalize(),
			        'value': groupValue,
			        'count': count,
			        'type': itemType}