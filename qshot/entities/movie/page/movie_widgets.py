import time
import warnings
import qshot
from qshot import Path
import qshot.qt
from qshot.qt import QtGui, QtCore, Qt, QtWebKit
import qshot.icons2 as qicons
from qshot.qt.widgets.stateful import _SplitterWithCustomHandle
import qshot.config.tasks as config_tasks
import qshot.projectpaths.projectpaths as prp


class InfoPanel(QtGui.QWidget):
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
		self._vlcHeight = self.settings().get('vlcHeight', 200)

		mainLayout = QtGui.QVBoxLayout(self)
		self.setLayout(mainLayout)
		self.setContentsMargins(0, 0, 0, 0)
		mainLayout.setContentsMargins(0, 0, 0, 0)

		self.splitter = _SplitterWithCustomHandle(self)
		self.splitter.setOrientation(Qt.Vertical)
		mainLayout.addWidget(self.splitter)

		from qshot.qt.mediaviewer.vlc import gui
		self.vlcWidget = app18.gui.vlc_widget(self)
		self.webView = WebViewPanel(self)

		self.splitter.addWidget(self.vlcWidget)
		self.splitter.addWidget(self.webView)
		print 'BUILT MOVIEPANEL IN', round(time.time()-tm, 3)

	def showEvent(self, event):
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
			print 'DESTROYED', self.vlcWidget.mediaPlayer
			self.vlcWidget.hide()
			if self.vlcWidget.mediaPlayer is not None:
				self.vlcWidget.mediaPlayer.release()
				self.vlcWidget.deleteLater()
			self.vlcWidget =  None


	def loadPanel(self, parentPageData, notes=None, secretArg=''):
		if secretArg!='strutsetryne':qshot.RAISE_HELL('strutsetryne')
		if parentPageData:
			if isinstance(parentPageData, (list,tuple)):
				entity = parentPageData[0]
			else:
				qshot.RAISE_HELL('This hould always be list')
				entity = parentPageData
		else:
			entity = None

		if entity['entity_type']!='Movie':
			self.webView.load(entity, notes)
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
		self.webView.webView.loadInfoPanel(None)

	def getMovie(self, entity):
		if entity['entity_type']=='Movie':
			return entity['path_base']
		elif entity['entity_type']=='Shot':
			if entity['version_latest'] == 'deferred_load':
				return ''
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


class WebViewPanel(QtGui.QWidget): # removed in 2.7 branch
	def __init__(self, parent):
		super(WebViewPanel, self).__init__(parent)
		#self.app18 = qshot.connect_app2018(self, app)
		self.newNoteWidget = None

		# Extra noteBox. Ugly hack from Qshot 2.7 - probably deprecate
		### Pass the NoteApp to NewNoteBox, NOT the main app18!
		##self.newNoteWidget = note.NewNoteBox2(self, noteApp18, None, None)
		###self.newNoteWidget.setStyleSheet('background:pink')
		##self.newNoteWidget.enterKeyPressed.connect(self.saveNote)
		##self.newNoteWidget.saveBitch.connect(self.saveNote)
		###self.newNoteWidget._defaultHeight = None
		if parentPageType=='Movie':
			self.activityView = MovieInfoView(self, objectName+'/movieInfoView')
			self.statusView = None
			self.addTab(self.activityView, ' Info ')
		else:
			self.activityView = ActivityView(self, objectName+'/activityView')
			self.statusView = StatusView(self, objectName+'/statusView')

##	@property
##	def noteApp18(self):
##		# Very hacky way of getting hold of the Note App for the parent page.
##		# Fix later - we just need this to work NOW
			self.addTab(self.activityView, ' Activities ')
			self.addTab(self.statusView, ' Summary ')

	def load(self, entity, notes=None):
		self._current = (entity, notes)
		if self.newNoteWidget:
			self.newNoteWidget.reset()
			self.newNoteWidget.fillStepCombo(entity)
		if entity is None:
			self.activityView.setHtml('')
			if self.statusView:
				self.statusView.setHtml('')
			return

		app = qshot.core.get_app_from_parent(self)
		page = app.page() # fuckit 2.7.2
		entities = page.selectedEntities()

		tm = time.time()
		self.activityView.loadInfoPanel(entities, page, notes)
		if self.statusView:
			self.statusView.loadInfoPanel(entities, page)
		print 'Load panel:', round(time.time()-tm, 3)

	def saveNote(self):
		data = {'author':    qshot.LoggedInUser.name.capitalize(),
		        'link_type': self.noteApp18.context.entity_type,
		        'link_ids':  self.noteApp18.context['id'],
		        'subject':   self.newNoteWidget.f_subject.text(),
		        'content':   self.newNoteWidget.f_content.toPlainText(),
		        'step':      self.newNoteWidget.nb2_stepCombo.get_value()
		        }
		self.noteApp18.SAVE(**data)
		self.load(self._current[0], self.noteApp18.context.notes)

if qshot.qt._PYSIDE2:
	# Seems
	# 	from PySide2.QtWebEngineWidgets import QWebEngineView
	webview = QtGui.QWidget
