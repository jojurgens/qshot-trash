import sys
if 'hiero' in sys.executable:
	if r'C:\qvisten_pipeline\python\py26-x64' not in sys.path:
		sys.path.insert(0, r'C:\qvisten_pipeline\python\py26-x64')
	import MySQLdb
	import _pyqt
import qshot.gui.main as qshot_main
import weakref

class HieroQshot(qshot_main.QshotWindow):
	pass



def currentProject(): # probably stupid
	cv = hiero.ui.currentViewer()
	player = cv.player()
	sequence = player.sequence()
	return sequence.project()

def findAllItems(rootbin, clips=None, sequences=None):

	"""Recursively find all clips and sequences in a bin.
     If started from the root bin of a project it will return
     all clips and sequences in the entire project.
	 """
	if not rootbin:
		currentProject().clipsBin()
	if not isinstance(rootbin, list):
		rootbin = [rootbin]
	for s in rootbin:
		if isinstance(s, hiero.core.Bin):
			for item in s.items():
				if isinstance(item, hiero.core.BinItem) and hasattr(item, "activeItem"):
					if isinstance(item.activeItem(), hiero.core.Clip):
						clips.append(item.activeItem())
					if isinstance(item.activeItem(), hiero.core.Sequence):
						sequences.append(item.activeItem())
				elif isinstance(item, hiero.core.Bin):
					findAllItems([item], clips, sequences)
		elif isinstance(s, hiero.core.BinItem) and hasattr(s, "activeItem"):
			if isinstance(s.activeItem(), hiero.core.Clip):
				clips.append(s.activeItem())
			if isinstance(s.activeItem(), hiero.core.Sequence):
				sequences.append(s.activeItem())

	return clips, sequences

def currentProject(): # probably stupid
	cv = hiero.ui.currentViewer()
	player = cv.player()
	sequence = player.sequence()
	return sequence.project()


"""
 cv = hiero.ui.currentViewer()
        player = cv.player()
        sequence = player.sequence()


	def goToResult(self):
		currentTrackItem = self.resultSelectionChanged()
		self.goToShot(currentTrackItem)

	def goToShot(self, trackItem):
		'''Go to the track item in the sequence.
		'''
		if not trackItem:
			return
		sequence = trackItem.parentSequence()

		cv = self.findViewer(sequence)
		if not cv:
			cv = hiero.ui.currentViewer()
			p = cv.player()
			p.setSequence(sequence)
		tIn = trackItem.timelineIn()
		cv.setTime(tIn)
		tl = hiero.ui.findMenuAction("Show Timeline Editor")
		settings = hiero.core.ApplicationSettings()
		tl.trigger()

		startView = hiero.ui.activeView()
		np = hiero.ui.findMenuAction("Next Pane")
		while not isinstance(hiero.ui.activeView(), hiero.ui.TimelineEditor):
			np.trigger()
			if hiero.ui.activeView() == startView:
				return None

		activeView = hiero.ui.activeView()
		if isinstance(activeView, hiero.ui.TimelineEditor):
			activeView.selectNone()
		if isinstance(activeView, hiero.ui.TimelineEditor) and activeView.sequence() == trackItem.sequence():
			activeView.setSelection(trackItem.linkedItems())
		QApplication.processEvents()
		sequence.editFinished()

		# Return focus to the search text field
		# Comment this out if you want focus to stay on the track item
		self.searchTextField.setFocus()

"""

def main():
	#import wing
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
		hiero_ui.QSHOT = weakref.proxy(gui)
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