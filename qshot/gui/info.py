import qshot
import qshot.icons2 as qicons
import qshot.config_tasks as config_tasks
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

##    'Shot':  u'''
##<strong><font size="+1">{code} and anal</strong></font><br>
##    {shot_title}
##<table border="0">
##   <!-- TASK ROWS -->
##</table>
##''',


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
		if count_all==0:
			text = ['']
		elif items and count_all!=count_selected:
			text = ['%i/%s %ss' % (count_selected, count_all, what)]
		else:
			text = ['%i %ss' % (count_all, what)]

		return text

	def shotText(self, length_key='', show_total=False):
		tm = time.time()
		what = self.pageType.lower() + 's'
		length_key = 'cut_duration'

		if not self.entities:
			return ''

		shots_by_type = {
		    'main': {'shots': [x for x in self.entities if not x['parent_id']]},
		    'nochild': {'shots': [x for x in self.entities
		                          if not x['parent_id'] and not x['_cache_parent_child']]},
		    'parent': {'shots': [x for x in self.entities
		                         if x['_cache_parent_child'] and not x['parent_id']]},
		    'child': {'shots': [x for x in self.entities if x['parent_id']]},
		    }
		omitted = dict((x, []) for x in shots_by_type.keys())
		for group, data in shots_by_type.items():
			omitted[group] = [s for s in data['shots'] if s['status']=='omt']
			data['shots'] = [s for s in data['shots'] if s['status']!='omt']

		for k,v in shots_by_type.items():
			if not v['shots']:
				shots_by_type[k] = {}
			else:
				shots_by_type[k].update({'count': len(v['shots']), 'length': 0, 'atleast':''})

		slected = [s for s in self.selected if s['status'] != 'omt']
		if show_total:
			slected = []
		omitted['selected'] = [s for s in self.selected if s['status'] == 'omt']
		slected_mainshots = 0
		slected_childshots = 0
		count_selected = len(slected)
		count_all = (shots_by_type['main'].get('count',0)
		             + shots_by_type['child'].get('count',0))

		if shots_by_type['main']:
			text = '%i %s' % (shots_by_type['main']['count'], what)
		else:
			text = ''
		approx = ''
		#if shots_by_type['child']:
		#	if not slected:
		for category, data in shots_by_type.items():
			if data:
				for x in data['shots']:
					if x[length_key]:
						data['length'] += x[length_key]
					else:
						data['atleast'] = 'At least '

		if shots_by_type['main'] and shots_by_type['child']\
		   and (not slected or len(slected)==len(self.entities)):
				fps = 24
				shots_by_type['main']['seconds'] = int(shots_by_type['main']['length']) / fps
				shots_by_type['child']['seconds'] = int(shots_by_type['child']['length']) / fps
				shots_by_type['total'] = {
				    'count': shots_by_type['main']['count'] + shots_by_type['child']['count'],
				    'length': shots_by_type['main']['length'] + shots_by_type['child']['length'],
				    'seconds': shots_by_type['main']['seconds'] + shots_by_type['child']['seconds']}

				# subshots - only used on Solan3 up until this point
				text = ('{main[count]} shots/{child[count]} subshots'
				        ' - {main[length]}/{child[length]} frames,'
				        ' ({main[seconds]}/{child[seconds]} seconds)'
				        ' - Total: {total[count]} shots, {total[length]}'
				       ' frames ({total[seconds]} seconds) ').format(**shots_by_type)
				return text

		if slected and count_all!=count_selected:
			text = '%i/%s %s' % (count_selected, count_all, what)
			frames = 0
			for x in slected:
				if x[length_key]:
					frames += x[length_key]
				else:
					approx = 'At least '
			if frames >  0:
				seconds = self.sec_or_min(frames)
				text += ' - %s%i frames  (%s)' % (approx, frames, seconds)
				if omitted['selected']:
					text += ' (+ %i omitted shots)' % len(omitted['selected'])

		elif self.entities:
			if not slected and omitted['selected']:
				text = 'Selected %i omitted shots' % len(omitted['selected'])
			else:
				frames = 0
				omitted['frames'] = 0
				for s in self.entities:
					if s['status'] == 'omt':
						omitted['frames'] += s[length_key]
					else:
						if s[length_key]:
							frames += s[length_key]
						else:
							approx = 'At least '
				if frames >  0:
					seconds = self.sec_or_min(frames)
					text += ' - %s%i frames  (%s)' % (approx, frames, seconds)
				elif omitted['main']:
					text = '%i omitted shots' % len(omitted['main'])
		else:
			text = 'xxx'
		#self.__debug(text)

