
from qshot.qt import QtCore, QtGui, QtWebKit


class ActivityTab(QtGui.QWidget):
	def __init__(self, parent, addTabCallback, config_page, app):
		super(ActivityTab, self).__init__(parent)
		self.config_page = config_page
		self.APP = app
		lay = QtGui.QVBoxLayout(self)
		self.textEdit = QtWebKit.QWebView(self)
		self.DICT = self.__dict__
		#self.textEdit.setAcceptRichText(True)
		#self.textEdit.setStyleSheet('font: 9pt "courier";')
		#self.textEdit.setWordWrapMode(QtGui.QTextOption.NoWrap)


##		lab = QtGui.QLabel('Activity')
##		lab.setStyleSheet('font-size:14px;font-weight:bold')
##		lay.addWidget(lab)
		lay.addWidget(self.textEdit)

##		if addTabCallback:
##			butt = QtGui.QPushButton('Duplicate tab')
##			butt.clicked.connect(addTabCallback)
##			lay.addWidget(butt)

##	def parentPageSelectionChanged(self, view, rows):
##		#import qshot.gui.pages.entity_page_SCRATCH as bab
##		#reload(bab)
##		self.load(view, rows)

	def isVisible(self):
		if self.width() < 20:
			return False
		return super(ActivityTab, self).isVisible()

	def load(self, view, rows):
		if not self.isVisible():
			return
		#print page, widget, view, rows
		if not rows:
			self.clear()
			return
		ids = [x.sourcedata['id'] for x in rows]

		self._do_load(ids)

	def _do_load(self, ids):
		import qshot.api.activity as api_activity
		#reload(api_activity)
		self.textEdit.setHtml('')
		html = api_activity.get_html(self.config_page['page_type'], ids[0])
		self.textEdit.setHtml(html)


	def clear(self):
		self.textEdit.setHtml('')

if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = ActivityTab(None, None)
	widget.show()
	app.exec_()