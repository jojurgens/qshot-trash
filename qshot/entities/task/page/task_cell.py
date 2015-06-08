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
import qshot._config as CONFIG
import qshot.gui.datatypes.status
import qshot.gui.datatypes.thumbnail
import qshot.entities.qgrid
import qshot.entities.task.page.task_menu as task_menu
import qshot._config as QCONFIG
import qshot.configg.gui as QCONFIG2
import qshot.config_tasks as config_tasks
import qshot.qgrid.config as QGRID_CONFIG2

import qshot.loggers
_LOGNAME = qshot.loggers.get_logname(__file__)


class TaskSummaryCell(qshot.gui.datatypes.status.StatusCell):
	# todo: Don think anything else inherits from qshot.gui.datatypes.status.StatusCell
	"""
	Data class for the task summary cells that are shown in grids for Shot, Asset, etc.
	This provides a summary of the task, with status, user name, duration and deadline.

	Summary cells are rendered by ``TaskSummaryDelegate``.

	By default summary cells will only show deadlines if the start and/or due date
	is in the current week or the next, *or* the task is overdue.
	"""
	_lazy = False
	pixmaps = {}

	if qshot.loggers.annoying_logging['Model.sort']:
		__debug = qshot.loggers.register_logger(_LOGNAME+'.TaskSummaryCell')
	else:
		__debug = unicode

	def __init__(self, *args, **kwargs):
		super(TaskSummaryCell, self).__init__(*args, **kwargs)
		tasks = self._rowSourceData.get('tasks')
		if not tasks:
			return

		"""
		Tasks are usually loaded separately, after the main entities.
		If entity.tasks is set to 'deferred_load', that means we're still waiting
		for the task data to arrive.
		"""
		if tasks and tasks != 'deferred_load':
			step = self._columnConfig.step
			tasks_by_step = dict((t['step'], t) for t in tasks)
			task = tasks_by_step.get(step)
			self.value = task
			self.set_data(task)

	def set_data(self, task=None):
		if not task:
			if not self._rowSourceData['tasks']:
				self.value = None
				return
		self.value = task
		if not task:
			return

		if task['projectname'] == 'solan2' and task['status'] == 'wtg':
			self.pixmap = None
		elif task['status']:
			status_icon = self.get_icon(task['status'])
			self.PIXMAP(status_icon)
		else:
			self.pixmap = None

		#self.set_tooltip(task) # no, lazy

	def set_tooltip(self, task):
		if not task:
			return ''
		import qshot.apps.schedule.task_summary as summary
		#reload(scratch)
		return summary.task_summary(task)


	def get_tooltip(self):
		#if 'tooltip' in self.__dict__ and self.tooltip:
		#	return self.tooltip
		#self.tooltip = self.set_tooltip(self.value)
		return self.set_tooltip(self.value)


	def get_sort_value(self, what, default=''):
		if not self.value:
			return default
		if what=='assignees':
			what = 'usernames'
			print self._rowSourceData['code'], self.value['usernames'], '#03kd'
			if self.value['usernames']:
				return self.value['usernames']#[0]['name']
			return default

		elif what=='status':
			if self.value['status']:
				return '%02d' % config_tasks.STATUSES[self.value['status']].weight
			else:
				return '666' # show last
		else:
			raise KeyError('TaskSummaryCell.get_sort_value(%s)' % what)

# BUG #37371 Task display options are broken (show_all_tasks etc)
SHOW_ALL_TASKS = False
SHOW_ASSIGNED_WAITING = False
SHOW_UNASSIGNED_WAITING = False
SHOW_ASSIGNED_OMIT = False
SHOW_UNASSIGNED_OMIT = False
SHOW_TIME_RANGE = True


