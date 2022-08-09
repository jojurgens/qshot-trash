"""
https://github.com/enthought/pyface/blob/master/pyface/ui/qt4/workbench/split_tab_widget.py

This software is OSI Certified Open Source Software.
OSI Certified is a certification mark of the Open Source Initiative.

Copyright (c) 2006, Enthought, Inc.
All rights reserved.

Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions are met:

 * Redistributions of source code must retain the above copyright notice, this
   list of conditions and the following disclaimer.
 * Redistributions in binary form must reproduce the above copyright notice,
   this list of conditions and the following disclaimer in the documentation
   and/or other materials provided with the distribution.
 * Neither the name of Enthought, Inc. nor the names of its contributors may
   be used to endorse or promote products derived from this software without
   specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS" AND
ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED
WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT OWNER OR CONTRIBUTORS BE LIABLE FOR
ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES
(INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES;
LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON
ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT
(INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS
SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
"""
from __future__ import print_function
#------------------------------------------------------------------------------

# The TabWidget used to be a SplitTabWidget. It never worked all that great,
# and having tearoff tab functionality might be better in any case.
# Also, getting save/restore state to work with it is a lot of hassle.
# So at this point, splitTabWidget is not used at all

# Standard library imports.
import sys
import qshot
# Major library imports.
from qshot.qt import QtCore, QtGui, isdeleted

Signal = QtCore.Signal
from qshot import loggers
_LOGGING = False
_CRAZY_LOGGING = False
_fake_logger = loggers.FakeLogger()

if __name__=='__main__':
	LOG = loggers.getLogger('qshot.splittab', 1)
	loggers.setLevel(1)
	loggers.addSocketHandler(LOG)


