from qshot.qsix import basestring
import datetime as dt
import qshot
from qshot import loggers
from qshot.qt import Qt
from qshot import qgrid
import qshot.entities.deadjob.page as deadpage


_LOADLOG = loggers.getLogger('qshot.qgrid_loading')

class DeadJobModel(qgrid.TreeModel):
	def sort(self, numcol, order, _initial_sort=False, secret='', check=True):
		if check and self._checkThingsBeforeSort(numcol, order, _initial_sort) is False:
			return
		_LOADLOG.info('DeadJobModel.sort()')

		column = self.COLUMNS.get(numcol)
		groupingEnabled = self.modelGroupBy2 is not None
		groupingByBatch = (self.modelGroupBy2
						   and any([x['column']=='Batch' for x in self.modelGroupBy2]))
		sortHasChanged = (order != self.modelSortConfig['direction']
						  or column['name'] != self.modelSortConfig['name'])
		##if self.modelGroupBy2 \
		##   and any([x['column']=='Batch' for x in self.modelGroupBy2]):
		##	if order != self.modelSortConfig['direction'] \
		##	   or column['name'] != self.modelSortConfig['name']:

		if all([groupingEnabled, groupingByBatch, sortHasChanged]):
			# Groups are simply sorted alphabetically and that's it. We might
			# want to do various improvements there, but the really important
			# thing is getting Deadline Batch grouping to sort properly.

			# Ran into a lot of problems with just sorting groups on the store.
			# It seems that the only way that works at the moment is storing
			# the sort config and then rebuilding the entire model. Oh well...
			self.modelSortConfig.update({
				'name': column['name'],
				'num': column['num'],
				'direction':order
			})
			self.rebuildModel.emit()
		else:
			super(DeadJobModel, self).sort(numcol, order, _initial_sort,
										   secret='GAGAGAG', check=False)

class DeadJobStore(qgrid.store.GroupingStore):

	def _overrideGroupStoreSort(self, parent, numcol, direction,
							  is_summary_column, sortConfigRefactoring):
		groupsOnThisLevelMyGod = self.rootItem._store.items
		if '|Batch-' in groupsOnThisLevelMyGod[0].groupDefinition.key:
			self._deadlineSortHack(self.rootItem, numcol, direction)
			return True

	def _overrideGroupChildrenSort(self, item, parent, numcol, direction, is_summary_column):
		if '|Batch-' in item.childItems[0].groupDefinition.key:
			self._deadlineSortHack(item, numcol, direction)
			return True

	def _deadlineSortHack(self, parentItem, numcol, direction):
		_LOADLOG.debug('Evil Deadline sort group hacking')
		# AscendingOrder (0) a-z, DescendingOrder (1) z-a
		replaceNone = {
		    'str': '',
		    'int': -9999999999999999999,
		    'float': -999999999999999999.999,
		    'bool': False,
		    'datetime': dt.datetime(1940, 4, 9),
		}

		sortKeys = []
		sortableGroupDict = {}
		colConfig = self.COLUMNS.get(numcol)
		nones = []
		for gr in parentItem._store.items:
			sortValues = []
			for child in gr.childRows():
				if child.isGroupingRow:
					continue
				sortValue = child.sourceData[colConfig.code]
				if sortValue is None:
					sortValue = replaceNone[colConfig.datatype]
					nones.append(gr)
				sortValues.append(sortValue)

			groupKey = max(sortValues) if direction==1 else min(sortValues)
			sortableGroupDict.setdefault(groupKey, [])
			sortableGroupDict[groupKey].append(gr)

		sortKeys = sorted(sortableGroupDict.keys())
		if direction==Qt.DescendingOrder:
			sortKeys.reverse()

		if deadpage.EGO_SORTING_HACK:
			sortedResult = self._deadlineEgoSort(sortKeys, sortableGroupDict)
		else:
			sortedResult = []
			for group in sortKeys:
				sortedResult.extend(sortableGroupDict[group])
		parentItem._store.items = sortedResult

	def _deadlineEgoSort(self, sortKeys, sortableGroupDict):
		if isinstance(deadpage.EGO_SORTING_HACK, basestring):
			currentUser = deadpage.EGO_SORTING_HACK.lower()
		else:
			currentUser = qshot.LoggedInUser.user.login
		egocentricGroups = []
		otherGroups = []
		for group in sortKeys:
			usernames = []
			for gr in sortableGroupDict[group]:
				usernames.extend([row.sourceData['User'].lower()
								  for row in gr.childRows()])
			usernames = sorted(set(usernames))
			if len(usernames)>1:
				usernames
			if currentUser in usernames:
				egocentricGroups.extend(sortableGroupDict[group])
			else:
				otherGroups.extend(sortableGroupDict[group])
		return egocentricGroups + otherGroups
