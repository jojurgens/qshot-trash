#!/usr/bin/python
# -*- coding: utf-8-*-
import datetime as dt
import qshot
import qshot.ui.icons.qrc
import qshot.icons2 as qicons
import qshot.entities.prettydate as prdate
from qshot.config_tasks import STATUSES, STEPS3
import qshot.reader2 as read
if qshot.QGRID1:
	import qshot.qgrid.delegates_scratch as delegates_scratch
else:
	import qshot.qgrid2.delegates_scratch as delegates_scratch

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
		datestr = datestr.replace('\n', '<br>')
		data['start_date_pretty'] = datestr
	else:
		data['start_date_pretty'] = ''

	if data['due_date']:
		datestr, icon = prdate.task_cell_pretty_date1(data['due_date'], '%b %d')
		datestr = datestr.replace('\n', '<br>')
		data['due_date_pretty'] = datestr
	else:
		data['due_date_pretty'] = ''

	data['duration_str'] = data['duration_str'] or ''
	data.update(delegates_scratch.TAGS)

	data['status_icon'] = qicons.getStatusIcon(data['status'], webpage)
	data['status_name'] = STATUSES.get(data['status']).name
	#data['updated_by_str'] = data['updated_by_str'].capitalize()

	html = ''

	if data['projectname'] in ('knutsen', 'solan2', 'elias'): # dbconfig for this
		html = _create_entry(task, data, delegates_scratch, webpage)
	else:
		# standard tooltip
		html = u'''
			<table border="0">
			<tr>{tdr}{f}Status: {/f}</td><td> {status_icon} {status_name} </td></tr>
			<!-- xxx -->
			<tr>{tdr}{f}Artist: {/f}</td><td> {usernames}</td></tr>
			<tr>{tdr}{f}Start Date: {/f}</td><td> {start_date_pretty}</td></tr>
			<tr>{tdr}{f}Due Date: {/f}</td><td> {due_date_pretty}</td></tr>
			<tr>{tdr}{f}Duration: {/f}</td><td> {duration} days{/td}</tr>
			<tr>{tdr}{f}Bid Days: {/f}</td><td> {bid_days}</td></tr>
			</table>'''

##	<tr>{tdr}{f}Last Update: {/f}</td><td> {updated_by_str} / {updated_at}</td></tr>
##	from qshot.lib.helpers import str_plural
##	if CONFIG.IS_DEV:
##		html = html.split('</table>')
##		html = html[0] + ('<tr>{tdr}{f}Id: {/f}</td><td> {id}</td></tr></table>'
##		                  '<tr>{tdr}{f}Code: {/f}</td><td> {code}</td></tr></table>')

	status_rows = []
	if data.get('sequence_id') is not None and not webpage:
		#html = html.replace('Status', data['code'])#.replace('Due Date', 'First Due Date')
		if isinstance(data['_metadata'], basestring):
			data['_metadata'] = task['_metadata'] = eval(task['_metadata'])

		if isinstance(data['_metadata'], list)\
		   and len(data['_metadata'])>1:
			for status, shot_count, frames, percent in data['_metadata']:
				status_name = STATUSES.get(status).name
				status_icon = qicons.getStatusIcon(status, webpage)
				shotsss = 'shot' + ('s' if shot_count>1 else '')
				percent = int(percent)

				status_rows.append("""
        <tr> <!-- 939fje -->
		    <td align=right>
			    <b>{status_name}</b> {status_icon}
			</td>
			<td>
			    - {percent}% ({shot_count} {shotsss})
			</td>
		</tr>""".format(**locals()))

	if status_rows:
		statuses = '<table>'+' '.join(status_rows)+'</table>'
##		try:
##			html += statuses + '<table border="0">' + html.split('-->')[1]
##		except:
##			#print 'Splitting tooltip html on Solan sequence error'
		html += '<hr>' + statuses

	tooltip = html.format(**data)
	if 'qshot-dev' in __file__:
		html += '<br>#393jkd'
	return tooltip


def _create_entry(task, data, delegates_scratch, webpage=False):

	def pretty_datex(text):
		date = dt.datetime.strptime(text, '%Y-%m-%d')
		return date.strftime('%b %d, %Y')

	html = """
        <table border="0"><!-- e3d2r1 -->
                %s <b>%s</b>
                <tr><td style="width: 66px" align=right>{f}Status: {/f}</td><td> {status_icon} {status_name} </td></tr>
                <tr><td style="width: 66px" align=right>{f}Artist: {/f}</td><td> {usernames}</td></tr>
    """ % (qicons.getStepIcon(task['step'], webpage), task['code'])
	if task.get('asset_id') :
		# no fancy Tripletex summary stuff on assets
		return html

	entry = data['metadata']
	if entry and not isinstance(entry, list):
		if not entry.get('summary'):
			return ''
		# additional scheduling data - only on some shits
		entry = entry.copy()

		entry['worked']      = task['worked']
		if 'days' in entry: # maybe not on assets?
			entry['actual_days'] = len(entry['days'])
			entry['start']       = pretty_datex(entry['days'][0]['date'])
			entry['end']         = pretty_datex(entry['days'][-1]['date'])
		else:
			entry['actual_days'] = entry['start'] = entry['end'] = ''
		entry.update(delegates_scratch.TAGS)

		html += ("""
		        <tr>{tdr}{f}Days:        {/f}</td><td> {worked}      </td></tr>
		        <tr>{tdr}{f}Actual Days: {/f}</td><td> {actual_days} {/td}</tr>
		        <tr>{tdr}{f}From:        {/f}</td><td> {start}       </td></tr>
		        <tr>{tdr}{f}To:          {/f}</td><td> {end}         </td></tr>
		        """.format(**entry))

		if len(entry['summary'])>1:
			html += '<tr>{tdr}{f}All Artists:{/f}</td><td>'
			for summ in entry['summary']:
				html += '{user} ({days} days)<br>'.format(**summ)
	html += '</table>'
	return html
def write_html(projectname, steps):
	from qshot.sql.model import Task
	all_tasks = Task.find(Task.sequence_id!=None,
	                      Task.projectname==projectname)
	all_tasks = [t.extract() for t in all_tasks]
	tasks = {}
	for t in all_tasks:
		seq,step = t['code'].split('_')
		tasks.setdefault(seq, {})
		tasks[seq][step] = t

	HTML = ["""
<head>
  <style type="text/css">
    td { font-size: 12px;
	     width: 250px;
	     font-family: Arial, Verdana, sans-serif; }
  </style>
</head>
<body>
    <table border=0 cellspacing=0>"""]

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
	from qshot import Path
	Path(r'c:\qvisten_pipeline\task_summary_%s.html'%projectname).write('\n'.join(HTML))



if __name__=='__main__':
	write_html('knutsen', ('layout','block','anim','sim','light','comp'))
	write_html('solan2',  ('shoot','cleanup','vfx','comp'))