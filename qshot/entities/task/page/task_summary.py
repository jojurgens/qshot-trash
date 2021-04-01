from __future__ import print_function
import datetime as dt
import time
import qshot
import pprint
import qshot.icons2 as qicons
import qshot.gui.info
import qshot.config.tasks.step_status_config as stepstatconf
import qshot.reader2 as read
import qshot.config.tasks as config_tasks
import qshot.lib.timedate as timedate
import qshot.qgrid2.columns as qgrid_columns
from task_summary_delegate import TaskSummaryDelegate

import qshot.loggers2
_LOGNAME = qshot.loggers2.getLogName(__file__)

_THIS_WEEK = timedate.get_days_in_week()
_NEXT_WEEK = timedate.get_days_in_week(offset=1)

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

def is_this_week(date):
	if not date:
		return False
	try:
		return date >= _THIS_WEEK[0] and date <= _THIS_WEEK[1]
	except:
		# TASK DATETIME SCHEMA
		return (date >= dt.datetime.combine(_THIS_WEEK[0], dt.datetime.min.time())\
				and date <= dt.datetime.combine(_THIS_WEEK[1], dt.datetime.min.time()))

if 1:

	def __getSortValue2019(self, what, default=''):
		_DEBUG = {'ID': self._rowSourceData.get('ID'),
				  'colName': self.colName,
				  'value': self.value,
				  'value_display': self.__dict__.get('value_display', '<NOT SET>')}
		if not self.dateValue:
			return default

		if what=='assignees':
			what = 'usernames'
			print(self._rowSourceData['code'], self.dateValue['usernames'], '#03kd')
			if self.dateValue['usernames']:
				return self.dateValue['usernames']#[0]['name']
			return default

		elif what=='status':
			# 2.6.4
			status = self.value['status']
			if status in ('',None,'wtg'):
				return default
			else:
				return '%02d' % config_tasks.STATUSES[status].weight
		else:
			raise KeyError('TaskSummaryCell.get_sort_value(%s)' % what)