##		if CONFIG.IS_DEV:
##			return str(round(time.time()-tm,2)) + 's ' + text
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
				seconds = self.sec_or_min(frames)
				text += ' - %s%i frames  (%s)' % (approx, frames, seconds)

		elif self.entities:
			frames = 0
			for x in self.entities:
				if x[length_key]:
					frames += x[length_key]
				else:
					approx = 'At least '
			if frames >  0:
				seconds = self.sec_or_min(frames)
				text += ' - %s%i frames  (%s)' % (approx, frames, seconds)
		else:
			text = 'xxx'

##		if CONFIG.IS_DEV:
##			return str(round(time.time()-tm,2)) + 's ' + text
		return text

	def versionText(self):
		import qshot.lib.qpath.pathstr as pathstr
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
		counts = {}
		for k in ('chunks','waiting','running','fucked','complete'):
			counts['sel-'+k] = sum([x[k] for x in self.selected if x[k]])
			counts['tot-'+k]  = sum([x[k] for x in self.entities if x[k]])

		labels = {'chunks':'total',
		          'waiting':'block/pending',
		          'running':'running',
		          'fucked':'fail/killed',
		          'complete':'complete'}

		if self.selected:
			text = 'Selected: {sel-chunks} of {tot-chunks} frames -'.format(**counts)
			for k in ('chunks','waiting','running','fucked','complete'):
				text += (' {sel-%s} %s,' % (k, labels[k])).format(**counts)
		else:
			text = '{tot-chunks} frames -'.format(**counts)
			for k in ('chunks','waiting','running','fucked','complete'):
				text += (' {tot-%s} %s,' % (k, labels[k])).format(**counts)
		return text[:-1]


	def sec_or_min(self, frames, fps=24):
		if frames > 86400:#(fps*60*60)  bug: 24fps, wont work w frames > 2 hours
			frames -= 86400
			seconds = round((frames/fps))

			import datetime as dt
			sec = dt.timedelta(seconds=seconds)
			d = dt.datetime(1,1,1) + sec
			return '1hr, %i min, %i sec' % (d.minute, d.second)
		else:
			seconds = round((frames/fps))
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

		steps = config_tasks.get_steps3(entities[0]['entity_type'],
		                                entities[0]['projectname'])
		tasks = {}
		for step in steps:
			tasks[step.code] = {'bid_days': 0, 'worked': 0, 'remaining': 0}

		for e in entities:
			if e.get(qshot._RELX+'tasks') in (None, 'deferred_load'):
				continue
			for t in e[qshot._RELX+'tasks']:
				step = t['step']
				if step in tasks:
					tasks[step]['bid_days']  += t['bid_days'] or 0
					tasks[step]['worked']    += t['worked'] or 0
					tasks[step]['remaining'] += t['remaining'] or 0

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
				                    bid_days = round(entry['bid_days'], 1) if entry['bid_days'] else '',
				                    worked = round(entry['worked'], 1) if entry['worked'] else '',
				                    remaining = round(entry['remaining'], 1) if entry['remaining'] else ''))
			#rows.append(str(entry)+'<br>')

			#ask_data['icon'] = cached_icons[status].fslash
			#oc.addResource(QtGui.QTextDocument.ImageResource,
	        #       cached_icons[status].QUrl,
	        #       cached_icons[status].QPixmap)
            #
		data.append('</table>')
		return data


##	def projectText(self):
##
##		def total_size_count(slected):
##			totalsize, totalsize_all   = 0, True
##			totalcount, totalcount_all = 0, True
##
##			for x in slected:
##				if x['size']:
##					totalsize += x['size']
##				else:
##					totalsize_all = False
##				if x['file_count']:
##					totalcount += x['file_count']
##				else:
##					totalcount_all = False
##			return totalsize, totalsize_all, totalcount, totalcount_all
##
##		def sizeof_fmt(num):
##			#num = num / 1024.0 / 1024.0
##			#num = num * 1024
##			for x in [' mb',' gb',' tb']:
##				if num < 1024.0:
##					return "%3.1f %s" % (num, x)
##				num /= 1024.0
##
##		if not self.ENTITY_LIST2:
##			return ''
##		count_all = len(self.ENTITY_LIST2)
##		slected = self.get_selected_entities()
##		count_selected = len(slected)
##
##		if count_selected and count_all!=count_selected:
##			text = '%i/%s projects' % (count_selected, count_all)
##			totalsize, totalsize_all, totalcount, totalcount_all = total_size_count(slected)
##
##		elif self.ENTITY_LIST2:
##			text = '%i projects%s' % (count_all, ('','s')[count_all>1])
##			totalsize, totalsize_all, totalcount, totalcount_all = total_size_count(self.ENTITY_LIST2)
##		else:
##			text = ''
##		if totalcount:
##			totalcount = pretty_number(totalcount)
##
##		if count_all and totalsize == 0:
##			pass#text += ' - 0 kb'
##		elif totalsize:
##			if not totalcount_all:
##				at_least = 'at least '
##			else:
##				at_least = ''
##			text += ' - %s%s / %s files' % (at_least, sizeof_fmt(totalsize), totalcount)
##		return text
##