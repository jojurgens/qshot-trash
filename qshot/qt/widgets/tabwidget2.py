import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.style as qtstyle
from qshot import loggers
import qshot.icons2 as qicons
from qshot.qt.widgets import stateful2

if qshot.TYPE_CHECKING:
	from qshot.gui.pages import _stuff
	from  qshot.core import application, app_2022


# type: ignore
# CONSTANT TO SWITCH BETWEEN DIFFERENT IMPLEMENTATIONS OF toggleCollapse
# 0 = original code (with insane inline comments added)
# 1 = minimally refactored version that works more consistently
# 2 = version that uses a separate Toggler class
TOGGLER_MODE = 2


class FunkyTabWidgetNew(QtGui.QTabWidget, stateful2.StatefulWidget):
	# Extracting this from stateful2.StatefulTabWidget
	_log = loggers.getLogger(__name__+'.FunkyTabWidgetNew')

	def __init__(
		    self,
			parent, # type: _stuff.EntityPage_mainWidget
		    app, # type: application.Application | app_2022.CoreApp
		    objectName, # type: str
		    parentSplitter = None, # type: stateful2.StatefulSplitter
			enableTearoff = True,
			collapseExpandOnClick = True,
			tearOffCallback = None, # type: callable | None
			restoreCallback = None, # type: callable | None
		):
		QtGui.QTabWidget.__init__(self, parent) # PyQt5 fail
		stateful2.StatefulWidget.__init__(self, parent, app, objectName)

		self._enableTearoff = enableTearoff
		self._tearOffCallback = tearOffCallback
		self._restoreCallback = restoreCallback
		self._beingTornOff = False
		self._window = None # type: TornOffPanelWindow | None

		self._collapseExpandOnClick = collapseExpandOnClick
		self._expandedSize = None
		self._currentIndex = None
		self._defaultTabSize = 300
		self._tabBarMinimumSize = 27
		self._parentSplitter = parentSplitter

		if parentSplitter:
			parentSplitter._shittySplitterHackOhNo.connect(
				self._shittySplitterHackOhNoItHurts)
			parentSplitter.splitterHandleDoubleClicked.connect(
			    lambda index, button: self.toggleCollapse(index, collapse=True))

		tabBar = TabBarWithTearoffButton(self, enableTearoff=enableTearoff)
		self.setTabBar(tabBar)
		tabBar.requestToggleCollapse.connect(self.toggleCollapse)
		tabBar.requestTearOff.connect(self.tearOff)
		tabBar.setObjectName(self.objectName() + '/tabBar')


	def restoreStateSettingsHoHey(self):
		if self._beingTornOff:
			return
		settings = self.savedStateSettings()
		if settings:
			self.setCurrentIndex(settings['currentIndex'])
			self._settingsApplied = True
		self._currentIndex = self.currentIndex()

	def statefulWidgetState(self):
		return {
			'currentIndex': self.currentIndex()
		}

	def tearOff(self): # type: () -> None
		self.tabBar()._isTornOff = True
		self._beingTornOff = True

		if not self._window:
			pos = self.mapToGlobal(self.pos())
			self._window = TornOffPanelWindow(
				self.parent(), self.objectName(), self.size(), pos
			)
			self._window.signal_closed.connect(self.restore)
		self._is_torn_off = True
		self._window.setCentralWidget(self)
		self._window.show()

		self._beingTornOff = False
		if self._tearOffCallback:
			self._tearOffCallback(self)

	def restore(self): # type: () -> None
		self.tabBar()._isTornOff = False
		self._beingTornOff = True
		self._is_torn_off = False
		def afterRestore(*x):
			self._beingTornOff = True
		QtCore.QTimer.singleShot(1000, afterRestore)
		if self._restoreCallback:
			self._restoreCallback(self)

	def collapsed(self): # type: () -> bool
		qshot.RAISE_HELL('collapsed')
		if tabw.tabPosition() in (QtGui.QTabWidget.West, QtGui.QTabWidget.East):
			return self.height() <= 30
		else:
			return self.width() <= 30

	def isCollapsed(self): # type: () -> bool
		qshot.RAISE_HELL('isCollapsed')
		if self.tabPosition() in (QtGui.QTabWidget.West, QtGui.QTabWidget.East):
			return self.width() <= self._tabBarMinimumSize+5
		else:
			return self.height() <= self._tabBarMinimumSize


	def toggleCollapse(
		     self,
		     index,         # type: int | None
		     expand=None,   # type: bool | None
		     collapse=None, # type: bool | None
		     force=False    # type: bool | None
		):
		# NOTE: The following code block is the "original" code with extremely detailed comments.
		# After this block, we will provide a refactored version (if TOGGLER_MODE==1), and finally
		# a separate Toggler class approach (if TOGGLER_MODE==2).

		if TOGGLER_MODE == 0:
			self._oldUglyPain(index, expand, collapse, force)
		elif TOGGLER_MODE == 1:
			self._cleaned_and_made_nice__thankyou_chatgpt(index, expand, collapse, force)
		else:
			self._the_new_funky(index, expand, collapse, force)

	def _oldUglyPain(self, index, expand, collapse, force):
		#######################################################################################
		# INSANELY DETAILED INLINE COMMENTS:
		#
		# Entry conditions:
		#  - index: which tab was clicked (or None if triggered otherwise)
		#  - expand/collapse: explicitly force an action
		#  - force: used when user double-clicks the splitter handle, forcing collapse
		#
		# Basic idea:
		#  We have a QSplitter that contains this FunkyTabWidgetNew and possibly
		#  another widget.
		#  By default, the FunkyTabWidgetNew might be "collapsed", meaning
		#  only its tabBar is visible.
		#  Clicking on a tab should:
		#     - If currently collapsed and user clicks a (possibly different) tab:
		#         --> expand the panel so the content becomes visible.
		#     - If currently expanded and user clicks the CURRENT tab:
		#         --> collapse the panel again so only tabBar is visible.
		#     - If currently expanded and user clicks a DIFFERENT tab:
		#         --> just switch tabs without collapsing or expanding.
		#
		# Another scenario:
		#  If user double clicks splitter handle (force=True), that should collapse
		#  (or maybe expand) as per the logic.
		#
		# Implementation details:
		#  The code tries to determine if we are in East/West or North/South orientation.
		#  Because for East/West, resizing width matters; for North/South, resizing height matters.
		#
		#  We store a "expandedSize" which is the size the widget had last time
		#  it was expanded. If unknown, we use a defaultTabSize as fallback.
		#
		#  The code tries to set splitter.setSizes(...) to show/hide the panel.
		#  setSizes expects a list of sizes, probably for a 2-pane layout: [otherPaneSize, thisPaneSize].
		#
		#  There's a chunk of commented-out code which tries to handle revealing/hiding.
		#  It may contain relevant logic.
		#  There's also code duplication: first "if 1:" block and then if eastWest: else: block. This is suspicious.
		#
		#######################################################################################

		if not self._collapseExpandOnClick:
			return
		splitter = self._parentSplitter
		if not splitter:
			return

		# If "force" is True, it means user double-clicked splitter handle. This usually triggers collapse.
		if force:
			# When forced, switchingTab is set to False since this action isn't triggered by a tab switch.
			switchingTab = False
		else:
			# Determine if user is switching tabs or just re-clicking the same tab:
			index = index or self.currentIndex()
			switchingTab = self._currentIndex not in (index, None)
			self._currentIndex = index

		tabw = self

		# Determine orientation:
		eastWest   = tabw.tabPosition() in (QtGui.QTabWidget.West,  QtGui.QTabWidget.East)
		northSouth = tabw.tabPosition() in (QtGui.QTabWidget.North, QtGui.QTabWidget.South)

		# Dimensions of splitter:
		splitterWidth = splitter.width()
		splitterHeight = splitter.height()

		# Depending on orientation, we look at width or height:
		splitterWidthOrHeight = splitterWidth if eastWest else splitterHeight

		# Minimum size needed to show only tabBar:
		# If North/South, tabBar minimum visible dimension is tabBar height
		# If East/West, tabBar minimum visible dimension is tabBar width
		tabwCollapsedSize = tabw.tabBar().height() if northSouth else tabw.tabBar().width()

		# expandedSize = previously saved expanded size or default if None:
		tabwExpandedSize = self._expandedSize or self._defaultTabSize

		if 1:
			# Just a dummy if that was originally there.

			if tabwExpandedSize < 100:
				# If the saved expanded size is too small, reset it to default.
				tabwExpandedSize = self._defaultTabSize

			# Original code has a commented out if that tried to ensure expandedSize is not too large.
			# We'll leave it commented.

			# The following large commented code block was an older approach that tried to handle both orientations together.
			# It sets sizes depending on conditions, possibly more correct than the code below.

			##			#if (eastWest and tabwExpandedSize > splitter.width() - 200)\
			##			#   or (northSouth and tabwExpandedSize > splitter.height() - 200):
			##			#if tabwExpandedSize > splitter.width() - 200)
			##			#	tabwExpandedSize = splitter.width() - 200
			##
			##			if expand or splitterWidthOrHeight < tabwCollapsedSize+10:
			##			    #(eastWest and tabw.width() < tabwCollapsedSize+10)
			##			    #or (northSouth and tabw.height() < tabwCollapsedSize+10)):
			##				# reveal tabs
			##				if eastWest:
			##					tabw.setMaximumWidth(12345)
			##					tabw.resize(tabwExpandedSize, tabw.height())
			##					splitter.setSizes([splitter.width()-tabwExpandedSize,
			##						               tabwExpandedSize])
			##				else:
			##					tabw.setMaximumHeight(12345)
			##					tabw.resize(tabwExpandedSize, tabw.height())
			##				splitter.setSizes([splitterWidthOrHeight-tabwExpandedSize,
			##			                       tabwExpandedSize])
			##			else:
			##				if switchingTab and not collapse:
			##					# user is switching to another tab - do nothing
			##					pass
			##				else:
			##					# User clicked the curent tab, in which case we want to
			##					# collapse the parent splitter's pane. Note that we're hiding most of the tabWidget, while
			##					# but still showing the tabBar
			##					tabw._expandedSize = tabw.width() if eastWest else tabw.width()
			##					tabw.setFixedWidth(tabwCollapsedSize)
			##					splitterSize = splitter.width() if eastWest else splitter.height()
			##					splitter.setSizes([splitterSize-tabwCollapsedSize,
			##					                   tabwCollapsedSize])
			##
			##		return

			#
			# We'll skip explaining every line of commented code since they are already commented, but note:
			#  it attempts to conditionally expand or collapse based on comparing current size to tabwCollapsedSize+10
			#  If expanded -> collapse by setting fixed width
			#  If collapsed -> expand by setting maximum width and resizing splitter.

			# The actual handling logic currently duplicates for eastWest and northSouth below.

			# The duplication below:
			# The code first handles eastWest orientation and then else: handles northSouth orientation separately.
			# It's basically two similar logic blocks.


			# E/W ORIENTATION BLOCK
			if eastWest:
				# already commented out:
				##if forceInitialCollapse:
				##	# Do this when building guis, in which case Splitter may not be visible yet
				##	tabw.setFixedWidth(20)
				##	splitter.setSizes([splitter.width()-20, 0])
				##	tabw.tabBar()._previousClick = -666
				##else:

				# If expanded size is less than 100, reset it:
				if tabwExpandedSize < 100:
					tabwExpandedSize = self._defaultTabSize

				# If expanded size is too large (ex: bigger than splitter width - 200), shrink it:
				if tabwExpandedSize > splitter.width() - 200:
					tabwExpandedSize = splitter.width() - 200

				# If `expand` is True (explicitly told to expand) or if currently the tabwidget width is
				# less than collapsedSize+10, meaning the panel is currently collapsed or almost collapsed:
				# In that case, we want to expand.
				if expand or tabw.width() < tabwCollapsedSize+10:
					# First remove maximumWidth constraints by setting a huge maximum width
					tabw.setMaximumWidth(12345)
					# Resize the tab widget to expanded size
					tabw.resize(tabwExpandedSize, tabw.height())
					# Adjust splitter sizes so that the tab widget occupies `tabwExpandedSize` and other pane
					# gets the remainder.
					splitter.setSizes([splitter.width()-tabwExpandedSize,
									   tabwExpandedSize])

				else:
					# If we are NOT told to expand, it means we might collapse or do nothing.
					# If user is switching tab and not told to collapse:
					if switchingTab and not collapse:
						# Just switching tabs in expanded state, do nothing to the size.
						pass
					else:
						# Otherwise user clicked the current tab (no switchingTab) or we are told to collapse
						# so we must collapse the panel.
						#
						# Save current expanded width so that next time we know how big to expand again.
						tabw._expandedSize = tabw.width()
						# Set fixed width to just show tabBar.
						tabw.setFixedWidth(tabwCollapsedSize)
						# Adjust splitter sizes so that we show mostly the other panel and just a tiny sliver for the tabbar.
						splitter.setSizes([splitter.width()-tabwCollapsedSize, tabwCollapsedSize])

			else:
				# N/S ORIENTATION BLOCK
				# Similar logic as above, but dealing with height instead of width.
				if tabwExpandedSize > splitter.height() - 200:
					tabwExpandedSize = splitter.height() - 200

				# If collapse is True OR current height > tabBar collapsed size + 10:
				# Actually, the original code logic here is inverted compared to E/W block.
				# It tries to collapse if height is big, and only expand otherwise.
				#
				# The code here looks suspicious because it checks:
				#   if collapse or tabw.height() > tabwCollapsedSize+10:
				# That means if currently expanded and we are told to collapse OR if currently expanded anyway:
				if collapse or tabw.height() > tabwCollapsedSize+10:
					if switchingTab:
						# If user is switching tabs while expanded, do nothing.
						return
					# Otherwise we try to "collapse" by making maximumHeight small
					self._expandedSize = self.height() if northSouth else self.width()
					# Attempt to set maximumHeight to tabwCollapsedSize+10, presumably a partially collapsed state.
					if northSouth:
						tabw.setMaximumHeight(tabwCollapsedSize+10)
					else:
						tabw.setMaximumWidth(tabwCollapsedSize+10)
					# Adjust splitter sizes so that tabwCollapsedSize is visible and remainder is for other pane.
					splitter.setSizes([splitter.height()-tabwCollapsedSize,
									   tabwCollapsedSize])
					# This code is inconsistent with E/W logic. It's not symmetrical.

				else:
					# If we don't meet that condition, we try the opposite action:
					# This code is incomplete and commented out. Possibly it intended to restore from collapsed state.
					#
					# The commented code below sets maximumHeight to a large number and expands again:
					tabw.setMaximumHeight(123456)
					tabSize = self._expandedSize or self._defaultTabSize
					splitter.setSizes([splitter.height()-tabSize,
									   tabSize])

	def _cleaned_and_made_nice__thankyou_chatgpt(self, index, expand, collapse, force):

		#######################################################################################
		# MINIMAL REFACTOR FOR CORRECTNESS (still heavily commented above in original mode)
		#
		# Key goals:
		# - Make expanding/collapsing consistent for both orientations.
		# - Keep minimal changes to original code structure.
		#
		# Changes made:
		# - Use a unified logic: If clicking current tab and expanded -> collapse. If clicking another tab:
		#   If collapsed -> expand and switch tab. If expanded -> just switch tab.
		# - If explicitly told to collapse/expand, do it.
		# - Ensure that for N/S orientation, logic mirrors E/W properly.
		# - Use tabw._expandedSize correctly in both orientations.
		#######################################################################################
		if not self._collapseExpandOnClick:
			return
		splitter = self._parentSplitter
		if not splitter:
			return

		if force:
			switchingTab = False
		else:
			index = index or self.currentIndex()
			switchingTab = self._currentIndex not in (index, None)
			self._currentIndex = index

		tabw = self
		eastWest   = tabw.tabPosition() in (QtGui.QTabWidget.West,  QtGui.QTabWidget.East)
		northSouth = tabw.tabPosition() in (QtGui.QTabWidget.North, QtGui.QTabWidget.South)

		splitterWidth = splitter.width()
		splitterHeight = splitter.height()
		tabwCollapsedSize = tabw.tabBar().height() if northSouth else tabw.tabBar().width()
		tabwExpandedSize = self._expandedSize or self._defaultTabSize
		if tabwExpandedSize < 100:
			tabwExpandedSize = self._defaultTabSize

		# Adjust expanded size if too large:
		if eastWest and tabwExpandedSize > splitterWidth - 200:
			tabwExpandedSize = splitterWidth - 200
		elif northSouth and tabwExpandedSize > splitterHeight - 200:
			tabwExpandedSize = splitterHeight - 200

		def doExpand():
			# Remove constraints
			if eastWest:
				tabw.setMaximumWidth(999999)
				tabw.resize(tabwExpandedSize, tabw.height())
				splitter.setSizes([splitterWidth - tabwExpandedSize, tabwExpandedSize])
			else:
				tabw.setMaximumHeight(999999)
				tabw.resize(tabw.width(), tabwExpandedSize)
				splitter.setSizes([splitterHeight - tabwExpandedSize, tabwExpandedSize])

		def doCollapse():
			if eastWest:
				self._expandedSize = tabw.width()
				tabw.setFixedWidth(tabwCollapsedSize)
				splitter.setSizes([splitterWidth - tabwCollapsedSize, tabwCollapsedSize])
			else:
				self._expandedSize = tabw.height()
				tabw.setFixedHeight(tabwCollapsedSize)
				splitter.setSizes([splitterHeight - tabwCollapsedSize, tabwCollapsedSize])

		# Determine current state:
		if eastWest:
			isCurrentlyCollapsed = tabw.width() <= tabwCollapsedSize+10
		else:
			isCurrentlyCollapsed = tabw.height() <= tabwCollapsedSize+10

		if expand:
			# Forced expand
			doExpand()
			return
		if collapse:
			# Forced collapse
			doCollapse()
			return

		if switchingTab:
			# If switching tabs:
			if isCurrentlyCollapsed:
				# If collapsed and switching tab, we want to expand
				doExpand()
			else:
				# If expanded and switching tab, just switch tab without resizing
				# do nothing
				pass
		else:
			# Not switching tab means user clicked current tab
			if isCurrentlyCollapsed:
				# If currently collapsed and user clicks the same tab, expand
				doExpand()
			else:
				# If currently expanded and user clicks the same tab, collapse
				doCollapse()


	def _the_new_funky(self, index, expand, collapse, force):
		#######################################################################################
		# COMPLETE REFACTOR WITH A SEPARATE Toggler CLASS
		#
		# We implement a helper class that encapsulates all toggling logic cleanly.
		#######################################################################################

		if not self._collapseExpandOnClick:
			return
		splitter = self._parentSplitter
		if not splitter:
			return

		if force:
			switchingTab = False
		else:
			index = index or self.currentIndex()
			switchingTab = self._currentIndex not in (index, None)
			self._currentIndex = index

		toggler = Toggler(
			tabWidget=self,
			splitter=splitter,
			tabBarMinSize=self._tabBarMinimumSize,
			defaultTabSize=self._defaultTabSize
		)
		toggler.toggle(
			index=index,
			switchingTab=switchingTab,
			expand=expand,
			collapse=collapse
		)


	def _shittySplitterHackOhNoItHurts(self): # type: () -> None
		self._log.nag('oh no')
		northSouth = self.tabPosition() in (QtGui.QTabWidget.North,
		                                    QtGui.QTabWidget.South)
		if northSouth:
			self._log.nag('max height', self.maximumHeight())
			if self.maximumHeight() < 100:
				self.setMaximumHeight(123456)
				self._log.nag('OUCH IN THE SOUTH')
		else:
			self._log.nag('max width', self.maximumWidth())
			if self.maximumWidth() < 100:
				self.setMaximumWidth(123456)
				self._log.nag('OUCH IN THE EAST')


