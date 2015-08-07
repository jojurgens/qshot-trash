import qshot
from qshot.qt import QtCore, QtGui, Qg, Qc, Qt
from qshot.qt import QtWebKit
from qshot.config import FEATURE, COMMERCIAL
from qshot import Path


class WebView(QtWebKit.QWebView):

	def __init__(self, parent):
		super(WebView, self).__init__(parent)
		self.DICT = self.__dict__
		self.setUrl(Qc.QUrl(''))
		self.settings().setAttribute(QtWebKit.QWebSettings.PluginsEnabled, True)
		self.page().mainFrame().setScrollBarPolicy(Qc.Qt.Vertical, Qc.Qt.ScrollBarAlwaysOff)
		self.page().mainFrame().setScrollBarPolicy(Qc.Qt.Horizontal, Qc.Qt.ScrollBarAlwaysOff)
		self.setMinimumSize(Qc.QSize(615, 400))
		self._currentMovie = ''


	def linkToFormHack(self, detailsPanel):
		self.PANEL = detailsPanel
		self.gui = detailsPanel.gui
		self.projectname = detailsPanel.projectname
		self.config_global = detailsPanel.DADDY.config_global
		self.WEBVIEW = self


	def set_webview(self, movie_path='', resize_only=False, size=None):#, width=720, height=405):
		#LOG('')
		#parent_widget.setStyleSheet('')
		if size is None:
			size = self.PANEL.get_preview_area_size()

		width, height, resized = _resize_thumb_webview(self.PANEL, size)
		self.WEBVIEW.show()

		if movie_path or resize_only:
			if resize_only:
				movie_path = self._currentMovie
			else:
				if not Path(movie_path).exists():
					self.WEBVIEW.setHtml(movie_path)
					self.WEBVIEW.show()
					print 'Missing file:',movie_path
					return
				self.gui.thumbnailContainer.hide()

			args = locals().copy()
			args.update(self.config_global['playback']['quicktime'])
			args['volume'] = [0,100][self.config_global['playback']['quicktime']['play_audio']]
			args['starttime'] = ''
			if not 'solan' in movie_path and 'solan2' not in movie_path:
				args['starttime'] = 'STARTTIME=00:00:00:02'
			# #444444
			html = """
		    <body bgcolor="green" padding=0 border=0 margin=0>
		    <embed src="file:///{movie_path}"
		           width="{width}" height="{height}"
		           scale=tofit
		           controller=true
		           loop={loop}
		           {starttime}
		           volume={volume}
		           showlogo=false
		           margin=0
		           padding=0
		           BGCOLOR = green
		           autoplay={auto_play}></embed><br> {width} {height}
		    </body></html>""".format(**args)
			self._currentMovie = movie_path # wheres this supposed to be set?
			self.WEBVIEW.setHtml(html)
			self.WEBVIEW.show()
		else:
			self.WEBVIEW.setHtml('')
			self.WEBVIEW.hide()


	def load(self, rows):
		#LOG('')
		change_movie = False
		if self.PANEL.CONFIG['has_webview']:
			# this is same codeas in set+webview. Clean up after schema refactor
			movie_path = ''
			if rows == qshot.NO_VALUE:
				pass

			elif rows and self.projectname=='solan':
				movie_path = FEATURE+'solan/editorial/reels/assets/%s_comp.mov' % rows[0]['code']

			elif rows and self.projectname=='solan2':
				movie_path = 'C:/qvisten/solan2/editorial/sequences/%s/shots/animatic/%s_animatic_v001.mov' % (rows[0]['seqname'], rows[0]['code'])
				comp_path = 'C:/qvisten/solan2/editorial/sequences/%s/shots/comp/%s_comp.mov' % (rows[0]['seqname'], rows[0]['code'])
				if Path(comp_path).exists():
					movie_path = comp_path

			elif rows and self.projectname=='solan2_animatic35':
				# "N:\solan2_animatic35\editorial\sequences\q005.0\shots\animatic\q005.0_s001.0_animatic35.mov"
				movie_path = (FEATURE+'solan2_animatic35/editorial/sequences/%s/shots/animatic/'
							  '%s_animatic35.mov') % (rows[0]['seqname'], rows[0]['code'])

			elif rows and self.projectname=='solan2_animatic4':
				# "N:\solan2_animatic35\editorial\sequences\q005.0\shots\animatic\q005.0_s001.0_animatic35.mov"
				movie_path = (FEATURE+'solan2_animatic4/editorial/sequences/%s/shots/animatic/'
							  '%s_animatic4.mov') % (rows[0]['seqname'], rows[0]['code'])

			elif rows and rows[0].get('thumbnail') and rows[0]['thumbnail'].get('movie'):
				movie_path = rows[0]['thumbnail']['movie']['path'].replace('\\','/')

			else:
				change_movie = True
				movie_path = None

		if not movie_path:
			self._currentMovie = ''
			movie_path = r"S:/pipeline/resources/universalCountingLeader/universalCountingLeader_1280x720-h264.mov"
			change_movie = True

		if self._currentMovie != movie_path and self.PANEL.CONFIG['has_webview']:
			self.set_webview(movie_path)



