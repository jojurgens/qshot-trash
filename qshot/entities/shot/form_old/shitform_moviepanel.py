"""This is still in use, but it's old shitcode that should be completely rewritten"""
from __future__ import print_function
import sys
import qshot

from qshot import Path
from qshot.qt import QtCore, QtGui, Qt
from qshot.qt import QtWebKit
import qshot.qt.qthelpers as qth
from qshot.qt.delayedSignalProxy import SignalProxy
from qshot.config import drives # , SHITBANG_SPLITTER
from qshot import Path
import qshot.lib.helpers as h
import qshot.thumbnail

from qshot.loggers2 import getLogger, getLogName
_LOGNAME = getLogName(__file__)
WEBVIEW_ADD_HEIGHT = 0 # 20  # compensate for movie scrub bar when setting height

class _AutoResizeScrollArera(QtGui.QScrollArea):
	resized = QtCore.Signal()

	def __init__(self, parent):
		super(_AutoResizeScrollArera, self).__init__(parent)

		self._signalProxy_resized = SignalProxy(self, self.resized,
		                                        delay = 0.01,
		                                        slot = self._delayedResizeEvent)

	def _setup(self, daddy, splitter):
		self.webView = daddy.gui.webView
		self.thumbSucker = daddy.gui.thumbSucker23
		self.DADDY = daddy
		self.splitter = splitter
		self.webView.hide(secretArgument=34378734)
		#self.setStyleSheet('background-color:red')

	def setDefaultSize(self, width, height):
		return

	def resizeEvent(self, event):
		super(_AutoResizeScrollArera, self).resizeEvent(event)
		if hasattr(self, 'thumbSucker'): #deprecated
			w,h = self.width(), self.height()-WEBVIEW_ADD_HEIGHT
			h2 = int(w / 1.777777)
			if h2 > h:
				w2 = int(h * 1.777777)
	##			print '@2w/h: %i/%i - w2/h2: %i/%i  -- rz: %ix%i' % (w,h,w2,h2,w2, h)
				self.thumbSucker.resize(w2, h)
				self.thumbSucker.setMaximumWidth(w2)
				self.thumbSucker.setMaximumHeight(h)
			else:
				self.thumbSucker.resize(w, h2)
		self.resized.emit()


	def _delayedResizeEvent(self):
		if hasattr(self, 'webView') and self.webView.isVisible():
			self.webView.set_webview(None, True)


# We no longer support QuickTime, so this is no longer needed:
class WebView(QtWebKit.QWebView):
	__debug = getLogger(_LOGNAME+'.WebView').debug

	def __init__(self, parent):
		super(WebView, self).__init__(parent)
		self.__debug('')
		self.DICT = self.__dict__
		if qshot.qt._PYSIDE2:
			return
		self.setUrl(QtCore.QUrl('file://'))
		##self.settings().setAttribute(QtWebKit.QWebSettings.PluginsEnabled, True)
		self.page().mainFrame().setScrollBarPolicy(QtCore.Qt.Vertical, QtCore.Qt.ScrollBarAlwaysOff)
		self.page().mainFrame().setScrollBarPolicy(QtCore.Qt.Horizontal, QtCore.Qt.ScrollBarAlwaysOff)
##		if not SHITBANG_SPLITTER:
##			self.setMinimumSize(QtCore.QSize(615, 400))
		self._currentMovie = ''


	def linkToFormHack(self, detailsPanel):
		self.__debug('')
		self.PANEL = detailsPanel
		self.gui = detailsPanel.gui
		self.projectname = detailsPanel.projectname
		self.config_global = detailsPanel.mainPage.config_global
		self.WEBVIEW = self


	def set_webview(self, movie_path='', resize_only=False, size=None):#, width=720, height=405):
		self.__debug('')
##		if size is None:
##			size = self.PANEL.get_preview_area_size()

		width, height, resized = _resize_thumb_webview(self.PANEL, size)