class Toggler(object):
	# type: (object) -> None
	# Helper class for managing panel expansion/collapse logic cleanly.
	def __init__(
		    self,
		    tabWidget,   # type: FunkyTabWidgetNew
		    splitter,    # type: QSplitter
		    tabBarMinSize, # type: int
		    defaultTabSize # type: int
	   ):
		# Store references
		self.tabw = tabWidget
		self.splitter = splitter
		self.tabBarMinSize = tabBarMinSize
		self.defaultTabSize = defaultTabSize

	def toggle(
		self,
		index,      # type: int
		switchingTab, # type: bool
		expand=None, # type: bool | None
		collapse=None # type: bool | None
	):
		tabw = self.tabw
		splitter = self.splitter

		eastWest   = tabw.tabPosition() in (QtGui.QTabWidget.West,  QtGui.QTabWidget.East)
		northSouth = tabw.tabPosition() in (QtGui.QTabWidget.North, QtGui.QTabWidget.South)

		if eastWest:
			sizeCollapsed = tabw.tabBar().width()
			currSize = tabw.width()
			fullSize = splitter.width()
		else:
			sizeCollapsed = tabw.tabBar().height()
			currSize = tabw.height()
			fullSize = splitter.height()

		tabwExpandedSize = tabw._expandedSize or self.defaultTabSize
		if tabwExpandedSize < 100:
			tabwExpandedSize = self.defaultTabSize

		if eastWest and tabwExpandedSize > fullSize - 200:
			tabwExpandedSize = fullSize - 200
		elif northSouth and tabwExpandedSize > fullSize - 200:
			tabwExpandedSize = fullSize - 200

		isCurrentlyCollapsed = (currSize <= sizeCollapsed+10)

		if expand:
			self.doExpand(eastWest, fullSize, tabwExpandedSize)

		elif collapse:
			self.doCollapse(eastWest, fullSize, sizeCollapsed)

		elif switchingTab:
			if isCurrentlyCollapsed:
				self.doExpand(eastWest, fullSize, tabwExpandedSize)
			else:
				# Just switch tab, no size changes
				pass
		else:
			if isCurrentlyCollapsed:
				# expand current tab
				self.doExpand(eastWest, fullSize, tabwExpandedSize)
			else:
				# collapse current tab
				self.doCollapse(eastWest, fullSize, sizeCollapsed)

	def doExpand(self, eastWest, fullSize, tabwExpandedSize):
		tabw = self.tabw
		splitter = self.splitter
		if eastWest:
			tabw.setMaximumWidth(999999)
			tabw.resize(tabwExpandedSize, tabw.height())
			splitter.setSizes([fullSize - tabwExpandedSize, tabwExpandedSize])
		else:
			tabw.setMaximumHeight(999999)
			tabw.resize(tabw.width(), tabwExpandedSize)
			splitter.setSizes([fullSize - tabwExpandedSize, tabwExpandedSize])

	def doCollapse(self, eastWest, fullSize, sizeCollapsed):
		tabw = self.tabw
		if eastWest:
			tabw._expandedSize = tabw.width()
			tabw.setFixedWidth(sizeCollapsed)
			self.splitter.setSizes([fullSize - sizeCollapsed, sizeCollapsed])
		else:
			tabw._expandedSize = tabw.height()
			tabw.setFixedHeight(sizeCollapsed)
			self.splitter.setSizes([fullSize - sizeCollapsed, sizeCollapsed])