else:
	webview = QtWebKit.QWebView

class MovieView(webview):
	def __init__(self, parent=None, config_page=None):
		super(MovieView, self).__init__(parent)
		self.config_page = config_page
		self._webView_current_size = (0,0)

		self.webView = self#QtWebKit.QWebView(self)
		self.webView.settings().setAttribute(QtWebKit.QWebSettings.PluginsEnabled, True)
		self.webView.page().mainFrame().setScrollBarPolicy(QtCore.Qt.Vertical, QtCore.Qt.ScrollBarAlwaysOn)
		self.webView.page().mainFrame().setScrollBarPolicy(QtCore.Qt.Horizontal, QtCore.Qt.ScrollBarAlwaysOff)

	def loadInfoPanel(self, entity, notes=None):
		app = qshot.core.get_app_from_parent(self)
		page = app.page() # fuckit 2.7.2
		entities = page.selectedEntities()
		if not entities or not entities[0]:
			#self._setSelectionSummary(page)
			html = [('<body style="color:rgb(230,230,230);'
			         'font-family:arial; font-size:12px">')]
			html.extend(
				self.getSelectionSummary(page))
			self.webView.setHtml('\n'.join(html))
			return

		entity = entities[0]
		if entity and ['entity_type']=='Movie':
			self.loadMovieInfo(entity)
		else:
			if notes and len(entities)==1:
				note_html = []
				#if notes:
				notes = [x for x in notes if not x['closed']]
				closed = [x for x in notes if x['closed']]
				for note in notes:
##					typeIcon = {'sticky': qicons.qshot.sticky.url,
##					            'comment': qicons.qshot.info.url,
##					            'todo': qicons.qshot.todo.url}
					stepConfig = config_tasks.STEPS.get(note['step'])
					if stepConfig and stepConfig.icon:
						icon = '<IMG SRC="%s">' % stepConfig.icon.url
					else:
						icon = '<IMG SRC="%s">' % qicons.shotgun.Task.url

					if note['author']:
						author = note['author'].encode('ascii', 'xmlcharrefreplace')
					else:
						author = 'Unknown Author'
					note_html.append(('{icon} <font color=lightgreen><b>{subject}</b>'
						              ' </font><font color=lightgrey>{author} ({date}) </font>')
						             .format(icon = icon,
						                     subject = ((note['subject'] or note['content'][:100])\
						                                .encode('ascii', 'xmlcharrefreplace')),
						                     author = author,
						                     date = note['created_at'].strftime('%b %d')))
				if closed:
					note_html.append('%i closed notes' % len(closed))
##						note_html.append('<hr style="border-color: rgb(55,55,55);'
##					                     'border-top: 1px dashed #8c8b8b; margin-top:15px">')
##				note_html.append('<div style="font-size:14px;'
##				                 'font-weight:bold; margin-bottom:5px">Activity:</div>')
			else:
				note_html = ''
			# -----------------------------------------------------------------
			if len(entities)==1:
				import qshot.apps.activity.activity_html as activity_html
				activity_html = activity_html.html(entity['entity_type'], [entity], page) # Hack @40923: Pass page so we can do all the statistics/info stuff
			else:
				activity_html = ''

			html = ['<body style="color:rgb(230,230,230); font-family:arial; font-size:12px">']
			html.extend(
			    self.getSelectionSummary(page))

			html.append(('<hr style="border-color: rgb(55,55,55);'
			             'border-top: 1px dashed #8c8b8b; margin-top:5px; margin-bottom:15px">'))

			if note_html:
				note_html = '<br>'.join(note_html)
				html.extend([
				    '<span style="font-size:14px;font-weight:bold;">Notes:</span>',
				    '<div style="padding:10px">%s</div>' % note_html,
				    ('<hr style="border-color: rgb(55,55,55);'
				     'border-top: 1px dashed #8c8b8b; margin-top:5px; margin-bottom:15px">')])

			if activity_html:
				html.extend(['<span style="font-size:14px;font-weight:bold;">Activity:</span>',
			             '<div style="padding:10px">%s</div>' % activity_html])

			self.webView.setHtml('\n'.join(html))

	def getSelectionSummary(self, page):
		import qshot.gui.info as info
		html = []
		hack = info.StatusBarInfo(page.page_type, page.ENTITY_LIST2,
	                              page.selectedEntities())
		text = hack.selectionInfoText(detailed=True)
		html.append('<b>' + text[0] + '</font></b>')

		if len(text)==2:
			html.append('<br>%s<br><br>' % text[1])

		html.extend(hack.selectedTaskInfo())
		return html

