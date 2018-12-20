# -*- coding: utf-8-*-
import time
import pprint
import datetime as dt

from qshot.qt import QtCore, QtGui, Qt
import qshot.icons2 as qicons
import qshot.lib.timedate as timedate
import qshot.lib.helpers as h
import qshot.qgrid.columns
#import qshot.qgrid.data
import qshot.config as CONFIG
import qshot.gui.datatypes.status
import qshot.gui.datatypes.thumbnail
import qshot.entities.qgrid
import qshot.config as QCONFIG
import qshot.configg.gui as QCONFIG2
import qshot.config_tasks as config_tasks
import qshot.qgrid.config as QGRID_CONFIG2
import task_summary
##import qshot.entities.prettydate as prdate
##from qshot.entities.prettydate import task_cell_pretty_date1 as prettydate
##from qshot.entities.prettydate import task_cell_pretty_date2 as pretty_date2
COLORS = QGRID_CONFIG2.colors

import qshot.loggers
_LOGNAME = qshot.loggers.get_logname(__file__)



class StatusCell(qshot.qgrid.data.Cell):
	_lazy = True
	_listOfShit = dict((st.code, st) \
	                 for st in qshot.config_tasks.get_all_statuses())
	_pixmaps = {}

	def set_data(self):
		tm = time.time()

		data = self._rowSourceData.get(self._columnConfig.code)
		self.value_display = self.value = self.value_sort = data or ''

		if self.value in self._listOfShit:
			self.value_display = self._listOfShit[self.value].name
			self.value_sort = self._listOfShit[self.value].weight
		else:
			self.value_display = self.value

		img = self._listOfShit.get(self.value)
		entity = self._listOfShit.get(self.value)
		if entity:
			self.pixmap = self.PIXMAP(entity['icon'])
		else:
			self.pixmap = ''

		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data

	def PIXMAP(self, icon):
		if str(icon) not in self._pixmaps:
			self._pixmaps[str(icon)] = icon.getQPixmap()
		return self._pixmaps[str(icon)]



##class StepCell(StatusCell):
##	_lazy = True
##	_listOfShit = dict((st.code, st) \
##	                 for st in qshot.config_tasks.get_steps('', '',  ''))
##	_pixmaps = {}
##	def __init__(self, *args, **kwargs):
##		super(StepCell, self).__init__(*args, **kwargs)
##	def set_data(self):
##		super(StepCell, self).set_data()
##		self


class StepCell3(qshot.qgrid.data.Cell):
	"""Uses get_steps3, not 1. Makes for happier sorting and grouping"""
	_lazy = True
	_pixmaps = {}
	_steps = qshot.config_tasks.get_steps_all()
##	_steps = dict((code, st) \
##	              for code, st in qshot.config_tasks.get_steps_all())

	def set_data(self):
		entity_type = self._rowSourceData['entity_type']
		if entity_type=='Task':
			entity_type = self._rowSourceData['link_type']
		elif entity_type == 'Note':
			entity_type = self._rowSourceData['linked_entity_type']

		data = self._rowSourceData.get(self._columnConfig.code)
		self.value_display = self.value = self.value_sort = data or ''

##		if entity_type not in self._steps:
##			self._steps[entity_type] = dict((x.code,x)
##		                    for x in config_tasks.get_steps3(entity_type, ''))
		step = self._steps.get(data)
		if step:
			self.value_display = step.name
			self.value_sort = str('%03d' % step.weight)
			self.pixmap = self.PIXMAP(step.icon)


	def PIXMAP(self, icon):
		if str(icon) not in self._pixmaps:
			self._pixmaps[str(icon)] = icon.getQPixmap()
		return self._pixmaps[str(icon)]




