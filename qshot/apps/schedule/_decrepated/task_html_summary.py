#!/usr/bin/python
# -*- coding: utf-8-*-
import datetime
import datetime as dt
from qshot.qt import QtGui
if __name__=='__main__':
	app = QtGui.QApplication([])

from qshot import Path
import qshot.ui.icons.qrc
import qshot.icons2 as qicons
import qshot.entities.prettydate as prdate
import qshot.qgrid.delegates_scratch as delegates_scratch
import qshot.configg.step_status_config as stepstatconf
from qshot.config_tasks import STATUSES, STEPS3
import qshot.apps.schedule._crap as crap # Must put html in separate file, due to bug in WingIde's debugger
import qshot.reader2 as read

def task_summary(task, webpage=False):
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

	if data['start_date']:
		datestr, icon = prdate.task_cell_pretty_date1(data['start_date'], '%b %d')
		datestr = datestr.replace('\n', '`br^')
		data['start_date_pretty'] = datestr
	else:
		data['start_date_pretty'] = ''

	if data['due_date']:
		datestr, icon = prdate.task_cell_pretty_date1(data['due_date'], '%b %d')
		datestr = datestr.replace('\n', '`br^')
		data['due_date_pretty'] = datestr
	else:
		data['due_date_pretty'] = ''

	if data['status_changed']:
		#statchanged = prdate.task_cell_pretty_date1(data['status_changed'], '%b %d')[0].replace('\n','<br>')
		data['status_changed_str'] = data['status_changed'].strftime('%b %d, %Y')
		if data['status_changed_by']:
			data['status_changed_str'] += '<br>by %s' % data['status_changed_by']
	elif data['status_changed_by']:
			data['status_changed_str'] += data['status_changed_by']
	else:
		data['status_changed_str'] = ''

	# 48471 deprecate Task.duration/duration_str
	data['duration_str'] = data.get('duration_str') or ''
	data.update(delegates_scratch.TAGS)

	data['status_icon'] = qicons.getStatusIcon(data['status'], webpage)
	data['status_name'] = STATUSES.get(data['status']).name
	#data['updated_by_str'] = data['updated_by_str'].capitalize()

	html = ''

	if data['projectname'] in ('knutsen', 'solan2', 'elias'): # dbconfig for this
		html = _create_entry(task, data, delegates_scratch, webpage)
	else:
		# standard tooltip
		if not any([data[x] for x in ('_metadata','duration','bid_days','start_date','due_date')]):
			html = crap.TASK_SUMMARY_BASIC
			if 'qshot-dev' in __file__:
				html += '`font color=grey^#agg66`/font^'
		else:
			html = crap.TASK_SUMMARY
			if 'qshot-dev' in __file__:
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
				status_name = STATUSES.get(status).name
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
	return tooltip


def _create_entry(task, data, delegates_scratch, webpage=False):

	def pretty_datex(text):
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
			entry['status_changed_str'] = pretty_datex(task['status_changed'])
			if task['status_changed_by']:
				entry['status_changed_str'] += '<br>by %s' % task['status_changed_by']

			if 'days' in entry: # maybe not on assets?
				entry['actual_days'] = len(entry['days'])
				entry['start']       = pretty_datex(entry['days'][0]['date'])
				entry['end']         = pretty_datex(entry['days'][-1]['date'])
			else:
				entry['actual_days'] = entry['start'] = entry['end'] = ''
			entry.update(delegates_scratch.TAGS)

			html += crap.TASK_OINKA_BOINKA.format(**entry)

			if len(entry['summary'])>1:
				html += '`tr^{tdr}{f}All Artists:{/f}`/td^`td^'
				for summ in entry['summary']:
					html += '{user} ({days} days)`br^'.format(**summ)
	if 'qshot-dev' in __file__:
		html += '`font color=grey^#eff2t`/font^'
	html += '`/table^'
	return html


def write_html(projectname, steps):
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



if __name__=='__main__':
	write_html('elias', ('layout','block','anim','sim','light','comp'))
	#write_html('solan2',  ('shoot','cleanup','vfx','comp'))
