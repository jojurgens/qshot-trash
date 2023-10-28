from __future__ import print_function, division
import datetime as dt
import time
import pprint

import qshot
from qshot import qgrid
from qshot import constants as c
import qshot.icons2 as qicons
import qshot.gui.info
import qshot.gui.readers.task as reader_tasks
import qshot.config.tasks as config_tasks
import qshot.lib.timedate as timedate
from qshot.sql.helpers import json_decode
from qshot.entities.task.page.task_summary_delegate import TaskSummaryDelegate


_THIS_WEEK = timedate.get_days_in_week()
_NEXT_WEEK = timedate.get_days_in_week(offset=1)

_TODAY_DATETIME = dt.datetime.now()
_TODAY_DATE     = dt.date.today()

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

if 1:

	def __getSortValue2019(self, what, default=''):
		# type: (str, str) -> str
		_DEBUG = {
			'ID': self._rowSourceData.gets('ID'),
			  'colName': self.colName,
			  'value': self.value,
			  'value_display': self.__dict__.get('value_display', '<NOT SET>')
		} # type: ignore

		if not self.dateValue:
			return default

		if what=='assignees':
			what = 'usernames'
			print(self._rowSourceData['code'], self.dateValue['usernames'], '#03kd')
			if self.dateValue['usernames']:
				return self.dateValue['usernames']#[0]['name']
			return default

		elif what=='status':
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

		self._html = TaskHtmlTooltip()

	def toolTipSetter2019(self, item, colConfigX, rowDataX, cellDataX):
		# type: (qgrid.TreeItem, qgrid.Column, dict, dict) -> str
		tm = time.time()
		tip = self._html.task_summary(cellDataX['value'])

		# Add delegate timing info to tooltip when debugging
		tm = time.time() - tm
		if tm > 0.3:
			import qshot.core._timing as qtime
			tip += '</b><i>Built tooltip in {0:.2f} seconds</i><br>'.format(tm)
			if qtime.OPTIONS['tx-task_summary']:
				table = qtime._print_table(
					'Timing:', do_print=False, data=qtime.MAIN_TIMING['tx-task_summary']
				)
				tip += '<pre>%s</pre>' % table
		return tip

	def headerWordWrap(self, name, rect):
		# type: (str, QtCore.QRect) -> str
		if name=='Assetsim':
			return 'Asset<br>Sim' if rect.width()<70 else name
		if name=='Cache_anim':
			return 'Cache<br>Anim' if rect.width()<80 else 'Cache Anim'
		if '_' in name and rect.width()<80:
			return name.replace('_', '<br>')
		return name

	def dataSetter(self, item, rowObjectX, colConfigX, rowDataX): # compat  - 3.0 only
		# type: (qgrid.TreeItem, qgrid.RowDataX, qgrid.Column, dict) -> dict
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
				taskIcon = config_tasks.STATUSES._icons.get(task['status'])
				if taskIcon:
					task['_ICON_PIXMAP'] = taskIcon.QPixmap
		entry = {
			'value': task,
			'display': str(task),
			'group': 'none',
			'pixmap': task['_ICON_PIXMAP'],
		    'hello':   'afawg3qw35t'
		}
		return entry

	def sortSetter(self, cellDataX):
		# type: (dict) -> str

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
	    <tr>{tdr}{f}Status<br>changed: {/f}</td><td>{status_changed_str} </td></tr>
	    </table>'''

	_htmlSummary = u'''
	    <table border="0">
	    <tr>{tdr}{f}Artist:           {/f}</td><td></td><td> {usernames}</td></tr>
	    <tr>{tdr}{f}Status:           {/f}</td><td></td><td> {status_icon} {status_name} </td></tr>
	    <tr>{tdr}{f}Status<br>changed:{/f}</td><td></td><td>{status_changed_str}         </td></tr>
	    <tr>{tdr}{f}                  {/f}</td><td></td><td>                             </td></tr>
	    <tr>{tdr}{f}Bid:              {/f}</td><td></td><td> {bid_days:.1f} days         </td></tr>
	    <tr>{tdr}{f}Adjust:           {/f}</td><td></td><td> {days_adjust:.1f} days      </td></tr>
	    <tr>{tdr}{f}Worked:           {/f}</td><td></td><td> {worked_total_days:.1f} days</td></tr>
	    <tr>{tdr}{f}Remaining:        {/f}</td><td></td><td> {remain_total_days:.1f} days</td></tr>'''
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
	            - ({shot_count} {shotsss})
	        </td>
	    </tr>""" # {percent}%
	def task_summary(self, task, webpage=False):
		# type: (dict, bool) -> str
		if not task:
			return ''
		if '_metadata' not in task: # Task._metadata
			# Fetch more data from db. Since this only happems when user
			# hovers a cell, it won't add much overhead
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
			# Show date and user for task status changed
			##statchanged = prdate.task_summary_pretty_date(data['status_changed'], '%b %d')[0].replace('\n','<br>')
			if (_TODAY_DATETIME - data['status_changed']).days < 7:
				# Show time if status changed within the last week
				formatting = '%A, %b %d, %H:%M'
			elif data['status_changed'].year == _TODAY_DATETIME.year:
				# Skip year if status changed within the current year
				formatting = '%b %d'
			else:
				# Show year if status changed before the current year
				formatting = '%b %d, %Y - %H:%M'

			data['status_changed_str'] = '%s' % data['status_changed'].strftime(formatting)
			if data['status_changed_by']:
				data['status_changed_str'] += '<br>by %s' % data['status_changed_by']

		elif data['status_changed_by']:
			data['status_changed_str'] += data['status_changed_by']
		else:
			data['status_changed_str'] = ''


		if not task['metadata']:
			# Use only basic tooltip template, sine we don't have any metadata to inject
			html = '<b>%s</b>%s' % (data['code'], self._htmlBasic)
		else:
			html = '<b>%s</b>%s' % (data['code'], self._htmlSummary)

			## Show combined work per artist. Need to combine Tripletex and Qclock here
			#if 'summary' in metadata:
			#	if len(metadata['summary'])>1:
			#		html += '<tr>{tdr}{f}All Artists:{/f}</td><td>'
			#		for entry in metadata['summary']:
			#			html += '{user} ({days:.1f} days)<br>'.format(**entry)
		html += '</table>'


		if task.get('timelogs'):
			html += '<hr><b>Work:</b><br>'
			html += '<br>'.join(work_summary(task['timelogs']))
			#for d in [t for t in task['timelogs'] if t['hours']][-5:]:
			#	#d['commentstr'] = ' - %s' % d['comment'] if d['comment'] else ''
			#	#d['hours'] = d['hours'] or 0.0
			#	#html += '{datestr}, {username}: {hours:.1f} hr{commentstr}<br>'.format(
			#	#	datestr=self._date_format(d['date']), **d
			#	#)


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
					try:
						percent = round(percent, 1) # has wrongness
					except TypeError:
						percent = 0
					status_rows.append(self._htmlStatusRow.format(**locals()))

		if status_rows:
			html += '<hr><b>Sequence Status:'
			statuses = '<table>'+' '.join(status_rows)+'</table>'
			html += statuses

		# ..............................................................................

		# Add versions - rough fix, gonna cleanup:
		if task.get('shot_id'):
			from qshot.api import find
			versions = find(
				'Version', [
					['shot_id', 'is', task['shot_id']],
					['step', 'is', task['step']]
					], map_entity=False
			)

			if versions:
				versions = sorted(versions, key=lambda v: v['newest'], reverse=True)
				html += '<hr>'
				html += '<b>Latest versions:</b>'
				html += '<table>'
				for v in versions[:2]:
					status_icon = qicons.getStatusIcon(v['status'])
					html += (
						'<tr><td>{status_icon}</td><td><b>{date}:</b> {code}</td></tr>'
						.format(
							status_icon = qicons.getStatusIcon(v['status']),
							code = v['code'], #.replace(v['shotname']+'_v', ''),
							date = self._date_format(v['newest'])
						)
					)

		# ..............................................................................

		data.update(qshot.gui.info.TAGS) # html hack
		tooltip = html.format(**data)
		tooltip = tooltip.replace('.0 ', ' ')
		return tooltip

	def _date_format(self, date):
		if not date:
			return '?'
		if isinstance(date, dt.datetime):
			date = date.date()
		if (_TODAY_DATE - date).days < 7:
			# Show time if status changed within the last week
			formatting = '%A, %b %d, %H:%M'
		elif date.year == _TODAY_DATE.year:
			# Skip year if status changed within the current year
			formatting = '%b %d'
		else:
			# Show year if status changed before the current year
			formatting = '%b %d, %Y - %H:%M'

		return date.strftime(formatting)

def work_summary(timelogs):
	from collections import defaultdict
##	from datetime import timedelta

##	data_list = [
##		# Your list here
##	]
##
	summary = defaultdict(lambda: {'days': 0, 'dates': []})

	for entry in timelogs:
		if entry['hours']:
			username = entry['username']
			hours = entry['hours']
			date = entry['date']
			summary[username]['days'] += hours / 7.5
			summary[username]['dates'].append(date)

	result = []
	for username, info in summary.items():
		total_days = round(info['days'], 2)
		dates = sorted(info['dates'])
		start_date = dates[0].strftime("%b %d")
		end_date = dates[-1].strftime("%b %d")
		result.append(
			"{} - {:.1f} days, {}-{}".format(username, total_days, start_date, end_date)
		)
	return result