class TaskSummaryColumn(qgrid_columns.Column):
	def __init__(self, step, **kwargs):
		import task_menu
		self._defaults = {
			'datatype': 'task',
			'editable': False,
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
		tm = time.time()
		tip = self._html.task_summary(cellDataX['value'])

		# Add delegate timing info to tooltip when debugging
		if qshot.DEV:
			import qshot._timing as qtime
			tip += '<br>Built tooltip in {0:.2f} seconds<br>'.format(time.time()-tm)
			if qtime.OPTIONS['tx-task_summary']:
				table = qtime._print_table('Timing:', do_print=False,
				                           data=qtime.MAIN_TIMING['tx-task_summary'])
				tip += '<pre>%s</pre>' % table
		return tip

	def dataSetter(self, item, rowObjectX, colConfigX, rowDataX): # compat  - 3.0 only
		if '_tasks' not in rowDataX\
		   or not rowDataX['_tasks']:
			return self._emptyPlaceholder

		tasks = dict((x['step'],x) for x in rowDataX['_tasks'])
		task = tasks.get(colConfigX.step)

		if not task:
			return self._emptyPlaceholder

		if '_ICON_PIXMAP' not in task \
		   or task['_ICON_STATUS'] != task['status']:
			task['_ICON_STATUS'] = task['status']
			task['_ICON_PIXMAP'] = None
			if task['status']:
				taskIcon = self.STATUS_ICONS.get(task['status'])
				if taskIcon:
					task['_ICON_PIXMAP'] = taskIcon.QPixmap
		entry = {
			'value': task,
			'display': str(task),
			'group': 'none',
			'pixmap': task['_ICON_PIXMAP'],
		    'hello':   'afawg3qw35t'}

		return entry

	def sortSetter(self, cellDataX):
		tm = time.time()
		if not cellDataX['value']:
			return 'zzzZZZzzz'
		what = getattr(self, '_sortTaskColumnHack', 'usernames')

		if what=='usernames':
			if cellDataX['value']['usernames']:
				return cellDataX['value']['usernames']#[0]['name']
			return 'zzzZZZzzz'

		elif what=='status':
			status = cellDataX['value']['status']
			if status in ('', None, 'wtg'):
				return 'zzzZZZzzz'
			else:
				return '%02d' % config_tasks.STATUSES[status].weight
		else:
			raise KeyError('TaskSummaryCell.get_sort_value(%s)' % what)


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

	    `tr^{tdr}{f}Bid: {/f}`/td^`td^ {bid_days:.1f} days`/td^`/tr^
	    `tr^{tdr}{f}Adjust: {/f}`/td^`td^ {days_adjust:.1f} days`/td^`/tr^
	    `tr^{tdr}{f}Worked: {/f}`/td^`td^ {worked:.1f} days`/td^`/tr^
	    `tr^{tdr}{f}Remaining: {/f}`/td^`td^ {remaining:.1f} days`/td^`/tr^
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
	    `tr^{tdr}{f}Days:        {/f}`/td^`td^ {worked:.1f}      `/td^`/tr^
	    `tr^{tdr}{f}Actual Days: {/f}`/td^`td^ {actual_days:.1f} {/td}`/tr^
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
					task['metadata'] = None
					# report_error here
			else:
				task['metadata'] = None

		data = task.copy()
		metadata = task['metadata']
		data.update(qshot.gui.info.TAGS)
		for k in ('bid_days', 'days_adjust', 'worked', 'remaining'):
			if data[k] is None:
				data[k] = 0

		data['status_icon'] = qicons.getStatusIcon(data['status'], webpage)
		data['status_name'] = config_tasks.STATUSES.get(data['status']).name

		html = ''
		if data['status_changed']:
			##statchanged = prdate.task_summary_pretty_date(data['status_changed'], '%b %d')[0].replace('\n','<br>')
			if data['status_changed'].year==2019: # dont forget to fix this!
				formatting = '%b %d, %H:%M'
			else:
				formatting = '%b %d, %Y - %H:%M'
			# @timeago-mess
			#data['status_changed_str'] = '%s (%s)' % (data['status_changed'].strftime(formatting),
			#                                          timedate.time_ago(data['status_changed']))
			data['status_changed_str'] = '%s' % data['status_changed'].strftime(formatting)
			if data['status_changed_by']:
				data['status_changed_str'] += '<br>by %s' % data['status_changed_by']

		elif data['status_changed_by']:
			data['status_changed_str'] += data['status_changed_by']
		else:
			data['status_changed_str'] = ''

		if not metadata: # , 'start_date', 'due_date'
			# Basic tooltip
			html = self._htmlBasic
		else:
			html = self._htmlSummary
			if 'summary' in metadata:
				if len(metadata['summary'])>1:
					html += '`tr^{tdr}{f}All Artists:{/f}`/td^`td^'
					for entry in metadata['summary']:
						html += '{user} ({days:.1f} days)`br^'.format(**entry)
			if 'days' in metadata:# and qshot.DEV:
				html += '</table><br><br><b>Tripletex entries:</b><br>'
				for d in metadata['days']:
					html += '{date}, {user}: {hours:.1f} hr<br>'.format(**d)
		if qshot.DEBUGMODE:
			html += '`font color=grey^#akk71` id: %s/font^' % task['id']

		status_rows = []
		if not webpage:
			# I *think* this gives us rows per status of finished shots and
			# percentage - believe this is only for sequence page
			if isinstance(data['_metadata'], list)\
			   and len(data['_metadata'])>1:
				for status, shot_count, frames, percent in data['_metadata']:
					status_name = config_tasks.STATUSES.get(status).name
					status_icon = qicons.getStatusIcon(status, webpage)
					shotsss = 'shot' + ('s' if shot_count>1 else '')
					percent = int(percent)
					status_rows.append(self._htmlStatusRow.format(**locals()))

		if status_rows:
			statuses = '`table^'+' '.join(status_rows)+'`/table^'
			html += '`hr>' + statuses

		tooltip = html.format(**data)
		tooltip = tooltip.replace('`','<').replace('^','>')
		tooltip = tooltip.replace('.0 ', ' ')
		##if qshot.DEV:
		##	import cgi
		##	tooltip =  '%s<pre>%s</pre>' % (tooltip, cgi.escape(tooltip))
		return tooltip

	def _prettydate(self, text):
		if isinstance(text, dt.date):
			# Python is stupid: date has no `to datetime` method
			text = dt.datetime.combine(text, dt.datetime.min.time())
			return text.strftime('%b %d, %Y')
		if isinstance(text, dt.datetime):
			return text.strftime('%b %d, %Y')
		elif text:
			date = dt.datetime.strptime(text, '%Y-%m-%d')
			return date.strftime('%b %d, %Y')
		return ''