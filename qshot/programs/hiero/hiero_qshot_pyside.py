import sys
from PySide import QtGui, QtCore
if 'hiero' in sys.executable:
	if r'C:\qvisten_pipeline\python\py26-x64' not in sys.path:
		sys.path.insert(0, r'C:\qvisten_pipeline\python\py26-x64')
	import MySQLdb


##import qshot.gui.main as qshot_main
##import weakref
##
##class HieroQshot(qshot_main.QshotWindow):
####	def on_after_selection_changed_DATA(self, page, view, selected):
####		#import qshot.programs.hiero.wing
####		print 'on_after_selection_changed_DATA', selected
##
##	def on_after_selection_changed_DATA(self, page, view, selected):
##		import qshot.programs.hiero.hiero_qshot_pyside as hiero_qshot
##		reload(hiero_qshot)
##		hiero_qshot.selectTrackItems(selected)
##		self.statusbar_contents.set_info('', page) #
##		print 'on_after_selection_changed_DATA'
##
##def selectTrackItems(selected):
##	import hiero
##	viewer = hiero.ui.currentViewer()
##	sequence = viewer.player().sequence()
##	if not sequence:
##		return
##	trackItems = sequence.videoTracks()[0].items()
##	#trackItems = dict((t.timelineIn(),t) for t in trackItems)
##	selectTracks = []
##	selectedRows_startFrames = dict((int(x.sourcedata['edit_in']), x.sourcedata)
##	                                for x in selected)
##	for trackItem in trackItems:
##		if int(trackItem.timelineIn()) in selectedRows_startFrames:
##			selectTracks.append(trackItem)
##
##	if selectTracks:
##		viewer.setTime(selectTracks[0].timelineIn())


def main(wing=False):
	if wing:
		import qshot.hiero.commands as cmd
		cmd.wing()


	from qshot.programs.hiero.hiero_qshot import HieroQshot
	import hiero.ui as hiero_ui
##	from qshot.qt import QtGui, Qt
##	hiero_ui.mainWindow().setCursor(Qt.BusyCursor)

	if hasattr(hiero_ui, 'QSHOT'):
		hiero_ui.QSHOT.setVisible(True)
	else:
		wm = hiero_ui.windowManager()
		def panelWidget(name, title):
			widget = QtGui.QWidget()
			layout = QtGui.QVBoxLayout(widget)
			widget.setWindowTitle(title)
			widget.setObjectName(name)
			wm.addWindow(widget)
			return widget

		noteWidget = panelWidget('qshot_notes', 'Qshot Notes')
		infoWidget = panelWidget('qshot_cutInfo', 'Qshot Cut Info')
		#noteWidget.setCursor(QtCore.Qt.BusyCursor)
		gui = HieroQshot(noteWidget, infoWidget)
		gui.windowSetPage('Cut', 'knutsen')

		hiero_ui.QSHOT = gui#weakref.proxy(gui)
		import __main__
		setattr(__main__, 'QSHOT', gui)

		widget = gui.centralWidget()
		widget.setWindowTitle("Qshot")
		widget.setObjectName('qshot')
		wm.addWindow(widget)

		gui.show()
		import qshot.gui.main
		qshot.gui.main.SPLASH.hide()
##		hiero_ui.mainWindow().setCursor(Qt.ArrowCursor)
		return gui

if __name__=='__main__':
	import qshot
	qshot.EXECUTABLE = 'hiero'
	from qshot.qt import QtGui
	qapp = QtGui.QApplication([])
	widget = HieroQshot()
	widget.show()
	qapp.exec_()