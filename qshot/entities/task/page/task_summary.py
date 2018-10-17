# Pretty decent refactor:

"""
+-------------------------+--------+-------+-----+
|                     col |   time | calls | avg |
+-------------------------+--------+-------+-----+
|             paint_total | 12.515 |       |     |
|                 paint-5 |  5.061 |       |     |
|                 paint-4 |  3.802 |       |     |
|    paint_days_remaining |  1.772 |       |     |
|                 paint-7 |  0.925 |       |     |
|                paint-1a |    0.5 |       |     |
|                 paint-6 |  0.181 |       |     |
| paint-2 paintBackground |  0.115 |       |     |
+-------------------------+--------+-------+-----+

+-------------------------+-------+-------+-----+
|                     col |  time | calls | avg |
+-------------------------+-------+-------+-----+
|             paint_total | 1.516 |       |     |
|                paint-1a | 0.525 |       |     |
|                 paint-6 | 0.294 |       |     |
|    paint_days_remaining | 0.215 |       |     |
| paint-2 paintBackground | 0.192 |       |     |
|                 paint-5 | 0.033 |       |     |
|                 paint-7 | 0.018 |       |     |
|                 paint-4 | 0.017 |       |     |
+-------------------------+-------+-------+-----+
"""


import datetime
import datetime as dt
import os, time
from random import randint
import qshot
import pprint
from qshot.qt import QtGui, Qt, QtCore
import qshot.icons2 as qicons
import qshot.config as CONFIG
import qshot.configg.gui as CONFIG2
from qshot.qt.color import Color2
import qshot.config2.color as colorconf

import qshot.config_tasks as config_tasks
import qshot.lib.timedate as timedate
import qshot.qgrid2 as qgrid
import qshot.qgrid2.config as QGRID_CONFIG2
import qshot.qgrid2.columns as qgrid_columns
import qshot.qgrid2.delegates as qgrid_delegates
import qshot.qgrid2.data as qgrid_data
from qshot.qgrid2.delegates.delegates_base import TIMING

from qshot.entities.task.page.task_summary_delegate import TaskSummaryDelegate

import qshot.loggers
_LOGNAME = qshot.loggers.get_logname(__file__)
import qshot._timing


if qshot._timing.OPTIONS['tx-task_summary']:
	_TIMING = qshot._timing.MAIN_TIMING['tx-task_summary']
else:
	_TIMING = False

if qshot._timing.OPTIONS['tx_delegates-getColor']:
	TIMING_COLOR = qshot._timing.MAIN_TIMING['tx-tasksummary-getColor']
else:
	TIMING_COLOR = False

##if qshot._timing.OPTIONS['tx_delegates']:
##	TIMING_DELEGATES = qshot._timing.MAIN_TIMING['tx_delegates']
##else:
##	TIMING_DELEGATES = False

THIS_WEEK = timedate.get_days_in_week()
NEXT_WEEK = timedate.get_days_in_week(offset=1)
DONT_CREATE_IF_NO_TASK = False

TASK_DISPLAY = {
    'show_all_tasks': False,
    'paint_id_on_empty_tasks': True,
    'show_assigned_waiting': False,
    'show_unassigned_waiting': False,
    'show_assigned_omit': False,
    'show_unassigned_omit': False,
    'show_all_on_final': False, # not used
    'show_time_range': True,
    'ALWAYS_SHOW_WTG': True
}

import qshot.configg.gui
colorConfig = qshot.configg.gui.look['colors']['taskSummary']['gridBackground']
PAINT_DATES = True
PAINT_DAYS_REMAINING = True
PAINT_EMPTY = False


##import qshot.icons2 as qicons
##
##def set_date(self):
##	reloax(timedate)
##	data = self._rowSourceData.get(self._columnConfig.code)
##	self.cockValue = data and data or ''
##	self.value_sort = self.cockValue
##	if self.cockValue:
##		self.cockValue_display = '%s\n%s' %\
##		    (self.cockValue.strftime('%B %d'), timedate.pretty_day(self.cockValue))
##		if self.cockValue == dt.date.today():
##			self.pixmap = qicons.icons.calendar12.getQPixmap()
##		elif self.cockValue < dt.date.today():
##			self.pixmap = qicons.arrow.thin_left_8.getQPixmap()
##		else:
##			self.pixmap = qicons.arrow.thin_right_8.getQPixmap()
##
##	else:
##		self.cockValue_display = ''