class SplitTabWidget(QtGui.QSplitter):
	""" The SplitTabWidget class is a hierarchy of QSplitters the leaves of
	which are QTabWidgets.  Any tab may be moved around with the hierarchy
	automatically extended and reduced as required.
	"""
	_statefulWidget = True

	# Signals for WorkbenchWindowLayout to handle
	new_window_request = Signal(QtCore.QPoint, QtGui.QWidget)
	tab_close_request = Signal(QtGui.QWidget)
	tab_window_changed = Signal(QtGui.QWidget)
	splitTabCurrentChanged = Signal(QtGui.QWidget, int)# jj

	# The different hotspots of a QTabWidget.  An non-negative value is a tab
	# index and the hotspot is to the left of it.
	_HS_NONE = -1
	_HS_AFTER_LAST_TAB = -2
	_HS_NORTH = -3
	_HS_SOUTH = -4
	_HS_EAST = -5
	_HS_WEST = -6
	_HS_OUTSIDE = -7

	_log = (loggers.getLogger('qshot.splittab.SplitTabWidget')
		    if _LOGGING else _fake_logger)

	def __init__(self, parent, objectName='SplitTabWidget'):#jj
		""" Initialise the instance. """
		QtGui.QSplitter.__init__(self, parent)#jj
		self.setObjectName(objectName)#jj
		self.DICT = self.__dict__#jj
		self._tabPosition = None

		# Need to call removeTabWidgets() first, for some reason, or
		# SplitTabWidget._current_tab_w won't have been set when we move
		# tabs programatically. Figure out later...
		self.removeTabWidgets()

		self._qApp = QtGui.QApplication.instance()
		self._qApp.focusChanged.connect(lambda *x: self._focus_changed(*x))


	def removeTabWidgets(self, delete=True):
		""" Restore the widget to its pristine state. """
		self._log.debug('')
		w = None
		for i in range(self.count()):
			w = self.widget(i)
			w.hide()
			if delete:
				w.deleteLater()
		del w

		self._repeat_focus_changes = True
		self._rband = None
		self._selected_tab_widget = None
		self._selected_hotspot = self._HS_NONE

		self._current_tab_w = None
		self._current_tab_idx = -1

	def saveState(self):
		""" Returns a Python object containing the saved state of the widget.
		Widgets are saved only by their object name.
		"""
		self._log.debug('')
		return self._save_qsplitter(self)

	def _save_qsplitter(self, qsplitter):
		# A splitter state is a tuple of the QSplitter state (as a string) and
		# the list of child states.
		#self._log.debug('')
		sp_ch_states = []

		# Save the children.
		for i in range(qsplitter.count()):
			ch = qsplitter.widget(i)

			if isinstance(ch, _TabWidget):
				# A tab widget state is a tuple of the current tab index and
				# the list of individual tab states.
				tab_states = []

				for t in range(ch.count()):
					# A tab state is a tuple of the widget's object name and
					# the title.
					name = unicode(ch.widget(t).objectName())
					title = unicode(ch.tabText(t))

					tab_states.append((name, title))

				ch_state = (ch.currentIndex(), tab_states)
			else:
				# Recurse down the tree of splitters.
				ch_state = self._save_qsplitter(ch)

			sp_ch_states.append(ch_state)

		return (str(QtGui.QSplitter.saveState(qsplitter)), sp_ch_states)

	def restoreState(self, state, factory):
		""" Restore the contents from the given state (returned by a previous
		call to saveState()).  factory is a callable that is passed the object
		name of the widget that is in the state and needs to be restored.  The
		callable returns the restored widget.
		"""
		self._log.debug('')

		# Ensure we are not restoring to a non-empty widget.
		if self.count() != 0:
			print('Count is %s' % self.count())

		self._restore_qsplitter(state, factory, self)

	def _restore_qsplitter(self, state, factory, qsplitter):
		#self._log.debug('')
		sp_qstate, sp_ch_states = state

		# Go through each child state which will consist of a tuple of two
		# objects.  We use the type of the first to determine if the child is a
		# tab widget or another splitter.
		for ch_state in sp_ch_states:
			if isinstance(ch_state[0], int):
				current_idx, tabs = ch_state

				new_tab = _TabWidget(self)

				# Go through each tab and use the factory to restore the page.
				for name, title in tabs:
					page = factory(name, title) # jj

					if page is not None:
						new_tab.addTab(page, title)

				# Only add the new tab widget if it is used.
				if new_tab.count() > 0:
					qsplitter.addWidget(new_tab)

					# Set the correct tab as the current one.
					new_tab.setCurrentIndex(current_idx)
				else:
					del new_tab
			else:
				new_qsp = QtGui.QSplitter()

				# Recurse down the tree of splitters.
				self._restore_qsplitter(ch_state, factory, new_qsp)

				# Only add the new splitter if it is used.
				if new_qsp.count() > 0:
					qsplitter.addWidget(new_qsp)
				else:
					del new_qsp

		# Restore the QSplitter state (being careful to get the right
		# implementation).
		if sp_qstate is not None:
			QtGui.QSplitter.restoreState(qsplitter, sp_qstate)

	def addTab(self, w, *args):#jj
		""" Add a new tab to the main tab widget. """
		self._log.debug('')
		# jj: make this work same way as equivalent QTabWidget method

		# Find the first tab widget going down the left of the hierarchy.  This
		# will be the one in the top left corner.
		if self.count() > 0:
			ch = self.widget(0)

			while not isinstance(ch, _TabWidget):
				assert isinstance(ch, QtGui.QSplitter)
				ch = ch.widget(0)
		else:
			# There is no tab widget so create one.
			ch = _TabWidget(self)
			self.addWidget(ch)

		idx = ch.addTab(w, *args)

		# If the tab has been added to the current tab widget then make it the
		# current tab.
		if ch is not self._current_tab_w:
			self._set_current_tab(ch, idx)
			ch.tabBar().setFocus()

	def _close_tab_request(self, w):
		""" A close button was clicked in one of out _TabWidgets """
		self._log.debug('')

		self.tab_close_request.emit(w)

	def setCurrentWidget(self, w):
		""" Make the given widget current. """
		tw, tidx = self._tab_widget(w)
		self._log.debug(_logTwTidx(tw, tidx))

		if tw is not None:
			self._set_current_tab(tw, tidx)

	def setActiveIcon(self, w, icon=None):
		""" Set the active icon on a widget. """

		tw, tidx = self._tab_widget(w)
		self._log.debug(_logTwTidx(tw, tidx))

		if tw is not None:
			if icon is None:
				icon = tw.active_icon()

			tw.setTabIcon(tidx, icon)

	def setTabTextColor(self, w, color=None):
		""" Set the tab text color on a particular widget w
		"""
		tw, tidx = self._tab_widget(w)
		self._log.debug(_logTwTidx(tw, tidx))

		if tw is not None:
			if color is None:
				# null color reverts to foreground role color
				color = QtGui.QColor()
			tw.tabBar().setTabTextColor(tidx, color)

	def setWidgetTitle(self, w, title):
		""" Set the title for the given widget. """

		tw, tidx = self._tab_widget(w)
		self._log.debug(_logTwTidx(tw, tidx))

		if tw is not None:
			tw.setTabText(tidx, title)

	def _tab_widget(self, w):
		""" Return the tab widget and index containing the given widget. """

		for tw in self.findChildren(_TabWidget, None):
			idx = tw.indexOf(w)

			if idx >= 0:
				self._log.debug(_logTwTidx(tw, idx))
				return (tw, idx)

		self._log.debug(_logTwTidx(None, None))
		return (None, None)

	def _set_current_tab(self, tw, tidx):
		""" Set the new current tab. """

		# Handle the trivial case.
		if self._current_tab_w is tw and self._current_tab_idx == tidx:
			return

		if tw is not None:
			self._log.nag(_logTwTidx(tw, tidx))
			tw.setCurrentIndex(tidx)
			self.splitTabCurrentChanged.emit(tw, tidx)
		elif _LOGGING:
			self._log.nag(_logTwTidx(tw, tidx))

		# Save the new current widget.
		self._current_tab_w = tw
		self._current_tab_idx = tidx

	def _set_focus(self):
		""" Set the focus to an appropriate widget in the current tab. """
		self._log.debug('')

		# Only try and change the focus if the current focus isn't already a
		# child of the widget.
		w = self._current_tab_w.widget(self._current_tab_idx)
		fw = self.window().focusWidget()

		if fw is not None and not w.isAncestorOf(fw):
			# Find a widget to focus using the same method as
			# QStackedLayout::setCurrentIndex().  First try the last widget
			# with the focus.
			nfw = w.focusWidget()

			if nfw is None:
				# Next, try the first child widget in the focus chain.
				nfw = fw.nextInFocusChain()

				while nfw is not fw:
					if nfw.focusPolicy() & QtCore.Qt.TabFocus and \
					   nfw.focusProxy() is None and \
					   nfw.isVisibleTo(w) and \
					   nfw.isEnabled() and \
					   w.isAncestorOf(nfw):
						break

					nfw = nfw.nextInFocusChain()
				else:
					# Fallback to the tab page widget.
					nfw = w

			nfw.setFocus()

	def _focus_changed(self, old, new):
		""" Handle a change in focus that affects the current tab. """
		if _CRAZY_LOGGING: self._log.nag2('')

		# It is possible for the C++ layer of this object to be deleted between
		# the time when the focus change signal is emitted and time when the
		# slots are dispatched by the Qt event loop. This may be a bug in PyQt4.
		if isdeleted(self):
			return

		# Dont think this has any effect, and it fails in PyQt5, so removed it:
