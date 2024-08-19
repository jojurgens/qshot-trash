from  __future__ import print_function, absolute_import
from  qshot.qsix import unicode, basestring

# 2019-06-09: Deleted tiny NoteBox - used by InfoPanel in Qshot 2.x
# Last seen in 1a09956c64cd822b8152c242dde76ebfe07122d1

# This thing is a bloody mess and needs a big refactor
import time
import warnings

import qshot
from qshot import Path
from qshot import loggers
import qshot.qt
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.widgets.stateful import _SplitterWithCustomHandle
import qshot.sql.helpers as sqh
LOG = loggers.getLogger(__name__)

class InfoPanel(QtGui.QWidget):
	_log = loggers.getLogger(__name__+'.InfoPanel')

	def __init__(self, parent, app18, noteApp18=None, objectName='InfoPanel',
	             parentPageType='', **swallow):
		super(InfoPanel, self).__init__(parent)
		assert parent is not None
		if swallow:
			warnings.warn('Unknown arguments to InfoPanel: %s' % swallow)

		self._shown = False
		tm = time.time()
		self.setObjectName(objectName)
		self.app18 = qshot.connect_app2018(self, app18)
		self._showVlcWidget = (parentPageType in ('Shot', 'Movie', 'Cutlist',
												  qshot.constants.DEADLINE_PAGETYPE)
							   and 'python' in qshot.EXECUTABLE)

		mainLayout = QtGui.QVBoxLayout(self)
		self.setLayout(mainLayout)
		self.setContentsMargins(0, 0, 0, 0)
		mainLayout.setContentsMargins(0, 0, 0, 0)

		self.splitter = _SplitterWithCustomHandle(self)
		self.splitter.setOrientation(Qt.Vertical)
		mainLayout.addWidget(self.splitter)

		if self._showVlcWidget:
			self._vlcHeight = self.settings().get('vlcHeight', 200)
			from qshot.qt.mediaviewer.vlc import gui
			self.vlcWidget = app18.gui.vlc_widget(self)
			self.splitter.addWidget(self.vlcWidget)
		else:
			self.vlcWidget = None

		self.infoTabs = InfoTabs(self, objectName+'/InfoTabs', parentPageType)
		self.splitter.addWidget(self.infoTabs)
		self._log.debug('Built InfoPanel in {:.2f} seconds'.format(time.time()-tm))

	def showEvent(self, event):
		if self._showVlcWidget:
			if qshot.config.DESTROY_VLC:
				if self.vlcWidget is None:
					self.vlcWidget = self.app18.gui.vlc_widget(self)
					self.splitter.insertWidget(0, self.vlcWidget)
			elif self.vlcWidget not in self.splitter.children():
				self.splitter.insertWidget(0, self.vlcWidget)

			if not self._shown:
				height = self.height()
				if self._vlcHeight > height:
					self._vlcHeight = height - 150
				self.splitter.setSizes([self._vlcHeight,
					                    height-self._vlcHeight])
		super(InfoPanel, self).showEvent(event)

	def hideEvent(self, event):
		if self.vlcWidget:
			self._vlcHeight = self.vlcWidget.height()
			if qshot.config.DESTROY_VLC and self.vlcWidget:
					self.destroyVlcWidget()
			elif self.vlcWidget in self.splitter.children():
				self.vlcWidget.openFile('')
				self.vlcWidget.hide()
		super(InfoPanel, self).hideEvent(event)

	def destroyVlcWidget(self):
		"""
		Delete the Vlc widget. We do this each time the parent widget is
		hidden, since it messes with the preview when hovering over the Qshot
		icon in Windows TaskBar"""
		# Oh lordie Lord, I hope this works...
		if self.vlcWidget:
			self._log.debug('Destroyed vlcWidget %s' % self.vlcWidget.mediaPlayer)
			self.vlcWidget.hide()
			if self.vlcWidget.mediaPlayer is not None:
				self.vlcWidget.mediaPlayer.release()
				self.vlcWidget.deleteLater()
			self.vlcWidget =  None

	def loadPanel(self, parentPageData, notes=None, passPageWholeWay=None):
		self._log.debug('Load infoPanel')
		if parentPageData:
			entity = parentPageData[0]
			_entity_name = entity['code'] # type: ignore ## debug
		else:
			entity = None
		if self.vlcWidget:
			if entity:
				movie = getMovie(entity)
				self.vlcWidget.openFile(movie)
			else:
				self.vlcWidget.openFile('')

		self.infoTabs.load([entity], passPageWholeWay=passPageWholeWay)

	def clear(self):
		if self.vlcWidget:
			self.vlcWidget.openFile('')
		if hasattr(self, 'noteApp18'):
			self.noteApp18.clear_context(refresh_gui=False)
		self.infoTabs.load(None)

	def save_settings(self):
		return None, None
		qsettings = QtCore.QSettings(*qshot.__id__)
		if self.vlcWidget:
			self._vlcHeight = self.vlcWidget.height()
		data = {'vlcHeight': self._vlcHeight}
		qsettings.setValue('widgets///'+self.objectName(), data)
		return qsettings, data

	def settings(self):
		qsettings = QtCore.QSettings(*qshot.__id__)
		return qsettings.value('widgets///'+self.objectName(), {})