##	def _setSelectionSummary(self, page):
##		"""Show *only* selection/tasks summary, not Activity"""
##		html = ['<body style="color:rgb(230,230,230); font-family:arial; font-size:12px">']
##		html.extend(
##		    self.getSelectionSummary(page))
##		self.webView.setHtml('\n'.join(html))

	def loadMovieInfo(self):
		if not entity \
		   or (entity['entity_type']=='Movie' and not entity['path_base'])\
		   or (entity['entity_type']=='Cut' and not entity['movie']):
			self.setHtml('')
			return

		if entity['entity_type']=='Task' and entity['projectname'] != 'odd':
			self.webView.setHtml('<font color=lightgrey>This only works on odd for now, sorry</font>')
			self.webView.show()
			return

		width, height, resized = self._resize_thumb_webview(parent_widget=None)
		if entity['entity_type']=='Movie':
			movie_path = entity['path_base']
		elif entity['entity_type']=='Task':
			if entity['projectname'] == 'odd':
				import qshot.projectpaths.projectpaths_new as prpnew
				ppaths = prpnew.ProjectPaths(entity['projectname'],
				                             entity['code'][:6],
				                             entity['code'][:13], # ok
				                             step=entity['step'])
				movie_path = ppaths.movie_shot

		else:
			movie_path = entity['movie']



		data = ['<table style="font-size:11px; color:rgb(200,200,200);">']

		video_info = self._video_info_table(entity)

		args = {
		    'movie_path': movie_path,
		    'movie_dir': Path(movie_path).parent,
		    'movie_name': Path(movie_path).name,
		    'loop': 0,
		    'volume': 50,
		    'autoplay': 0,
		    'width': width-20,
		    'aspect': float(width-20)/height if width and height else 0,
		    'height': height,
		    'starttime': '',
		    'video_info': '\n'.join(video_info),
		}

##	        <!--<embed src="file:///{movie_path}"
##	               width="{width}" height="{height}"
##	               scale=tofit
##	               controller=true
##	               loop={loop}
##	               {starttime}
##	               volume={volume}
##	               showlogo=false
##	               margin=0
##	               padding=0
##	               BGCOLOR = #444444
##	               autoplay={autoplay}></embed>
##		    <br>
##		    <br>-->
		html = """
	        <body bgcolor="#444444"
		          style="font-size:small; color:rgb(200,200,200); font-family:arial"
		          padding=0 border=0 margin=0>
		    <b style="font-size:normal; color:white">{movie_name}</b>
		    <br>
		    {movie_dir}
		    <!--{width} {height} {aspect}-->
		    <br>
		    <br>
		    {video_info}
	        </body></html>""".format(**args)
		self._current_quicktime = movie_path # wheres this supposed to be set?
		self.webView.setHtml(html)
		self.webView.show()

	def _video_info_table(self, entity):
		if entity['entity_type'] in('Cut','Task'):
			return []
		if 'info' not in entity and entity['_info']:
			entity['info'] = eval(entity['_info'])

		info = ['<table style="font-size:11px; color:rgb(200,200,200)">']

		first_rows = ('Width;Height;Display aspect ratio;Duration;Frame rate;Compression mode;'
	                  'Format;Overall bit rate;Sampling rate;File size').split(';')
		skip = 'Language;Title;Complete name;Scan type;Bit depth;'.split(';')

		for k in first_rows:
			if k in entity.get('info', {}):
				info.append('<tr><td align=right width=150px><b>%s:</b> </td><td> %s</td></tr>' \
			                % (k,entity['info'][k]))
		info.append('<tr><td><br></b> </td><td></td></tr>')

##		for k in sorted(entity['info'].keys()):
##			if k not in first_rows and k not in skip:
##				info.append('<tr><td align=right><b>%s:</b> </td><td> %s</td></tr>' \
##				            % (k,entity['info'][k]))
		info.append('</table>')
		return info


##	def get_preview_area_size(self):
##		size = self.config_page['config_global'].playback['quicktime']
##		if size.get('size_tiny')==True:
##			return 'tiny'
##		elif size.get('size_small')==True:
##			return 'tiny'
##		return 'auto'

	def _resize_thumb_webview(self, parent_widget, size='auto'):
		#LOG('')

		if size=='tiny':
			width,height = 240, int(240/1.777777)
		else:
			container_widget = self.parent()#.gui.mainFrame_right
			#container_widget = self
			rect = container_widget.visibleRegion().boundingRect()
			parent_w, parent_h = rect.width(), rect.height()
			if parent_w == 0 or parent_w == 0:
				print 'WIDGET SIZE IS 0x0. ABORT, DAMNIT'
				return 0,0,0

			width = parent_w - 20 # is scrollbar visible
			if width > 720:
				width = 720
			height = int(width/1.7777)
	##		self.gui.debugLabel.setText('%s %s / %s %s - %s' \
	##		                            % (width, height, parent_w, parent_h, resized ))

		w,h = 12,12

		resized = False
##		if (width, height) != self._webView_current_size:
##			#self.setMinimumHeight(height+20)
##			#self.setMaximumHeight(height+20)
##			self.webView.setMinimumWidth(width)
##			self.webView.setMaximumWidth(width)
##
####			self.webView.setMinimumSize(QtCore.QSize(width+w, height+h))
####			self.webView.setMaximumSize(QtCore.QSize(height, height+h))
##			resized = True
##			self._webView_current_size = (width, height)

		#print 'web ',width, height
		if any([x is None for x in (width, height, resized)]):
			return 0,0,0
		return width, height, resized