##		if self._repeat_focus_changes:
##			self.emit(QtCore.SIGNAL('focusChanged(QWidget *,QWidget *)'), old, new)

		elif isinstance(new, _DragableTabBar):
			ntw = new.parent()
			ntidx = ntw.currentIndex()
		else:
			ntw, ntidx = self._tab_widget_of(new)

		if ntw is not None:
			self._set_current_tab(ntw, ntidx)

		# See if the widget that has lost the focus is ours.
		otw, _ = self._tab_widget_of(old)

		if otw is not None or ntw is not None:
			if ntw is None:
				nw = None
			else:
				nw = ntw.widget(ntidx)

			try:
				self.emit(QtCore.SIGNAL('hasFocus'), nw)
			except:
				# qt4/qt5
				pass

	def _tab_widget_of(self, target):
		""" Return the tab widget and index of the widget that contains the
		given widget.
		"""

		for tw in self.findChildren(_TabWidget, None):
			for tidx in range(tw.count()):
				w = tw.widget(tidx)

				if w is not None and w.isAncestorOf(target):
					if _CRAZY_LOGGING:
						self._log.nag(_logTwTidx(tw, tidx))
					return (tw, tidx)

		if _CRAZY_LOGGING:
			self._log.nag2('None/None')
		return (None, None)

	def _move_left(self, tw, tidx):
		""" Move the current tab to the one logically to the left. """
		self._log.debug('')

		tidx -= 1

		if tidx < 0:
			# Find the tab widget logically to the left.
			twlist = self.findChildren(_TabWidget, None)
			i = twlist.index(tw)
			i -= 1

			if i < 0:
				i = len(twlist) - 1

			tw = twlist[i]

			# Move the to right most tab.
			tidx = tw.count() - 1

		self._set_current_tab(tw, tidx)
		tw.setFocus()

	def _move_right(self, tw, tidx):
		""" Move the current tab to the one logically to the right. """
		self._log.debug('')

		tidx += 1

		if tidx >= tw.count():
			# Find the tab widget logically to the right.
			twlist = self.findChildren(_TabWidget, None)
			i = twlist.index(tw)
			i += 1

			if i >= len(twlist):
				i = 0

			tw = twlist[i]

			# Move the to left most tab.
			tidx = 0

		self._set_current_tab(tw, tidx)
		tw.setFocus()

	def _select(self, pos):
		if _CRAZY_LOGGING: self._log.nag('')
		tw, hs, hs_geom = self._hotspot(pos)

		# See if the hotspot has changed.
		if self._selected_tab_widget is not tw or self._selected_hotspot != hs:
			if self._selected_tab_widget is not None:
				self._rband.hide()

			if tw is not None and hs != self._HS_NONE:
				if self._rband:
					self._rband.deleteLater()
				position = QtCore.QPoint(*hs_geom[0:2])
				window = tw.window()
				self._rband = QtGui.QRubberBand(QtGui.QRubberBand.Rectangle,
								                window)
				self._rband.move(window.mapFromGlobal(position))
				self._rband.resize(*hs_geom[2:4])
				self._rband.show()

			self._selected_tab_widget = tw
			self._selected_hotspot = hs

	def _drop(self, pos, droppedTab, droppedTabIndex): # stab_w, stab
		droppedTabName = droppedTab.widget(droppedTabIndex).objectName()
		self._log.debug('Dropped %s/%i' % (droppedTabName, droppedTabIndex))

		if not hasattr(self, '_rband') or self._rband is None:
			self._log.warn('SplitTabWidget drop fail - attr _rband not set')
			return
		self._rband.hide()

		# Get the destination locations.
		selectedTab = self._selected_tab_widget # dtab_w
		selectedHotspot = self._selected_hotspot # dhs
		self._log.nag('   hotspot %s' % selectedHotspot)

		splitTabW = None
		if selectedHotspot == self._HS_NONE:
			return
		elif selectedHotspot != self._HS_OUTSIDE:
			splitTabW = selectedTab.parent() # dsplit_w
			while not isinstance(splitTabW, SplitTabWidget):
				splitTabW = splitTabW.parent() # dsplit_w
		if splitTabW is None:
			raise Exception('Failed to get splitTabWidget')

		self._log.nag("  dropped on SplitTabWidget '%s'" % splitTabW.objectName())

		self._selected_tab_widget = None
		self._selected_hotspot = self._HS_NONE

		# See if the tab is being moved to a new window.
		if selectedHotspot == self._HS_OUTSIDE:
			# Disable tab tear-out for now. It works, but this is something that
			# should be turned on manually. We need an interface for this.
			#ticon, ttext, ttextcolor, removedWidget = self._remove_tab(droppedTab, droppedTabIndex)
			#self.new_window_request.emit(pos, removedWidget)
			return

		# See if the tab is being moved to an existing tab widget.
		if selectedHotspot >= 0 or selectedHotspot == self._HS_AFTER_LAST_TAB:

			# Make sure it really is being moved.
			if droppedTab is selectedTab:
				if droppedTabIndex == selectedHotspot:
					return

				if (selectedHotspot == self._HS_AFTER_LAST_TAB
				    and droppedTabIndex == droppedTab.count()-1):
					return

			self._qApp.blockSignals(True)
			self._log.info('Moving to existing tabWidget (%s)' % splitTabW.objectName())

			ticon, ttext, ttextcolor, removedWidget = self._remove_tab(droppedTab, droppedTabIndex) # twidg

			if selectedHotspot == self._HS_AFTER_LAST_TAB:
				self._log.nag('  selectedHotspot is after last tab')
				insertIndex = selectedTab.addTab(removedWidget, ticon, ttext) # insertIndex
				selectedTab.tabBar().setTabTextColor(insertIndex, ttextcolor)

			elif selectedTab is droppedTab:
				# Adjust the index if necessary in case the removal of the tab
				# from its old position has skewed things.
				self._log.nag('  selectedTab is droppedTab')
				dst = selectedHotspot

				if selectedHotspot > droppedTabIndex:
					dst -= 1

				insertIndex = selectedTab.insertTab(dst, removedWidget, ticon, ttext)
				selectedTab.tabBar().setTabTextColor(insertIndex, ttextcolor)
			else:
				self._log.nag('  fuck you')
				insertIndex = selectedTab.insertTab(selectedHotspot, removedWidget, ticon, ttext)
				selectedTab.tabBar().setTabTextColor(insertIndex, ttextcolor)

			self._log.nag('  splitTabW._set_current_tab(selectedTab, insertIndex)')
			splitTabW._set_current_tab(selectedTab, insertIndex)

		else:
			# Ignore drops to the same tab widget when it only has one tab.
			if droppedTab is selectedTab and droppedTab.count() == 1:
				self._log.info('Ignore drops to the same tab widget when it only has one tab')
				return
			self._log.info('Moving to NEW tabWidget')

			self._qApp.blockSignals(True)

			# Remove the tab from its current tab widget and create a new one
			# for it.
			self._log.nag('Remove tab from its current tabWidget and create a new one')
			ticon, ttext, ttextcolor, removedWidget = self._remove_tab(droppedTab, droppedTabIndex) # twidg

			newTab = _TabWidget(splitTabW)
			newTab.addTab(removedWidget, ticon, ttext)
			newTab.tabBar().setTabTextColor(0, ttextcolor)

			# Get the splitter containing the destination tab widget.
			destSplitWdg = selectedTab.parent()
			dspl_idx = destSplitWdg.indexOf(selectedTab)

			if selectedHotspot in (self._HS_NORTH, self._HS_SOUTH):
				self._log.debug('  make horizontal split')
				destSplitWdg, dspl_idx = \
				    splitTabW._horizontal_split(destSplitWdg, dspl_idx, selectedHotspot)
			else:
				self._log.debug('  make vertical split')
				destSplitWdg, dspl_idx = \
				    splitTabW._vertical_split(destSplitWdg, dspl_idx, selectedHotspot)

			# Add the new tab widget in the right place.
			destSplitWdg.insertWidget(dspl_idx, newTab)

			splitTabW._set_current_tab(newTab, 0)

		splitTabW._set_focus()

		# Signal that the tab's SplitTabWidget has changed, if necessary.
		if splitTabW != self:
			self.tab_window_changed.emit(removedWidget)

		self._qApp.blockSignals(False)

	def _horizontal_split(self, spl, idx, hs):
		""" Returns a tuple of the splitter and index where the new tab widget
		should be put.
		"""

		if spl.orientation() == QtCore.Qt.Vertical:
			if hs == self._HS_SOUTH:
				idx += 1
		elif spl is self and spl.count() == 1:
			# The splitter is the root and only has one child so we can just
			# change its orientation.
			spl.setOrientation(QtCore.Qt.Vertical)

			if hs == self._HS_SOUTH:
				idx = -1
		else:
			new_spl = QtGui.QSplitter(QtCore.Qt.Vertical)
			new_spl.setObjectName(spl.objectName()+'-splitter')
			new_spl.addWidget(spl.widget(idx))
			spl.insertWidget(idx, new_spl)

			if hs == self._HS_SOUTH:
				idx = -1
			else:
				idx = 0

			spl = new_spl

		self._log.debug('%s/%i' % (spl, idx))
		return (spl, idx)

	def _vertical_split(self, spl, idx, hs):
		""" Returns a tuple of the splitter and index where the new tab widget
		should be put.
		"""

		if spl.orientation() == QtCore.Qt.Horizontal:
			if hs == self._HS_EAST:
				idx += 1
		elif spl is self and spl.count() == 1:
			# The splitter is the root and only has one child so we can just
			# change its orientation.
			spl.setOrientation(QtCore.Qt.Horizontal)

			if hs == self._HS_EAST:
				idx = -1
		else:
			new_spl = QtGui.QSplitter(QtCore.Qt.Horizontal)
			new_spl.setObjectName(spl.objectName()+'-splitter')
			new_spl.addWidget(spl.widget(idx))
			spl.insertWidget(idx, new_spl)

			if hs == self._HS_EAST:
				idx = -1
			else:
				idx = 0

			spl = new_spl

		self._log.debug('%s/%i' % (spl, idx))
		return (spl, idx)

	def _remove_tab(self, tab_w, tab):
		""" Remove a tab from a tab widget and return a tuple of the icon,
		label text and the widget so that it can be recreated.
		"""
		self._log.info('_remove_tab tab_w=%s, tab=%s' % (tab_w.objectName(), tab))

		icon = tab_w.tabIcon(tab)
		text = tab_w.tabText(tab)
		text_color = tab_w.tabBar().tabTextColor(tab)
		w = tab_w.widget(tab)
		tab_w.removeTab(tab)

		return (icon, text, text_color, w)

	def setTabPosition(self, position):
		self._log.debug(str(position))
		if qshot._GUI_STYLE != 'light':
			from qshot.qt.style.stylesheet.dark_stylesheet import DARK_TABS
			style = DARK_TABS.replace('/*xxx*/ border-bottom:',
			                          '/*xxx*/ border-left:')

		for tw in self.findChildren(_TabWidget, None):
			tw.setTabPosition(position)
			if qshot._GUI_STYLE != 'light':
				tw.setStyleSheet(style)
		self._tabPosition = position


	def _hotspot(self, pos):
		""" Return a tuple of the tab widget, hotspot and hostspot geometry (as
		a tuple) at the given position.
		"""
		PRINT = False
		global_pos = self.mapToGlobal(pos)
		miss = (None, self._HS_NONE, None)

		# Get the bounding rect of the cloned QTbarBar.
		top_widget = QtGui.QApplication.instance().topLevelAt(global_pos)
		top_widget2 = QtGui.QApplication.topLevelAt(global_pos)
		if top_widget != top_widget2:
			qshot.RAISE_HELL('topLevelAt')
		if isinstance(top_widget, QtGui.QTabBar):
			cloned_rect = top_widget.frameGeometry()
		else:
			cloned_rect = None

		# Determine which visible SplitTabWi)dget, if any, is under the cursor
		# (compensating for the cloned QTabBar that may be rendered over it).
		split_widget = None
		topLevelWidgets = QtGui.QApplication.topLevelWidgets()
		topLevelWidgets2 = self._qApp.topLevelWidgets()
		if topLevelWidgets != topLevelWidgets2:
			# Just assertin'
			qshot.RAISE_HELL('topLevelWidgets')
		for top_widget in self._qApp.topLevelWidgets():
			for split_widget in top_widget.findChildren(SplitTabWidget, None):
				visible_region = split_widget.visibleRegion()
				widget_pos = split_widget.mapFromGlobal(global_pos)
				if cloned_rect and split_widget.geometry().contains(widget_pos):
					visible_rect = visible_region.boundingRect()
					widget_rect = QtCore.QRect(
						split_widget.mapFromGlobal(cloned_rect.topLeft()),
						split_widget.mapFromGlobal(cloned_rect.bottomRight()))
					if not visible_rect.intersected(widget_rect).isEmpty():
						break
				elif visible_region.contains(widget_pos):
					break
			else:
				split_widget = None
			if split_widget:
				break

		# Handle a drag outside of any split tab widget.
		if not split_widget:
			if self.window().frameGeometry().contains(global_pos):
				if PRINT: print('hotspot 1 %s' % miss)
				return miss
			else:
				return (None, self._HS_OUTSIDE, None)

		# Go through each tab widget.
		pos = split_widget.mapFromGlobal(global_pos)
		for tw in split_widget.findChildren(_TabWidget, None):
			if tw.geometry().contains(tw.parent().mapFrom(split_widget, pos)):
				break
		else:
			if PRINT: print('hotspot 2 %s' % miss)
			return miss

		# See if the hotspot is in the widget area.
		widg = tw.currentWidget()
		if widg is not None:

			# Get the widget's position relative to its parent.
			wpos = widg.parent().mapFrom(split_widget, pos)

			if widg.geometry().contains(wpos):
				# Get the position of the widget relative to itself (ie. the
				# top left corner is (0, 0)).
				p = widg.mapFromParent(wpos)
				x = p.x()
				y = p.y()
				h = widg.height()
				w = widg.width()

				# Get the global position of the widget.
				gpos = widg.mapToGlobal(widg.pos())
				gx = gpos.x()
				gy = gpos.y()

				# The corners of the widget belong to the north and south
				# sides.
				if y < h / 4:
					if PRINT: print('hotspot corner 1 north', (self._HS_NORTH, (gx, gy, w, h / 4)))
					return (tw, self._HS_NORTH, (gx, gy, w, h / 4))

				if y >= (3 * h) / 4:
					if PRINT: print('hotspot corner 2 south', (self._HS_SOUTH, (gx, gy + (3*h) / 4, w, h / 4)))
					return (tw, self._HS_SOUTH, (gx, gy + (3*h) / 4, w, h / 4))

				if x < w / 4:
					if PRINT: print('hotspot corner 3 west', (self._HS_WEST, (gx, gy, w / 4, h)))
					return (tw, self._HS_WEST, (gx, gy, w / 4, h))

				if x >= (3 * w) / 4:
					if PRINT: print('hotspot corner 3 east', (self._HS_EAST, (gx + (3*w) / 4, gy, w / 4, h)))
					return (tw, self._HS_EAST, (gx + (3*w) / 4, gy, w / 4, h))

				if PRINT: print('hotspot corner 3 miss', miss)
				# jj mod
				return (tw, self._HS_AFTER_LAST_TAB, (gx, gy, w, h))
				#return miss no!

		# See if the hotspot is in the tab area.
		tpos = tw.mapFrom(split_widget, pos)
		tab_bar = tw.tabBar()
		top_bottom = tw.tabPosition() in (QtGui.QTabWidget.North,
				                          QtGui.QTabWidget.South)
		for i in range(tw.count()):
			rect = tab_bar.tabRect(i)

			if rect.contains(tpos):
				w = rect.width()
				h = rect.height()

				# Get the global position.
				gpos = tab_bar.mapToGlobal(rect.topLeft())
				gx = gpos.x()
				gy = gpos.y()

				if top_bottom:
					off = pos.x() - rect.x()
					ext = w
					gx -= w / 2
				else:
					off = pos.y() - rect.y()
					ext = h
					gy -= h / 2

				# See if it is in the left (or top) half or the right (or
				# bottom) half.
				if off < ext / 2:
					print('tabArea 1',(i, (gx, gy, w, h)))
					return (tw, i, (gx, gy, w, h))

				if top_bottom:
					gx += w
				else:
					gy += h

				if i + 1 == tw.count():
					if PRINT: print('tabArea 2 after last',(self._HS_AFTER_LAST_TAB, (gx, gy, w, h)))
					return (tw, self._HS_AFTER_LAST_TAB, (gx, gy, w, h))

				if PRINT: print('tabArea 3',(i + 1, (gx, gy, w, h)))
				return (tw, i + 1, (gx, gy, w, h))
		else:
			rect = tab_bar.rect()
			if rect.contains(tpos):
				gpos = tab_bar.mapToGlobal(rect.topLeft())
				gx = gpos.x()
				gy = gpos.y()
				w = rect.width()
				h = rect.height()
				if top_bottom:
					tab_widths = sum(tab_bar.tabRect(i).width()
									 for i in range(tab_bar.count()))
					w -= tab_widths
					gx += tab_widths
				else:
					tab_heights = sum(tab_bar.tabRect(i).height()
									  for i in range(tab_bar.count()))
					h -= tab_heights
					gy -= tab_heights
				if PRINT: print('tabArea 2 after last',(self._HS_AFTER_LAST_TAB, (gx, gy, w, h)))
				return (tw, self._HS_AFTER_LAST_TAB, (gx, gy, w, h))
		print('final miss')
		return miss


