import sys
import qshot
from qshot.qt import QtCore, QtGui, Qg, Qc, Qt
from qshot.qt import QtWebKit
import qshot.qt.qthelpers as qth
import qshot.qt.delayedSignalProxy
from qshot.config import FEATURE, COMMERCIAL, SHITBANG_SPLITTER
from qshot import Path

from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)


class _AutoResizePanel(QtGui.QWidget):
	resized = QtCore.Signal()

	def __init__(self, parent):
		super(_AutoResizePanel, self).__init__(parent)

		self._signalProxy_resized = \
	        qshot.qt.delayedSignalProxy.SignalProxy(self.resized,
		                                            delay = 0.01,
		                                            slot = self._delayedResizeEvent)

	def resizeEvent(self, event):
		super(_AutoResizePanel, self).resizeEvent(event)
		import qshot.gui.pages.details_scratch as FAEN
		reload(FAEN)
		FAEN.resizeButtFucker(self)

	def _delayedResizeEvent(self):
		import qshot.gui.pages.details_scratch as FAEN
		reload(FAEN)
		FAEN._delayedResizeEvent(self)


class _AutoResizeScrollArera(QtGui.QScrollArea):
	resized = QtCore.Signal()

	def __init__(self, parent):
		super(_AutoResizeScrollArera, self).__init__(parent)

		self._signalProxy_resized = \
	        qshot.qt.delayedSignalProxy.SignalProxy(self.resized,
		                                            delay = 0.01,
		                                            slot = self._delayedResizeEvent)

	def _setup(self, daddy):
		self.webView = daddy.gui.webView
		self.thumbSucker = daddy.gui.thumbSucker23
		self.DADDY = daddy
		#self.thumbSucker.setFlat(True)

		self.webView.hide()
		#self.thumbSucker.hide()
##		if hasattr(daddy.gui, 'thumbnailContainer'):
##			daddy.gui.thumbnailContainer.hide()

	def setDefaultSize(self, width, height):
		if width:
			self.setMinimumWidth(width)
			self.setMaximumWidth(width)
		else:
			self.setMinimumWidth(0)
			self.setMaximumWidth(0)

		if height:
			self.setMinimumHeight(height)
			self.setMaximumHeight(height)
		else:
			self.setMinimumHeight(16777215)
			self.setMaximumHeight(16777215)

		QtCore.QTimer.singleShot(3000, lambda: self.setDefaultSize(None, None))

	def resizeEvent(self, event):
		super(_AutoResizeScrollArera, self).resizeEvent(event)
		import qshot.gui.pages.details_scratch as FAEN
		reload(FAEN)
		FAEN.resizeButtFucker(self)

	def _delayedResizeEvent(self):
		import qshot.gui.pages.details_scratch as FAEN
		reload(FAEN)
		FAEN._delayedResizeEvent(self)

class WebView(QtWebKit.QWebView):
	__debug = register_logger(_LOGNAME+'.WebView').debug

	def __init__(self, parent):
		super(WebView, self).__init__(parent)
		self.__debug('')
		self.DICT = self.__dict__
		self.setUrl(Qc.QUrl(''))
		self.settings().setAttribute(QtWebKit.QWebSettings.PluginsEnabled, True)
		self.page().mainFrame().setScrollBarPolicy(Qc.Qt.Vertical, Qc.Qt.ScrollBarAlwaysOff)
		self.page().mainFrame().setScrollBarPolicy(Qc.Qt.Horizontal, Qc.Qt.ScrollBarAlwaysOff)
		if not SHITBANG_SPLITTER:
			self.setMinimumSize(Qc.QSize(615, 400))
		self._currentMovie = ''


	def linkToFormHack(self, detailsPanel):
		self.__debug('')
		self.PANEL = detailsPanel
		self.gui = detailsPanel.gui
		self.projectname = detailsPanel.projectname
		self.config_global = detailsPanel.DADDY.config_global
		self.WEBVIEW = self


	def set_webview(self, movie_path='', resize_only=False, size=None):#, width=720, height=405):
		self.__debug('')