def getMovie(entity):
	import qshot.filesys.version_path as vp
	if entity['entity_type']=='Movie':
		return entity['path_base']
	elif entity['entity_type']==qshot.constants.DEADLINE_ENTITY_TYPE:
		if entity['DateComp'] and entity['version_id']:
			version = qshot.api._gui_find_one('Version', id=entity['version_id'])
			path = vp.movie_path(version)
			if not path.exists():
				LOG.debug('Mov not found: %s' % path)
			else:
				if path.modified().datetime >= entity['DateComp']:
					return path
				else:
					LOG.debug('Movie is older than render - %s' % path)
			return None
	elif entity['entity_type']=='Shot':
		if entity['version_latest'] == 'deferred_load':
			return ''
		try:
			path = vp.movie_path(entity['version_latest'])
			return path if path.exists() else None
		except Exception as err:
			qshot.report_exception()
			# Probably an older project. Deal with later
			##from qshot.filesys.projectpaths import PROJECTPATHS_REFACTOR
			##prpaths = PathTemplate(
			##	projectname = entity['projectname'],
			##	seqname = entity['code'][:6],
			##	shotname = entity['code'][:13], # ok
			##	step = entity['version_latest']['step']
			##)
			##return prpaths.movie_shot

class InfoTabs(QtGui.QTabWidget): # removed in 2.7 branch
	_log = loggers.getLogger(__name__+'.InfoTabs')
	def __init__(self, parent, objectName, parentPageType):
		super(InfoTabs, self).__init__(parent)
		self.setObjectName(objectName)
		self.statusView = None
		self._parentPageType = parentPageType

		if parentPageType=='Movie':
			self.activityView = MovieInfoView(self, objectName+'/movieInfoView')
			self.addTab(self.activityView, ' Info ')

		elif parentPageType==qshot.constants.DEADLINE_PAGETYPE:
			from qshot.entities.deadjob.page import job_properties_widget
			self.baffa = job_properties_widget.SearchListWidget(self)
			self.addTab(self.baffa, ' Job Details ')

			from qshot.entities.version.page.form import version_form
			self.activityPanels = {}
			for what in ('Task', 'Version'):
				panel = ActivityView(self, objectName+'/activityView/%s' % what)
				self.addTab(panel, ' %s History ' % what)
				self.activityPanels[what] = panel

			self.versionForm = version_form.Form(self)
			self.addTab(self.versionForm.widget, ' Version Data ')

		else:
			self.activityView = ActivityView(self, objectName+'/activityView')

			self.addTab(self.activityView, ' Activities ')
			if parentPageType in ('Shot', 'Asset', 'Sequence'):
				self.statusView = StatusView(self, objectName+'/statusView')
				self.addTab(self.statusView, ' Summary ')


	def load(self, entities, passPageWholeWay=None):
		if passPageWholeWay:
			# page should be passed from loader, or sub panels may not
			# load correctly when showing Details subpage
			page = passPageWholeWay
		else:
			app = qshot.core.get_app_from_parent(self)
			page = app.page() # fuckit 2.7.2
			entities = page._pageSelectedEntities()

		if self._parentPageType==qshot.constants.DEADLINE_PAGETYPE:
			for what, panel in self.activityPanels.items():
				if not entities:
					panel.setHtml(panel._bodyHtml + '</body>')
				else:
					panel.loadInfoPanel(page, what, entities)
				if entities and entities[0]['version_id']:
					self.versionGetter = VersionGetter(self,
													   entities[0]['version_id'])
					self.versionGetter.gotIt.connect(
						lambda x: self.versionForm.loadForm([x]))
					self.versionGetter.run()
				else:
					self.versionForm.loadForm([])
			if entities:
				from qshot.entities.deadjob.page import job_properties_widget
				from qshot.lib.qdead.api import find_jobs
				jobs = find_jobs(_id=entities[0]['_id'], as_dict=True)
				if jobs:
					job = job_properties_widget.cleanup_ugly_deadline_dict(jobs[0])
					self.baffa.load(job)
				else:
					self.baffa.listWidget.clear()
			else:
				self.baffa.listWidget.clear()

		else:
			if not entities:
				self.activityView.setHtml('')
				if self.statusView:
					self.statusView.setHtml('')
			else:
				tm = time.time()
				self.activityView.loadInfoPanel(page, entities[0]['entity_type'],
												entities)
				if self.statusView:
					self.statusView.loadInfoPanel(page, entities[0]['entity_type'],
												  entities)
				self._log.debug('Load panel: {:.2f}'.format(time.time()-tm, 3))