active_style = """QTabWidget::pane { /* The tab widget frame */
     border: 2px solid #00FF00;
 }
"""
inactive_style = """QTabWidget::pane { /* The tab widget frame */
     border: 2px solid #C2C7CB;
     margin: 0px;
 }
"""

CLOSABLE = False

class _TabWidget(QtGui.QTabWidget):
	""" The _TabWidget class is a QTabWidget with a dragable tab bar. """

	# The active icon.  It is created when it is first needed.
	_active_icon = None

	_log = (loggers.getLogger('qshot.splittab._TabWidget')
		    if _LOGGING else _fake_logger)

	def __init__(self, root, objectName='', *args):
		""" Initialise the instance. """
		self._log.nag('Init splitTabWidget._TabWidget')
		assert isinstance(root, SplitTabWidget)

		QtGui.QTabWidget.__init__(self, *args)
		self.DICT = self.__dict__ # jj
		#self.setStyleSheet('background-color:blue')
		# XXX this requires Qt > 4.5
		if sys.platform == 'darwin':
			self.setDocumentMode(True)
		#self.setStyleSheet(inactive_style)
		self.setMouseTracking(True)
		self.setObjectName(objectName)
		self._root = root

		# in PyQt v4.2 and earlier.
		TAB_BAR = _DragableTabBar(self._root, self)
		if hasattr(self._root, '_onTabMouseClick'):
			# We explicitly pass the parent to the tab bar in order to work round a bug
			TAB_BAR.mouseReleased.connect(lambda x: self._root._onTabMouseClick(x))
		self.setTabBar(TAB_BAR)

		self.setTabsClosable(CLOSABLE)
		self.tabCloseRequested.connect(self._close_tab)

	def active_icon(self):
		""" Return the QIcon to be used to indicate an active tab page. """
		self._log.debug('')

		if _TabWidget._active_icon is None:
			# The gradient start and stop colours.
			start = QtGui.QColor(0, 255, 0)
			stop = QtGui.QColor(0, 63, 0)

			size = self.iconSize()
			width = size.width()
			height = size.height()

			pm = QtGui.QPixmap(size)

			p = QtGui.QPainter()
			p.begin(pm)

			# Fill the image background from the tab background.
			p.initFrom(self.tabBar())
			p.fillRect(0, 0, width, height, p.background())

			# Create the colour gradient.
			rg = QtGui.QRadialGradient(width / 2, height / 2, width)
			rg.setColorAt(0.0, start)
			rg.setColorAt(1.0, stop)

			# Draw the circle.
			p.setBrush(rg)
			p.setPen(QtCore.Qt.NoPen)
			p.setRenderHint(QtGui.QPainter.Antialiasing)
			p.drawEllipse(0, 0, width, height)

			p.end()

			_TabWidget._active_icon = QtGui.QIcon(pm)

		return _TabWidget._active_icon

	def _still_needed(self):
		""" Delete the tab widget (and any relevant parent splitters) if it is
		no longer needed.
		"""
		self._log.debug('')

		if self.count() == 0:
			prune = self
			parent = prune.parent()

			# Go up the QSplitter hierarchy until we find one with at least one
			# sibling.
			while parent is not self._root and parent.count() == 1:
				prune = parent
				parent = prune.parent()

			prune.hide()
			prune.deleteLater()

	def tabRemoved(self, idx):
		""" Reimplemented to update the record of the current tab if it is
		removed.
		"""
		self._log.debug('')

		self._still_needed()

		if self._root._current_tab_w is self and self._root._current_tab_idx == idx:
			self._root._current_tab_w = None

	def _close_tab(self, index):
		""" Close the current tab. """
		self._root._close_tab_request(self.widget(index))

