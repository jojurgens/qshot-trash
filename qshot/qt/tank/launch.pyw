from qshot.qt import QtGui
import thumbnail_widget

if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = thumbnail_widget.main(None)
	#widget.layout().addWidget(QtGui.QLabel('Try to make your selection as sq'))
	widget.show()
	app.exec_()