def is_this_week(date):
	if not date:
		return False
	try:
		return date >= THIS_WEEK[0] and date <= THIS_WEEK[1]
	except:
		# TASK DATETIME SCHEMA
		return (date >= dt.datetime.combine(THIS_WEEK[0], dt.datetime.min.time())\
				and date <= dt.datetime.combine(THIS_WEEK[1], dt.datetime.min.time()))
"""
Always show task dates (hege request)
def show_dates(status, start_date, due_date):
	'''Returns True task is in progress OR given start and/or due dates are
	no later than the week after the current one.'''
	if status in ('ip','rev','apr'):
		return True
	elif status=='fin':
		return False
	else:
		if (start_date, due_date) == (None, None):
			return False
		elif start_date is None:
			return due_date <= NEXT_WEEK[1]
		elif due_date is None:
			start_date <= NEXT_WEEK[1]
		else:
			return start_date <= NEXT_WEEK[1] or due_date <= NEXT_WEEK[1]
"""
# hege says ALWAYS SHOW
def show_dates(status, start_date, due_date):
	if status in (None, '', 'ip','rev','apr'):
		return 1
	elif status in 'fin':
		return 0
	else:
		if (start_date, due_date) == (None, None):
			return 0
		return 1

if 1:

	def __getSortValue2019(self, what, default=''):
##		if _TIMING:
##			tm = time.time()
		_DEBUG = {'ID': self._rowSourceData.get('ID'),
				  'colName': self.colName,
				  'value': self.value,
				  'value_display': self.__dict__.get('value_display', '<NOT SET>')}
		if not self.cockValue:
			return default

		if what=='assignees':
			what = 'usernames'
			print self._rowSourceData['code'], self.cockValue['usernames'], '#03kd'
			if self.cockValue['usernames']:
				return self.cockValue['usernames']#[0]['name']
			return default

		elif what=='status':
			# 2.6.4
			status = self.value['status']
			if status in ('',None,'wtg'):
				return default
			else:
				return '%02d' % config_tasks.STATUSES[status].weight
			# 3.0
			#if self.cockValue['status']:
			#	return '%02d' % config_tasks.STATUSES[self.cockValue['status']].weight
	#
			#else:
			#	return '666' # show last
		else:
			raise KeyError('TaskSummaryCell.get_sort_value(%s)' % what)


