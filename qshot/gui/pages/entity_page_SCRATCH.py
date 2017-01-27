__all__ = ['_after_grid_selection_changed_DATA', '_on_received_drop',
           'DragonTab', 'EntityPage_mainWidget', 'ScreenplayTab', 'addActivityTab',
           'addDragonframeTab', 'addScreenplayTab']


"""This contains various methods that are used by entity_page.py. We put
them here, so we can just reload this module instead of having to restart
Qshot all the time."""

import sys, os, time, datetime
import imp
from copy import deepcopy
_now = datetime.datetime.now
import socket
import warnings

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
		if hasattr(self, '_afterSelectionChanged_DATA'):
			# reroute calls to another method - this is just so we can set
			# breakpoints in one place
			self._afterSelectionChanged_DATA(view, rows,
			                                 thisSuckerIsCalledByDetailsTab)
			return
		if self.GUI.detailsTabActive():#
			if not thisSuckerIsCalledByDetailsTab:
				# 3i93jd QuickScrub
				import qshot.gui.pages.details_scratch as details_scratch
				details_scratch._after_grid_selection_changed(self, view, rows)
				return
		try:
			self.set_load_id()
		except Exception as err:
##			print 'Failed to set load_id', repr(err)
			self.LOAD_ID = None

		if self.GUI.sub_tabs is not None:
			if self.page_type=='PublishFile':
				#print 'HACK: self.loadManager.loadSubtabs(rows)'
				return
			self.loadManager.loadSubtabs(rows)

		if rows:
			if hasattr(rows[0], 'sourcedata'):
				sourcedata = rows[0].sourcedata
			else:
				sourcedata = rows[0]
		else:
			sourcedata = []
		"""
		if self.notePanel() and self.notePanel().width() > 10:
			if sourcedata:
				# 2.6 if not sourcedata: self.notePanel().clearNotes()
				self.loadManager.loadNotes(sourcedata)
			else:
				self.notePanel().clearNotes()
		"""
		if self.notePanel() and self.notePanel().width() > 10:
			# how to know is visible ASK FOR CURRENT TAB BITCH
			self.loadManager.loadNotes(sourcedata)

		self.loadManager.loadWhatever(sourcedata)

		if self.page_type == 'Cut':# and self.cutInfoPanel.isVisible():
			self.loadManager.loadCutInfo(sourcedata)

		if self.panels['movieView'] and self.panels['movieView'].isVisible():
			self.loadManager.loadMoviePanel(sourcedata)


	def _on_received_drop(self, view, cell, dropped): # anchor
		import qshot._compat.qgrid_dragdrop
		qshot._compat.qgrid_dragdrop.EntityPage_mainWidget_on_received_drop(self, view, cell, dropped)


class DragonTab(QtGui.QWidget):
	def __init__(self, parent, addTabCallback):
		super(DragonTab, self).__init__(parent)
		lay = QtGui.QVBoxLayout(self)

		self.textEdit = QtGui.QPlainTextEdit(self)
		self.textEdit.setStyleSheet('font: 9pt "courier";')
		self.textEdit.setWordWrapMode(QtGui.QTextOption.NoWrap)

		lab = QtGui.QLabel('DragonFrame Paths Preview')
		lab.setStyleSheet('font-size:14px;font-weight:bold')
		lay.addWidget(lab)
		lay.addWidget(self.textEdit)
##		if addTabCallback:
##			butt = QtGui.QPushButton('Duplicate tab')
##			butt.clicked.connect(addTabCallback)
##			lay.addWidget(butt)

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

		cuts = drcuts.get_cutlist(shot['projectname'],
	                              shot['seqname'])#, [x.sourcedata for x in rows])
		cuts = dict((x['shotname'],x) for x in cuts)
		cut = cuts[shot['code']]

		# cuts
		for k in sorted(cut.keys()):
			if k == 'calculations':
				continue
			v = cut[k]
			text.append(k.ljust(20)+str(v))
##		text.append('-'*100)
##		text.append('Calculations')

##		# calculations
##		for k in sorted(cut['calculations'].keys()):
##			v = cut['calculations'][k]
##			text.append('   '+k.ljust(20)+str(v))

		# paths
		text.append('-'*100)

		for k in sorted(paths.keys()):
			v = paths[k]
			text.append(k.ljust(20)+str(v))

		scr = self.textEdit.verticalScrollBar()
		scrollValue = scr.value()
		self.textEdit.setPlainText('\n'.join(text))
		scr.setValue(scrollValue)


@qshot.catch_errors
def addDragonframeTab(page, TAB):
	def addTab(*x):
		widget = DragonTab(TAB, addTab)
		TAB.addTab(widget,
			       qicons.apps.dragon_head16.QIcon, 'Dr Info')

		page.GRID.CONTROLLER.signal_afterSelectionChanged_DATA.connect(
			lambda view, rows: widget.load(view, rows))
		return widget
	addTab()




