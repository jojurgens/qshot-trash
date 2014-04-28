from qshot.qt import QtCore
from qshot import Path
def set_values(self, rows):
	self.current_quicktime = ''
	self.gui.webView.hide()

	self.gui.webView.setMinimumSize(QtCore.QSize(720, 510))
	self.gui.webView.setMaximumSize(QtCore.QSize(720, 500))

	if not self.sidebar:

		if rows[0].get('thumbnail') and rows[0]['thumbnail'].get('movie'):
			self.thumbnail.hide()
			movie_path = rows[0]['thumbnail']['movie']['path'].replace('\\','/')
			html = """
		        <body bgcolor="#444444" padding:0;border:0" padding=0 border=0>
		        <embed src="file:///%s"
		               width="720" height="405"
		               scale=aspect
		               controller=true
		               loop=true
			           showlogo=false
			           BGCOLOR = #444444
		               autoplay=False></embed><br>
		        </body></html>""" % (movie_path)
			if movie_path == self.current_quicktime:
				return
			self.gui.webView.setHtml(html)
			self.current_quicktime = movie_path
			self.gui.webView.show()
##			#prinxt html
##			# embed src="file:///%s" width="600" height="386" scale=tofit controller=true loop=true autoplay=true</pre>
##			import tempfile
##			self.tempfile = Path(tempfile.gettempdir(),
##			                     '/qshot_%s_%s.htm' % (self.projectname, self.page_type))
##			self.gui.webView.setUrl(QtCore.QUrl(self.tempfile.url))
		else:
			self.gui.webView.setHtml('')
			self.thumbnail.show()