# -*- coding: utf-8-*-
from qshot.qt import QtGui, QtCore
import qshot.qt.icons as qicons
import qshot.gui.datatypes.project as dt_project
import qshot.config_tasks as config_tasks


# SAME AS IN TASK SCRATCH:
import qshot.lib.timedate as timedate
import datetime as dt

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


def task_tooltip(task):
	if not task:
		return ''
	data = task.copy()
	if data['start_date']:
		datestr, icon = pretty_date(data['start_date'], '%b %d')
		datestr = datestr.replace('\n', '<br>')
		data['start_date_pretty'] = datestr
	else:
		data['start_date_pretty'] = ''

	if data['due_date']:
		datestr, icon = pretty_date(data['due_date'], '%b %d')
		datestr = datestr.replace('\n', '<br>')
		#icon = '<img src="file:///%s" alt="">' % icon
		data['due_date_pretty'] = datestr

	else:
		data['due_date_pretty'] = ''

	data['duration_str'] = data['duration_str'] or ''


	#data['imageWidth'] = 0#self.imageWidth > 100 and self.imageWidth or 100
	data.update({
	    'title_width': 100,
	    'td': '<td>',
	    'tdr': '<td align=right>',
	    '/td': '</td>',
	    'tr': '<tr>',
	    '/tr': '</tr>',
	    'f': '<strong>',
	    '/f': '</strong>',
	    'icon_url_status': '',
	})
#	            {tr}{tdr}{f}Project: </strong>{/f}{/td}{td} {projectname}{/td}{/tr}

	html = u'''
	    <table border="0">
	        <tr>
	          <!-- TITLE -->
	          <td valign ="top" colspan=2>
	              <!-- <img src="[ icon_url_status " width="14" height="14" />
	              {status}-->
	              <strong><font size="+1">{code}</strong></font>
	          </td>
	        </tr>
	            {tr}{tdr}{f}Status: </strong>{/f}{/td}{td} {status}{/td}{/tr}
	            {tr}{tdr}{f}Artist: </strong>{/f}{/td}{td} {usernames}{/td}{/tr}
	            {tr}{tdr}{f}Start Date: </strong>{/f}{/td}{td} {start_date_pretty}{/td}{/tr}
	            {tr}{tdr}{f}Due Date: </strong>{/f}{/td}{td} {due_date_pretty}{/td}{/tr}
	            {tr}{tdr}{f}Duration: </strong>{/f}{/td}{td} {duration_str}{/td}{/tr}
	    </table>
	'''.format(**data)
	return html


##class ProjectTypeIcons(qicons._Icons):
##	__shared_state__ = {}
##	_icon_path = PROJECT_ICONS + '/project_type'
##
##	def __init__(self):
##		if not self.__dict__:
##			self.__dict__ = self.__shared_state__
##
##		for ic in Path(self._icon_path).files('*.png'):
##			setattr(self, ic.stem, qicons.Icon(ic))

##icons_type   = dt_project.ProjectTypeIcons()
##icons_status = dt_project.ProjectStatusIcons()
##icons_tech   = dt_project.ProjectTechniqueIcons()

statuses = dt_project.ProjectStatusColumn._defaults
##
##class ProjectTechniqueIcons(ProjectTypeIcons):
##	__shared_state__ = {}
##	_icon_path = PROJECT_ICONS + '/technique'
##
##class ProjectStatusIcons(ProjectTypeIcons):