class TabBarWithTearoffButton(QtGui.QTabBar):
	"""seems QTabBar in PyQt4 has no tabBarClicked signal."""
	requestToggleCollapse = QtCore.Signal(int) # _StatefulTabBar
	requestTearOff = QtCore.Signal()

	_icon = qicons.gui.open_in_new_window.QPixmap

	def __init__(self, parent, enableTearoff=True):
		super(TabBarWithTearoffButton, self).__init__(parent)
		self._enableTearoff = enableTearoff
		self._isTornOff = False

	def mouseReleaseEvent(self, event):
		if self._enableTearoff and self._clickAreaRect().contains(event.pos()):
			self.requestTearOff.emit()
		elif not self._isTornOff:
			self.requestToggleCollapse.emit(self.currentIndex())

	def paintEvent( self, event):
		if not self._isTornOff and self._enableTearoff:
			painter = QtGui.QPainter()
			painter.begin(self)

			clickArea = self._clickAreaRect()
			painter.drawPixmap(clickArea.x(), clickArea.y() + 8, self._icon)
			painter.end()

		super(TabBarWithTearoffButton, self).paintEvent(event)

	def _clickAreaRect(self):
		rect = self.rect()
		#if self.tabPosition() == QtGui.QTabWidget.East:
		#	return QtCore.QRect(rect.width() - 45, rect.y(), 30, 50)
		return QtCore.QRect(rect.width() - 20, rect.y(), rect.width(), rect.height())