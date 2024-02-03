# -*- coding: utf-8-*-
from __future__ import print_function, absolute_import
__all__ = ['Details', 'Form', 'prent2']

import warnings

import qshot
from qshot.qt import QtCore, QtGui, Qt
##import qshot.qgrid.constants as qgconst
import qshot.application
import qshot.icons2 as qicons2
from qshot.entities.taskworkpivot.page import taskworkpivot_page

from qshot import loggers

##AUTO_SAVE = True
##
##_ENABLE_GRIDCOMBO = False
##_ENABLE_WHEEL_NAV = False
##
##SHOTS = 'entities/shot' in __file__.lower().replace('\\', '/')
##PROJECTS = 'entities/project' in __file__.lower().replace('\\', '/')
##ENTITY_TYPE = 'Shot' if SHOTS else 'Project'
##WIDGET_PREFIX = 'f_' if SHOTS else 'w_'

if qshot.TYPE_CHECKING:
	from qshot.entities._all import *

if 0:
	# Navigation helpers...
	# This is where the Form panel is inited from
	import qshot.gui.pages.entity_page_gui as __x
	__x.EntityPage_Gui._buildDetailsTab

	# Some helper methdos here and there
	__x.EntityPage_Gui.detailsTabActive
	__x.EntityPage_Gui._detailsTab
	__x.EntityPage_Gui._detailsPage
	__x.EntityPage_Gui.hasMainTabs()


class TaskWorkPivotPanel(QtGui.QWidget):
	signal_detailsPageLoaded = QtCore.Signal(list) # 3i93jd QuickScrub
	_log = loggers.getLogger(__name__+'.TaskWorkPivotPanel')

	def __init__(self, parent, APPX, project, mainPage, standalone=False, **pageArgs):
		#self._log.debug('')
		self.DICT = self.__dict__
		super(TaskWorkPivotPanel, self).__init__(parent) # reload fail
		lay = QtGui.QHBoxLayout(self)
		self.setLayout(lay)
		self.form = self
		self.gui = self # booo

		# Just asserting that various args get passed here

		pageArgs = pageArgs or {}
		if qshot.DEBUGMODE:
			assert pageArgs['config_page']['foo-barf-ding-dang-dong']
			assert pageArgs['gridConfig']['yippeti-yappeti-boom-boom-boom']
		pageArgs.update({
			'parent': self,
			'APPX': APPX,
			'project': project,
			'objectName2018': parent.page.objectName()+'/details',
			'has_sidebar': pageArgs.get('has_sidebar') or False,
			'has_subtabs': pageArgs.get('has_subtabs') or True,
		})
		self.page = taskworkpivot_page.Page(**pageArgs)


##		self.page.pageGrid.signal_afterGridSelectionChanged.connect(
##	        self._formGridSelectionChanged
##		)


		# app_id=None,
		# config_page=None,
		# gridConfig=None,
		# subTab=None,
		# initialView='card',
		# parentPage=None,
		# viewLayout_box=True,
		# viewLayout_card=False,
		# has_toolbar=True,
		# sidebar_width=700,
		# auto_load=None,
		# has_details=None,
		# has_right_sidebar=None,
		# has_movie=None,
		# has_text_search=None,
		# has_add_entity=True,
		# has_edit_entity=None,
		# has_open_dir=None,
		# has_tabs=None,
		# hasDetailsForm=None,
		# has_retire=None,
		# has_editMenu=None,
		# side_tabs=None,
		# thumbnailRatio=None

		self.page.buildPage()
		lay.addWidget(self.page.widget)

		self._loadSameAsMainPanel(
			parentRows = mainPage.ENTITY_LIST2,
			parentSelection = mainPage.selectedEntities(),
			parentFilters=mainPage.sidebar.getSidebarFilters(),
			caller='init',
			force=True
		)

	def _loadShotPanel(self, entity, force=False): # in use
		# This gets called by main page, but that seems redundant...
		self

	def _clearShotPanel(self): # in use
		self._log.debug('DetailsTab.clear_form')
		self.page._clearPage()
		self.current_entity = None
		#self.form.clearForm()
	clear = _clearShotPanel

	# @2022_shotdetails_assetsave_fail
	# 2022: renamed from `_load_shot_grid`
	def _loadSameAsMainPanel(self, parentRows, parentSelection,
							 parentFilters=None,
							 caller='', force=True):
		"""Called from __init__() and EntityPage.finishedLoadingGrid()
		(when Controller emits `signal_dataLoaded`. Loads data into this panel's page
		using the same filters"""
		self.page._on_sidebar_filters_changed(
			filters = parentFilters,
			caller='TaskWorkPivotPanel._loadSameAsMainPanel'
		)

	def __repr__(self):
		return (
			"<%s '%s' at %s>"
			% (self.__class__.__name__, self.objectName(), hex(id(self)))
		)