##		if size is None:
##			size = self.PANEL.get_preview_area_size()

		width, height, resized = _resize_thumb_webview(self.PANEL, size)
		self.WEBVIEW.show()

		if movie_path or resize_only:
			if '64-bit' in sys.executable:
				self.WEBVIEW.setHtml('Movie playback is not available in Python 64 bit')
				self.WEBVIEW.show()
				return

			if resize_only:
				movie_path = self._currentMovie
			else:
				if not Path(movie_path).exists():
					self.WEBVIEW.setHtml(movie_path)
					self.WEBVIEW.show()
					print 'Missing file:',movie_path
					return

			args = locals().copy()
			args.update(self.config_global['playback']['quicktime'])
			args['volume'] = [0,100][self.config_global['playback']['quicktime']['play_audio']]
			args['starttime'] = ''
			if not 'solan' in movie_path and 'solan2' not in movie_path:
				args['starttime'] = 'STARTTIME=00:00:00:02'

			html = """
		    <body bgcolor="#444444" padding=0 border=0 margin=0>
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
		           BGCOLOR = #444444
		           autoplay={auto_play}></embed><br> {width} {height}
		    </body></html>""".format(**args)
			self._currentMovie = movie_path # wheres this supposed to be set?
			self.WEBVIEW.setHtml(html)
			self.WEBVIEW.show()
		else:
			self.WEBVIEW.setHtml('')
			self.WEBVIEW.hide()


	def load(self, rows):
		self.__debug('')
		if not isinstance(rows, list):
			rows = [rows]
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

			elif rows and self.projectname=='hakkebakke':
				movie_path = 'N:/hakkebakke/editorial/sequences/%s/shots/animatic/%s_animatic.mov' % (rows[0]['seqname'], rows[0]['code'])
				comp_path = 'N:/hakkebakke/editorial/sequences/%s/shots/comp/%s_comp.mov' % (rows[0]['seqname'], rows[0]['code'])

			elif rows and self.projectname=='odd':
				import qshot.projectpaths.projectpaths_new as prpnew
				shot = rows[0]
				ppaths = prpnew.ProjectPaths(shot['project'],
				                             shot['seqname'],
				                             shot['code'],
				                             step=shot['version_latest']['step'])
				movie_path = ppaths.movie_shot
				#movie_path = 'N:/odd/editorial/sequences/%s/shots/layout/%s_layout.mov' % (rows[0]['seqname'], rows[0]['code'])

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
	__debug = register_logger(_LOGNAME+'.ThumbnailController').debug

	def __init__(self, panel):
		self.__debug('')
		self.panel = panel

	def show(self):
		self.__debug('')
		panel = self.panel
		panel.gui.webView.hide()
##		if hasattr(panel.gui.thumbSucker23, 'initialShowHack'):
##			panel.gui.thumbSucker23.fitHeight()
##		else:
##			QtGui.QApplication.processEvents()
####			panel.gui.thumbSucker23.fitHeight()

		panel.gui.thumbSucker23.initialShowHack = True
		panel.gui.webView.setHtml('')

	def setThumbnail(self, entity):
		self.__debug('')
		panel = self.panel
		if not entity:
			panel.gui.thumbSucker23.setSource(None, None, None)
			return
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

##def setThumbHeight(self, scrollArea, size='auto'):
##	return
##	#LOG('')
##	#if not self.isVisible():
##	#	return
##	w,h = scrollArea.width(), scrollArea.height()
##	h_16_9 = int(w / 1.777777)
##	w_16_9 = int(h * 1.777777)
##
##	if h_16_9 < h:
##		self.resize(w_16_9, h_16_9)
##	else:
##		self.resize(w, h)
####	print 'aaaa', w_16_9, h_16_9
####	if size=='tiny':
####		w,h = 240, int(240/1.777777)
####	self.resize(QtCore.QSize(w,h))
####	#self.setMinimumWidth(w)
####	#self.setMaximumWidth(w)
####	self.setMinimumHeight(h)
####	self.setMaximumHeight(h)
####	if not SHITBANG_SPLITTER:
####		scrollArea.setMinimumHeight(h+0)
####		scrollArea.setMaximumHeight(h+0)
####	#print 'thumb', w,h


def _resize_thumb_webview(parentWidget, size='auto'):
	thumb = parentWidget.gui.thumbSucker23
	width,height = thumb.width(), thumb.height()