class TaskSummaryColumn(qgrid_columns.Column):
	def __init__(self, step, **kwargs):
		import task_menu
		self._defaults = {
			'datatype': 'task',
			'editable': False,
			#'cellClass': TaskSummaryCell,
			'cellDelegateClass': TaskSummaryDelegate,
			'cellContextMenu': task_menu.TaskSummaryMenu,
			'showMenuOnDoubleClick': True
		}
		kwargs.pop('width',None)

		super(TaskSummaryColumn, self).__init__(code = 'task:'+step.code,
				                                name = 'task:'+step.code,
				                                nicename = step.name,
				                                step = step.code,
				                                hidden = kwargs.pop('hidden', step.substep),
				                                columnGroup = ['Tasks','SubTasks'][step.substep],
				                                width = [60,30][step.substep],
				                                **kwargs)
		stepdata = step.__dict__.copy()
		del(stepdata['code'], stepdata['name'])
		self.update(stepdata)
		self.update(kwargs)
		self.width = [60,30][step.substep]

		self.STATUS_ICONS = config_tasks.STATUSES._icons
		self._html = TaskHtmlTooltip()

	def toolTipSetter2019(self, item, colConfigX, rowDataX, cellDataX):
		tip = self._html.task_summary(cellDataX['value'])
		if _TIMING:
			tip += '<pre>%s</pre>' % pprint.pformat(_TIMING)
		return tip

	def dataSetter(self, item, rowObjectX, colConfigX, rowDataX): # compat  - 3.0 only
		if '_tasks' not in rowDataX\
		   or not rowDataX['_tasks']:
			return self._emptyPlaceholder

		tasks = dict((x['step'],x) for x in rowDataX['_tasks'])
		task = tasks.get(colConfigX.step)

		if not task:
			##print 'No Task', rowDataX['code'], colConfigX.step
			return self._emptyPlaceholder

		if '_ICON_PIXMAP' not in task \
		   or task['_ICON_STATUS'] != task['status']:
			task['_ICON_STATUS'] = task['status']
			if task['status']:
				task['_ICON_PIXMAP'] = self.STATUS_ICONS.get(task['status']).QPixmap
			else:
				task['_ICON_PIXMAP'] = None

		entry = {
			'value': task,
			'display': str(task),
			'group': 'none',
			#'sort': 'zzzzz',
			'pixmap': task['_ICON_PIXMAP'],
		    'hello':   'afawg3qw35t'}

		return entry

	# NEW SORT
	def sortSetter(self, sortConfig, cellData): # compat  - 3.0 only
		tm = time.time()
		#_DEBUG = {'ID': self._rowSourceData.get('ID'),
		#          'colName': self.colName,
		#          'value': self.value,
		#          'value_display': self.__dict__.get('value_display', '<NOT SET>')}
		if not cellData['value']:
			return 'zzzZZZzzz'
		what = sortConfig.get('taskSort', 'assignees')
		if what=='assignees':
			#what = 'usernames'
			#print self._rowSourceData['code'], cellData['value']['usernames'], '#03kd'
			if cellData['value']['usernames']:
				return cellData['value']['usernames']#[0]['name']
			return 'zzzZZZzzz'

		elif what=='status':
			status = cellData['value']['status']
			if status in ('',None,'wtg'):
				return 'zzzZZZzzz'
			else:
				return '%02d' % config_tasks.STATUSES[status].weight
		else:
			raise KeyError('TaskSummaryCell.get_sort_value(%s)' % what)



		# BUG #37371 Task display options are broken (show_all_tasks etc)
		"""
##		if not TASK_DISPLAY['show_all_tasks']:
##			if not show_time_range and status == 'wtg':
##				if not (TASK_DISPLAY['show_assigned_waiting']\
##						and cell['cockValue']['usernames'])\
##				   or (not TASK_DISPLAY['show_unassigned_waiting']\
##					   and not cell['cockValue']['usernames']):
##					self.drawGrid(painter, option, index)
##					return
##			elif not show_time_range and status == 'omt':
##				if not (TASK_DISPLAY['show_assigned_omit']\
##						and cell['cockValue']['usernames'])\
##				   or (not TASK_DISPLAY['show_unassigned_omit']\
##					   and not cell['cockValue']['usernames']):
##					self.drawGrid(painter, option, index)
##					return




##	def set_task_display_option(self, what):
##		# This doesnt belong here at all if we're supposed to write kosher
##		# object oriented coe. But let's just get it done, m'kay?
##		import qshot.entities.task.page.task_cell as task_cell
##		if what == 'show_all_tasks':
##			task_cell.SHOW_ALL_TASKS = not task_cell.SHOW_ALL_TASKS
##		if what == 'show_assigned_waiting':
##			task_cell.SHOW_ASSIGNED_WAITING = not task_cell.SHOW_ASSIGNED_WAITING
##		if what == 'show_unassigned_waiting':
##			task_cell.SHOW_UNASSIGNED_WAITING = not task_cell.SHOW_UNASSIGNED_WAITING
##		if what == 'show_assigned_omit':
##			task_cell.SHOW_ASSIGNED_OMIT = not task_cell.SHOW_ASSIGNED_OMIT
##		if what == 'show_unassigned_omit':
##			task_cell.SHOW_UNASSIGNED_OMIT = not task_cell.SHOW_UNASSIGNED_OMIT
##		if what == 'show_time_range':
##			task_cell.SHOW_TIME_RANGE = not task_cell.SHOW_TIME_RANGE
##		self.VIEW.model().layoutChanged.emit()
		"""
