import sys
if 'hiero' in sys.executable:
	if r'C:\qvisten_pipeline\python\py26-x64' not in sys.path:
		sys.path.insert(0, r'C:\qvisten_pipeline\python\py26-x64')
		import MySQLdb
		import _pyqt
import qshot.gui.main as qshot_main
import weakref

class HieroQshot(qshot_main.QshotWindow):
##	def on_after_selection_changed_DATA(self, page, view, selected):
##		#import qshot.programs.hiero.wing
##		print 'on_after_selection_changed_DATA', selected

	def on_after_selection_changed_DATA(self, page, view, selected):
		import qshot.programs.hiero.hiero_qshot as hiero_qshot
		reload(hiero_qshot)
		hiero_qshot.selectTrackItems(selected)
		self.statusbar_contents.set_info('', page) #
		print 'on_after_selection_changed_DATA'

def selectTrackItems(selected):
	import hiero
	viewer = hiero.ui.currentViewer()
	sequence = viewer.player().sequence()
	if not sequence:
		return
	trackItems = sequence.videoTracks()[0].items()
	#trackItems = dict((t.timelineIn(),t) for t in trackItems)
	selectTracks = []
	selectedRows_startFrames = dict((int(x.sourcedata['edit_in']), x.sourcedata)
	                                for x in selected)
	for trackItem in trackItems:
		if int(trackItem.timelineIn()) in selectedRows_startFrames:
			selectTracks.append(trackItem)

	if selectTracks:
		viewer.setTime(selectTracks[0].timelineIn())
		startView = hiero.ui.activeView()
		np = hiero.ui.findMenuAction("Next Pane")
		while not isinstance(hiero.ui.activeView(), hiero.ui.TimelineEditor):
			np.trigger()
			if hiero.ui.activeView() == startView:
				return None
		activeView = hiero.ui.activeView()
		#if not activeView:
		#	activeView = hiero.ui.currentViewer()
		if isinstance(activeView, hiero.ui.TimelineEditor):
			activeView.selectNone()
		if isinstance(activeView, hiero.ui.TimelineEditor) and activeView.sequence() == selectTracks[0].sequence():
			items = []
			for trk in selectTracks:
				items.extend(trk.linkedItems())
			activeView.setSelection(items)


def main():
	#import wing
	import qshot.programs.hiero.wing
	import hiero.ui as hiero_ui
	if hasattr(hiero_ui, 'QSHOT'):
		hiero_ui.QSHOT.setVisible(True)
	else:
##		from PyQt4 import QtGui, QtCore
##		app = QtGui.QApplication.instance()
##		mainWindow = [x for x in app.topLevelWidgets() \
##		              if isinstance(x, QtGui.QMainWindow)]
##		parentWidget = mainWindow[0].centralWidget() if mainWindow else None
##		gui = HieroQshot(parentWidget)
		gui = HieroQshot()
		hiero_ui.QSHOT = gui#weakref.proxy(gui)
		gui.show()
		gui.raise_()

if __name__=='__main__':
	import qshot
	qshot.EXECUTABLE = 'hiero'
	from qshot.qt import QtGui
	app = QtGui.QApplication([])
	widget = HieroQshot()
	widget.show()
	app.exec_()