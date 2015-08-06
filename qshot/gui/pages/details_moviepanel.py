import qshot
from qshot.qt import Qg, Qc, Qt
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
			self.set_webview(self, movie_path)


	def set_webview(self, parent_widget, movie_path='', resize_only=False, size=None):#, width=720, height=405):
		#LOG('')
		parent_widget.setStyleSheet('')
		if size is None:
			size = self.PANEL.get_preview_area_size()

		width, height, resized = self.PANEL._resize_thumb_webview(parent_widget, size)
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