##		if WEBVIEW_ADD_HEIGHT==0: # hhaaaaa
##			width = width / 100 * 97
##			height = height / 100 * 97
##		# bloody hell
		width = width / 100 * 95
		height += WEBVIEW_ADD_HEIGHT # compensate for scrub bar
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
					print('Missing file:',movie_path)
					return

			args = locals().copy()
			app = qshot.core.get_app_from_parent(self)
			playPrefs = app.preferences2018.playPrefs
			args.update(playPrefs['quicktime'])
			args['volume'] = [0,100][self.config_global['playback']['quicktime']['play_audio']]
			args['starttime'] = ''
			if not 'solan' in movie_path and 'solan2' not in movie_path:
				args['starttime'] = 'STARTTIME=00:00:00:02'

			html = """
		    <body bgcolor="#414141" style="margin:0; padding:0">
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
		           bgcolor = #414141
		           autoplay={auto_play}></embed>
		    </body></html>""".format(**args)
			html = 'xxx'
			self._currentMovie = movie_path # wheres this supposed to be set?
			self.WEBVIEW.setHtml(html)
			self.WEBVIEW.show()
		else:
			self.WEBVIEW.setHtml('')
			self.WEBVIEW.hide()


	def load(self, rows):
		self.__debug('Load movie')
		if not isinstance(rows, list):
			rows = [rows]
		change_movie = False
		if self.PANEL.CONFIG['has_webview']:
			# this is same codeas in set+webview. Clean up after schema refactor
			movie_path = ''
			if rows == qshot._NO_VALUE:
				pass

			elif rows and self.projectname=='solan':
				movie_path = drives.feature+'solan/editorial/reels/assets/%s_comp.mov' % rows[0]['code']

			elif rows and self.projectname=='solan2':
				movie_path = 'C:/qvisten/solan2/editorial/sequences/%s/shots/animatic/%s_animatic_v001.mov' % (rows[0]['seqname'], rows[0]['code'])
				comp_path = 'C:/qvisten/solan2/editorial/sequences/%s/shots/comp/%s_comp.mov' % (rows[0]['seqname'], rows[0]['code'])
				if Path(comp_path).exists():
					movie_path = comp_path

			elif rows and self.projectname in ('hakkebakke','solan3'):
				movie_path = 'N:/%s/editorial/sequences/%s/shots/animatic/%s_animatic.mov' % (self.projectname, rows[0]['seqname'], rows[0]['code'])
				comp_path = 'N:/%s/editorial/sequences/%s/shots/comp/%s_comp.mov' % (self.projectname, rows[0]['seqname'], rows[0]['code'])

			elif rows and self.projectname=='odd':
				import qshot.projectpaths.projectpaths as projectpaths
				shot = rows[0]
				if shot['version_latest'] in ('',None,'deferred_load'):
					movie_path = None
				else:
					ppaths = projectpaths.ProjectPaths(shot['project'],
						                               shot['seqname'],
						                               shot['code'],
						                               step=shot['version_latest']['step'])
					movie_path = ppaths.movie_shot
					#movie_path = 'N:/odd/editorial/sequences/%s/shots/layout/%s_layout.mov' % (rows[0]['seqname'], rows[0]['code'])

			elif rows and self.projectname=='solan2_animatic35':
				# "N:\solan2_animatic35\editorial\sequences\q005.0\shots\animatic\q005.0_s001.0_animatic35.mov"
				movie_path = (drives.feature+'solan2_animatic35/editorial/sequences/%s/shots/animatic/'
							  '%s_animatic35.mov') % (rows[0]['seqname'], rows[0]['code'])

			elif rows and self.projectname=='solan2_animatic4':
				# "N:\solan2_animatic35\editorial\sequences\q005.0\shots\animatic\q005.0_s001.0_animatic35.mov"
				movie_path = (drives.feature+'solan2_animatic4/editorial/sequences/%s/shots/animatic/'
							  '%s_animatic4.mov') % (rows[0]['seqname'], rows[0]['code'])

			elif rows and rows[0].get('thumbnail') and rows[0]['thumbnail'].get('movie'):
				movie_path = rows[0]['thumbnail']['movie']['path'].replace('\\','/')

			else:
				change_movie = True
				movie_path = None

		if not movie_path:
			self.PANEL.gui.movieWarning.setText('')
			self._currentMovie = ''
			movie_path = r"S:/pipeline/resources/universalCountingLeader/universalCountingLeader_1280x720-h264.mov"
			change_movie = True

		if hasattr(self.PANEL.gui, 'movieWarning'):
			self.PANEL.gui.movieWarning.setText('')

		if not self.PANEL.CONFIG['has_webview']:
			self.__debug('Panel does not have a WebView; abort')
		else:
			if self._currentMovie == movie_path:
				self.__debug('Movie already set')
				print('Movie already set', movie_path)
				self.WEBVIEW.show()
			else:
				print('Set movie', movie_path)
				#self.gui.thumbSucker23.hide() # FAEN
				self.set_webview(movie_path)

		self.setDateInfo(rows)


	def hide(self, clear=True, secretArgument=None):
		if secretArgument != 34378734:
			x = 'breakpoint 2016-02-05'
		self.setHtml('')
		self._currentMovie = ''
		super(WebView, self).hide()

	def setDateInfo(self, entities):
		self.PANEL.gui.movieWarning.update(entities[0], self._currentMovie)