class VersionGetter(QtCore.QThread):
	gotIt = QtCore.Signal(dict)
	def __init__(self, parent, version_id):
		super(VersionGetter, self).__init__(parent)
		self._version_id = version_id

	def run(self):
		versions = qshot.sql.helpers.execute_query('SELECT * FROM Version WHERE id=%i'
												   % self._version_id,
												   scoped_session=True)
		from qshot.gui.readers.version import _add_data_to_versions
		_add_data_to_versions(versions, set_project=True)
		self.gotIt.emit(versions[0])


if qshot.qt._PYQT4:
	from PyQt4.QtWebKit import QWebView as QWebEngineView # type: ignore
	from PyQt4.QtWebKit import QWebSettings as QWebEngineSettings # type: ignore
elif qshot.qt._ENABLE_WEBVIEW:
	from qtpy.QtWebEngineWidgets import QWebEngineView, QWebEngineSettings
else:
	from qshot.qt import QWebViewPlaceHolder as QWebEngineView


class ActivityView(QWebEngineView):
	_log = loggers.getLogger(__name__+'.ActivityView')
	_bodyHtml = (
		'<body style="background-color: rgb(50,50,50);'
		'             font-family:arial; font-size:12px; color:rgb(222,222,222)">'
		'<div style="background-color: rgb(50,50,50); padding=0px">'
	)

	def __init__(self, parent, config_page=None):
		super(ActivityView, self).__init__(parent)
		self.config_page = config_page
		self._webView_current_size = (0, 0)

		if qshot.qt._ENABLE_WEBVIEW:
			settings = self.settings()
			settings.setAttribute(QWebEngineSettings.PluginsEnabled, True)

		if qshot.qt._PYQT4:
			self.page().mainFrame().setScrollBarPolicy(QtCore.Qt.Vertical, QtCore.Qt.ScrollBarAlwaysOn)
			self.page().mainFrame().setScrollBarPolicy(QtCore.Qt.Horizontal, QtCore.Qt.ScrollBarAlwaysOff)
		elif qshot.qt._ENABLE_WEBVIEW:
			settings.setAttribute(QWebEngineSettings.LocalContentCanAccessRemoteUrls, True)
			settings.setAttribute(QWebEngineSettings.LocalContentCanAccessFileUrls, True)
			settings.setAttribute(QWebEngineSettings.AllowRunningInsecureContent, True)
			self.page().runJavaScript("document.body.style.overflowX = 'hidden';")
			self.page().runJavaScript("document.body.style.overflowY = 'scroll';")
		self.setHtml(self._bodyHtml + '</body>')

	def loadInfoPanel(self, page, what, entities):
		self._log.nag('')
		self.htmlThread = GetFeedHtmlThread(self, what, entities[0])
		self.htmlThread.gotIt.connect(lambda htm: self.loadHtml(page, htm))
		self.htmlThread.start()

	def loadHtml(self, page, activity_html):
		html = [self._bodyHtml]
		html.extend(self.getSelectionSummary(page))
		html.append(activity_html + '</body>')
		if qshot.qt._PYQT4:
			self.setHtml('\n'.join(html))
		else:
			self.setHtml(
				'\n'.join(html).replace('file:///S:/pipeline/qshot_storage2/', ''),
				baseUrl=QtCore.QUrl.fromLocalFile('S:/pipeline/qshot_storage2/')
			)

	def getSelectionSummary(self, page, taskInfo=False):
		if not page:
			return []
		import qshot.gui.info as info
		html = []
		hack = info.StatusBarInfo(page.page_type, page.ENTITY_LIST2,
	                              page._pageSelectedEntities())
		text = hack.selectionInfoText(detailed=True)
		html.append('<b>' + text[0] + '</font></b>')

		if len(text)==2:
			html.append('<br>%s<br><br>' % text[1])

		if taskInfo:
			html.extend(hack.selectedTaskInfo())
		return html