class TaskSummaryDelegate(qshot.qgrid.delegates.BaseDelegate):
	__debug = qshot.loggers.register_logger(_LOGNAME+'.TaskSummaryDelegate').debug

	def createEditor(self, parent, option, index):
		self.__debug('')
		return

	def paint(self, painter, option, index):
		'''Paints an icon on the left of the text'''
		import qshot.entities.task.page.scratch as scratch
		if QCONFIG.debug['reload_paint_task']:
			reload(scratch)

		# BUG #37371 Task display options are broken (show_all_tasks etc)
		task_display_options_HACK_HACK_HACK = {
		    'show_all_tasks': SHOW_ALL_TASKS,
		    'show_assigned_waiting': SHOW_ASSIGNED_WAITING,
		    'show_unassigned_waiting': SHOW_UNASSIGNED_WAITING,
	        'show_assigned_omit': SHOW_ASSIGNED_OMIT,
		    'show_unassigned_omit': SHOW_UNASSIGNED_OMIT,
	        'show_time_range': SHOW_TIME_RANGE}
		scratch.paint(self, painter, option, index, task_display_options_HACK_HACK_HACK)

	def helpEvent(self, event):
		event




class StatusCell(qshot.qgrid.data.Cell):
	_NOT_LAZY = True

	_listOfShit = dict((st.code, st) \
	                 for st in qshot.config_tasks.get_statuses('Task', '',  ''))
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



class StepCell(StatusCell):
	def __init__(self, *args, **kwargs):
		raise Exception('sdklsdlksdl')


class StepCell3(StatusCell):
	"""Uses get_steps3, not 1. Makes for happier sorting and grouping"""
	#_lazy = True
	_NOT_LAZY = True
	_pixmaps = {}
	_steps = {}
	_hakkestepshack = None

	def set_data(self):
		entity_type = self._rowSourceData['entity_type']
		columnCode = self._columnConfig['code']
		if entity_type=='Task':
			entity_type = self._rowSourceData['link_type']
		elif entity_type == 'Note':
			entity_type = self._rowSourceData['linked_entity_type']

		if self._rowSourceData['projectname']=='hakkebakke':
			if not self._hakkestepshack:
				self._hakkestepshack = config_tasks.get_steps3('Asset','hakkebakke')
				self._hakkestepshack = dict((h.code,h) for h in self._hakkestepshack)
			#if self._columnConfig.code == 'stepGroup':
			#	step = self._rowSourceData['stepGroup']
			#else:
			step = self._rowSourceData[columnCode]
			step = self._hakkestepshack.get(step)
			#self.pixmap = step.icon.QPixmap
			self.value_display = step.name
			if ':' in step.name\
			   and columnCode=='step':
				name = step.name.split(':')[1].strip()
				stepGroup = step.code.split(':')[0].strip()
				self.value_display = name
				self.pixmap = self._hakkestepshack[stepGroup].icon.QPixmap
				#self._rowSourceData['stepGroup'] = stepGroup
			else:
				self.pixmap = step.icon.QPixmap

			self.value = step.code
			self.value_sort = '%03d' % step.weight

		else:
			data = self._rowSourceData.get(self._columnConfig.code)
			self.value_display = self.value = self.value_sort = data or ''

			if entity_type not in self._steps:
				self._steps[entity_type] = dict((x.code,x)
					            for x in config_tasks.get_steps3(entity_type, ''))
			step = self._steps[entity_type].get(data)
			if step:
				self.value_display = step.name
				self.value_sort = str('%03d' % step.weight)
				self.pixmap = QtGui.QPixmap(step.icon)

##class MainStep(qshot.qgrid.data.Cell):
##
##	def set_data(self):
##		if self._rowSourceData['projectname']=='hakkebakke':
##			if not self._hakkestepshack:
##				self._hakkestepshack = config_tasks.get_steps3('Asset','hakkebakke')
##				self._hakkestepshack = dict((h.code,h) for h in self._hakkestepshack)
##				step = self._rowSourceData['step']
##				step = self._hakkestepshack.get(step)
##				#self.pixmap = step.icon.QPixmap
##				self.value_display = step.name
##				if ':' in step.name:
##					name = step.name.split(':')[1].strip()
##					stepGroup = step.code.split(':')[0].strip()
##					self.value_display = name
##					self.pixmap = self._hakkestepshack[stepGroup].icon.QPixmap
##					self.value_display = stepGroup
##				else:
##					self.pixmap = step.icon.QPixmap
##
##				self.value = step.code
##				self.value_sort = '%03d' % step.weight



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

		img = self._icons.get(self._rowSourceData['link_type'])
		if img:
			self.pixmap = self.PIXMAP(img)
		else:
			self.pixmap = ''