##	if size=='tiny':
##		width,height = 240, int(240/1.777777)
##	else:
##		container_widget = parentWidget.gui.mainFrame_right
##		#container_widget = parentWidget.gui.scrollArea
##		rect = container_widget.visibleRegion().boundingRect()
##		parent_w, parent_h = rect.width(), rect.height()
##		if parent_w == 0 or parent_w == 0:
##			print 'WIDGET SIZE IS 0x0. ABORT, DAMNIT'
##			return None, None, None
##
##		width = parent_w - 20 # is scrollbar visible
##		if width > 720:
##			width = 720
##		height = int(width/1.7777)
####		parentWidget.gui.debugLabel.setText('%s %s / %s %s - %s' \
####		                            % (width, height, parent_w, parent_h, resized ))

	w,h = 12,12

##	resized = False
##	if (width, height) != parentWidget._webView_current_size:
##		if not SHITBANG_SPLITTER:
##			parentWidget.gui.TOP_SHITBANG.setMinimumHeight(height+20)
##			parentWidget.gui.TOP_SHITBANG.setMaximumHeight(height+20)
	#parentWidget.gui.webView.setMinimumSize(QtCore.QSize(width+w, height+h))
	parentWidget.gui.webView.setMaximumSize(QtCore.QSize(width+w, height+h))
	resized = True
	parentWidget._webView_current_size = (width, height)

	#print 'web ',width, height
	return width, height, resized


class QuicktimeSettingsMenu(QtGui.QMenu):
	change_preview_size = QtCore.pyqtSignal(str)

	def __init__(self, parent, config_global):
		super(QuicktimeSettingsMenu, self).__init__(parent)
		self.setTearOffEnabled(True)
		self._config = config_global['playback'].get('quicktime', {})
		actionGroup = QtGui.QActionGroup(self)
		actionGroup.setExclusive(True)

##		self._add_action('Play in Rv',            'play_with_rv', actionGroup)
##		self._add_action('Play Quicktime movies', 'play_with_quicktime', actionGroup)
##		self.addSeparator()
		self._add_action('Auto Load Quicktimes',  'auto_load')
		self._add_action('Auto Play Quicktimes',  'auto_play')
		self._add_action('Loop Playback',         'loop')
		self._add_action('Play Audio',            'play_audio')
		self.addSeparator()

		size_actionGroup = QtGui.QActionGroup(self)
		size_actionGroup.setExclusive(True)

####		print 'size_tiny', self._config['size_tiny']
####		print 'size_small', self._config['size_small']
####		print 'size_auto', self._config['size_auto']
		self._config.setdefault('size_tiny', False)
		self._config.setdefault('size_small', False)
		self._config.setdefault('size_auto', True)
		if (self._config['size_tiny'] + self._config['size_small']
		    + self._config['size_auto']) > 1:
			self._config['size_tiny'] = False
			self._config['size_small'] = False
			self._config['size_auto'] = True
##
##
		sz1 = self._add_action('Tiny Player',         'size_tiny',  size_actionGroup)
		sz2 = self._add_action('Small Player',        'size_small', size_actionGroup)
		sz3 = self._add_action('Auto Size Player',    'size_auto',  size_actionGroup)
##
		sz1.triggered.connect(lambda *x: self.change_preview_size.emit('tiny'))
		sz2.triggered.connect(lambda *x: self.change_preview_size.emit('small'))
		sz3.triggered.connect(lambda *x: self.change_preview_size.emit('auto'))

	def _add_action(self, label, key, action_group=None):
		def set_value(key, value):
			self._config[key] = value
			print self._config

		action = qth.makeAction(self, label,
		                        lambda x: set_value(key, x),
		                        checkable=True,
		                        checked=self._config.get(key, False))
		#self.actions[rv_options_key] = action
		if action_group:
			action_group.addAction(action)
		self.addAction(action)
		return action

##if __name__=='__main__':
##	app = QtGui.QApplication([])
##	butt = QtGui.QPushButton('pikk')
##	menu = QuicktimeSettingsMenu(None, {'playback':{'quicktime': {
##			    'play_with_rv': False,
##			    'play_with_quicktime': True,
##			    'auto_load': False,
##			    'auto_play': False,
##			    'loop': False
##		}}})
##	butt.setMenu(menu)
##	butt.show()
##	app.exec_()
##
