import qshot.programs.hiero.wing
qshot.programs.hiero.wing.Ensure()
import hiero.ui as ui
import hiero.core.events as events
hiero.selectedItems.timelineIn()
gaffel = {}
len(gaffel['x'])
def trackItemsToEntities(trackItem):
	frame = trackItem[0].timelineIn()
	gaffel['x'] = entitiesOnFrame(frame)

def entitiesOnFrame(frame=None):
	if frame is None:
		frame = ui.currentViewer().time()
	qs = ui.QSHOT
	page = qs.current_page()
	if page.page_type != 'Cut':
		return
	cuts = page.ENTITY_LIST2
	import qshot.lib.edl.util as edl_util
	reload(edl_util)
	fasanFitte = edl_util.find(cuts, frame, frame, True)
	print [c['code'] for c in fasanFitte]
	return fasanFitte

def selectionChangedCallback(event):
	selection = event.sender.selection()
	entities = trackItemsToEntities(selection)
	if entities:
		selectQshotRow(entities)

def playbackStoppedCallback(event):
	entities = entitiesOnFrame()
	if entities:
		selectQshotRow(entities)

def selectQshotRow(entities):
	qs = ui.QSHOT
	ui.DONT_DO_SHITBANG = True
	qs.page().selectRows(entities)
	ui.DONT_DO_SHITBANG = False

events.unregisterInterest('kSelectionChanged', selectionChangedCallback)
events.unregisterInterest('kPlaybackStopped', playbackStoppedCallback)
events.registerInterest('kSelectionChanged', selectionChangedCallback)
events.registerInterest('kPlaybackStopped', playbackStoppedCallback)
##events.registerInterest('kSelectionChanged/playbackClipChanged', selectionChanged)






"""
def contextMenuEvent3(event, *args):
    print 'contextMenuEvent3', args
    print event.sender.selection()
    createLocaliseMenuForView('kTimeline/kSpreadsheet', event)

def doThis(*args, **kwargs):
    print 'Do that', args, kwargs

def createLocaliseMenuForView(viewName, event):
    print 'createLocaliseMenuForView ANUS',viewName, "menu: '%s'" %event.menu.title()
    localiseMenu = PySide.QtGui.QMenu("Make Anal")
    action = createMenuAction('sdsdsd', doThis)
    localiseMenu.addAction(action)
    hiero.ui.insertMenuAction(localiseMenu.menuAction(), event.menu)

def createMenuAction(title, method, icon = None ):
  action = PySide.QtGui.QAction(title,None)
  action.setIcon(PySide.QtGui.QIcon(icon))
  action.triggered.connect( method )
  return action


#events.registerInterest("kShowContextMenu/kBin", contextMenuEvent)
events.unregisterInterest("kShowContextMenu/kTimeline", contextMenuEvent2)
events.registerInterest("kShowContextMenu/kTimeline", contextMenuEvent3)
events.registerInterest("kShowContextMenu/kSpreadsheet", timelineSpreadsheetEventHandler)
"""


##def selectionChanged(event):
##	print 'selectionChangedEvent',  event.sender.selection()
##
##def playbackClipChanged(event):
##	print 'playbackClipChanged', event
##def kPlayback(event):
##	print 'kPlayback',event
##events.unregisterInterest('kSelectionChanged', selectionChanged)
##events.registerInterest('kSelectionChanged', selectionChanged)
##events.registerInterest('kSelectionChanged/playbackClipChanged', selectionChanged)




def getFrameSourceFromCurrentViewer():
	# Current Viewer and Player
	import hiero.ui as hi
	cv = hi.currentViewer()
	cp = cv.player()

	# Current Sequence
	seq = cp.sequence().binItem().activeItem()

	# Current time of the Player
	T = cp.time()
	# Current TrackItem of the
	trackItem = seq.trackItemAt(T)

	d = T-trackItem.timelineIn()
	frame = trackItem.sourceIn()+d

	# Source Clip
	fileIn = trackItem.source().mediaSource().firstpath()
	# Now we have to calculate the Source frame of the TrackItem
	return {'viewer': cv,
		    'player': cp,
		    'time': T,
		    'trackItem': trackItem,
		    'timelineIn': trackItem.timelineIn(),
		    'frame': frame,
		    'fileIn': fileIn}

for k, v in getFrameSourceFromCurrentViewer().items():
	print k.ljust(15,'.'),v

from PySide import QtGui
for w in QtGui.QApplication.allWidgets():
	if isinstance(w, QtGui.QMenu):
		w.setTearOffEnabled(True)
	w.setToolTip(str(id(w)))
	if id(w) == 452866760:
		print w
		breaka

