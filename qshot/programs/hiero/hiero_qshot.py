import sys
if 'hiero' in sys.executable:
	if r'C:\qvisten_pipeline\python\py26-x64' not in sys.path:
		sys.path.insert(0, r'C:\qvisten_pipeline\python\py26-x64')
		import MySQLdb
		import _pyqt
import qshot.gui.main as qshot_main
import weakref

class HieroQshot(qshot_main.QshotWindow):
	def __init__(self, _NOTES_DADDY_WIDGET_HACK, _INFO_DADDY_WIDGET_HACK):
		self._NOTES_DADDY_WIDGET_HACK = _NOTES_DADDY_WIDGET_HACK
		self._INFO_DADDY_WIDGET_HACK = _INFO_DADDY_WIDGET_HACK
		super(HieroQshot, self).__init__()

##	def on_after_selection_changed_DATA(self, page, view, selected):
##		#import qshot.programs.hiero.wing
##		print 'on_after_selection_changed_DATA', selected

	def on_after_selection_changed_DATA(self, page, view, selected):
		import qshot.programs.hiero.hiero_qshot as hiero_qshot
		reload(hiero_qshot)
		hiero_qshot.selectTrackItems(selected)
		self.statusbar_contents.set_info('', page) #

def selectTrackItems(selected):
	import hiero
	if hasattr(hiero.ui, 'DONT_DO_SHITBANG')\
	   and hiero.ui.DONT_DO_SHITBANG:
		return
	viewer = hiero.ui.currentViewer()
	sequence = viewer.player().sequence()
	selectedRows_startFrames = dict((int(x.sourcedata['edit_in']), x.sourcedata)
	                                for x in selected)
	if not sequence:
		return

	selectItems = []
	for videoTrack in sequence.videoTracks():
		# Add all trackItems, regadless of which track it is on, to list of items to select
		trackItems = videoTrack.items()
		#trackItems = dict((t.timelineIn(),t) for t in trackItems)
		for trackItem in trackItems:
			if int(trackItem.timelineIn()) in selectedRows_startFrames:
				selectItems.append(trackItem)

	if selectItems:
		viewer.setTime(selectItems[0].timelineIn())
		startView = hiero.ui.activeView()
		np = hiero.ui.findMenuAction("Next Pane")
		i = 0
		while i<100 and not isinstance(hiero.ui.activeView(), hiero.ui.TimelineEditor):
			i += 1
			np.trigger()
##			if hiero.ui.activeView() == startView:
##				print 'Found no view'
##				#return None
		activeView = hiero.ui.activeView()
		if not activeView:
			activeView = hiero.ui.currentViewer()
		if isinstance(activeView, hiero.ui.TimelineEditor):
			activeView.selectNone()
		if isinstance(activeView, hiero.ui.TimelineEditor) \
		   and activeView.sequence() == selectItems[0].sequence():
			items = []
			for trk in selectItems:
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

from PySide import QtGui
for w in QtGui.QApplication.allWidgets():
	if isinstance(w, QtGui.QMenu):
		w.setTearOffEnabled(True)

if __name__=='__main__':
	import qshot
	qshot.EXECUTABLE = 'hiero'
	from qshot.qt import QtGui
	app = QtGui.QApplication([])
	widget = HieroQshot()
	widget.show()
	app.exec_()