class TaskCodeCell(StatusCell):
	_pixmaps = {}
	_icons = {
        'Asset': qicons.shotgun.Asset,
        'Shot': qicons.shotgun.Shot,
        'Sequence': qicons.shotgun.Sequence
    }

	def set_data(self):
		tm = time.time()

		data = self._rowSourceData.get(self._columnConfig.code)
		self.value = self.value_sort = self.value_display = data or ''
		if data:
			self.value_display = self.value_display.replace('_',' ')

		img = self._icons.get(self._rowSourceData['link_type'])
		if img:
			self.pixmap = self.PIXMAP(img)
		else:
			self.pixmap = ''


class TaskLinkCell(TaskCodeCell):
	_lazy = False
	def set_data(self):
		tm = time.time()

		code = self._rowSourceData['code'].split('_')
		code = '_'.join(code[:-1])
		self.value = self.value_sort = self.value_display = code

		img = self._icons.get(self._rowSourceData['link_type'])
		if img:
			self.pixmap = self.PIXMAP(img)
		else:
			self.pixmap = ''

		return self.value_display


class TaskLinkSeqAssTypeCell(TaskCodeCell):
	_lazy = True
	def set_data(self):
		tm = time.time()

		sourcedata = self._rowSourceData
		if sourcedata['link_type']=='Shot':
			self.value = self.value_sort = self.value_display = \
			    self._rowSourceData['code'].split('_')[0]
		else:
			self.value = self.value_sort = self.value_display = ''
		return self.value_display


##class TaskLinkDelegate(qshot.entities.qgrid.IconTextDelegate):
##	def paint(self, painter, option, index):
##		super(TaskLinkDelegate, self).paint(painter, option, index)
##		data = index.internalPointer().itemData[index.column()]
##		note_count = data._rowSourceData['note_count']
##		if note_count:
##			if note_count['open']:
##				if note_count['open_todo']:
##					note_icon = qicons.qshot.note_yellow_10.getQPixmap()
##				else:
##					note_icon = qicons.qshot.note_10.getQPixmap()
##
##				painter.drawPixmap((option.rect.x() + option.rect.width() - 15 ),
##				                   option.rect.y()+3,  note_icon)


##class TaskCodeDelegate(qshot.entities.qgrid.IconTextDelegate):
##	def paint(self, painter, option, index):
##		super(TaskCodeDelegate, self).paint(painter, option, index)
##		data = index.internalPointer().itemData[index.column()]
##		note_count = data._rowSourceData['note_count']
##		if note_count:
##			if note_count['open']:
##				if note_count['open_todo']:
##					note_icon = qicons.qshot.note_yellow_10.getQPixmap()
##				else:
##					note_icon = qicons.qshot.note_10.getQPixmap()
##
##				painter.drawPixmap((option.rect.x() + option.rect.width() - 15 ),
##				                   option.rect.y()+3,  note_icon)


class TaskNoteCountCell(qshot.qgrid.data.Cell):
	def set_data(self):
		tm = time.time()
		rowData = self._rowSourceData
		if  'note_count' not in rowData:
			if rowData['_note_count']:
				rowData['note_count'] = eval(rowData['_note_count'])
			else:
				rowData['note_count'] = {}
		data = rowData.get(self._columnConfig.code)
		self.value = self.value_display = data or ''
		self.value_display = ''
		if self.value:
			self.value_sort = self.value['open']
			self.value_display = '{open}'.format(**self.value)
		else:
			self.value_sort = 'zzzzzz'

class TaskNoteCountDelegate(qshot.qgrid.delegates.BaseDelegate):
	def paint(self, painter, option, index):
		data = index.internalPointer().itemData[index.column()]
		data
		super(TaskNoteCountDelegate, self).paint(painter, option, index)
		note_count = data._rowSourceData.get('note_count')
		if note_count:
			if note_count['open']:
				if note_count['open_todo']:
					note_icon = qicons.qshot.note_yellow_10.getQPixmap()
				else:
					note_icon = qicons.qshot.note_10.getQPixmap()

				pos = (option.rect.x() + option.rect.width() / 2) - 4
				painter.drawPixmap(pos, option.rect.y()+3,  note_icon)