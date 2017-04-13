# -*- coding: utf-8-*-
from qshot.qt import QtGui, QtCore
import qshot.icons2 as qicons
import qshot.config_tasks as config_tasks
import qshot.gui.info as info
from qshot.gui.info import TAGS, HTML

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

#TASK_R = dt_project.ProjectStatusColumn._defaults

FAEN_ERROR = {1:0}
def getCardHtml(self, data, doc=None):
	data = data.copy()
	data['imageWidth'] = 0#self.imageWidth > 100 and self.imageWidth or 100
	data['tdWidth'] = data['imageWidth'] + 1
	data['box_width'] = 290
	data['title_width'] = data['box_width'] - 80
	data['text_width'] = data['box_width'] - 100

	data['transparent'] = 'AAA'#self._icons['transparent'].url
	#data['grey'] = self._icons['grey'].url
	data['black_1pix'] = 'BBB'#self._icons['black_1pix'].url
	data['url'] = 'UUU'#self._icons['black_1pix'].url
	data['c'] = '<font color=grey>'
	data['/c'] = '</font>'
	data['tag_str'] = 'tag_str'
	data.update(TAGS)

	tasks_html = []

	if 'tasks' in data and data['tasks']!='deferred_load':
		for task in config_tasks.sort_tasks_by_step(data['tasks']):
			if task['step'] in ('xsheet','editorial','edit','focus'):
				continue
			tasks_html.append(info.task_row(task))
		try:
			sortweight = x[0].weight if x[0] else 666
			tasks_html = sorted(tasks_html, key=lambda x: sortweight)
		except:
			if FAEN_ERROR[1]==0:
				print "GODDAMN ERROR #e393839"
				FAEN_ERROR[1]=1
		tasks_html = [t[1] for t in tasks_html]

	if 'entity_type' in data:
		if data['entity_type']=='Project':
			return getCardHtml__project(self, data, doc)
		if data['entity_type']=='Note':
			data['content'] = data['content'] or ''

			HTML = (u'<b>{subject}</b><br>'
			        u'<font color=grey>{author}, {created_at}</font><br>'
			        '{content}').format(**data)
			return HTML, data

		elif data['entity_type']=='ProjectFile':
			if 'step' in data:
				data['step_icon'] = qicons.getStepIcon(data['step'], html=False)
			else:
				data['step_icon'] = ''
			data['icon_ip'] = qicons.getStatusIcon('ip')

##			data['file_icon']= '<img src=":/filetypes/document">'
##			for ext in ('mb','ma','abc',('yaml','txt'),('xgen','xml')):
##				if isinstance(ext, str):
##					if data['code'].lower().endswith(ext):
##						data['file_icon']= '<img src=":/filetypes/%s">' % ext
##				elif data['code'].lower().endswith(ext[0]):
##					data['file_icon']= '<img src=":/filetypes/%s">' % ext[1]

			if data.get('version'):
				data['version'] = '<font color=#B4B4B4> v%03d </font>' % data['version']
			else:
				data['version'] = ''

			text = '{step_icon} <font color=lightblue><b>{name}</b></font> {version} - {icon_ip}'.format(**data)

			text += ('<br>'
			         '<b>Raymond</b>'
			         '<br>'
			         'Saved 2016-02-01 17:46:28<br>(2 days ago)'
			         '<br><br>'
			         'Published').format(**data)
##		             '<img src=":/icons/transparent" width=10 height=5>'
##		             '{file_icon} <font color=#B4B4B4>{code}</font><br>').format(**data)
			return text, data

		elif data['entity_type']=='Cut':
				import qshot.entities.cut.page.cut_widgets as cw
				html = cw.getHtml(data, False)
				return html, data
		else:
			if data['entity_type']=='Assetfile' and data.get('asset'):
				data['asset'] = data.get('asset',{}).get('code', 'No idea, man')
			else:
				data['asset'] = ''

			if data['entity_type']=='Version':
				data['shotname'] = data['shot']['code']

			if  data['entity_type']=='Shot':
				if data['title']:
					data['shot_title'] = ('<tr><td>%s<br>'
					                      '<font color=#B0B0B0>%s frames</font></td></tr>')\
					                      % (data['title'], data['cut_duration'])
				else:
					data['shot_title'] = ('<tr><td><font color=#B0B0B0>%s frames</font></td></tr>')\
					                      % (data['cut_duration'])

			# 2.6.8
			if data['entity_type']=='Assetfile' and data['projectname']=='elias':
				if data['qubeinfo']:
					html = info.HTML['elias_gallery'].format(**data['qubeinfo'])
				else:
					html = info.HTML[data['entity_type']].format(**data)
			else:                                         
				html = info.HTML[data['entity_type']].format(**data)

	elif 'imseq_name' in data:
		# moviedrop hack
		html = """
		<tr><td>{name}</td></tr>
		<tr><td><b>Length:</b> {cut_duration}</td></tr>""".format(**data)
	else:
		html = 'bug #34930'

	if tasks_html:
		html = html.replace('TASK_ROWS', '\n'.join(tasks_html))

	#if data['entity_type'] == 'Note':
	#	HTML = '<b>{subject}</b><br>{content}'
	return html, data


def _addPixmapUrlResource(self, doc, k, cell):
	v = cell.get(k)
	if not v:
		ic = self._icons[k][v] = self._icons['transparent']
	elif v not in self._icons[k]:
		ic = self._icons[k][v] = qicons.getProjectIcon(k, v)
	else:
		ic = self._icons[k][v]

	if ic:
		cell['icon_url_'+k] = ic.url
		doc.addResource(QtGui.QTextDocument.ImageResource, ic.QUrl, ic.QPixmap)
	else:
		cell['icon_url_'+k] = qicons.firebug.url


def getCardHtml__project(self, data, doc):
	doc.addResource(QtGui.QTextDocument.ImageResource,
	                self._icons['transparent'].QUrl,
	                self._icons['transparent'].QPixmap)

	# status, type., technique icons
	for k in ('status', 'technique', 'project_type'):
		v = data[k]
		if not v:
			ic = self._icons[k][v] = self._icons['transparent']
		elif v not in self._icons[k]:
			ic = self._icons[k][v] = qicons.getProjectIcon(k, v)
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