def addActivityTab(page, TAB, showDuplicateButton=True):
	def addTab(*x):
		import qshot.apps.activity.activity_gui as gui
		reload(gui)
		if showDuplicateButton:
			widget = gui.ActivityTab(TAB, addTabCallback=addTab,
			                         config_page=page.config_page,
			                         app=page.APP)
		else:
			widget = gui.ActivityTab(TAB, addTabCallback=addTab,
			                         config_page=page.config_page,
			                         app=page.APP)

		TAB.addTab(widget,
	               qicons.icons.history.QIcon, 'Activity')
		if showDuplicateButton:
			if not hasattr(TAB, 'INITIAL_TAB_COUNT'):
				TAB.INITIAL_TAB_COUNT = TAB.count()
			if TAB.count() > TAB.INITIAL_TAB_COUNT:
				TAB.setCurrentIndex(TAB.count()-1)

		page.GRID.CONTROLLER.signal_afterSelectionChanged_DATA.connect(
	        lambda view, rows: widget.load(view, rows))
		return widget
	addTab()



if __name__=='__main__':
	from qshot.sql.model import Shot, Activity
	shots = Shot.find(Shot.projectname=='hakkebakke',
	                  Shot.seqname=='q001.0',
	                  joinedload = ['versions'])
	for shot in shots:
		for version in shot.versions:
			activity = 	Activity('Created Version %s/%s/%s' % (shot.projectname, version.code, version.id),
				        name = 'Created Version %s',
			            entity_name = version.code,
				        project_id = shot.project_id,
				        projectname = shot.projectname,
				        shotname = shot.code,
				        shot_id = shot.id,
				        version_name = version.code,
				        version_id = version.id,
			            group = 'version_created',
				        text = '')
			activity.created_by_str = version.created_by_str
			activity.created_at = version.created_at
			activity.add_to_session()

		activity = 	Activity('Created Shot %s/%s/%s' % (shot.projectname, shot.code, shot.id),
                    name = 'Created Shot',
                    project_id = shot.project_id,
                    projectname = shot.projectname,
		            entity_name = shot.code,
                    shotname = shot.code,
                    shot_id = shot.id,
		            group = 'shot_created',
                    text = '')
		activity.created_by_str = shot.created_by_str
		activity.created_at = shot.created_at
		activity.add_to_session()
##		data = {
##		   'length': shot.cut_duration,
##		   'path':  'G:/hakkebakke/footage/q006.0/xsheet/q006.0_xsheet.dng'}
##
##		activity = 	Activity('Created Empty Xsheet',
##			                name = 'Created Empty Xsheet',
##			                project_id = shot.project_id,
##			                projectname = shot.projectname,
##			                shotname = shot.code,
##			                shot_id = shot.id,
##			                text = '{path}',
##			                data = data)
##		activity.add_to_session()
##
##
##
##		activity = 	Activity('Exported Audio',
##			                name = 'Exported Audio',
##			                project_id = shot.project_id,
##			                projectname = shot.projectname,
##			                shotname = shot.code,
##			                shot_id = shot.id,
##			                text = 'From: {source}<br>to {dest}',
##			                data = {
##		                        'source': 'G:/hakkebakke/editorial/sequences/q006.0/audio/q006.0_animatic1_v003_Vo.wav',
##		                        'dest':   'G:/hakkebakke/editorial/sequences/q006.0/audio/shots/%s_v003_[Vo|VoMu].wav' % shot.code})
##		activity.add_to_session()

	activity.commit()


def inject_column(self, key, new_data, load_id=None, highlight=False):
	loaded_rows = dict((x['id'],x) for x in self.ENTITY_LIST2)
	print 'inject_column',key
	for id, inject_data in new_data.items():
##		CODE, id =  rowdata['code'], rowdata['id']
##		if qshot.QGRID_ENTITY:
##			assert not isinstance(r, dict)
##		else:
##			assert isinstance(rowdata, dict)

		rowdata = loaded_rows.get(id)

		if not rowdata:
			# The row we're supposed to inject can't be found.
			# That's probably because the grid contents have changed in the
			# meantime, so just pretend like nothing happened and move on
			##warnings.warn(u"Nothing to inject for '%s' on %s %s/%s"
			##              % (key, rowdata['entity_type'], rowdata['id'], rowdata['code']))
			continue

		# Stupid: We should have som way of knowing how the data should be injected
		# - probably set that in the grid's column config. Just trying it out here:
		if key=='tasks':
			column_schema = 'list_of_things'
		elif key=='assets':
			column_schema = 'list_of_things2'

		if key=='tasks':
			#for entry in inject_data:
			if qshot.QGRID_ENTITY:
				rowdata.set_relationship_attr(key, inject_data, use_list=False)
			else:
				rowdata[key] = inject_data
			continue
		elif key=='assets':
			# Cheap hack. We used to have separate html colors for this
			# but that has to wait
			inject_data = '#'.join([x['code'] for x in inject_data])
			if qshot.QGRID_ENTITY:
				rowdata.set_relationship_attr(key, inject_data, use_list=False)
			else:
				rowdata[key] = inject_data
			continue

		else:
			rowdata[key] = inject_data
