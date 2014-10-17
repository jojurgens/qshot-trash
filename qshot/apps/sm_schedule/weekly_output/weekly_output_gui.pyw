import qshot.apps.sm_schedule.weekly_output.weekly_output as weekly_output
from qshot.qt import QtGui, QtCore, Qt,QtWebKit

if __name__=='__main__':
	app = QtGui.QApplication([])
	mainWidget = QtGui.QWidget()
	layout = QtGui.QVBoxLayout(mainWidget)

	webview = QtWebKit.QWebView(mainWidget)
	url = str('file:///'+weekly_output.HERE+'/index.htm').replace('\\','/')
	#url = str('file:///C:/qvisten_pipeline/qshot-dev/qshot/apps/sm_schedule/weekly_output/index.htm')
	webview.setUrl(QtCore.QUrl(url))
	print url

	butt = QtGui.QPushButton('Reload')

	layout.addWidget(webview)
	layout.addWidget(butt)

	mainWidget.show()
	app.exec_()