HTML = {
    'Shot':  u'''
<table border="0">
  <tr>
    <!-- TITLE -->
	<td valign ="top" colspan=2>
      <strong><font size="+1">{code}</strong></font>
	</tr>
    <tr><td><b> {c}Length:{/c} </b></td> <td>{cut_duration} frames</td></tr>
    TASK_ROWS
</table>
''',

    'Assetfile':  u'''
<table border="0" width=200>
  <tr>
    <!-- TITLE -->
	<td valign ="top" colspan=2>
      <strong><font size="+1">{code}</strong></font>
	</tr>
    <tr><td><b> {c}Type:{/c} </b></td> <td>{type}</td></tr>
    <tr><td><b> {c}Status:{/c} </b></td> <td>{status}</td></tr>
    <tr><td><b> {c}Link:{/c} </b></td> <td>{asset}</td></tr>
    <tr><td><b> {c}Modified:{/c} </b></td> <td>{file_modified}</td></tr>
    <tr><td><b> {c}Size:{/c} </b></td> <td>{file_size}</td></tr>
    <tr><td colspan=2>{path}</td></tr>
</table>
{path}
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
                        <img src="{black}" width="{title_width}" height=1>
                    </td>
                </tr>
            </table>
            <table>
                <tr><td><strong>{c}Type: {/c}</strong></td><td>{type}</td></tr>
                <tr><td><strong>{c}SubType: {/c}</strong></td><td>{subtype}</td></tr>
            </table>
            <br>
            <table>
                TASK_ROWS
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
	          <br>
	          <img src="{transparent}" width="{title_width}" height=1>
	          </td>
	        </tr>
	        <tr>
	          <td colspan=0 valign=top><p>
	              <strong>{c}Project:{/c}</strong> {projectname}<br />
	              <strong>{c}Status:{/c}</strong> {status}<br />
	              <strong>{c}Assigned to:{/c}</strong> {usernames}<br />
	              <strong>{c}Start Date:{/c}</strong> {start_date}<br />
	              <strong>{c}Due Date:{/c}</strong> {due_date}<br />
	              </table>
	          </p></td>
	        </tr>
	    </table></td>
	</tr>
</table>
''',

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
                  <br>{title}
	          </td>
	        </tr>
	        <tr>
	          <td colspan=0 valign=top><p>
	              <strong>{c}Description:{/c}</strong> {description}<br />
	              </table>
	          </p></td>
	        </tr>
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
                      <td>{summary_dates}</td>
                      <td> </td>
                      <td> </td>
                      <td> </td>
                      <td>{summary_frames}</td>
                  </tr></table>
	             {path_root}/{path_base}
                 </td></tr>
	             </table>
	          </p></td>
	        </tr>
	    </table></td>
	</tr>
</table>'''
}

def paint_info_fucker(self, img, index, doc):
	item = index.internalPointer()
	data = item.sourceData().copy()
	data['imageWidth'] = 0#self.imageWidth > 100 and self.imageWidth or 100
	data['tdWidth'] = data['imageWidth'] + 1
	data['box_width'] = 290
	data['title_width'] = data['box_width'] - 80
	data['text_width'] = data['box_width'] - 100

	if not doc:
		doc = QtGui.QTextDocument(self)

	if not self._icons['transparent']:
		self._icons['transparent'] = qicons.gui.transparent
	data['transparent'] = self._icons['transparent'].url
	data['grey'] = self._icons['grey'].url
	data['black'] = self._icons['grey'].url
	data['c'] = '<font color=grey>'
	data['/c'] = '</font>'
	data['tag_str'] = 'tag_str'

	# thumbnail
	if img:
		data['url'] = 'file:///'+img
		pixmap = self.pixmaps[img][0]
		doc.addResource(QtGui.QTextDocument.ImageResource,
			            QtCore.QUrl(data['url']), self.pixmaps[img][0])
	else:
		data['url'] = self._icons['transparent'].url

	# status icon
	# status, type., technique icons
	#for k in ('status', 'technique', 'project_type'):
	add_shitbang_fuck(self, doc, 'status', data)

	# add task status icons
	tasks_html = []

	if 'tasks' in data and data['tasks']!='deferred_load':
		for task in data['tasks']:
			tasks_html.append(task_row(self, task, doc))


	if data['entity_type']=='Project':
		return paint_info_fucker__project(self, img, data, doc)
	else:
		data = data.copy()
		if data['entity_type']=='Version':
			data['shotname'] = data['shot']['code']
		html = HTML[data['entity_type']].format(**data)
	if tasks_html:
		html = html.replace('TASK_ROWS', '\n'.join(tasks_html))
	return doc, html

def task_row(self, task, doc):
	task_data = {'c':'<font color=grey>', '/c': '</font>'}
	task_data['step'], task_data['user'], status\
	    = task['step'].capitalize(), task['usernames'], task['status']

	cached_icons = self._icons['status']
	if status and not cached_icons.get(status):
		#if status in (None, ''):
		#	cached_icons[status] = task_data['icon'] = \
		cached_icons[status] = task_data['icon'] = \
		    config_tasks.STATUSES[status].icon
	task_data['icon'] = cached_icons[status]
	doc.addResource(QtGui.QTextDocument.ImageResource,
	                cached_icons[status].QUrl,
	                cached_icons[status].QPixmap)

	return  ('<tr><td><b> {c}{step}:{/c} </b></td> '
	         '<td><img src="file:///{icon}"> {user}</td></tr>').format(**task_data)


def add_shitbang_fuck(self, doc, k, data):
	v = data.get(k)
	if not v:
		ic = self._icons[k][v] = self._icons['transparent']
	elif v not in self._icons[k]:
		ic = self._icons[k][v] = dt_project.get_icon(k, v)
	else:
		ic = self._icons[k][v]

	if ic:
		data['icon_url_'+k] = ic.url
		doc.addResource(QtGui.QTextDocument.ImageResource, ic.QUrl, ic.QPixmap)
	else:
		data['icon_url_'+k] = qicons.firebug.url


def paint_info_fucker__project(self, img, data, doc):
	#data['in_harvest'] = False#data['timetracker_id'] is not None
	#data['imageWidth'] = self.imageWidth > 100 and self.imageWidth or 100
	#data['tdWidth'] = data['imageWidth'] + 1


	doc.addResource(QtGui.QTextDocument.ImageResource,
	                self._icons['transparent'].QUrl,
	                self._icons['transparent'].QPixmap)

	# status, type., technique icons
	for k in ('status', 'technique', 'project_type'):
		v = data[k]
		if not v:
			ic = self._icons[k][v] = self._icons['transparent']
		elif v not in self._icons[k]:
			ic = self._icons[k][v] = dt_project.get_icon(k, v)
		else:
			ic = self._icons[k][v]

		if ic:
			data['icon_url_'+k] = ic.url
			doc.addResource(QtGui.QTextDocument.ImageResource, ic.QUrl, ic.QPixmap)
		else:
			data['icon_url_'+k] = qicons.firebug.url


	data['year'] = data['year'] or '2???'
	for k, v in data.items():
		if v is None:
			data[k] = '...'
	for k in ('path_root', 'path_online', 'path_movie'):
		data[k] = data[k].replace('\\','/')


##	if img:
##		data['url'] = 'file:///'+img
##		pixmap = self.pixmaps[img][0]
##		doc.addResource(QtGui.QTextDocument.ImageResource,
##			            QtCore.QUrl(data['url']), self.pixmaps[img][0])
##	else:
##		data['url'] = self._icons['transparent'].url


##	data.update({
##	    'icon_status': self._icons[k]['status'].url,
##	    'icon_technique': self._icons[k]['technique'].url,
##	    'icon_project_type': self._icons[k]['project_type'].url
##	})

##	data['c'] = '<font color=grey>'
##	data['/c'] = '</font>'
##
##	data['box_width'] = 290
##	data['title_width'] = data['box_width'] - 80
##	data['text_width'] = data['box_width'] - 100

	html = u'''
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
	          <td valign ="top"><strong><font size="+1">{name}</strong></font>
	          <br>
	          <img src="{transparent}" width="{title_width}" height=1>
	          </td>
	          <!-- ICONS -->
	          <td valign=bottom align=right>
	              <img src="{icon_url_project_type}" width="14" height="14" />
	              <img src="{icon_url_technique}" width="14" height="14" />
	              <img src="{icon_url_status}" width="14" height="14" />
	              {year}
	              <br></td>
	        </tr>
	        <tr>
	          <td colspan=2 valign=top><p>
	              <strong><img src="{transparent}" width=2 height=1> {c}Client/Product:{/c}</strong> {client}
	              <!--<strong>{c}Tags:{/c}</strong> {tag_str}<br />
	              <strong>{c}Description:{/c}</strong> {description}<br />-->

	              <table border="0" cellspacing="5" cellpadding="0">
	                  <tr><td><b> {c}Description:{/c} </b></td> <td>{description} </td></tr>
	                  <tr><td><b> {c}Tags:{/c}        </b></td> <td>{tag_str} </td></tr>
	                  <tr><td><b> {c}Root:{/c}       </b></td> <td>{path_root} </td></tr>
	                  <tr><td valign=bottom><b> {c}Type:{/c}       </b></td> <td><img src="{icon_url_project_type}" alt=" " width="16" height="16"> {project_type} </td></tr>
	                  <tr><td valign=bottom><b> {c}Status:{/c}     </b></td> <td><img src="{icon_url_status}"       alt=" " width="16" height="16"> {status}       </td></tr>
	                  <tr><td valign=bottom><b> {c}Technique:{/c}  </b></td> <td><img src="{icon_url_technique}"    alt=" " width="16" height="16"> {technique}    </td></tr>
	                  <!--<tr><td><b> {c}Qshot Upd:{/c}  </b></td> <td>{updated_at}</td></tr>
	                  <tr><td><b> {c}Project Id:{/c} </b></td> <td>{project_id}</td></tr>
	                  <tr><td><b> {c}Online:{/c}     </b></td> <td>{path_online}</td></tr>
	                  <tr><td><b> {c}Movie:{/c}      </b></td> <td>{path_movie}</td></tr>-->
	                  <tr><td><img src="{transparent}" width=70 height=1></td>
	                  <td> <img src="{transparent}" width={text_width} height=1></td></tr>
	              </table>
	          </p></td>
	        </tr>
	    </table></td>
	</tr>
</table>
'''.format(**data)
	# <tr><td><b> Harvest Id: </b></td> <td> {timetracker_id}</td></tr>

	return doc, html
##	else:
##		html = '''
##	    <table border="0">
##	        <tr>
##	            <td align=center valign=center>%(url)s
##	            <br>%(text)s
##	        </tr>
##	    </table>''' % {'url': '',
##	                   'imageWidth': self.imageWidth-10,
##	                   'imageHeight': self.imageHeight,
##	                   'text': item.get('name')['value']}
##
##	doc.setHtml(html)
##	doc.setTextWidth(self.imageWidth+400)#option.rect.width())
##	ctx = QtGui.QAbstractTextDocumentLayout.PaintContext()
##
##	painter.save()
##	painter.translate(option.rect.topLeft());
##	painter.setClipRect(option.rect.translated(-option.rect.topLeft()))
##	dl = doc.documentLayout()
##	dl.draw(painter, ctx)
##	painter.restore()


##	def __sizeHint(self, option, index):
##		self.gridXConfig['showColumnBorders'] = True
##		return QtCore.QSize(self.totalWidth+300, self.totalHeight)