w.setMaximumHeight(23)
w.objectName()
w.property()


import threading
runningThreads = threading.enumerate()
.parent()

	#if isinstance(w, QtGui.QLineEdit):
	try:
		value = w.text()
		if value == '398':
			print w
	except:
		pass
	try:
		value = w.value()
		if str(value) == '398':
			print w
	except:
		pass
	try:
		value = w.value()
		if str(value) == '398':
			print w
	except:
		pass



events.unregisterInterest('kPlaybackStarted', playbackStartStop)
events.unregisterInterest('kPlaybackStopped', playbackStartStop)

GLOBALS = {}
def playbackStartStop(event):
	print 'playbackStartStop'
	print dir(event)
	currentFrame = getFrameSourceFromCurrentViewer()
	GLOBALS['currentFrame'] = currentFrame

events.registerInterest('kPlaybackStarted', playbackStartStop)
events.registerInterest('kPlaybackStopped', playbackStartStop)
events.registerInterest('kPlayback', kPlayback)

	hiero.core.events.EventType.kShowContextMenu





"""
Give Me Python Selection

This example adds a right-click Menu to the Timeline, Spreadsheet and Bin
View for getting the current Selection

After running this action, 'hiero.selectedItems' will store the selected
items for use in the Script Editor.

An Action is also added to the Edit Menu, with a keyboard shortcut of
Ctrl/Cmd+Alt+C.

By default in the Bin View, the selection will return the activeItem, i.e.
the Clip or Sequence, rather than the BinItem.

This behaviour can be overridden by changing kAlwaysReturnActiveItem = True to False

This can be set dynamically in the Script editor via:
hiero.plugins.getPythonSelection.SelectedShotAction.kAlwaysReturnActiveItem =
False

v1.3 - Antony Nasce, Oct 19th, 2013

Install in ~/.hiero/Python/Startup
"""
import hiero.core
import hiero.ui
from PySide.QtGui import QAction

class SelectedShotAction(QAction):
	kAlwaysReturnActiveItem = True # Change me to False if you want BinItems rather than Clips/Sequences in the BinView
	def __init__(self):
		QAction.__init__(self, "MonkeyFucker", None)
		self.triggered.connect(self.getPythonSelection)
		hiero.core.events.registerInterest("kShowContextMenu/kTimeline", self.eventHandler)
		hiero.core.events.registerInterest("kShowContextMenu/kBin", self.eventHandler)
		hiero.core.events.registerInterest("kShowContextMenu/kSpreadsheet", self.eventHandler)
		self.setShortcut("Ctrl+Alt+C")
		self._selection = ()

	def getPythonSelection(self):
		"""Get the Python selection and stuff it in: hiero.selectedItems"""
		self.updateActiveViewSelection()

		#print "Python selection stored in: hiero.selectedItems:\n", self._selection
		hiero.selectedItems = self._selection

	def updateActiveViewSelection(self):
		view = hiero.ui.activeView()

		if hasattr(view, 'selection'):
			selection = view.selection()

			# If we're in the BinView, we pretty much always want the activeItem, so whack that in...
			if isinstance(view,hiero.ui.BinView):
				if self.kAlwaysReturnActiveItem:
					self._selection = [(item.activeItem() if hasattr(item,'activeItem') else item) for item in selection]

					# We  special case when a Project is selected, as the default selection method returns a Bin('Sequences') item, not a Project.
					indices_to_replace = [i for i, item in enumerate(self._selection) if (hasattr(item,'parentBin') and isinstance(item.parentBin(), hiero.core.Project))]
					for ix in indices_to_replace:
						self._selection[ix] = self._selection[ix].parentBin()

				else:
					self._selection = selection

			elif isinstance(view,(hiero.ui.TimelineEditor, hiero.ui.SpreadsheetView)):
				self._selection = selection

			# Finally, if there is only one item selected, don't bother returning a tuple, just that item
			if len(self._selection)==1:
				self._selection = self._selection[0]

	def eventHandler(self, event):
		self._selection = () # Clear the curent selection

		# Add the Menu to the right-click menu
		event.menu.addAction( self )

# The act of initialising the action adds it to the right-click menu...
SelectedShotAction = SelectedShotAction()

# And to enable the Ctrl/Cmd+Alt+C, add it to the Menu bar Edit menu...
editMenu = hiero.ui.findMenuAction("Edit")
editMenu.menu().addAction(SelectedShotAction)