"""This contains various methods that are used by entity_page.py. We put
them here, so we can just reload this module instead of having to restart
Qshot all the time."""

import sys, os, time, datetime
import imp
from copy import deepcopy
_now = datetime.datetime.now
import socket

from qshot.qt import QtCore, QtGui#, QtWebKit
Qt, pyqtSignal = QtCore.Qt, QtCore.pyqtSignal

from qshot.gui.splashscreen import SPLASH

import qshot

import qshot.config_tasks

from qshot import _get_page_module

import qshot.lib.helpers as h

import qshot.qt.qthelpers as qth

from qshot.qt.color import Color2

import qshot.configg.gui as config2


import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)


import qshot.qgrid.controller


import qshot.gui.menus

import qshot.gui.toolbar3 as toolbar

import qshot.qt.widgets.stateful


LABELS = False


from qshot.lib.qpath import Path
import qshot.config as CONFIG
import qshot.configg.gui as CONFIG2
import qshot.icons2 as qicons


class EntityPage_mainWidget(QtGui.QWidget):
	# these are used for sure
	# connected to slots on main window by QshotWindow.setup_pages
	signal_go_to_project = pyqtSignal(object, bool)
if 1:
	def __toolbars():pass
	def __data():pass
	def __save(): pass
	def __controller():pass
	def __view_signals():pass


	def set_load_id(self): # anchor BeyondCompare diff
		selected = self.get_selected_entities()
		if not selected:
			self.LOAD_ID = str(time.time())
			return
		selected = selected[0]


	def _after_grid_selection_changed_DATA(self, view, rows,
	                                       thisSuckerIsCalledByDetailsTab=False):

		if self.detailsTabActive():#
			if not thisSuckerIsCalledByDetailsTab:
				# 3i93jd QuickScrub
				import qshot.gui.pages.details_scratch as details_scratch
				details_scratch._after_grid_selection_changed(self, view, rows)
				return

		try:
			self.set_load_id()
		except Exception as err:
			print 'Failed to set load_id', repr(err)
			self.LOAD_ID = None
		if self.GUI.sub_tabs is not None:
			self.loadManager.loadSubtabs(rows)
		sourcedata = None
		if rows:
			if hasattr(rows[0], 'sourcedata'):
				sourcedata = rows[0].sourcedata
			else:
				sourcedata = rows[0]

		if self.notePanel() and self.notePanel().width() > 10:
			# how to know is visible ASK FOR CURRENT TAB BITCH
			self.loadManager.loadNotes(sourcedata)

		self.loadManager.loadWhatever(sourcedata)

		if self.page_type == 'Cut':# and self.panels['cutInfo'].isVisible():
			self.loadManager.loadCutInfo(sourcedata)

		if self.panels['movieView'] and self.panels['movieView'].isVisible():
			self.loadManager.loadMoviePanel(sourcedata)

# 3i93jd QuickScrub
##		if hasattr(self, 'PARENT_DETAILS_PAGE') \
##		   and not self.config_page['main_area_tabs_for_fucks_sake']:
##			# oh but what the fuck
##			import qshot.gui.pages.details_scratch as details_scratch
##			details_scratch._after_grid_selection_changed(self, view, rows)

##		elif self.config_page['main_area_tabs_for_fucks_sake']\
##		     or self.config_page['solan_sidebar_hack']:
##			import qshot.gui.pages.details_scratch as details_scratch
##			#reload(details_scratch)
##			details_scratch._after_grid_selection_changed(self, view, rows)


	def _on_received_drop(self, view, cell, dropped): # anchor
		"""Handle dropped thumbnail"""
		if self.page_type == 'Version'\
		   and hasattr(self, 'SUBTAB_PARENT_ENTITIES_HACK'):
			import qshot.entities.version.scan_folders4 as scan
			reload(scan)
			for thing in scan._VERSION_DROP_HACK_(self.SUBTAB_PARENT_ENTITIES_HACK[0],
			                                      dropped):
				self.GRID.reload('Version _on_received_drop')
			return
