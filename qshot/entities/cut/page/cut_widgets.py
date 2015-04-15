import qshot
from qshot.entities.movie.page.movie_widgets import *
import datetime
from qshot import Path

class MoviePanel(QtGui.QWidget):
	def __init__(self, parent=None):
		super(MoviePanel, self).__init__(parent)

		mainLayout = QtGui.QVBoxLayout(self)
		self.setLayout(mainLayout)
		self.webView = MovieView(self)
		mainLayout.addWidget(self.webView)

	def load(self, entity):
		self.webView.load(entity)


class CutInfo(QtWebKit.QWebView):
	def __init__(self, parent=None, config_page=None):
		super(CutInfo, self).__init__(parent)
		self.config_page = config_page
		self._webView_current_size = (0,0)
		self.webView = self

	def load(self, entity, resize_only=False):
		if self.parent().isVisible():
			if not entity:
				self.setHtml('')
				return
			html = getHtml(entity, detailed=True)
			self.setHtml(html)
			#self.show()

def getHtml(entity, detailed=True):
	def tr(label, value):
		colon = ['',':'][label!='']
		return ('<tr><td align=right valign=top><b>{label}{colon}</b></td>'
	            '<td> </td><td>{value}</td></tr>').format(**locals())

	try:
		thumbnail = eval(entity['_thumbnail'])
		thumbnail_path = thumbnail['thumbnail_path'] % 320
		filmstrip_path = thumbnail['filmstrip_path'] % 320
	except:
		thumbnail = thumbnail_path = filmstrip_path = ''

	clipname = entity['code'][7:]
##	if entity['errors']:
##		errors = [x for x in entity['errors'].split('#') if x]
##		errors = '<br>'.join(errors)
##	else:
##		errors = ''

	if detailed:
		fafa = [
		    tr('Clip Number', entity['id']),
		    tr('Reel in', '%s - %s'       % (entity['edit_in_tc'],        entity['edit_in'])),
		    tr('Reel out', '%s - %s'      % (entity['edit_in_tc'],        entity['edit_in'])),
		    tr('Quicktime in', '%s - %s'  % (entity['edit_source_in_tc'], entity['edit_source_in'])),
		    tr('Quicktime out', '%s - %s' % (entity['edit_source_out_tc'],entity['edit_source_out'])),
		    tr('Length Cut',                 entity['length_edit']),
		    tr('Length Version',             entity['length_version']),
		    tr('Qshot In - Out', '%s - %s'% (entity['qshot_in'], entity['qshot_out'])),
		    tr('',''),
		    tr('Rendered',  entity['rendered']),
##		    tr('Errors',  errors+'@@@'+entity['errors']),
		    tr('','')
		]
		if entity['projectname'] == 'solan2':
			shoot_task = cleanup_task = comp_task = {}
			try:
				shoot_task  = [x for x in entity['tasks'] if x['step'] == 'shoot'][0]
				comp_task   = [x for x in entity['tasks'] if x['step'] == 'comp'][0]
				cleanup_task= [x for x in entity['tasks'] if x['step'] == 'cleanup'][0]
			except:
				pass
			fafa.extend([
			    tr('Shoot Task',  '%s - %s'  % (shoot_task.get('usernames'  ),shoot_task.get('status'))),
			    tr('Cleanup Task', '%s - %s' % (cleanup_task.get('usernames'),cleanup_task.get('status'))),
			    tr('Comp Task',  '%s - %s'   % (comp_task.get('usernames'   ),comp_task.get('status')))])
		else:
			light_task = render_task = comp_task = {}
			try:
				light_task  = [x for x in entity['tasks'] if x['step'] == 'light'][0]
				render_task = [x for x in entity['tasks'] if x['step'] == 'render'][0]
				comp_task   = [x for x in entity['tasks'] if x['step'] == 'comp'][0]
			except:
				pass
			fafa.extend([
			    tr('Light Task',  '%s - %s' % (light_task.get('usernames' ),light_task.get('status'))),
			    tr('Render Task', '%s - %s' % (render_task.get('usernames'),render_task.get('status'))),
			    tr('Comp Task',   '%s - %s' % (comp_task.get('usernames'  ),comp_task.get('status')))])

	else:
		fafa = [
		    tr('Reel in', '%s - %s'       % (entity['edit_in_tc'],        entity['edit_in'])),
		    tr('Reel out', '%s - %s'      % (entity['edit_in_tc'],        entity['edit_in'])),
		    tr('Movie in', '%s - %s'  % (entity['edit_source_in_tc'], entity['edit_source_in'])),
		    tr('Movie out', '%s - %s' % (entity['edit_source_out_tc'],entity['edit_source_out'])),
		    tr('Length',    '%s - %s (edit/version)' % (entity['length_edit'], entity['length_version'])),
		    tr('Qshot In/Out', '%s - %s'% (entity['qshot_in'], entity['qshot_out'])),
		    #tr('',''),
		    tr('Rendered',  entity['rendered']),
##		    tr('Errors',  errors),
		    #tr('',''),
		    tr('Light Task',  '%s - %s' % (light_task.get('usernames'),light_task.get('status'))),
		    tr('Render Task', '%s - %s' % (render_task.get('usernames'),render_task.get('status'))),
		    tr('Light Task',  '%s - %s' % (comp_task.get('usernames'),comp_task.get('status'))),
		]

	info = '\n'.join(fafa)
	hiero = qshot.EXECUTABLE == 'hiero'
	thumbnail_top = '' if hiero else '<img src="file:///%s"><br><br>' % thumbnail_path
	thumbnail_bottom = '<br><br><img src="file:///%s"><br><br>'%thumbnail_path if hiero else ''
	if detailed:
		html = """
		<body bgcolor="#444444"
		      style="font-size:small; color:rgb(200,200,200)"
		      padding=0 border=0 margin=0>
		{thumbnail_top}
		<br>
		<br>
		<b style="font-size:normal; color:white">{clipname}</b>
		<br>
		<table style="font-size:11px; color:rgb(200,200,200)" width=200px>
		<tr> <td><img src="file:///C:/qvisten_pipeline/qshot/icons/gui/transparent.png"  width=96 height=1></td>
		      <td></td><td><img src="file:///C:/qvisten_pipeline/qshot/icons/gui/transparent.png"  width=150 height=1></td></tr>
		{info}
		</table>
		<!--<img src="file:///{filmstrip_path}">-->
		{thumbnail_bottom}
		</body></html>""".format(**locals())
	else:
		html = """
		<body bgcolor="#444444"
		      style="font-size:small; color:rgb(200,200,200)"
		      padding=0 border=0 margin=0>
		<b style="font-size:normal; color:white">{clipname}</b>
		<table style="font-size:12px; color:rgb(200,200,200)">
		{info}
		</table width=999px>
		<!--<img src="file:///{filmstrip_path}">-->
		</body></html>""".format(**locals())


	return html