##def paintTooltip(self, option, index, task):
##	try:
##		r = option.widget.rect
##		pos = option.widget.mapToGlobal(QtCore.QPoint(r.x(), r.y()))
##		QtGui.QToolTip.showText(pos, task, self.parent())
##	except Exception as err:
##		prinxt err

##def set_breakdown_date(rows):
##	import datetime.datetime as dt
##	self.signal_set_task_multiple_values.emit(values)



from qshot import Path
import qshot.ui.icons.qrc
import qshot.gui.info
import qshot.configg.step_status_config as stepstatconf
import qshot.reader2 as read
	# Must put html in separate file, due to bug in WingIde's that makes the app extremely slow at times
import qshot.entities.task.page.ui.task_summary_html as crap

class TaskHtmlTooltip(object):
	#SUMMARY_HTML = {
	_htmlBasic = u'''
	    `table border="0"^
	    `tr^{tdr}{f}Artist: {/f}`/td^`td^ {usernames}`/td^`/tr^
	    `tr^{tdr}{f}Status: {/f}`/td^`td^ {status_icon} {status_name} `/td^`/tr^
	    `tr^{tdr}{f}Status Changed: {/f}`/td^`td^{status_changed_str} `/td^`/tr^
	    `/table^'''

	_htmlSummary = u'''
	    `table border="0"^
	    `tr^{tdr}{f}Artist: {/f}`/td^`td^ {usernames}`/td^`/tr^
	    `tr^{tdr}{f}Status: {/f}`/td^`td^ {status_icon} {status_name} `/td^`/tr^
	    `tr^{tdr}{f}Status Changed: {/f}`/td^`td^{status_changed_str} `/td^`/tr^
	    `!-- xxx --^

	    `tr^{tdr}{f}Bid: {/f}`/td^`td^ {bid_days} days`/td^`/tr^
	    `tr^{tdr}{f}Adjust: {/f}`/td^`td^ {days_adjust} days`/td^`/tr^
	    `tr^{tdr}{f}Worked: {/f}`/td^`td^ {worked} days`/td^`/tr^
	    `tr^{tdr}{f}Remaining: {/f}`/td^`td^ {remaining} days`/td^`/tr^
	    `/table^'''
	## `tr^{tdr}{f}Start Date: {/f}`/td^`td^ {start_date_pretty}`/td^`/tr^
	## `tr^{tdr}{f}Due Date: {/f}`/td^`td^ {due_date_pretty}`/td^`/tr^

	_htmlStatusRow = """
	    `tr^ `!-- 939fje --^
	        `td align=right^
	            `b^{status_name}`/b^ {status_icon}
	        `/td^
	        `td^
	            - {percent}% ({shot_count} {shotsss})
	        `/td^
	    `/tr^"""

	_htmlSomething = """
	    `tr^{tdr}{f}Status Changed: {/f}`/td^`td^{status_changed_str} `/td^`/tr^
	    `tr^{tdr}{f}Days:        {/f}`/td^`td^ {worked}      `/td^`/tr^
	    `tr^{tdr}{f}Actual Days: {/f}`/td^`td^ {actual_days} {/td}`/tr^
	    `tr^{tdr}{f}From:        {/f}`/td^`td^ {start}       `/td^`/tr^
	    `tr^{tdr}{f}To:          {/f}`/td^`td^ {end}         `/td^`/tr^
	    """

	def task_summary(self, task, webpage=False):
		if not task:
			return ''
		if '_metadata' not in task:
			task.update(read._fetch_more_taskdata(task['id']))
		if 'metadata' not in task:
			if task['_metadata']:
				try:
					task['metadata'] = eval(task['_metadata']) # security risk, woohoo
				except:
					print 'EVAL METADATA FAIL'
					print task['_metadata']
					task['metadata'] = None
			else:
				task['metadata'] = None

		data = task.copy()

