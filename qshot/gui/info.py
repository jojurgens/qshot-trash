from __future__ import division
import qshot
from qshot import constants as c
import qshot.icons2 as qicons
import qshot.config.tasks as config_tasks
from qshot.qt import QtGui

TAGS = {
    'title_width': 100,
    'td': '<td>',
    'tdr': '<td align=right>',
    '/td': '</td>',
    'tr': '<tr>',
    '/tr': '</tr>',
    'f': '<strong>',
    '/f': '</strong>',
    'icon_url_status': '',
}

CARD_HTML = {
    'Shot':  u'''
<table border="0">
  <tr>
	<td valign ="top" colspan=2>
      <strong><font size="+1">{code}</strong></font> <!-- TITLE -->
	</tr>
    {shot_title}
</table>
<table border="0">
   <!-- TASK ROWS -->
</table>
''',


    'Assetfile':  u'''
    <strong><font size="+1">{code}</strong></font>
<table border="0" width=200>
  <tr>
    <tr>{tdr}<b> {c}Type:{/c} </b></td> <td>{type}</td></tr>
    <tr>{tdr}<b> {c}Status:{/c} </b></td> <td>{status}</td></tr>
    <tr>{tdr}<b> {c}Link:{/c} </b></td> <td>{asset}</td></tr>
    <tr>{tdr}<b> {c}Modified:{/c} </b></td> <td>{file_modified}</td></tr>
    <tr>{tdr}<b> {c}Size:{/c} </b></td> <td>{file_size}</td></tr>
</table>
{path}
''',

    'elias_gallery':  u'''
    <strong><font size="+1">{code}</strong></font><br>
    <b>Created:</b> {file_modified}<br>
{html}
''',


    'Asset':  u'''
<table border="0">
    <tr>
        <td height="252" valign ="top">
            <img src="{url}" width="{imageWidth}" />
        </td>
        <!--<td height="252" valign ="top">
            <img src="{transparent}" width="5" />
            </td>
        -->
        <td valign ="top">
            <!== DATA TABLE -->
            <table border="0" width=22>
                <tr>
                    <!-- TITLE -->
                    <td valign ="top">
                        <!-- <img src="[{icon_url_status}" width="14" height="14" />
                            {status}-->
                        <strong><font size="+1">{code}</strong></font>
                        <br>
                        -------------------------------------------------------
                        <img src="{black_1pix}" width="{title_width}" height=1>
                    </td>
                </tr>
            </table>
            <table>
                <tr><td><strong>{c}Type: {/c}</strong></td><td>{type}</td></tr>
                <tr><td><strong>{c}SubType: {/c}</strong></td><td>{subtype}</td></tr>
            </table>
            <br>
            <table>
                <!-- TASK ROWS -->
            </table>
        </td>
    </tr>
</table>
''',


   'Task':  u'''
<table border="0">
  <tr>
	<td height="252" valign ="top">
	    <img src="{url}" width="{imageWidth}" />
	</td>
	<!--<td height="252" valign ="top">
	    <img src="{transparent}" width="5" />
	</td>-->
	<td valign ="top">
	    <!== DATA TABLE -->
	    <table border="0" >
	        <tr>
	          <!-- TITLE -->
	          <td valign ="top">
	              <!-- <img src="[{icon_url_status}" width="14" height="14" />
	              {status}-->
	              <strong><font size="+1">{code}</strong></font>
	          </td>
	        </tr>
	        <tr>
	          <td colspan=0 valign=top><p>
	              <strong>{c}Project:{/c}</strong> {projectname}<br />
	              <strong>{c}Status:{/c}</strong> {status}<br />
	              <strong>{c}Assigned to:{/c}</strong> {usernames}<br />
	              </table>
	          </p></td>
	        </tr>
	    </table></td>
	</tr>
</table>
''',

## <strong>{c}Start Date:{/c}</strong> {start_date}<br />
## <strong>{c}Due Date:{/c}</strong> {due_date}<br />

    'User':  u'''
<table border="0">
  <tr>
	<td height="252" valign ="top">
	    <img src="{url}" width="{imageWidth}" />
	</td>
	<!--<td height="252" valign ="top">
	    <img src="{transparent}" width="5" />
	</td>-->
	<td valign ="top">
	    <!== DATA TABLE -->
	    <table border="0" >
	        <tr>
	          <!-- TITLE -->
	          <td valign ="top">
	              <strong><font size="+1">{name}</strong></font>
                  <br>
	          </td>
	        </tr>
	        <tr>
	          <td colspan=0 valign=top><p>
	              <strong>{c}Email:{/c}</strong> {email}<br />
	              <strong>{c}Email Private:{/c}</strong> {email_private}<br />
	              <strong>{c}Phone:{/c}</strong> {phone}<br />
	              </table>
	          </p></td>
	        </tr>
	    </table></td>
	</tr>
</table>
''',


    'Sequence':  u'''
    <strong><font size="+1">{code}</strong></font> - {title}<br>
	<!--<b> {c}Length:{/c} </b> -->{cut_duration} frames/{seconds} sec
        <!-- TASK ROWS -->
    </table>
    </table></td>
	</tr>
</table>
''',


    'Version':  u'''
<table border="0">
  <tr>
	<td height="252" valign ="top">
	    <img src="{url}" width="{imageWidth}" />
	</td>
	<!--<td height="252" valign ="top">
	    <img src="{transparent}" width="5" />
	</td>-->
	<td valign ="top">
	    <!== DATA TABLE -->
	    <table border="0" >
	        <tr>
	          <!-- TITLE -->
	          <td valign ="top">
	              <!-- <img src="[{icon_url_status}" width="14" height="14" />
	              {status}-->
	              <strong><font size="+1">{shotname} {step} {name}</strong></font>
	          <br>
	          <img src="{transparent}" width="{title_width}" height=1>
	          </td>
	          <!-- ICONS
	              <td valign=bottom align=right>
	                  <img src="[icon_url_status]" width="14" height="14" />
	                  [year]
	                  <br>
                    </td>
            -->
	        </tr>
	        <tr>
	          <td colspan=0 valign=top><p>
                  <table><tr>
                      <td>{_html_summary_dates}</td>
                      <td> </td>
                      <td> </td>
                      <td> </td>
                      <td>{_html_summary_frames}</td>
                  </tr></table>
	             {path_root}/{path_base}
                 </td></tr>
	             </table>
	          </p></td>
	        </tr>
	    </table></td>
	</tr>
</table>''',



    'Take':  u'''
	    <strong><font size="+1">{code} </strong></font>
	    <table border="0" >
	          <tr><td><b><font color=grey>Week</b></font></td>     <td>{Shot>shoot_week}</td></tr>
	          <tr><td><b><font color=grey>Length</b></font></td>   <td>{length_xsheet}/{length_real}</td></tr>
	          <tr><td><b><font color=grey>Animator</b></font></td> <td>{animator}</td></tr>
	          <tr><td><b><font color=grey>DOP</b></font></td>      <td>{lighting_camera}</td></tr>
	          <tr><td><b><font color=grey>Lens</b></font></td>     <td>{lens}</td></tr>
	          <tr><td><b><font color=grey>Aperture</b></font></td> <td>{aperture}</td></tr>
	          <tr><td><b><font color=grey>Shutter</b></font></td>  <td>{shutter}</td></tr>
	          <tr><td><b><font color=grey>Camera</b></font></td>   <td>{camera}</td></tr>
	    </table>''',

    'Movie':  u'''
    <strong><font size="+1">{code}</strong></font>
<table border="0" width=200>
  <tr>
    <tr>{tdr}<b> {c}Step:{/c} </b></td> <td>{step}</td></tr>
    <tr>{tdr}<b> {c}ratio:{/c} </b></td> <td>{ratio}</td></tr>
    <tr>{tdr}<b> {c}file_date:{/c} </b></td> <td>{file_date}</td></tr>
</table>
''',
}


