
import qshot
import _qshot_bootstrap
from qshot.qt import QtCore, QtGui, QtWebKit

class ActivityTab(QtGui.QWidget):
	def __init__(self, parent, APPX, addTabCallback, config_page):
		super(ActivityTab, self).__init__(parent)
		self.config_page = config_page
		self.appx = qshot.core.connect_to_app2(self, APPX, 'ActivityTab')
		lay = QtGui.QVBoxLayout(self)

		if QtWebKit._ENABLE_QTWEBKIT:
			self.textEdit = QtWebKit.QWebView(self)
		else:
			self.textEdit = QtGui.QTextEdit(self)

		self._threads = []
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
##			butt.clcked.connect(addTabCallback)
##			lay.addWidget(butt)

	def isVisible(self):
		if self.width() < 20:
			return False
		return super(ActivityTab, self).isVisible()

	def load(self, rows, entity_type):
		if not self.isVisible():
			return
		#print page, widget, view, rows
		self.clear()
		if rows:
			if not isinstance(rows[0], dict):
				rows = [x.sourcedata for x in rows]
			entity_type = entity_type or self.config_page['page_type']
			thread = ActivityLoadThread(self, entity_type, rows)
			self._threads.append(thread)
			thread.result.connect(self._do_load)
			thread.start()

		#if not rows:
		#	self.clear()
		#	return
		###try:
		##	ids = [x.sourcedata['id'] for x in rows]
		##except:
		##	ids = [x['id'] for x in rows]
		##
		##self._do_load(ids)

	def _do_load(self, thread, html):
		if not QtWebKit._ENABLE_QTWEBKIT:
			self.textEdit.setText(html)
		else:
			self.textEdit.setHtml('')
			self.textEdit.setHtml(html)
		thread.deleteLater()

	def clear(self):
		self.textEdit.setHtml('')


class ActivityLoadThread(QtCore.QThread):
	result = QtCore.Signal(object, unicode)

	def __init__(self, parent, entity_type, entities):
		super(ActivityLoadThread, self).__init__(parent)
		self.entity_type = entity_type
		self.entities = entities

	def run(self):
		import qshot.apps.activity.activity_html as activity_html
		html = activity_html.get_entity_html(self.entity_type, self.entities)
		self.result.emit(self, html)


if __name__=='__main__':
	qapp = QtGui.QApplication([])
	import qshot.core
	app = qshot.core.DemoApplication(id_2018=['qshot', 'ActivityTabDemo'])
	widget = ActivityTab(None, app, None, None)
	app.gui.apply_dark_scheme()
	widget.show()
	widget.load([{'id': 33379, 'entity_type':'Shot'}],
	            entity_type = 'Shot')
	qapp.exec_()