class _DragableTabBar(QtGui.QTabBar):
	""" The _DragableTabBar class is a QTabBar that can be dragged around. """
	mouseReleased = QtCore.Signal(object)

	_log = (loggers.getLogger('qshot.splittab._DragableTabBar')
		    if _LOGGING else _fake_logger)

	def __init__(self, root, parent):
		""" Initialise the instance. """
		self._log.nag('')
		assert isinstance(root, SplitTabWidget)
		assert isinstance(parent, _TabWidget)
		QtGui.QTabBar.__init__(self, parent)

		# XXX this requires Qt > 4.5
		#if sys.platform == 'darwin':
		self.setDocumentMode(True)
		self.setMouseTracking(True)
		self.setStyleSheet("""QTabBar::tab:selected {
             /*font-weight: bold;*/
             /*color:rgb(254,194,58)*/
             color:rgb(255,255,255)
        }""")
		import qshot.config._stupid_gui_config as config_gui
##        self.setStyleSheet(config_gui.scheme.css.TABWIDGET_STYLESHIT_single_tab)

		self._root = root
		self._drag_state = None

	def keyPressEvent(self, e):
		""" Reimplemented to handle traversal across different tab widgets. """
		self._log.debug('')

		if e.key() == QtCore.Qt.Key_Left:
			self._root._move_left(self.parent(), self.currentIndex())
		elif e.key() == QtCore.Qt.Key_Right:
			self._root._move_right(self.parent(), self.currentIndex())
		else:
			e.ignore()

	def mousePressEvent(self, e):
		""" Reimplemented to handle mouse press events. """
		self._log.debug('')

		# There is something odd in the focus handling where focus temporarily
		# moves elsewhere (actually to a View) when switching to a different
		# tab page.  We suppress the notification so that the workbench doesn't
		# temporarily make the View active.
		self._root._repeat_focus_changes = False
		QtGui.QTabBar.mousePressEvent(self, e)
		self._root._repeat_focus_changes = True

		# Update the current tab.
		self._root._set_current_tab(self.parent(), self.currentIndex())
		self._root._set_focus()

		if e.button() != QtCore.Qt.LeftButton:
			return

		if self._drag_state is not None:
			return

		# Potentially start dragging if the tab under the mouse is the current
		# one (which will eliminate disabled tabs).
		tab = self._tab_at(e.pos())

		if tab < 0 or tab != self.currentIndex():
			return

		self._drag_state = _DragState(self._root, self, tab, e.pos())

	def mouseMoveEvent(self, e):
		""" Reimplemented to handle mouse move events. """
		if _CRAZY_LOGGING: self._log.nag2('')

		QtGui.QTabBar.mouseMoveEvent(self, e)

		if self._drag_state is None:
			return

		if self._drag_state.dragging:
			self._drag_state.drag(e.pos())
		else:
			self._drag_state.start_dragging(e.pos())

			# If the mouse has moved far enough that dragging has started then
			# tell the user.
			if self._drag_state.dragging:
				QtGui.QApplication.setOverrideCursor(QtCore.Qt.OpenHandCursor)

	def mouseReleaseEvent(self, e):
		""" Reimplemented to handle mouse release events. """
		self._log.debug('')
		#print '_DraggableTabBar.mouseReleaseEvent', e.pos()
		self.mouseReleased.emit(e.pos())
		QtGui.QTabBar.mouseReleaseEvent(self, e)

		if e.button() != QtCore.Qt.LeftButton:
			return

		if self._drag_state is not None and self._drag_state.dragging:
			QtGui.QApplication.restoreOverrideCursor()
			self._drag_state.drop(e.pos())

		self._drag_state = None

	def _tab_at(self, pos):
		""" Return the index of the tab at the given point. """
		self._log.debug('')

		for i in range(self.count()):
			if self.tabRect(i).contains(pos):
				return i

		return -1