class TaskLinkCell(TaskCodeCell):
	"""Ugly hack to show name of asset/shot in Link column"""
	_lazy = True
	def set_data(self):
		tm = time.time()
		code = self._rowSourceData['code'].split(':')[0]
		code = code.split('_')
		# hakkebakke asset task name hack
		if ':' in code[-1]:
			code[-1] = code[-1]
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


class TaskDateCell(qshot.qgrid.data.Cell):
	_lazy = True

	def set_data(self):
		tm = time.time()

		self.value = self._rowSourceData.get(self._columnConfig.code)
		self.value_sort = str(self.value)
		self.value_display, icon = pretty_date(self.value)
		self.value_grouping = self.value_display.split('\n')[0]
		if icon:
			self.pixmap = icon.getQPixmap()

		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data

def pretty_date(date, date_format='%B %d'):
	if not date:
		return '', None
	# TASK DATETIME SCHEMA
	try:
		date_display = '%s\n%s' %\
			    (date.strftime(date_format), timedate.pretty_day(date))
		if date == dt.date.today():
			icon = qicons.icons.calendar12
		elif date < dt.date.today():
			icon = qicons.arrow.thin_left_8
		elif date:
			icon = qicons.arrow.thin_right_8
	except:
		date_display = '%s\n%s' %\
			    (date.strftime(date_format), timedate.pretty_day(date))
		if date == dt.datetime.today():
			icon = qicons.icons.calendar12
		elif date < dt.datetime.today():
			icon = qicons.arrow.thin_left_8
		elif date:
			icon = qicons.arrow.thin_right_8

	return date_display, icon

class TaskDateCell2(qshot.qgrid.data.Cell):
	_lazy = True

	def set_data(self):
		tm = time.time()

		self.value = self._rowSourceData.get(self._columnConfig.code)
		self.value_sort = str(self.value)
		if self.value:
			self.value_display = '%s\n%s' % (self.value.strftime('%b %d'), pretty_date2(self.value))
			self.value_grouping = str(self.value.date())

##			if self.value.date() == dt.datetime.today().date():
##				self.pixmap = qicons.icons.calendar12.getQPixmap()
##			elif self.value.date() < dt.datetime.today().date():
##				self.pixmap = qicons.arrow.thin_left_8.getQPixmap()
##			else:
##				self.pixmap = qicons.arrow.thin_right_8.getQPixmap()
		else:
			self.value_display = ''
			self.value_grouping
##			self.pixmap = None


		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data

def pretty_date2(date, date_format='%b %d'):
	if not date:
		return ''
	pretty = ''
	datestr = date.strftime('%b %d')
	if date.date() == dt.datetime.now().date(): # ha ha cheap
		return 'Today'
	elif date.date() == date.today() - dt.timedelta(1):
		return 'Yesterday'
	elif date.date() == date.today() + dt.timedelta(1):
		return 'Tomorrow'
	if timedate.is_this_week(date):
		return date.strftime('%A')
	elif timedate.is_last_week(date):
		return date.strftime('%A') + ' previous week'
	elif timedate.is_next_week(date):
		return date.strftime('%A') + ' next week'
	else:
		return timedate.time_ago(date, h=False)

	# TASK DATETIME SCHEMA
##	try:
	pretty = timedate.pretty_day(date)
	date_display = '%s\n%s' %\
            (date.strftime('%a, %b %d'), timedate.pretty_day(date))
