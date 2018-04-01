import warnings
import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.config as CONFIG
import warnings

import qshot
import qshot.config as CONFIG
from qshot.qt import QtCore, QtGui, Qt


# grouping2017 -----------------------------------------------------------------
def setGroupingNEW(self, grouping2017, caller):
	if grouping2017 == [{'column': u'false', 'groupSort': [], 'rowSort': []}]:
		# some bug with preference saving
		warnings.warn('Saved grouping has wrongness in it')
		return
	#caller += 'Ctr.setGroupingNEW > '
	if not self.gridView:
		# This may be called by viewManager while gui is being built, at which point
		# view doesnt exist yet
		return
	if self.viewManager.currentViewType in ('cardView', 'boxView'):
		return

	if grouping2017 == 'turnOffMotherFucker':
		self.savedSettings._setGrouping2017(False)
		self.MODEL.setGrouping(None)
		self.gridView.setGroupingOff2(secretArgument=2383823)
		self.updateView(self.sourceData(), emit_layout_changed=False)

	elif grouping2017:
		grouping2017 = self.savedSettings._setGrouping2017(grouping2017, caller)
		if grouping2017:
			self.MODEL.setGrouping(grouping2017, caller='')
			self.gridView.setGrouping(grouping2017, secretArgument=2383823)
			if self.savedSettings.autoCollapseGroups:
				self.gridView.collapseAll()


def _makeGroupingConfig(self, grouping2017):
	if isinstance(grouping2017, (list,tuple)):
		return grouping2017
	elif isinstance(grouping2017, basestring):
		return [{'column': grouping2017,
		         'groupSort': [],
		         'rowSort': []}]
	else:
		raise TypeError('grouping2017')



@qshot.swallow
def doGroupColSummary(columnNames, ROWDATA):
	result = {}
	if len(ROWDATA) < 2:
		return {}
	sourcedata = ROWDATA[0]
##	if 'percent_frames' in columnNames:
##		import qshot.apps.taskstatus.gui as taskstatus
##		return taskstatus._gridGroupColSummary(columnNames, ROWDATA, columnList=None)

	if 'cpu_hours' in columnNames:#sourcedata['entity_type']=='Render':
		if 'cpu_avg' in ROWDATA:
			result['cpu_avg']   = [x['cpu_avg'].value for x in ROWDATA if x['cpu_avg'].value]
			result['cpu_avg']   = int(sum(result['cpu_avg']) / len(result['cpu_avg']))

		result['peak']   = [x['peak'].value for x in ROWDATA if x['peak'].value]
		if result['peak']:
			result['peak']   = max(result['peak'])
		else:
			result['peak'] = ''

		result['cpu_use']   = [x['cpu_use'].value for x in ROWDATA if x['cpu_use'].value]
		if result['cpu_use']:
			result['cpu_use']   = max(result['cpu_use'])
		else:
			result['cpu_use'] = ''

		result['work_avg']  = [x['work_avg'].value  for x in ROWDATA if x['work_avg'].value]
		if result['work_avg']:
			result['work_avg']  = int(sum(result['work_avg']) / len(result['work_avg']))
		else:
			result['work_avg'] = ''

		result['cpu_hours'] = [x['cpu_hours'].value for x in ROWDATA if x['cpu_hours'].value]
		if result['cpu_hours']:
			result['cpu_hours'] = int(sum(result['cpu_hours']))
		else:
			result['cpu_hours'] = ''

		result['complete']    = int(sum([x['complete'].value    for x in ROWDATA if x['complete'].value]))
		if not result['complete']:
			result['complete'] = ''

		return result

	if 'projectname' not in sourcedata:
		# TaskStatus is missing expected columns
		return {}

	if sourcedata['entity_type']=='Take' and sourcedata['projectname']=='knerten4':
		result = [t['lens'].value_display.split(' ')[-1] for t in ROWDATA]
		result = {'lens': ', '.join(sorted(set(result)))}
		return result
	# this is too hard. assets are lazy
	if sourcedata['entity_type']=='Shot'\
	   and sourcedata['projectname'].startswith('solan')\
	   and 'SoSu' in ROWDATA:
		result = dict((x,0) for x in CONFIG.SOLAN3_PUPPET_COUNT)
		for k in CONFIG.SOLAN3_PUPPET_COUNT:
			result[k] = len([k for row in ROWDATA if row[k].value])
			if not result[k]:
				result[k] = ''

	if sourcedata['entity_type']=='Shot':
		sum_columns = ['anim_days','sched_setup_time','sched_light_time']
		result.update(dict((x,0) for x in sum_columns))
		for k in sum_columns:
			if k in ROWDATA[0]:
				result[k] = round(sum([row[k].value for row in ROWDATA if row[k].value]),1)

##	elif sourcedata['entity_type']=='Asset':# and sourcedata['projectname'].startswith('solan'):
##		shot_count = 0
##		for row in ROWDATA:
##			if row.shot_count.value:
##				shot_count += int(row.shot_count.value.split(' ')[0])
##		if shot_count:
##			result['shot_count'] = str(shot_count)
##
####		if sourcedata['projectname'].startswith('solan3'):
####			seqColumns = [x.code for x in columnList if x.columnGroup=='Sequences']
####			#result = dict((x,0) for x in CONFIG.SOLAN3_PUPPET_COUNT)
####			for k in seqColumns:
####				result[k] = len([k for row in ROWDATA if row[k].value])
####				if not result[k]:
####					result[k] = ''
####		if result:
####			result

	elif sourcedata['entity_type']=='Shot'\
	   and sourcedata['project']['technique']=='Stop Motion' \
	   and sourcedata.get('assets') not in (None,'deferred_assets'):
		#assets = dict((x['type'].lower(),[]) for x in sourcedata['assets'])
		assets_by_type = {}
		for row in ROWDATA:
			for x in row['assets'].value:
				assets_by_type.setdefault(x['type'].lower(),[])
				assets_by_type[x['type'].lower()].append(x['code'])
		if any([x for x in assets_by_type.values()]):
			result['assets'] = '%i pup, %i prp, %i set' % (len(set(assets_by_type.get('char',[]))),
		                                                   len(set(assets_by_type.get('prop', []))),
		                                                   len(set(assets_by_type.get('set', []))))

	elif 'bid_days' in columnNames:
		for k in ('bid_days','days_adjust','worked','remaining'):
			result[k] = sum([x[k].value for x in ROWDATA if x[k ].value])
			result[k] = round(result[k], 1)
	return result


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