class _DragState(object):
	""" The _DragState class handles most of the work when dragging a tab. """

	_log = (loggers.getLogger('qshot.splittab._DragState')
		    if _LOGGING else _fake_logger)

	def __init__(self, root, tab_bar, tab, start_pos):
		""" Initialise the instance. """
		self._log.debug('')

		self.dragging = False

		self._root = root
		self._tab_bar = tab_bar
		self._tab = tab
		self._start_pos = QtCore.QPoint(start_pos)
		self._clone = None

		assert isinstance(root, SplitTabWidget)
		assert isinstance(tab_bar, _DragableTabBar)
		assert isinstance(tab, int)

	def start_dragging(self, pos):
		""" Start dragging a tab. """
		self._log.nag('')

		if (pos - self._start_pos).manhattanLength() <= QtGui.QApplication.startDragDistance():
			return

		self.dragging = True

		# Create a clone of the tab being moved (except for its icon).
		otb = self._tab_bar
		tab = self._tab

		ctb = self._clone = QtGui.QTabBar()
		if sys.platform == 'darwin' and QtCore.QT_VERSION >= 0x40500:
			ctb.setDocumentMode(True)

		ctb.setAttribute(QtCore.Qt.WA_TransparentForMouseEvents)
		ctb.setWindowFlags(QtCore.Qt.FramelessWindowHint |
				           QtCore.Qt.Tool |
				           QtCore.Qt.X11BypassWindowManagerHint)
		ctb.setWindowOpacity(0.5)
		ctb.setElideMode(otb.elideMode())
		ctb.setShape(otb.shape())

		ctb.addTab(otb.tabText(tab))
		ctb.setTabTextColor(0, otb.tabTextColor(tab))

		# The clone offset is the position of the clone relative to the mouse.
		trect = otb.tabRect(tab)
		self._clone_offset = trect.topLeft() - pos

		# The centre offset is the position of the center of the clone relative
		# to the mouse.  The center of the clone determines the hotspot, not
		# the position of the mouse.
		self._centre_offset = trect.center() - pos

		self.drag(pos)

		ctb.show()

	def drag(self, pos):
		""" Handle the movement of the cloned tab during dragging. """
		if _CRAZY_LOGGING: self._log.nag2('')
		if not self._clone:
			return
		self._clone.move(self._tab_bar.mapToGlobal(pos) + self._clone_offset)
		self._root._select(self._tab_bar.mapTo(self._root,
				                               pos + self._centre_offset))

	def drop(self, pos):
		""" Handle the drop of the cloned tab. """
		self._log.debug('')

		self.drag(pos)
		self._clone = None

		global_pos = self._tab_bar.mapToGlobal(pos)
		self._root._drop(global_pos, self._tab_bar.parent(), self._tab)

		self.dragging = False