##		if date == dt.date.today():
##			icon = qicons.icons.calendar12
##		elif date < dt.date.today():
##			icon = qicons.arrow.thin_left_8
##		elif date:
##			icon = qicons.arrow.thin_right_8
##	except:
##		date_display = '%s\n%s' %\
##			    (date.strftime(date_format), timedate.pretty_day(date))
##		if date == dt.datetime.today():
##			icon = qicons.icons.calendar12
##		elif date < dt.datetime.today():
##			icon = qicons.arrow.thin_left_8
##		elif date:
##			icon = qicons.arrow.thin_right_8

	return date_display


class TaskLinkDelegate(qshot.entities.qgrid.IconTextDelegate):
	def paint(self, painter, option, index):
		super(TaskLinkDelegate, self).paint(painter, option, index)
		data = index.internalPointer().itemData[index.column()]
		if 'note_count' not in data._rowSourceData:
			# lazy set data right here, bitch
			if data._rowSourceData['_note_count']:
				note_count = data._rowSourceData['note_count'] = \
					eval(data._rowSourceData['_note_count'])
			else:
				note_count = data._rowSourceData['note_count'] = None
		else:
			note_count = data._rowSourceData['note_count']

		if note_count:
			if note_count['open']:
				if note_count['open_todo']:
					note_icon = qicons.qshot.note_yellow_10.getQPixmap()
				else:
					note_icon = qicons.qshot.note_10.getQPixmap()

				painter.drawPixmap((option.rect.x() + option.rect.width() - 15 ),
				                   option.rect.y()+3,  note_icon)


class TaskCodeDelegate(qshot.entities.qgrid.IconTextDelegate):
	def paint(self, painter, option, index):
		super(TaskCodeDelegate, self).paint(painter, option, index)
		data = index.internalPointer().itemData[index.column()]
		note_count = data._rowSourceData['note_count'] # task.lazy: .get('note_count')
		if note_count:
			if note_count['open']:
				if note_count['open_todo']:
					note_icon = qicons.qshot.note_yellow_10.getQPixmap()
				else:
					note_icon = qicons.qshot.note_10.getQPixmap()

				painter.drawPixmap((option.rect.x() + option.rect.width() - 15 ),
				                   option.rect.y()+3,  note_icon)


class TaskSummaryColumn(qshot.qgrid.columns.Column):
	_defaults = {
	    'datatype': 'task',
	    #'name': 'task',
	    'editable': False,
	    #'nicename': 'task',
	    'cellClass': TaskSummaryCell,
	    'cellDelegateClass': TaskSummaryDelegate,
	    'cellContextMenu': task_menu.TaskSummaryMenu,
	    'showMenuOnDoubleClick': True
	}
	def __init__(self, step, **kwargs):
		kwargs.pop('width',None)
		#hidden = kwargs.pop('hidden', step.substep)
		super(TaskSummaryColumn, self).__init__(code = 'task:'+step.code,
		                                        name = 'task:'+step.code,
		                                        nicename = step.name,
		                                        step = step.code,
		                                        hidden = kwargs.pop('hidden', step.substep),
		                                        columnGroup = ['Tasks','SubTasks'][step.substep],
		                                        width = [60,30][step.substep],
		                                        #mapToDb = '',
		                                        #datatype = 'task',
				                                #editable = False,
				                                #cellClass = TaskSummaryCell,
				                                #cellDelegateClass = TaskSummaryDelegate,
				                                #cellContextMenu = task_menu.TaskSummaryMenu,
				                                #showMenuOnDoubleClick = True,
				                                **kwargs)
		stepdata = step.__dict__.copy()
		del(stepdata['code'], stepdata['name'])
		self.update(stepdata)
		self.update(kwargs)
		self.width = [60,30][step.substep]
		#self.mapToDb = mapToDb
		#self.name = self.code
		#self.headerIcon = step.iconconfig_tasks.get_step_icon(step).getQPixmap()

