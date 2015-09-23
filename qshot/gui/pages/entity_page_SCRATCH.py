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
from qshot.gui.widgets import RotatedLabel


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
		if self.sub_tabs:
			self._loadManager.loadSubtabs(rows, self.LOAD_ID)
		sourcedata = None
		if rows:
			if 'sourcedata' in rows[0]:
				sourcedata = rows[0].sourcedata
			else:
				sourcedata = rows[0]

		if self.note_widget and self.note_widget.width() > 10:
			self._loadManager.loadNotes(sourcedata)

		if self.page_type == 'Cut':# and self.cutInfoPanel.isVisible():
			self._loadManager.loadCutInfo(sourcedata)

		if self.movie_view and self.movie_view.isVisible():
			self._loadManager.loadMoviePanel(sourcedata)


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

class DragonTab(QtGui.QWidget):
	def __init__(self, parent, addTabCallback):
		super(DragonTab, self).__init__(parent)
		lay = QtGui.QVBoxLayout(self)

		self.textEdit = QtGui.QPlainTextEdit(self)
		self.textEdit.setStyleSheet('font: 9pt "courier";')
		self.textEdit.setWordWrapMode(False)

		lab = QtGui.QLabel('DragonFrame Paths Preview')
		lab.setStyleSheet('font-size:14px;font-weight:bold')
		lay.addWidget(lab)
		lay.addWidget(self.textEdit)
		if addTabCallback:
			butt = QtGui.QPushButton('Duplicate tab')
			butt.clicked.connect(addTabCallback)
			lay.addWidget(butt)

##	def parentPageSelectionChanged(self, view, rows):
##		#import qshot.gui.pages.entity_page_SCRATCH as bab
##		#reload(bab)
##		self.load(view, rows)

	def load(self, view, rows):
		if not self.isVisible():
			return
		#print page, widget, view, rows
		import qshot.programs.dragon.paths as drpaths
		import qshot.programs.dragon.cuts as drcuts
	
		shot = rows[0].sourcedata
		paths = drpaths.get_paths(**rows[0].sourcedata)
		text = []
	
		for k in sorted(paths.keys()):
			v = paths[k]
			text.append(k.ljust(20)+str(v))
	
		text.append('-'*100)
	
		cuts = drcuts.get_cutlist(shot['projectname'],
	                              shot['seqname'])#, [x.sourcedata for x in rows])
		cuts = dict((x['shotname'],x) for x in cuts)
		cut = cuts[shot['code']]
	
		for k in sorted(cut.keys()):
			if k == 'calculations':
				continue
			v = cut[k]
			text.append(k.ljust(20)+str(v))
		text.append('-'*100)
		text.append('Calculations')
	
		for k in sorted(cut['calculations'].keys()):
			v = cut['calculations'][k]
			text.append('   '+k.ljust(20)+str(v))
	
		scr = self.textEdit.verticalScrollBar()
		scrollValue = scr.value()
		self.textEdit.setPlainText('\n'.join(text))
		scr.setValue(scrollValue)


def addDragonframeTab(page, TAB):
	def addTab(*x):
		widget = DragonTab(TAB, addTab)
		TAB.addTab(widget,
			       qicons.apps.dragon_head16.QIcon, 'Dr Info')
	
		page.GRID.CONTROLLER.signal_afterSelectionChanged_DATA.connect(
			lambda view, rows: widget.load(view, rows))
		return widget
	addTab()




class HistoryTab(QtGui.QWidget):
	def __init__(self, parent, addTabCallback):
		super(HistoryTab, self).__init__(parent)
		lay = QtGui.QVBoxLayout(self)

		self.textEdit = QtGui.QPlainTextEdit(self)
		#self.textEdit.setStyleSheet('font: 9pt "courier";')
		self.textEdit.setWordWrapMode(False)

		lab = QtGui.QLabel('DragonFrame Paths Preview')
		lab.setStyleSheet('font-size:14px;font-weight:bold')
		lay.addWidget(lab)
		lay.addWidget(self.textEdit)
		if addTabCallback:
			butt = QtGui.QPushButton('Duplicate tab')
			butt.clicked.connect(addTabCallback)
			lay.addWidget(butt)

##	def parentPageSelectionChanged(self, view, rows):
##		#import qshot.gui.pages.entity_page_SCRATCH as bab
##		#reload(bab)
##		self.load(view, rows)

	def load(self, view, rows):
		if not self.isVisible():
			return
		#print page, widget, view, rows
		import qshot.programs.dragon.paths as drpaths
		import qshot.programs.dragon.cuts as drcuts
	
		shot = rows[0].sourcedata
		paths = drpaths.get_paths(**rows[0].sourcedata)
		text = []
	
		for k in sorted(paths.keys()):
			v = paths[k]
			text.append(k.ljust(20)+str(v))
	
		text.append('-'*100)
	
		cuts = drcuts.get_cutlist(shot['projectname'],
	                              shot['seqname'])#, [x.sourcedata for x in rows])
		cuts = dict((x['shotname'],x) for x in cuts)
		cut = cuts[shot['code']]
	
		for k in sorted(cut.keys()):
			if k == 'calculations':
				continue
			v = cut[k]
			text.append(k.ljust(20)+str(v))
		text.append('-'*100)
		text.append('Calculations')
	
		for k in sorted(cut['calculations'].keys()):
			v = cut['calculations'][k]
			text.append('   '+k.ljust(20)+str(v))
	
		scr = self.textEdit.verticalScrollBar()
		scrollValue = scr.value()
		self.textEdit.setPlainText('\n'.join(text))
		scr.setValue(scrollValue)


def addHistoryTab(page, TAB):
	def addTab(*x):
		widget = HistoryTab(TAB, addTab)
		TAB.addTab(widget,
			       qicons.icons.history.QIcon, 'History')

		page.GRID.CONTROLLER.signal_afterSelectionChanged_DATA.connect(
		    lambda view, rows: widget.load(view, rows))
		return widget
	addTab()