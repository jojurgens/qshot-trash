import qshot.apps.sm_schedule.weekly_output.weekly_output as weekly_output
from qshot.qt import QtGui, QtCore, Qt,QtWebKit

def load(webview):
	weekly_output.main()
	url = str('file:///'+weekly_output.HERE+'/index.htm').replace('\\','/')
	webview.setUrl(QtCore.QUrl(url))

if __name__=='__main__':
	app = QtGui.QApplication([])
	mainWidget = QtGui.QWidget()
	layout = QtGui.QVBoxLayout(mainWidget)

	webview = QtWebKit.QWebView(mainWidget)
	#url = str('file:///'+weekly_output.HERE+'/index.htm').replace('\\','/')
	#url = str('file:///C:/qvisten_pipeline/qshot-dev/qshot/apps/sm_schedule/weekly_output/index.htm')
	load(webview)

	butt = QtGui.QPushButton('Reload')
	butt.clicked.connect(lambda *x: load(webview))

	layout.addWidget(webview)
	layout.addWidget(butt)

	from qshot.qt.darkscheme import applyScheme
	applyScheme(mainWidget)
	mainWidget.resize(800,475)
	mainWidget.show()
	app.exec_()