# -*- coding: utf-8-*-

from qshot.qt import Qt
import qshot.config_tasks as config_tasks

if 1:

	def sortySort(self, items, numcol, direction, is_summary_column):
		sortedItems = {}
		column = self.COLUMNS.get(numcol)

		for i, item in enumerate(items):
			data = item.itemData
			# todo: sort value getter function
			if is_summary_column:
				# task sort TODO: improve this
				if self.modelSortConfig.get('taskSort') in (None, 'artist', 'assignees'):
					value = data[numcol].get_sort_value('assignees', '')
				else:
					value = data[numcol].get_sort_value('status', '')
			else:
				value = data[numcol].get('value_sort', data[numcol]['value'])

				if column['name'] == 'version_latest' and value is None: # hach hack hack
					value = ''

				#data[numcol]['value'])

			# todo: list of ok datatypes, html fields need datatype too
			if isinstance(value, basestring):
				# sort strings lowercase
				value = value.lower()
			elif value in ([],{},()):
				value = ''
			elif isinstance(value, (list, dict, tuple)):
				#value = str(value)  # nononono
				pass
			elif isinstance(value, (int, float, long)):
				pass
##			elif isinstance(value, (dt.date, dt.datetime)):
##				pass
##				#value = str(value)  # nononono
			elif value is None:
				pass
			else:
				raise TypeError('Cannot sort data of type %s' %str(type(value)).split("'")[1])
			#if value in ('',None):
			#	value = u'ååååååå'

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

		# push empty values last
		#for x in sortedList

		return sortedList

	def _doSort(self, parent, numcol, direction, is_summary_column=False):
		'''Sort a parent.

		Todo: What if sort key value is None
		Todo: Recursive
		Todo: sort value getter function
		'''

		items = parent.childItems # recurse here
		sortedItems = {}

		sortedList = sortySort(self, items, numcol, direction, is_summary_column)

		# Overwrite the parent's existing childItems with the sorted list
		parent.childItems = sortedList