"""
This is kind of a mess: there are far too many ways to get the status/step icons
 - step_status_config.get_step_icon() lists ALL step types and returns qshot.Icon instances
 - info.task_rows() generates qrc resources on the fly
 - icons.getStatusIcon() returns urls for existing qrc icons
"""

def task_row(self, task, doc):
	task_data = {'c':'<font color=grey>', '/c': '</font>'}
	task_data['step'], task_data['user'], status\
	    = task['step'].capitalize(), task['usernames'], task['status']

	cached_icons = self._icons['status']
	if status=='wtg':
		cached_icons[status] = task_data['icon'] \
		    = qicons.gui.transparent.fslash
	elif status and not cached_icons.get(status):
		cached_icons[status] = task_data['icon'] = \
		    config_tasks.STATUSES[status].icon.fslash

	task_data['icon'] = cached_icons[status].fslash
	doc.addResource(QtGui.QTextDocument.ImageResource,
	                cached_icons[status].QUrl,
	                cached_icons[status].QPixmap)

	return  ('<tr><td width=70px><b> {c}{step}:{/c} </b></td> '
	         '<td><img src="file:///{icon}"> {user}</td></tr>').format(**task_data)


import time
class StatusBarInfo(object):
	def __init__(self, pageType, entities, selected, ):
		self.pageType = pageType
		self.entities = entities
		self.selected = selected

	def text(self):
		return self.selectionInfoText(False)[0]

	def selectionInfoText(self, detailed=False):
		if not self.entities:
			return ['']
		if self.pageType=='Shot':
			text = [self.shotText().replace('/', ' of ').replace('shots ', 'shots selected')]
			if detailed and len(self.entities) != len(self.selected):
				text.append('Total: ' + self.shotText(show_total=True))
			return text
		elif self.pageType == 'Version':
			return [self.versionText()]
		elif self.pageType=='Take':
			return [self.takeText()]
		elif self.pageType=='Render':
			return [self.renderText()]

		count_all = len(self.entities)#self.length()
		items = self.selected
		count_selected = len(items)

		what = self.pageType.lower()
		if what=='assetfile':
			what = 'item'
		elif what=='taskwork':
			what = 'entrie'
		if count_all==0:
			text = ['']

		elif items and count_all!=count_selected:
			text = ['%i/%s %ss' % (count_selected, count_all, what)]
		else:
			text = ['%i %ss' % (count_all, what)]

		if self.pageType=='TaskWork':
			selected_hours = sum([x['hours'] for x in self.selected if x['hours']])
			if selected_hours and selected_hours < 37.5:
				selected_hours = round(selected_hours, 1)
			else:
				selected_hours = int(selected_hours)

			selected_days = selected_hours / 7.5
			if selected_days and selected_days < 30:
				selected_days = round(selected_days, 1)
			else:
				selected_days = int(selected_days)

			total = sum([x['hours'] for x in self.entities if x['hours']]) / 7.5
			if total and total < 30:
				total = round(total, 1)
			else:
				total = int(total)

			if selected_hours:
				sum_text = (
				    ' - Selected: {selected_hours} hours'
				    ' ({selected_days} days) / Total: {total} days'
				).format(**locals()).replace('.0', '')
			else:
				sum_text = ' - {total} days'.format(**locals()).replace('.0', '')


			text[0] += sum_text

		return text

	def shotText(self, length_key='', show_total=False):
		tm = time.time()
		what = self.pageType.lower() + 's'
		length_key = 'cut_duration'

		if not self.entities:
			return ''
		shots = self.entities

		# Solan 3 had the concept of SubShots, where one shot could be parented to another
		# We used to have a lot of code here for counting the different types of shots
		# Last seen in bd5a4d25e8f8102cc154e3ac053fc2ddb7ee09a3

		slected = [s for s in self.selected if s['status'] != 'omt']
		if show_total:
			slected = []

		omitted = {
		    'all':[s for s in shots if s['status']=='omt'],
		    'selected': [s for s in self.selected if s['status'] == 'omt']}

		count_selected = len(slected)
		count_all = len(shots)

		text = '%i %s' % (count_all, what)

		atleast = ''
		length = 0
		for s in shots:
			if s[length_key]:
				length += s[length_key]
			else:
				atleast = 'At least '

		approx = ''
		if slected and count_all != count_selected:
			text = '%i/%s %s' % (count_selected, count_all, what)
			frames = 0
			for x in slected:
				if x[length_key]:
					frames += x[length_key]
				else:
					approx = 'At least '
			if frames >  0:
				seconds = self.sec_or_min(frames, slected[0]['project']['fps'])
				text += ' - %s%i frames  (%s)' % (approx, frames, seconds)
				if omitted['selected']:
					text += ' (+ %i omitted shots)' % len(omitted['selected'])

		else:
			if not slected and omitted['selected']:
				text = 'Selected %i omitted shots' % len(omitted['selected'])
			elif slected:
				frames = 0
				omitted['frames'] = 0
				for s in shots:
					if s['status'] == 'omt':
						omitted['frames'] += s[length_key]
					else:
						if s[length_key]:
							frames += s[length_key]
						else:
							approx = 'At least '
				if frames >  0:
					seconds = self.sec_or_min(frames, slected[0]['project']['fps'])
					text += ' - %s%i frames  (%s)' % (approx, frames, seconds)
				elif omitted['all']:
					text = '%i omitted shots' % len(omitted['all'])
		return text

	def takeText(self):
		if self.pageType=='Shot':
			return self.shotText()
		# Old style info
		tm = time.time()
		what = self.pageType.lower() + 's'
		length_key = 'length_real'


		if not self.entities:
			return ''
		count_all = len(self.entities)
		items = self.selected
		count_selected = len(items)

		text = '%i %s' % (count_all, what)
		approx = ''
		if items and count_all!=count_selected:
			text = '%i/%s %s' % (count_selected, count_all, what)
			frames = 0
			for x in items:
				if x[length_key]:
					frames += x[length_key]
				else:
					approx = 'At least '
			if frames >  0:
				seconds = self.sec_or_min(frames, items[0]['project']['fps'])
				text += ' - %s%i frames  (%s)' % (approx, frames, seconds)

		elif self.entities:
			frames = 0
			for x in self.entities:
				if x[length_key]:
					frames += x[length_key]
				else:
					approx = 'At least '
			if items and frames >  0:
				seconds = self.sec_or_min(frames, items[0]['project']['fps'] or qshot.constants.FPS_DEFAULT)
				text += ' - %s%i frames  (%s)' % (approx, frames, seconds)
		else:
			text = 'xxx'
		return text

	def versionText(self):
		from qshot.lib.qpath import pathstr
		if not self.entities:
			return ''
		count_all = len(self.entities)
		slected = self.selected
		count_selected = len(slected)
		all_frames = 0
		for v in self.entities:
			if v['length']:
				all_frames += v['length']

		slected_frames = 0
		for v in slected:
			if v['length']:
				slected_frames += v['length']

		totalsize = 0
		if count_selected and count_all!=count_selected:
			text = '%i/%s versions (%i frames)' % (count_selected, count_all, slected_frames)
			for v in slected:
				if v['size']:
					totalsize += v['size']

		elif self.entities:
			text = '%i version%s (%i frames)' % (count_all, ('','s')[count_all>1], all_frames)
			for v in self.entities:
				if v['size']:
					totalsize += v['size']
		else:
			text = ''

		if count_all and totalsize == 0:
			text += ' - 0 kb'
		elif totalsize:
			text += ' - '+pathstr.size_pretty('', totalsize)
		return text

	def renderText(self):
		tm = time.time()
		if qshot.DEBUGMODE:
			return 'Info text goes here'
		else:
			return ''
		counts = {}
		for k in ('QueuedChunks','SuspendedChunks','RenderingChunks','FailedChunks','CompletedChunks'):
			counts['sel-'+k] = sum([x[k] for x in self.selected if x[k]])
			counts['tot-'+k]  = sum([x[k] for x in self.entities if x[k]])
		counts['selected-jobs'] = len(self.selected)
		counts['total-jobs'] = len(self.entities)

		labels = {'chunks':   'total',
		          'waiting':  'block/pending',
		          'running':  'running',
		          'fucked':   'fail/killed',
		          'complete': 'complete'}

		if self.selected:
			text = 'Selected: {selected-jobs}/{total-jobs} jobs; {sel-chunks} of {tot-chunks} frames -'.format(**counts)
			for k in ('chunks','waiting','running','fucked','complete'):
				text += (' {sel-%s} %s,' % (k, labels[k])).format(**counts)
		else:
			text = '{total-jobs} jobs; {tot-chunks} frames -'.format(**counts)
			for k in ('chunks','waiting','running','fucked','complete'):
				text += (' {tot-%s} %s,' % (k, labels[k])).format(**counts)
		return text[:-1]


	def sec_or_min(self, frames, fps):
		if not fps:
			fps = qshot.constants.FPS_DEFAULT
		hour = 60 * 60 * fps
		if frames > hour:#(fps*60*60)  bug: 24fps, wont work w frames > 2 hours
			frames -= hour
			seconds = round((frames//fps))

			import datetime as dt
			sec = dt.timedelta(seconds=seconds)
			d = dt.datetime(1,1,1) + sec
			return '1hr, %i min, %i sec' % (d.minute, d.second)
		else:
			seconds = round((frames//fps))
			if seconds > 120:
				import datetime as dt
				sec = dt.timedelta(seconds=seconds)
				d = dt.datetime(1,1,1) + sec
				return '%i min, %i sec' % (d.minute, d.second)
			return '%i sec' % seconds

	def selectedTaskInfo(self):
		if self.selected:
			# Only show info for selected entities
			entities = self.selected
		else:
			# Nothing selected - show in for all that are loaded in grid
			entities = self.entities
		if not entities:
			return ''

		steps = config_tasks.get_steps(entities[0]['entity_type'],
		                               entities[0]['projectname'])
		tasks = {}
		for step in steps:
			tasks[step.code] = {'bid_days': 0, c.TASK_WORKED: 0, c.TASK_REMAIN: 0}

		for e in entities:
			if e.get(qshot.RELX+'tasks') in (None, 'deferred_load'):
				continue
			for t in e[qshot.RELX+'tasks']:
				step = t['step']
				if step in tasks:
					tasks[step]['bid_days']    += t['bid_days'] or 0
					tasks[step][c.TASK_WORKED] += t.get(c.TASK_WORKED) or 0
					tasks[step][c.TASK_REMAIN] += t.get(c.TASK_REMAIN) or 0

		data = [
		    '<table cellpadding="2" style="font-size:small; border: 1px solid grey; border-collapse:collapse;">',
		    '<tr style="background:rgb(40,40,40);color:white">'
		    '<td></td>'
		    '<td style="border: 1px solid grey; width:25px">Bid</td>'
		    '<td style="border: 1px solid grey; width:25px">Worked</td>'
		    '<td style="border: 1px solid grey; width:25px">Remain</td></tr>']

		for step in steps:
			if step.code not in ('animatic','editorial','sculpt','mockup'):
				entry = tasks.get(step.code, '')

				data.append(('<tr style="border: 1px solid grey">'
					         '<td align=right style="border: 1px solid grey"><b>{step}</b></td>'
					         '<td align=right style="border: 1px solid grey">{bid_days}</td>'
					         '<td align=right style="border: 1px solid grey">{worked}</td>'
					         '<td align=right style="border: 1px solid grey">{remaining}</td>')
				            .format(step=step,
				                    bid_days = round(entry['bid_days'], 1) or '',
				                    worked = round(entry[c.TASK_WORKED], 1) or '',
				                    remaining = round(entry[c.TASK_REMAIN], 1) or ''))
			#rows.append(str(entry)+'<br>')

			#ask_data['icon'] = cached_icons[status].fslash
			#oc.addResource(QtGui.QTextDocument.ImageResource,
	        #       cached_icons[status].QUrl,
	        #       cached_icons[status].QPixmap)
            #
		data.append('</table>')
		return data

# Removed projectText() - show file count/size in StatusBar on projects.
# Last seen in 80bb4864638825f3bcf6a30c6f3844ac55c7471c

##def taskworkSummaryJallaballa(entities, selected):
##		if not self.entities:
##			return ['']
##		if self.pageType=='Shot':
##			text = [self.shotText().replace('/', ' of ').replace('shots ', 'shots selected')]
##			if detailed and len(self.entities) != len(self.selected):
##				text.append('Total: ' + self.shotText(show_total=True))
##			return text
##		elif self.pageType == 'Version':
##			return [self.versionText()]
##		elif self.pageType=='Take':
##			return [self.takeText()]
##		elif self.pageType=='Render':
##			return [self.renderText()]
##
##		count_all = len(self.entities)#self.length()
##		items = self.selected
##		count_selected = len(items)
##
##		what = self.pageType.lower()
##		if what=='assetfile':
##			what = 'item'
##		elif what=='taskwork':
##			what = 'entrie'
##		if count_all==0:
##			text = ['']
##
##		elif items and count_all!=count_selected:
##			text = ['%i/%s %ss' % (count_selected, count_all, what)]
##		else:
##			text = ['%i %ss' % (count_all, what)]
##
##		if self.pageType=='TaskWork':
##			selected_hours = sum([x['hours'] for x in self.selected if x['hours']])
##			if selected_hours and selected_hours < 37.5:
##				selected_hours = round(selected_hours, 1)
##			else:
##				selected_hours = int(selected_hours)
##
##			selected_days = selected_hours / 7.5
##			if selected_days and selected_days < 30:
##				selected_days = round(selected_days, 1)
##			else:
##				selected_days = int(selected_days)
##
##			total = sum([x['hours'] for x in self.entities if x['hours']]) / 7.5
##			if total and total < 30:
##				total = round(total, 1)
##			else:
##				total = int(total)
##
##			if selected_hours:
##				sum_text = (
##				    ' - Selected: {selected_hours} hours'
##				    ' ({selected_days} days) / Total: {total} days'
##				).format(**locals()).replace('.0', '')
##			else:
##				sum_text = ' - {total} days'.format(**locals()).replace('.0', '')
##
##
##			text[0] += sum_text
##
##		return text