##		if not hasattr(self.PANEL.gui, 'movieWarning'):
##			return
##		if not rows\
##		   or not self._currentMovie:
##			self.PANEL.gui.movieWarning.setText('')
##			return
##
##		mov = Path(self._currentMovie)
##		if not mov.exists():
##			self.PANEL.gui.movieWarning.setText('')
##			return
##
##		version = rows[0]['version_latest']
##		v_date = version['newest']
##		m_date = mov.modified().datetime
##		if v_date > m_date:
##			diff = h.time_ago(v_date - m_date).replace(' ago','')
##			self.PANEL.gui.movieWarning.setStyleSheet('color:yellow')
##			self.PANEL.gui.movieWarning.setText('Render: %s\nMovie: %s\nMovie is %s older' \
##			                             % (v_date.strftime('%Y-%m-%d %H.%M.%S'),
##			                                m_date.strftime('%Y-%m-%d %H.%M.%S'),
##			                                diff))
##		else:
##			self.PANEL.gui.movieWarning.setStyleSheet('color:lightgrey')
##			self.PANEL.gui.movieWarning.setText('')



# FilmStrip/Thumbnail methods. This needs some refactor real bad

class ThumbnailController(object):
	__debug = getLogger(_LOGNAME+'.ThumbnailController').debug

	def __init__(self, panel):
		self.__debug('')
		self.panel = panel

	def show(self):
		"""Show thumbnail and hide/clear WebView"""
		self.__debug(self.show.__doc__)
		panel = self.panel
		panel.gui.webView.hide(secretArgument=34378734)
##		panel.gui.thumbSucker23.initialShowHack = True
		panel.gui.thumbSucker23.show()
		panel.gui.thumbSucker23.repaint()

	def setThumbnail(self, entity):
		panel = self.panel
		if not entity:
			self.__debug('Set thumbnail - no entity')
			panel.gui.thumbSucker23.setSource(None, None, None)
			return
##		entity = entity or panel.current_entity
##		if hasattr(panel.gui, 'thumbSucker'):
		if entity['thumbnail']:
##			#panel.gui.thumbSucker.setSource(entity['thumbnail']['thumbnail'],
##			                              entity['thumbnail']['filmstrip'])
			if entity['thumbnail'] in ('deferred',{},None) and entity.get('_thumbnail'):
				# this shouldnt happen here, thats a bug, sir
				import qshot.sql.base as sql
				entity['thumbnail'] = qshot.thumbnail.extract_thumbnail(entity, sql=True)

			if entity['thumbnail'] and entity['thumbnail']['thumbnail']:
				self.__debug('Set thumbnail')
				panel.gui.thumbSucker23.setSource(entity['thumbnail']['thumbnail'],
				                                  entity['thumbnail']['filmstrip'],
				                                  entity['thumbnail'].get('movie'),
				                                  reallyDoShowHaha = False)
				self.show()
				return
		self.__debug('Set thumbnail - no thumbnail')
		panel.gui.thumbSucker23.setSource(None,None,None)


# ------------------------------------------------------------------------------
# A couple of methods for setting size of panel. Dont really belong here, but
# easier to have it all in one place

def _resize_thumb_webview(parentWidget, size='auto'):
	thumb = parentWidget.gui.thumbSucker23
	width,height = thumb.width(), thumb.height()
	w,h = 12, WEBVIEW_ADD_HEIGHT

##	resized = False
##	if (width, height) != parentWidget._webView_current_size:
##		if not SHITBANG_SPLITTER:
##			parentWidget.gui.TOP_SHITBANG.setMinimumHeight(height+20)
##			parentWidget.gui.TOP_SHITBANG.setMaximumHeight(height+20)
	#parentWidget.gui.webView.setMinimumSize(QtCore.QSize(width+w, height+h))
	parentWidget.gui.webView.setMaximumSize(QtCore.QSize(width+w, height+WEBVIEW_ADD_HEIGHT))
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

	def _add_action(self, label, key, action_group=None):
		def set_value(key, value):
			self._config[key] = value
			print(self._config)

		action = qth.makeAction(self, label,
		                        lambda x: set_value(key, x),
		                        checkable=True,
		                        checked=self._config.get(key, False))
		#self.actions[rv_options_key] = action
		if action_group:
			action_group.addAction(action)
		self.addAction(action)
		return action


class MovieAgeWarning(QtGui.QLabel):

	@qshot.catch_errors
	def update(self, entity, movie):
		if not entity or not movie:
			self.setText('')

		mov = Path(movie)
		if not mov.exists():
			self.setText('')
			self.setToolTip('')
			return

		version = entity['version_latest']
		v_date = version['newest']
		m_date = mov.modified().datetime

		if v_date > m_date:
			diff = h.time_ago(v_date - m_date).replace(' ago','')
			self.setToolTip(('<font color=black>'
			                 'Frames rendered: %s<br>'
			                 'Movie created: %s<br>'
			                 'Movie is %s older</font>') \
			                % (v_date.strftime('%Y-%m-%d %H.%M.%S'),
			                   m_date.strftime('%Y-%m-%d %H.%M.%S'),
			                   diff))
			self.setText('Movie is %s older than render' % diff)
		else:
			self.setText('')


##if __name__=='__main__':
##	qapp = QtGui.QApplication([])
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
##	qapp.exec_()
##
