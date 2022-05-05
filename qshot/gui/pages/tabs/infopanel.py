from  __future__ import print_function as _pr

# 2019-06-09: Deleted tiny NoteBox - used by InfoPanel in Qshot 2.x
# Last seen in 1a09956c64cd822b8152c242dde76ebfe07122d1

import time
import warnings

import qshot
from qshot import Path
from qshot import loggers
import qshot.qt
from qshot.qt import QtGui, QtCore, Qt, QtWebKit
import qshot.qt.qtwidgets2 as qtw
import qshot.icons2 as qicons
from qshot.qt.widgets.stateful import _SplitterWithCustomHandle
import qshot.config.tasks as config_tasks
import qshot.projectpaths.projectpaths as prp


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
		self._showVlcWidget = (parentPageType in ('Shot', 'Movie', 'Cutlist')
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

		self.infoTabs = WebViewPanel(self, objectName+'/InfoTabs', parentPageType)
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

	def loadPanel(self, parentPageData, notes=None, passPageWholeWay=None, secretArg=''):
		if secretArg!='strutsetryne':qshot.RAISE_HELL('strutsetryne')
		if parentPageData:
			if isinstance(parentPageData, (list,tuple)):
				entity = parentPageData[0]
			else:
				qshot.RAISE_HELL('This hould always be list')
				entity = parentPageData
		else:
			entity = None

		_entity_name = entity['code'] # debug
		self.infoTabs.load([entity], passPageWholeWay=passPageWholeWay)
		if self.vlcWidget:
			if entity:
				movie = self.getMovie(entity)
				self.vlcWidget.openFile(movie)
			else:
				self.vlcWidget.openFile('')

	def clear(self):
		if self.vlcWidget:
			self.vlcWidget.openFile('')
		if hasattr(self, 'noteApp18'):
			self.noteApp18.clear_context(refresh_gui=False)
		self.infoTabs.load(None)

	def getMovie(self, entity):
		if entity['entity_type']=='Movie':
			return entity['path_base']
		elif entity['entity_type']=='Shot':
			if entity['version_latest'] == 'deferred_load':
				return ''
			#if (entity['project']['year'] or 0) > 2020:in ('kardemo')
			try:
				import qshot.projectpaths.version_path as vp
				path = vp.get_path(entity['version_latest'], movie=True)
				if path.exists():
					return path
				else:
					return None
			except:
				# Probably an older project. Deal with later
				ppaths = prp.ProjectPaths(entity['projectname'],
										  entity['code'][:6],
										  entity['code'][:13], # ok
										  step=entity['version_latest']['step'])
			return ppaths.movie_shot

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


class WebViewPanel(QtGui.QTabWidget): # removed in 2.7 branch
	_log = loggers.getLogger(__name__+'.WebViewPanel')
	def __init__(self, parent, objectName, parentPageType):
		super(WebViewPanel, self).__init__(parent)
		self.setObjectName(objectName)
		self.statusView = None

		if parentPageType=='Movie':
			self.activityView = MovieInfoView(self, objectName+'/movieInfoView')
			self.addTab(self.activityView, ' Info ')
		else:
			self.activityView = ActivityView(self, objectName+'/activityView')

			self.addTab(self.activityView, ' Activities ')
			if parentPageType in ('Shot', 'Asset', 'Sequence'):
				self.statusView = StatusView(self, objectName+'/statusView')
				self.addTab(self.statusView, ' Summary ')

	def load(self, entities, passPageWholeWay=None):
		if not entities:
			self.activityView.setHtml('')
			if self.statusView:
				self.statusView.setHtml('')
			return

		if passPageWholeWay:
			# page should be passed from loader, or sub panels may not
			# load correctly when showing Details subpage
			page = passPageWholeWay
		else:
			app = qshot.core.get_app_from_parent(self)
			page = app.page() # fuckit 2.7.2
			entities = page._pageSelectedEntities()

		tm = time.time()
		self.activityView.loadInfoPanel(entities, page)
		if self.statusView:
			self.statusView.loadInfoPanel(entities, page)
		self._log.debug('Load panel: {:.2f}'.format(time.time()-tm, 3))


class ActivityView(QtWebKit.QWebView):
	_log = loggers.getLogger(__name__+'.ActivityView')

	def __init__(self, parent, config_page=None):
		super(ActivityView, self).__init__(parent)
		self.config_page = config_page
		self._webView_current_size = (0,0)

		try:
			self.settings().setAttribute(QtWebKit.QWebSettings.PluginsEnabled, True)
			self.page().mainFrame().setScrollBarPolicy(QtCore.Qt.Vertical, QtCore.Qt.ScrollBarAlwaysOn)
			self.page().mainFrame().setScrollBarPolicy(QtCore.Qt.Horizontal, QtCore.Qt.ScrollBarAlwaysOff)
		except:
			self._log.debug('PySide2 can go to hell')

	def loadInfoPanel(self, entities, page):
		self._log.nag('')
		html = [('<body style="background-color: rgb(50,50,50);'
	             '             font-family:arial; font-size:12px; color:rgb(222,222,222)">'),
		         '<div style="background-color: rgb(50,50,50); padding=0px">']
		html.extend(
		    self._getHtml(entities, page))
		html.append('</body>')
		self.setHtml('\n'.join(html))

	def _getHtml(self, entities, page):
		html = self.getSelectionSummary(page)
		if not entities or not entities[0]:
			return html

		entity = entities[0]
		if len(entities)==1:
			import qshot.apps.activity.activity_html as activity_html
			# Hack @40923: Pass page so we can do all the statistics/info stuff
			activity_html = activity_html.get_entity_html(entity['entity_type'], [entity])
			html.append('<div style="padding:10px">%s</div>' % activity_html)

		return html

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
			entity['info'] = eval(entity['_info'])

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
