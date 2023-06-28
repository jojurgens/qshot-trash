from __future__ import print_function, division
import datetime as dt
import time
import pprint

import qshot
from qshot import qgrid
from qshot import constants as c
import qshot.icons2 as qicons
import qshot.gui.info
import qshot.config.tasks.step_status_config as stepstatconf
import qshot.reader2 as read
import qshot.gui.readers.task as reader_tasks
import qshot.config.tasks as config_tasks
import qshot.lib.timedate as timedate
from qshot.sql.helpers import json_decode
from qshot.entities.task.page.task_summary_delegate import TaskSummaryDelegate

from qshot import loggers

_THIS_WEEK = timedate.get_days_in_week()
_NEXT_WEEK = timedate.get_days_in_week(offset=1)
_TODAY = dt.datetime.now()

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
		_DEBUG = {'ID': self._rowSourceData.gets('ID'),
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


class TaskSummaryColumn(qgrid.columns.Column):
	def __init__(self, step, **kwargs):
		import qshot.entities.task.page.task_menu as task_menu
		self._defaults = {
			'datatype': 'task',
			'editable': False,
			'cellDelegateClass': TaskSummaryDelegate,
			'cellContextMenu': task_menu.TaskSummaryMenu,
			'showMenuOnDoubleClick': True
		}
		kwargs.pop('width',None)
		if not hasattr(step, 'code'):
			step = qshot.config.tasks.step.get_steps_all().get(step)
		super(TaskSummaryColumn, self).__init__(
		    code = 'task:'+step.code,
		    name = 'task:'+step.code,
		    nicename = step.name,
		    step = step.code,
		    hidden = kwargs.pop('hidden', step.substep),
		    columnGroup = ['Tasks','SubTasks'][step.substep],
		    width = [60,30][step.substep],
		    htmlHeaders = {
		        'enabled': True,
		        'wordwrap': self.headerWordWrap,
		        'highlight': True
		    },
		    **kwargs
		)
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
		if qshot.DEBUGMODE:
			import qshot._timing as qtime
			tip += '<br>Built tooltip in {0:.2f} seconds<br>'.format(time.time()-tm)
			if qtime.OPTIONS['tx-task_summary']:
				table = qtime._print_table('Timing:', do_print=False,
				                           data=qtime.MAIN_TIMING['tx-task_summary'])
				tip += '<pre>%s</pre>' % table
		return tip

	def headerWordWrap(self, name, rect):
		if name=='Assetsim':
			return 'Asset<br>Sim' if rect.width()<70 else name
		if name=='Cache_anim':
			return 'Cache<br>Anim' if rect.width()<80 else 'Cache Anim'
		if '_' in name and rect.width()<80:
			return name.replace('_', '<br>')
		return name

	def dataSetter(self, item, rowObjectX, colConfigX, rowDataX): # compat  - 3.0 only
		taskcol = qshot.RELX+'tasks'
		if (taskcol not in rowDataX
		   or rowDataX[taskcol] in (None, 'deferred_load')):
			return self._emptyPlaceholder

		tasks = dict((x['step'], x) for x in rowDataX[taskcol])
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
	    <table border="0">
	    <tr>{tdr}{f}Artist: {/f}</td><td> {usernames}</td></tr>
	    <tr>{tdr}{f}Status: {/f}</td><td> {status_icon} {status_name} </td></tr>
	    <tr>{tdr}{f}Status Changed: {/f}</td><td>{status_changed_str} </td></tr>
	    </table>'''

	_htmlSummary = u'''
	    <table border="0">
	    <tr>{tdr}{f}Artist: {/f}</td><td> {usernames}</td></tr>
	    <tr>{tdr}{f}Status: {/f}</td><td> {status_icon} {status_name} </td></tr>
	    <tr>{tdr}{f}Status Changed: {/f}</td><td>{status_changed_str}</td></tr>
	    <tr>{tdr}{f}Bid: {/f}</td><td> {bid_days:.1f} days</td></tr>
	    <tr>{tdr}{f}Adjust: {/f}</td><td> {days_adjust:.1f} days</td></tr>
	    <tr>{tdr}{f}Worked: {/f}</td><td> {worked_total_days:.1f} days</td></tr>
	    <tr>{tdr}{f}Remaining: {/f}</td><td> {remain_total_days:.1f} days</td></tr>'''
	##if qshot.DEBUGMODE:
	##	_htmlSummary += """
	##	<tr><td><td>
	##	<tr>{tdr}{f}worked1_hours: {/f}</td><td> {worked1_hours:.1f}</td></tr>
	##	<tr>{tdr}{f}worked1_days: {/f}</td><td> {worked1_days:.1f} </td></tr>
	##	<tr>{tdr}{f}worked2_hours: {/f}</td><td> {worked2_hours:.1f}</td></tr>
	##	<tr>{tdr}{f}worked2_days: {/f}</td><td> {worked2_days:.1f} </td></tr>
	##	<tr>{tdr}{f}worked_total_hours: {/f}</td><td> {worked_total_hours:.1f} </td></tr>
	##	<tr>{tdr}{f}worked_total_days: {/f}</td><td> {worked_total_days:.1f} </td></tr>
	##	<tr>{tdr}</td> <td></td></tr>
	##	<tr>{tdr}{f}remain2_hours: {/f}</td><td> {remain_total_hours:.1f} </td></tr>
	##	<tr>{tdr}{f}remain2_days: {/f}</td><td> {remain_total_days:.1f} </td></tr>
	##	</table>"""
	## <tr>{tdr}{f}Start Date: {/f}</td><td> {start_date_pretty}</td></tr>
	## <tr>{tdr}{f}Due Date: {/f}</td><td> {due_date_pretty}</td></tr>
	# Some extra debug stuff while switching to QClock

	_htmlStatusRow = """
	    <tr> <!-- 939fje -->
	        <td align=right>
	            <b>{status_name}</b> {status_icon}
	        </td>
	        <td>
	            - {percent}% ({shot_count} {shotsss})
	        </td>
	    </tr>"""

	def task_summary(self, task, webpage=False):
		if not task:
			return ''
		if '_metadata' not in task: # Task._metadata
			# Fetch more data from db. SInce tis only happems when user hovers a
			# cell, it won't add much overhead
			some_more_stuff = reader_tasks._fetch_more_taskdata(task['id'])
			task.update(some_more_stuff)

		if 'metadata' not in task:
			task['metadata'] = json_decode(task['_metadata'])  # Task._metadata

		# `data` will contain a copy of all task data, as well as other stuff that we'll use
		# when formatting the html templates
		data = task.copy()
		metadata = task['metadata']
		for k in ('bid_days', 'days_adjust', c.TASK_WORKED, c.TASK_OLDREMAIN):
			if data[k] is None:
				data[k] = 0

		data['status_icon'] = qicons.getStatusIcon(data['status'], webpage)
		data['status_name'] = config_tasks.STATUSES.get(data['status']).name

		if data['status_changed']:
			##statchanged = prdate.task_summary_pretty_date(data['status_changed'], '%b %d')[0].replace('\n','<br>')
			if (_TODAY - data['status_changed']).days < 7:
				formatting = '%A, %b %d, %H:%M'
			elif data['status_changed'].year == _TODAY.year:
				formatting = '%b %d'
			else:
				formatting = '%b %d, %Y - %H:%M'
			data['status_changed_str'] = '%s' % data['status_changed'].strftime(formatting)
			if data['status_changed_by']:
				data['status_changed_str'] += '<br>by %s' % data['status_changed_by']

		elif data['status_changed_by']:
			data['status_changed_str'] += data['status_changed_by']
		else:
			data['status_changed_str'] = ''

		if not task['metadata']: # , 'start_date', 'due_date'
			# Use only basic tooltip template, sine we don't have any metadata to inject
			html = self._htmlBasic
		else:
			html = self._htmlSummary
			# Show combined work per artist. Need to combine Tripletex and Qclock here
			##if 'summary' in metadata:
			##	if len(metadata['summary'])>1:
			##		html += '<tr>{tdr}{f}All Artists:{/f}</td><td>'
			##		for entry in metadata['summary']:
			##			html += '{user} ({days:.1f} days)<br>'.format(**entry)
            ##
		if 'dev' in __file__.lower():
			if task['metadata']:
				if 'days' in task['metadata']:# and qshot.DEV:
					html += '</table><br><br><b>Tripletex entries:</b> (debug)<br>'
					for d in task['metadata']['days']:
						html += '{date}, {user}: {hours:.1f} hr<br>'.format(**d)

			if task.get('timelogs'):
				html += '<br><b>Qclock entries:</b> (debug)<br>'
				for d in task['timelogs']:
					d['commentstr'] = ' - %s' % d['comment'] if d['comment'] else ''
					d['hours'] = d['hours'] or 0.0
					html += '{date}, {username}: {hours:.1f} hr{commentstr}<br>'.format(**d)

			if task.get('worked2_days') and task[c.TASK_OLDWORKED]:
				# Show QCLock and Tripletex total when we have both
				html += '<tr>{tdr}{f}QClock days: {/f}</td><td>{worked2_days:.1f} </td></tr>'
				if task.get(c.TASK_OLDWORKED):
					html += '<tr>{tdr}{f}Tripletex days: {/f}</td><td>{%s:.1f} </td></tr>' % c.TASK_OLDWORKED

		status_rows = []
		if not webpage:
			# I *think* this gives us rows per status of finished shots and
			# percentage - believe this is only for sequence page
			if isinstance(data['metadata'], list)\
			   and len(data['metadata']) > 1: # Task._metadata
				for status, shot_count, frames, percent in data['metadata']: # Task._metadata
					status_name = config_tasks.STATUSES.get(status).name
					status_icon = qicons.getStatusIcon(status, webpage)
					shotsss = 'shot' + ('s' if shot_count>1 else '')
					percent = int(percent)
					status_rows.append(self._htmlStatusRow.format(**locals()))

		if status_rows:
			statuses = '<table>'+' '.join(status_rows)+'</table>'
			html += '<hr>' + statuses

		data.update(qshot.gui.info.TAGS) # html hack
		tooltip = html.format(**data)
		tooltip = tooltip.replace('.0 ', ' ')
		return tooltip