class GetFeedHtmlThread(QtCore.QThread):
	gotIt = QtCore.Signal(unicode)
	def __init__(self, parent, what, entity):
		super(GetFeedHtmlThread, self).__init__(parent)
		self.entity = entity
		self.what = what

	def run(self):
		import qshot.apps.activity.activity_html as activity_html
		activity_html = activity_html.get_entity_html(self.what, [self.entity])
		self.gotIt.emit(activity_html)



class MovieInfoView(ActivityView):
	_log = loggers.getLogger(__name__+'.MovieInfoView')

	def _getHtml(self, entities, page):
		return self.loadMovieInfo(entities[0])

	def loadMovieInfo(self, entity):
		if not entity \
		   or (entity['entity_type']=='Movie' and not entity['path_base'])\
		   or (entity['entity_type']=='Cut' and not entity['movie']):
			return []

		if entity['entity_type']=='Movie':
			movie_path = entity['path_base']
		else:
			movie_path = entity['movie']

		data = ['<table style="font-size:11px; color:rgb(200,200,200);">']

		video_info = self._video_info_table(entity)
		args = {
		    'movie_dir': Path(movie_path).parent,
		    'movie_name': Path(movie_path).name,
		    'loop': 0,
		    'volume': 50,
		    'autoplay': 0,
		    'starttime': '',
		    'video_info': '\n'.join(video_info),
		}

		html = """
	        <body bgcolor="#444444"
		          style="font-size:small; color:rgb(200,200,200); font-family:arial"
		          padding=0 border=0 margin=0>
		    <b style="font-size:normal; color:white">{movie_name}</b>
		    <br>
		    {movie_dir}
		    <br>
		    <br>
		    {video_info}
	        </body></html>""".format(**args)
		return [html]

	def _video_info_table(self, entity):
		if entity['entity_type'] in('Cut','Task'):
			return []
		if 'info' not in entity and entity['_info']:
			entity['info'] = sqh.json_decode(entity['_info'], force_json=False)

		info = ['<table style="font-size:11px; color:rgb(200,200,200)">']

		first_rows = ('Width;Height;Display aspect ratio;Duration;Frame rate;Compression mode;'
	                  'Format;Overall bit rate;Sampling rate;File size').split(';')

		for k in first_rows:
			if k in entity.get('info', {}):
				info.append('<tr><td align=right width=150px><b>%s:</b> </td><td> %s</td></tr>' \
			                % (k,entity['info'][k]))
		info.append('<tr><td><br></b> </td><td></td></tr>')
		info.append('</table>')
		return info


class StatusView(ActivityView):
	_log = loggers.getLogger(__name__+'.StatusView')
	def _getHtml(self, entities, page):
		return self.getSelectionSummary(page, taskInfo=True)

if __name__=='__main__':
	qapp = QtGui.QApplication([])
	v = ActivityView(None)
