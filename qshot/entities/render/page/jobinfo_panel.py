import qshot
from qshot import Path
from qshot.qt import QtCore, QtGui, QtWebKit
import qshot.icons2 as qicons
import qshot.entities.render.render_reader as render_reader
import qshot.entities.render.render_actions as render_actions
import qshot.gui.pages.tabs.tabpanel as tabpanel
import qshot.ui.qube_info_ui as ui
import qshot.loggers2 as loggers


class JobInfoPanel(tabpanel.PagePanel):
	_widget_namex = 'JobInfoPanel'
	_tabRefactor = True
	_log = loggers.getLogger(__name__+'.PagePanel')

	def buildPanel(self, *args, **kwargs):
		self.content = JobInfoWidget(self)

	def loadPanel(self, parentPageData, secretArg=''):
		if secretArg!='strutsetryne':qshot.RAISE_HELL('strutsetryne')
		self._log.nag('')
		self.content.loadPanel(parentPageData, secretArg='strutsetryne')


class JobInfoWidget(QtGui.QWidget):
	_log = loggers.getLogger(__name__+'.PagePanel')

	def __init__(self, parent):
		super(JobInfoWidget, self).__init__(parent)

		self.ui = ui.Ui_Form()
		self.ui.setupUi(self)
		self.ui.b_open_dest.setIcon(qicons.filetype_folder_open.QIcon)
		self.ui.b_open_source.setIcon(qicons.filetype_folder_open.QIcon)

		self.ui.b_open_source.clicked.connect(lambda: self.openDir('sourcepath'))
		self.ui.b_open_dest.clicked.connect(lambda: self.openDir('destpath'))
		self.ui.w_source.setPlainText('')
		self.ui.w_dest.setPlainText('')

		self.ui.webView = QtWebKit.QWebView(self)
		self.ui.mainLayout.addWidget(self.ui.webView)

		self._threads = []
		self.DICT = self.__dict__
		self.clear()

##		if addTabCallback:
##			butt = QtGui.QPushButton('Duplicate tab')
##			butt.clcked.connect(addTabCallback)
##			self.ui.mainLayout.addWidget(butt)

	def isVisible(self):
		if self.width() < 20:
			return False
		return super(JobInfoWidget, self).isVisible()

	def loadPanel(self, parentPageData, secretArg=''):
		if secretArg!='strutsetryne':qshot.RAISE_HELL('deadDodo')
		if not self.isVisible() or not parentPageData:
			self._log.nag('Clear panel')
			self.clear()
			return
		if qshot.debug.qube_queries:
			job = (parentPageData[0] if isinstance(parentPageData, list)
			       else parentPageData)

			self.jobinfo = render_reader.get_jobinfo(job['id'])
			if not self.jobinfo:
				self.ui.webView.setHtml('')
				return

			html = self.jobinfo['html']

			if job['rendertype'].lower().strip()=='ass':
				assdir = Path(self.jobinfo['destpath']).parent
				if assdir.exists():
					manifest = assdir / '_manifest.txt'
					if manifest.exists():
						html = '<pre style="color:rgb(222,222,222)">%s\n\n\n%s</pre>' % (manifest.read(), html)

			self.ui.webView.setHtml(html)
			self.ui.w_source.setPlainText(self.jobinfo['sourcepath'])
			self.ui.w_dest.setPlainText(self.jobinfo['destpath'])
		else:
			self.ui.webView.setHtml('<font color=lightgrey>Qube not available</font>')

# threading
##		#print page, widget, view, rows
##		self.clear()
##		if rows:
##			if not isinstance(rows[0], dict):
##				rows = [x.sourcedata for x in rows]
##			entity_type = self.config_page['page_type']
##			thread = ActivityLoadThread(self, self.config_page['page_type'], rows)
##			self._threads.append(thread)
##			thread.result.connect(self._do_load)
##			thread.start()
##
##	def _do_load(self, thread, html):
##		#reload(api_activity)
##		self.ui.webView.setHtml('')
##		self.ui.webView.setHtml(html)
##		thread.deleteLater()

	def clear(self):
		self.ui.webView.setHtml('')
		self.ui.b_open_source.setText('')
		self.ui.b_open_dest.setText('')

	def openDir(self, what):
		render_actions.open_dir(what, self.jobinfo['id'], self)


class ActivityLoadThread(QtCore.QThread):
	result = QtCore.Signal(object, unicode)

	def __init__(self, parent, entity_type, entities):
		super(ActivityLoadThread, self).__init__(parent)
		self.entity_type = entity_type
		self.entities = entities

	def run(self):
		import qshot.api.activity as api_activity
		html = api_activity.get_html(self.entity_type, self.entities)
		self.result.emit(self, html)

if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = JobInfoWidget(None, None)
	widget.show()
	app.exec_()