def _logTwTidx(tw, tidx):
	if tw and tidx:
		return '%s/%i' % (tw.objectName(),tidx)
	return 'None/None'


if __name__=='__main__':
	qapp = QtGui.QApplication([])
	viggo = QtGui.QWidget(None)

	main_and_right = QtGui.QHBoxLayout(viggo)
	viggo.setLayout(main_and_right)
	#
	#main_and_right.addWidget(
	main_and_bottomTabs = QtGui.QVBoxLayout()
	main_and_right.addLayout(main_and_bottomTabs)

	saveButton = QtGui.QPushButton('Save')
	saveButton.setMinimumHeight(150)
	main_and_bottomTabs.addWidget(saveButton)

	restoreButton = QtGui.QPushButton('restore')
	restoreButton.setMinimumHeight(150)
	main_and_bottomTabs.addWidget(restoreButton)

	bottomTabs = SplitTabWidget(viggo, 'bottomTabs')
	bottomTabs.setOrientation(QtCore.Qt.Horizontal)
	main_and_bottomTabs.addWidget(bottomTabs)

	rightTabs = SplitTabWidget(viggo, 'RightTabs')
	main_and_right.addWidget(rightTabs)

	# -------------------------------------------------------------------------
	# Hacky state saving

	def saveState():
		bottomTabs.STATE = bottomTabs.saveState()
		rightTabs.STATE = rightTabs.saveState()
		states = {'bottomTabs': bottomTabs.STATE, 'rightTabs': rightTabs.STATE}
		import pprint
		pprint.pprint(states)

	def restoreFactory(name, title):
		return TABS[title]

	def restoreState():
		bottomTabs.removeTabWidgets(delete=False)
		rightTabs.removeTabWidgets(delete=False)
		QtGui.QApplication.processEvents()
		bottomTabs.restoreState(bottomTabs.STATE, restoreFactory)
		rightTabs.restoreState(rightTabs.STATE, restoreFactory)

	saveButton.clicked.connect(saveState)
	restoreButton.clicked.connect(restoreState)

	# -------------------------------------------------------------------------

	# Create the actual tabs and set up layout
	TABS = {' A ': _TabWidget(bottomTabs, 'tab_A'),
	        ' B ': _TabWidget(bottomTabs, 'tab_B'),
	        ' C ': _TabWidget(bottomTabs, 'tab_C'),
	        ' D ': _TabWidget(bottomTabs, 'tab_D'),
	        ' E ': _TabWidget(bottomTabs, 'tab_E'),
	        ' F ': _TabWidget(bottomTabs, 'tab_F'),
	        ' G ': _TabWidget(bottomTabs, 'tab_G'),
	        ' X ': _TabWidget(bottomTabs, 'tab_X')}
	for name, widget in TABS.items():
		#widget.setTitle('background: blue')
		widget.setStyleSheet('background: blue')


	state1 = (None, [(0, [('', ' A '),
	                      ('', ' B '),
	                      ('', ' C '),
	                      ('', ' D ')])])
	state2 = (None, [(1, [('', ' E '),
	                      ('', ' F '),
	                      ('', ' X '),
	                      ('', ' G ')])])

	bottomTabs.restoreState(state1, restoreFactory)
	rightTabs.restoreState(state2, restoreFactory)
	saveState()
	# -------------------------------------------------------------------------

	# Show the widget
	import qshot.qt.darkscheme as schm
	schm.applyScheme(viggo)
	from  qshot.qt.style.config.color import BUTTON_CSS
	saveButton.setStyleSheet(BUTTON_CSS['greyButton2'])
	restoreButton.setStyleSheet(BUTTON_CSS['greyButton2'])
	viggo.resize(800, 600)
	viggo.move(1000, 300)
	viggo.show()
	qapp.exec_()