# task_summary_pretty_date is deprecated, but we don't use dates on tasks anyway
##		if data['start_date']:
##			datestr, icon = prdate.task_summary_pretty_date(data['start_date'], '%b %d')
##			datestr = datestr.replace('\n', '`br^')
##			data['start_date_pretty'] = datestr
##		else:
##			data['start_date_pretty'] = ''
##
##		if data['due_date']:
##			datestr, icon = prdate.task_summary_pretty_date(data['due_date'], '%b %d')
##			datestr = datestr.replace('\n', '`br^')
##			data['due_date_pretty'] = datestr
##		else:
##			data['due_date_pretty'] = ''

		if data['status_changed']:
			#statchanged = prdate.task_summary_pretty_date(data['status_changed'], '%b %d')[0].replace('\n','<br>')
			data['status_changed_str'] = data['status_changed'].strftime('%b %d, %Y')
			if data['status_changed_by']:
				data['status_changed_str'] += '<br>by %s' % data['status_changed_by']
		elif data['status_changed_by']:
			data['status_changed_str'] += data['status_changed_by']
		else:
			data['status_changed_str'] = ''

		# 48471 deprecate Task.duration/duration_str
		data['duration_str'] = data.get('duration_str') or ''
		data.update(qshot.gui.info.TAGS)

		data['status_icon'] = qicons.getStatusIcon(data['status'], webpage)
		data['status_name'] = config_tasks.STATUSES.get(data['status']).name
		#data['updated_by_str'] = data['updated_by_str'].capitalize()

		html = ''

		if data['projectname'] in ('knutsen', 'solan2', 'elias'): # dbconfig for this
			html = self._create_entry(task, data, webpage)
		else:
			# standard tooltip
			# 48471 deprecate Task.duration/duration_str
			if not any([data[x] for x in ('_metadata', 'bid_days')]): # , 'start_date', 'due_date'
				html = self._htmlBasic
				if qshot.DEV:
					html += '`font color=grey^#agg66`/font^'
			else:
				html = self._htmlSummary
				if qshot.DEV:
					html += '`font color=grey^#agg41`/font^'

	##	<tr>{tdr}{f}Last Update: {/f}</td><td> {updated_by_str} / {updated_at}</td></tr>
	##	from qshot.lib.helpers import str_plural
	##	if CONFIG.IS_DEV:
	##		html = html.split('</table>')
	##		html = html[0] + ('<tr>{tdr}{f}Id: {/f}</td><td> {id}</td></tr></table>'
	##		                  '<tr>{tdr}{f}Code: {/f}</td><td> {code}</td></tr></table>')

		status_rows = []
		if not webpage:
			#html = html.replace('Status', data['code'])#.replace('Due Date', 'First Due Date')
	##		if isinstance(data['_metadata'], basestring): data['_metadata'] = task['_metadata'] = eval(task['_metadata'])

			# I *think* this gives us rows per status of finished shots and percentage - believe this is only for sequence page
			if isinstance(data['_metadata'], list)\
			   and len(data['_metadata'])>1:
				for status, shot_count, frames, percent in data['_metadata']:
					status_name = config_tasks.STATUSES.get(status).name
					status_icon = qicons.getStatusIcon(status, webpage)
					shotsss = 'shot' + ('s' if shot_count>1 else '')
					percent = int(percent)

					status_rows.append(crap.TASK_STATUS_ROW.format(**locals()))

		if status_rows:
			statuses = '`table^'+' '.join(status_rows)+'`/table^'
	##		try:
	##			html += statuses + '<table border="0">' + html.split('-->')[1]
	##		except:
	##			#print 'Splitting tooltip html on Solan sequence error'
			html += '`hr>' + statuses

		tooltip = html.format(**data)
		tooltip = tooltip.replace('`','<').replace('^','>')
		if 'qshot-dev' in __file__:
			import cgi
			tooltip =  '%s<pre>%s</pre>' % (tooltip, cgi.escape(tooltip))
		return tooltip

	def _create_entry(self, task, data, webpage=False):
		html = """
			`table border="0"^`!-- e3d2r1 --^
			        %s `b^%s`/b^
			        `tr^`td style="width: 66px" align=right^{f}Artist: {/f}`/td^`td^ {usernames}`/td^`/tr^
			        `tr^`td style="width: 66px" align=right^{f}Status: {/f}`/td^`td^ {status_icon} {status_name} `/td^`/tr^
		""" % (stepstatconf.get_step_icon(task['step']), task['code'])
		if task.get('asset_id') and data['projectname'] in ('knutsen', 'solan2',): # dbconfig
			# no fancy Tripletex summary stuff on assets
			return html

		entry = data['metadata']
		if entry is None:
			import qshot.sql.helpers as sqh
			data2 = sqh.execute('SELECT _metadata FROM Task WHERE id=%i' % task['id'])
			if data2[0]['_metadata']:
				entry = data['_metadata'] = eval(data2[0]['_metadata'])
			else:
				entry = data['_metadata'] = -1

		if entry is not None:
			if isinstance(entry, int):
				# ADD ROLLBAR WARNING
				return ''
			if not isinstance(entry, list) and entry not in (None,-1):
				if not entry.get('summary'):
					return ''
				# additional scheduling data - only on some shits
				entry = entry.copy()

				entry['worked']         = task['worked']
				entry['status_changed_str'] = self.prettydate(task['status_changed'])
				if task['status_changed_by']:
					entry['status_changed_str'] += '<br>by %s' % task['status_changed_by']

				if 'days' in entry: # maybe not on assets?
					entry['actual_days'] = len(entry['days'])
					entry['start']       = self.prettydate(entry['days'][0]['date'])
					entry['end']         = self.prettydate(entry['days'][-1]['date'])
				else:
					entry['actual_days'] = entry['start'] = entry['end'] = ''
				entry.update(qshot.gui.info.TAGS)

				html += self._htmlSomething.format(**entry)

				if len(entry['summary'])>1:
					html += '`tr^{tdr}{f}All Artists:{/f}`/td^`td^'
					for summ in entry['summary']:
						html += '{user} ({days} days)`br^'.format(**summ)
		if 'qshot-dev' in __file__:
			html += '`font color=grey^#eff2t`/font^'
		html += '`/table^'
		return html


	def prettydate(self, text):
		if isinstance(text, dt.date):
			# Python is stupid: date ha no `to datetime` method
			text = dt.datetime.combine(text, dt.datetime.min.time())
			return text.strftime('%b %d, %Y')
		if isinstance(text, dt.datetime):
			return text.strftime('%b %d, %Y')
		elif text:
			date = dt.datetime.strptime(text, '%Y-%m-%d')
			return date.strftime('%b %d, %Y')
		return ''

	def write_html(self, projectname, steps):
		from qshot.sql.model import Task
		all_tasks = Task.find(Task.sequence_id!=None,
				              Task.projectname==projectname)
		all_tasks = [t.extract() for t in all_tasks]
		tasks = {}
		for t in all_tasks:
			if 'cache_anim' in t['code']:
				seq,step = t['code'].split('_')[0], 'cache_anim'
			else:
				try:
					seq,step = t['code'].split('_')
				except:
					seq,step = t['code'].split('_')[0], '???'


			tasks.setdefault(seq, {})
			tasks[seq][step] = t

		HTML = [crap.TASK_HOOOOOBA]

		for seq in sorted(tasks.keys()):
			HTML.append('<tr>')
			for step in steps:
				task = tasks[seq].get(step)
				HTML.append('<td valign=top style="border: 1px solid rgb(188,188,188); padding:2px">')
				if task:
					HTML.append(task_summary(task, True))
				HTML.append('</td>')
			HTML.append('</tr>')
		HTML.append('</table>')

		HTML = '\n'.join(HTML)
		HTML = HTML.replace('`','<').replace('^','>')
		Path(r'c:\qvisten_pipeline\task_summary_%s.html'%projectname).write(HTML)

##if __name__=='__main__':
##	write_html('elias', ('layout','block','anim','sim','light','comp'))
##	#write_html('solan2',  ('shoot','cleanup','vfx','comp'))