# FilmStrip/Thumbnail methods. Thios needs some refactor real bad

class ThumbnailController(object):
	def __init__(self, panel):
		self.panel = panel

	def show(self):
		panel = self.panel
		#self.__debug('DetailsTab.show_webview')
		panel.gui.webView.hide()
		#panel.gui.thumbSucker23.resize(QtCore.QSize(panel.gui.thumbSucker23.width(),
		#                                           panel.gui.webView.height()))
		#panel.gui.thumbSucker23.setMinimumHeight(h)
		#if panel.initial_values:
		#	panel._set_filmstrip(panel.initial_values[0])
		#if hasattr(panel.gui, 'thumbSucker23'):
		panel.gui.thumbnailContainer.show()
		if hasattr(panel.gui.thumbSucker23, 'initialShowHack'):
			panel.gui.thumbSucker23.fitHeight()
		else:
			QtGui.QApplication.processEvents()
			panel.gui.thumbSucker23.fitHeight()

		panel.gui.thumbSucker23.initialShowHack = True
##		if panel.initial_values:
##			panel._set_filmstrip(panel.initial_values[0])
##		else:
##			print 'no filmstrip'
		panel.gui.webView.setHtml('')

	def setThumbnail(self, entity):
		#self.__debug('')
		panel = self.panel
		entity = entity or panel.current_entity
		#if hasattr(panel.gui, 'thumbSucker'):
		if entity['_thumbnail']:
			#panel.gui.thumbSucker.setSource(entity['thumbnail']['thumbnail'],
			#                               entity['thumbnail']['filmstrip'])
			if entity['thumbnail'] in ('deferred',{},None):
				# this shouldnt happen here, thats a bug, sir
				import qshot.sql.base as sql
				entity['thumbnail'] = sql.extract_thumbnail(entity['_thumbnail'])

			if entity['thumbnail'] and entity['thumbnail']['thumbnail']:
				panel.gui.thumbSucker23.setSource(entity['thumbnail']['thumbnail'],
			                                     entity['thumbnail']['filmstrip'],
			                                     entity['thumbnail'].get('movie'))
		else:
			panel.gui.thumbSucker23.setSource(None,None,None)


# ------------------------------------------------------------------------------
# A couple of methods for setting size of panel. Dont really belong here, but
# easier to have it all in oneplace

def setThumbHeight(self, scrollArea, size='auto'):
	#LOG('')
	#if not self.isVisible():
	#	return
	w,h = self.width(), self.height()
	h = int(w / 1.777777)
	if size=='tiny':
		w,h = 240, int(240/1.777777)
	self.resize(QtCore.QSize(w,h))
	#self.setMinimumWidth(w)
	#self.setMaximumWidth(w)
	self.setMinimumHeight(h)
	self.setMaximumHeight(h)
	scrollArea.setMinimumHeight(h+0)
	scrollArea.setMaximumHeight(h+0)
	#print 'thumb', w,h


def _resize_thumb_webview(parentWidget, size='auto'):
	#LOG('')

	if size=='tiny':
		width,height = 240, int(240/1.777777)
	else:
		container_widget = parentWidget.gui.mainFrame_right
		#container_widget = parentWidget.gui.scrollArea
		rect = container_widget.visibleRegion().boundingRect()
		parent_w, parent_h = rect.width(), rect.height()
		if parent_w == 0 or parent_w == 0:
			print 'WIDGET SIZE IS 0x0. ABORT, DAMNIT'
			return None, None, None

		width = parent_w - 20 # is scrollbar visible
		if width > 720:
			width = 720
		height = int(width/1.7777)
##		parentWidget.gui.debugLabel.setText('%s %s / %s %s - %s' \
##		                            % (width, height, parent_w, parent_h, resized ))

	w,h = 12,12

	resized = False
	if (width, height) != parentWidget._webView_current_size:
		parentWidget.gui.scrollArea.setMinimumHeight(height+20)
		parentWidget.gui.scrollArea.setMaximumHeight(height+20)
		parentWidget.gui.webView.setMinimumSize(QtCore.QSize(width+w, height+h))
		parentWidget.gui.webView.setMaximumSize(QtCore.QSize(height, height+h))
		resized = True
		parentWidget._webView_current_size = (width, height)

	#print 'web ',width, height
	return width, height, resized