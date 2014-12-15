from qshot.qt import QtGui, QtCore, Qt, QtWebKit


class MovieView(QtGui.QWidget):
	def __init__(self, parent=None):
		super(MovieView, self).__init__(parent)
		lay = QtGui.QHBoxLayout(self)

		self.webView = QtWebKit.QWebView(self)
		self.webView.setUrl(QtCore.QUrl(''))
		self.webView.settings().setAttribute(QtWebKit.QWebSettings.PluginsEnabled, True)
		self.webView.page().mainFrame().setScrollBarPolicy(QtCore.Qt.Vertical, QtCore.Qt.ScrollBarAlwaysOff)
		self.webView.page().mainFrame().setScrollBarPolicy(QtCore.Qt.Horizontal, QtCore.Qt.ScrollBarAlwaysOff)
		#self.webView.setMinimumSize(QtCore.QSize(615, 400))

		lay.addWidget(self.webView)

	def get_preview_area_size(self):
		return 614, 400

	def load(self, entity):
		self.webView.setUrl(QtCore.QUrl('file:///'+entity['path_base']))

	def setMovie(self, entity, parent_widget=None): # Details.show_webview
		# set_webviewBABY(self, rows or self.initial_values)
		# details.scratch.set_webview
		#LOG('')
		if parent_widget:
			parent_widget.setStyleSheet('')
		if size is None:
			size = self.get_preview_area_size()

		width, height, resized = self._resize_thumb_webview(parent_widget, size)
		#self.webView.show() @details

		if movie_path or resize_only:
			if resize_only:
				movie_path = self._current_quicktime
			else:
				if not Path(movie_path).exists():
					self.webView.setHtml(movie_path)
					self.webView.show()
					print 'Missin file:',movie_path
					return
				parent_widget.gui.thumbnailContainer.hide()

			args = locals().copy()
			args.update(self.DADDY.config_global['playback']['quicktime'])
			args['volume'] = [0,100][self.DADDY.config_global['playback']['quicktime']['play_audio']]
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
			self._current_quicktime = movie_path # wheres this supposed to be set?
			self.webView.setHtml(html)
			self.webView.show()
		else:
			self.webView.setHtml('')
			self.webView.hide()

