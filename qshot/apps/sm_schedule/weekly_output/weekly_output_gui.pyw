
from qshot.qt import QtGui, QtCore, Qt,QtWebKit

class WeeklyOutputWidget(QtGui.QWidget):
	def __init__(self, parent=None):
		super(WeeklyOutputWidget, self).__init__(parent)
		layout = QtGui.QVBoxLayout(self)

		self.webview = QtWebKit.QWebView(self)
		#url = str('file:///'+weekly_output.HERE+'/index.htm').replace('\\','/')
		#url = str('file:///C:/qvisten_pipeline/qshot-dev/qshot/apps/sm_schedule/weekly_output/index.htm')
		#load(webview)
	
		self.butt = QtGui.QPushButton('Reload')
		self.butt.clicked.connect(self.load)
	
		layout.addWidget(self.webview)
		layout.addWidget(self.butt)

	def showEvent(self, event):
		super(WeeklyOutputWidget, self).showEvent(event)
		self.load()
	
	def load(self, *x):
		import qshot.apps.sm_schedule.weekly_output.weekly_output as weekly_output
		weekly_output.main()
		url = str('file:///'+weekly_output.HERE+'/index.htm').replace('\\','/')
		self.webview.setUrl(QtCore.QUrl(url))

if __name__=='__main__':
	app = QtGui.QApplication([])	
	widget = WeeklyOutputWidget()
	from qshot.qt.darkscheme import applyScheme
	applyScheme(widget)
	widget.resize(800,830)
	widget.show()
	app.exec_()