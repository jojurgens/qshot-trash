### -*- coding: utf-8-*-
##import time
##import pprint
##import datetime as dt
##
##import qshot
##from qshot.qt import QtCore, QtGui, Qt
##import qshot.icons2 as qicons
##import qshot.config_tasks as config_tasks
##import qshot.lib.timedate as timedate
##import qshot.lib.helpers as h
##import qshot.qgrid2.data as qgrid_data
##import qshot.qgrid2.columns as qgrid_columns
##import qshot.qgrid2.delegates as qgrid_delegates
##import qshot.gui.columns.icon_columns as icon_columns
##import qshot.entities.task.page.task_menu as task_menu
##import task_summary
##
##import qshot.loggers
##_LOGNAME = qshot.loggers.get_logname(__file__)
##
##
####class StatusCell(qgrid_data.Cell):
####	_setDataForSorting = False
####
####	_listOfShit = dict((st.code, st) \
####	                 for st in config_tasks.get_statuses('Task', '',  ''))
####
####	#2.6.6
####	_listOfShit_266 = dict((st.code, st) \
####	                 for st in config_tasks.get_all_statuses())
####
####	def setCellData(self):
####		tm = time.time()
####
####		data = self._rowSourceData.get(self._columnConfig.code)
####		self.value_display = self.value = self.value_sort = data or ''
####
####		if self.value in self._listOfShit:
####			self.value_display = self._listOfShit[self.value].name
####			self.value_sort = self._listOfShit[self.value].weight
####		else:
####			self.value_display = self.value
####
####		img = self._listOfShit.get(self.value)
####		entity = self._listOfShit.get(self.value)
####		if entity:
####			self.pixmap = self.cachedPixmap(entity['icon'])
####		else:
####			self.pixmap = ''
####
####		self._cellTime = time.time()-tm
####
####
####class StepCell3(qgrid_data.Cell):
####	"""Uses get_steps3, not 1. Makes for happier sorting and grouping"""
####	_setDataForSorting = False
####	_steps = config_tasks.get_steps_all()
####	_hakkestepshack = None
####
####	def setCellData(self):
####		tm = time.time()
####		entity_type = self._rowSourceData['entity_type']
####
####		columnCode = self._columnConfig['code']
####		if entity_type=='Task':
####			entity_type = self._rowSourceData['link_type']
####		elif entity_type == 'Note':
####			entity_type = self._rowSourceData['linked_entity_type']
####
####		if entity_type == 'stupid_tasknote_hack':
####			self.value_display = '`step`'
####			self._cellTime = time.time()-tm
####			return
####
####		if self._rowSourceData.get('projectname')=='hakkebakke':
####			if not self._hakkestepshack:
####				self._hakkestepshack = config_tasks.get_steps3('Asset','hakkebakke')
####				self._hakkestepshack = dict((h.code,h) for h in self._hakkestepshack)
####			#if self._columnConfig.code == 'stepGroup':
####			#	step = self._rowSourceData['stepGroup']
####			#else:
####			step = self._rowSourceData[columnCode]
####			step = self._hakkestepshack.get(step)
####			if not step:
####				self.value_display = 'NADA'
####				self.value = None
####				self.value_sort = '66666'
####				return
####			#self.pixmap = step.icon.QPixmap
####			self.value_display = step.name
####			if ':' in step.name\
####			   and columnCode=='step':
####				name = step.name.split(':')[1].strip()
####				stepGroup = step.code.split(':')[0].strip()
####				self.value_display = name
####				self.pixmap = self._hakkestepshack[stepGroup].icon.QPixmap
####				#self._rowSourceData['stepGroup'] = stepGroup
####			else:
####				self.pixmap = step.icon.QPixmap
####
####			self.value = step.code
####			self.value_sort = '%03d' % step.weight
####
####		else:
####			data = self._rowSourceData.get(self._columnConfig.code)
####			self.value_display = self.value = self.value_sort = data or ''
####
####			if entity_type not in self._steps:
####				steps = config_tasks.get_steps3(entity_type, '')
####				self._steps[entity_type] = dict((x.code,x) for x in steps)
####			step = self._steps[entity_type].get(data)
####			if step:
####				self.value_display = step.name
####				self.value_sort = str('%03d' % step.weight)
####				self.pixmap = QtGui.QPixmap(step.icon)
####		self._cellTime = time.time()-tm
####
####	def __PIXMAP(self, icon):
####		if str(icon) not in self._pixmaps:
####			self._pixmaps[str(icon)] = icon.getQPixmap()
####		return self._pixmaps[str(icon)]
##
####class MainStep(qgrid_data.Cell):
####
####	def setCellData(self):
####		if self._rowSourceData['projectname']=='hakkebakke':
####			if not self._hakkestepshack:
####				self._hakkestepshack = config_tasks.get_steps3('Asset','hakkebakke')
####				self._hakkestepshack = dict((h.code,h) for h in self._hakkestepshack)
####				step = self._rowSourceData['step']
####				step = self._hakkestepshack.get(step)
####				#self.pixmap = step.icon.QPixmap
####				self.value_display = step.name
####				if ':' in step.name:
####					name = step.name.split(':')[1].strip()
####					stepGroup = step.code.split(':')[0].strip()
####					self.value_display = name
####					self.pixmap = self._hakkestepshack[stepGroup].icon.QPixmap
####					self.value_display = stepGroup
####				else:
####					self.pixmap = step.icon.QPixmap
####
####				self.value = step.code
####				self.value_sort = '%03d' % step.weight
##
##
##
##class TaskCodeColumn(qgrid_columns.Column):
##	_defaults = {
##        'datatype': 'str',
##        'name': 'code',
##        'editable': True,
##	    'hidden': True,
##        'nicename': 'Name',
##        'cellDelegateClass': icon_columns.IconTextDelegate,
##        'cellContextMenu': None
##    }
##	_icons = {
##        'Asset': qicons.shotgun.Asset,
##        'Shot': qicons.shotgun.Shot,
##        'Sequence': qicons.qshot.Sequence
##    }
##
##	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
##		code = rowDataX[colConfigX.code] or ''
##		entry = {
##			'value':   code.replace('_',' '),
##			'display': code,
##			'group':   code,
##		    'hello':   '3d22i'}
##		img = self._icons.get(rowDataX['link_type'])
##		entry['pixmap'] = self.cachedPixmap(img) if img else None
##		return entry
##
##
##class TaskLinkSeqAssTypeColumn(TaskCodeColumn):
##
##	def dataSetter(self, itemX, rowObjectX, colConfigX, rowDataX):
##		code = rowDataX['code'].split(':')[0]
##		code = code.split('_')
##		# hakkebakke asset task name hack
##		if ':' in code[-1]:
##			code[-1] = code[-1]
##		code = '_'.join(code[:-1])
##		entry = {
##			'value': code,
##			'display': code,
##			'group': code,
##		    'hello':   '23r14rt12rf'}
##
##		self.value = self.value_sort = self.value_display = code
##
##		img = self._icons.get(rowDataX['link_type'])
##		if img:
##			entry['pixmap'] = self.cachedPixmap(img)
##		else:
##			entry['pixmap'] = ''
##		return entry
##
##
##
####class TaskLinkCell(TaskCodeCell):
####	"""Ugly hack to show name of asset/shot in Link column"""
####
####	def setCellData(self):
####		tm = time.time()
####		code = self._rowSourceData['code'].split(':')[0]
####		code = code.split('_')
####		# hakkebakke asset task name hack
####		if ':' in code[-1]:
####			code[-1] = code[-1]
####		code = '_'.join(code[:-1])
####		self.value = self.value_sort = self.value_display = code
####
####		img = self._icons.get(self._rowSourceData['link_type'])
####		if img:
####			self.pixmap = self.cachedPixmap(img)
####		else:
####			self.pixmap = ''
####
####		self._cellTime = time.time()-tm
##
##
##
##class TaskLinkDelegate(icon_columns.IconTextDelegate):
##	def paint(self, painter, option, index):
##		super(TaskLinkDelegate, self).paint(painter, option, index)
##		item, cell = self.getData(index)
##		if item.isGroupingRow:
##			return self.paintGroupRow(painter, option, index)
##
##		rowData = cell._rowSourceData
##
##		if '_note_count' not in rowData \
##		   and 'note_count' not in rowData:
##			return
##		if 'note_count' not in rowData:
##			# lazy set cell right here, bitch
##			if rowData['_note_count']:
##				note_count = rowData['note_count'] = \
##					eval(rowData['_note_count'])
##			else:
##				note_count = rowData['note_count'] = None
##		else:
##			note_count = rowData['note_count']
##
##		if note_count:
##			if note_count['open']:
##				if note_count['open_todo']:
##					note_icon = qicons.qshot.note_yellow_10.getQPixmap()
##				else:
##					note_icon = qicons.qshot.note_10.getQPixmap()
##
##				painter.drawPixmap((option.rect.x() + option.rect.width() - 15 ),
##				                   option.rect.y()+3,  note_icon)
##
##
##class TaskCodeDelegate(icon_columns.IconTextDelegate):
##	def paint(self, painter, option, index):
##		super(TaskCodeDelegate, self).paint(painter, option, index)
##		item, cell = self.getData(index)
##		if item.isGroupingRow:
##			return self.paintGroupRow(painter, option, index)
##
##		note_count = cell._rowSourceData['note_count'] # task.lazy: .get('note_count')
##		if note_count:
##			if note_count['open']:
##				if note_count['open_todo']:
##					note_icon = qicons.qshot.note_yellow_10.getQPixmap()
##				else:
##					note_icon = qicons.qshot.note_10.getQPixmap()
##
##				painter.drawPixmap((option.rect.x() + option.rect.width() - 15 ),
##				                   option.rect.y()+3,  note_icon)
##
##
####class TaskNoteCountCell(qgrid_data.Cell):
####	def set_data(self):
####		tm = time.time()
####		data = self._rowSourceData.get(self._columnConfig.code)
####		self.value = self.value_display = data or ''
####		self.value_display = ''
####		if self.value:
####			self.value_sort = self.value['open']
####		else:
####			self.value_sort = 'zzzzzz'
##
##
##class TaskNoteCountDelegate(qgrid_delegates.BaseDelegate):
##	def paint(self, painter, option, index):
##		super(TaskNoteCountDelegate, self).paint(painter, option, index)
##		item, cell = self.getData(index)
##		if item.isGroupingRow:
##			return self.paintGroupRow(painter, option, index)
##
##
##		note_count = cell._rowSourceData.get('note_count')
##		if note_count:
##			if note_count['open']:
##				if note_count['open_todo']:
##					note_icon = qicons.qshot.note_yellow_10.getQPixmap()
##				else:
##					note_icon = qicons.qshot.note_10.getQPixmap()
##
##				pos = (option.rect.x() + option.rect.width() / 2) - 6
##				painter.drawPixmap(pos, option.rect.y()+3,  note_icon)