# -*- coding: utf-8 -*-
import os, sys, time
import datetime as dt
import itertools
from functools import partial
import pprint
import warnings

from qshot import constants as c
from qshot.qt import QtGui, QtCore, Qt, BlockAppSignals
if __name__=='__main__':
	_qapp = QtGui.QApplication([])

import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets as qtw
import qshot.qt.widgets.accordion as accordion
accordion.AccordionWidget.NoDragDrop = True

from qshot import odict
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_datebox as sidebar_datebox
import qshot.entities.task.page.task_sidebar_box as taskbox
import qshot.entities.task.page.task_sidebar_load as tsb_load
import qshot.entities.task.page.task_sidebar_debug as tsb_debug

import qshot.loggers as _loggers
import qshot._timing
_timing = qshot._timing.MAIN_TIMING['taskSideBar']

class SideBarGui(sidebar.SideBarGui):
	_log = _loggers.register_logger('qshot.SIDEBAR.SideBarGui(Task)')

	def buildSidebar(self):
		with BlockAppSignals('SideBarGui.buildSidebar'):
			super(SideBarGui, self).buildSidebar()
			self.SEARCH_FIELD_UGLY_HACK.textChanged.connect(
				lambda text: self._searchTextChanged(text))

	def _buildBox2018(self, boxCode, boxClass, boxTitle, boxHeight=None, boxCollapse=False):
		self._log.nag('')
		DADDY = self.DADDY
		isinstance(self.DADDY, SideBar)

		box = boxClass(self, what=boxCode, height=boxHeight, APPX=self.app18)
		acc = self.accordion_widget.addItem(boxCode, boxTitle, box, boxCollapse)

		self.boxes[boxCode] = box
		self.accordions[boxCode] = acc

		# signals
		box.signal_reloadBox.connect(lambda x: DADDY.reloadBox(boxCode)) # Reload individual box. Debug only

		if isinstance(box, taskbox.TaskFilterBox)\
		   or boxCode==c.t_dates:
			box.signal_boxfilters2_changed.connect(DADDY.FILTERS_CHANGED)
			box.signal_box_is_dirty.connect(
				lambda dirty: self._showAccordionClearButton(acc, dirty))
			acc.clear_selection.connect(box.clearSelection)
			acc.clear_selection.connect(self._setBoxHeightsFromContent)

			if boxCode==c.t_status:
				##def load_statuses2():
				##	gui_values = self.get_gui_values()
				##	box.loadTaskBox(gui_values)
				##	self._setBoxHeightsFromContent()
                ##
				##	# move this somewhere else: Reload grid if NO statuses already
				##	# selected in zbox
				##	if not self.boxes[c.t_status].get_selected_text():
				##		self.FILTERS_CHANGED('load_statuses2', True)
                ##
				##box.signal_show_work_steps.connect(load_statuses2)
				##acc.clear_selection.connect(self._setBoxHeightsFromContent)
				box.signal_show_work_steps.connect(DADDY.FILTERS_CHANGED)

		elif boxCode != 'notes':
			acc.clear_selection.connect(box.listWidget.clearSelection)
			box.listWidget.signal_selection_changed.connect(DADDY.FILTERS_CHANGED)

	def _addItems2018(self):
		super(SideBarGui, self)._addItems2018()
		self._addShowWhatCheckBoxes()
		self._addClearFilterButton()
		if qshot.beta.task_datefilters:
			self.accordions[c.t_dates].setCollapsed(True)

		for acc in self.accordions.values():
			acc.setMinimumWidth(210)
			acc.setMaximumWidth(210)

		if tsb_debug.SHOW_DEBUG_WIDGET:
			tsb_debug._debug_saveRestoreWidget(self)

		if tsb_debug.SHOW_BOOKMARK_WIDGET:
			self._debugBox = tsb_debug._DebugBox(self.DADDY)
			self._debugBox.setMaximumWidth(210)
			self.mainLayout.insertWidget(0, self._debugBox)

	def _addClearFilterButton(self):
		self._log.nag('')
		DADDY = self.DADDY
		self.clearFiltersButton = \
		    qtw.PushButton(self, 'Clear Filters',
		                   objectName = self.objectName()+'/clearFiltersButton',
		                   namedStyleSheet = 'blueButton',
		                   APPX = self.app18,
		                   clicked = lambda *x: self.clearGuiFilters(),
		                   visible = False)

		cleaButtonLayout = QtGui.QVBoxLayout()
		cleaButtonLayout.setContentsMargins(20,10,40,20)
		cleaButtonLayout.addWidget(self.clearFiltersButton)
		self.mainLayout.addLayout(cleaButtonLayout)

	def _addShowWhatCheckBoxes(self):
		self._log.nag('')
		DADDY = self.DADDY
		# All, Assets, Shot, Other checkboxes
		self.show_what = taskbox.ShowWhatBoxes(self, self.accordions,
				                               self.boxes, DADDY.FILTERS_CHANGED,
				                               self.sideBarGuiSavedPrefs)
		self.mainLayout.insertWidget(0, self.show_what)

	def _setClearButtonVisibility(self, forceVisible=False):
		#self._log.nag2('')
		assert isinstance(forceVisible, bool), TypeError('bool')
		if forceVisible:
			self.clearFiltersButton.show()
		else:
			defaultFilters = self.DADDY.hasDefaultFilters()
			self.clearFiltersButton.setVisible(not defaultFilters)

	def _showAccordionClearButton(self, accordion, state):
		#self._log.nag2('')
		if isinstance(accordion, basestring):
			accordion = self.accordions[accordion]
		if accordion.showClearButton() != state:
			accordion.setShowClearButton(state)
			accordion.repaint()

	def _searchTextChanged(self, text, set_clear_filters_button=True):
		if text:
			if set_clear_filters_button:
				self._setClearButtonVisibility(forceVisible=True)
		else:
			if set_clear_filters_button:
				self._setClearButtonVisibility()

	def clearGuiFilters(self, *x):
		self._log.debug('')
		for name, box in self.boxes.items():
			box.clearSelection(blockSignals=True)
		qth.setValue(self.SEARCH_FIELD_UGLY_HACK, '', blockSignals=True)
		self._searchTextChanged('', set_clear_filters_button=False)
		self.DADDY.FILTERS_CHANGED('clearSidebarFilters',
		                           resize_boxes_after_load=True)

	def clear(self):
		raise NotImplemented('use clearGuiFilters')

	def leaveEvent(self, event): # used by task_sidebar
		#self._log.nag2('')
		self._setBoxHeightsFromContent()


class SideBar(sidebar.SideBar):
	page_type = 'Task'
	_guiClass = SideBarGui
	_log = _loggers.register_logger('qshot.SIDEBAR.SideBar(Task)')

	def __init__(self, *args, **kwargs):
		self.loading = False
		super(SideBar, self).__init__(*args, **kwargs)

	def _boxConfig2018(self):
		boxes = odict()
		boxes[c.t_project]     = {'boxClass': taskbox.ProjectBox, 'boxTitle': 'Projects'}
		boxes[c.t_users]       = {'boxClass': taskbox.UserBox,    'boxTitle': 'Assignees',    'boxHeight': 200}
		boxes[c.t_status]      = {'boxClass': taskbox.StatusBox,  'boxTitle': 'Status'}
		if qshot.beta.task_datefilters:
			boxes[c.t_dates]       = {'boxClass': sidebar_datebox.DateBox, 'boxTitle': 'Date'}
		boxes[c.t_steps_asset] = {'boxClass': taskbox.StepBox,    'boxTitle': 'Asset Steps'}
		boxes[c.t_steps_shot]  = {'boxClass': taskbox.StepBox,    'boxTitle': 'Shot Steps'}

		boxCollapse = self.sideBarPrefs.get(c.sidebar_boxCollapsed, [])
		for code, conf in boxes.items():
			conf['boxCode'] = code
			conf['boxCollapse'] = code in boxCollapse
		return boxes

	def _afterSideBarBuild(self):
		if self.sideBarPrefs.get('guiFilters'):
			self.loadBookmark(self.sideBarGuiSavedPrefs['guiFilters'])
		else:
			self.loadDefaults()

	def __getattr__(self, key):
		if key not in self.__dict__ and 'gui' in self.__dict__:
			return self.gui.__dict__[key]

	# ==========================================================================
	def __filters(self): pass
	# ==========================================================================

	def FILTERS_CHANGED(self, caller='', resize_boxes_after_load=False,
		                forceSavedValues=None):#, changed_what):

		# Set self.loading to True, to avoid multiple loads. Use a timer to
		# reset this, in case something goes wrong
		if self.loading:
			return
		if BlockAppSignals._state:
			return
		self._log.info('Task.filtersChanged 0 - caller:'+caller)

		self.loading = True
		QtCore.QTimer.singleShot(2000, lambda: setattr(self, 'loading', False))

		self._log.nag('Task.filtersChanged 1 - getGuiValues')
		guiValues = tsb_load.getGuiValues(self, 'FILTERS_CHANGED')

		self._log.nag('Task.filtersChanged 2 - getSidebarFilters')
		filters = self.getSidebarFilters(caller='taskSideBar.filtersChanged') #'TaskSideBar.FILTERS_CHANGED')

		self._log.nag('Task.filtersChanged 3 - _setClearButtonVisibility')
		self.gui._setClearButtonVisibility()

##		if self._debug_printing:
##			print '\n' + ('='*80)
##			print pprint.pformat(filters)

		# Emit sidebar_filters_changed. This initiates main grid loading
		self._log.nag('Task.filtersChanged 4 - _emit_filters_changed')
		self._emit_filters_changed()

		# Update the filter boxes
		self._log.debug('Task.filtersChanged - guiValues: %s' % guiValues)
		self._log.debug('Task.filtersChanged - filters: %s' % filters)
		self._log.debug('Task.filtersChanged - Load FilterBoxes')
		with BlockAppSignals('FILTERS_CHANGED'):
			self._loadFilterBoxes(guiValues, caller, forceSavedValues)

		self.loading = False
		if resize_boxes_after_load:
			# Don't call setHeightFromContent - sidebar contents will jump all
			# over the place. Only do this on initial load, when loading bookmarks
			# or clearing sidebar - and on SideBar leaveEvent. Perhaps we should
			# call it when leaving each box?
			self._log.nag('Task.filtersChanged 5 - _emit_filters_changed')
			self.gui._setBoxHeightsFromContent()

	def getSidebarFilters(self, caller, guiValues=None):
		assert caller
		filters = self.get_standard_filters(caller)
		if filters.get('custom_search_filter', None):
			return filters
		log = self._log.debug if caller!='hasDefaultFilters' else self._log.nag
		log('%s-SideBar.get_filters() - called from: %s' \
		    % (self.config_page['page_type'], caller))
		if not guiValues:
			guiValues = tsb_load.getGuiValues(self, caller+'/getSidebarFilters')
		return tsb_load.getSidebarFilters(guiValues, caller=caller)

	def hasDefaultFilters(self):
		"""
		Usually equivalent to ``hasFilters()``, but in cases where a sidebar has
		a default set of filters (active projects on the Task page, for example),
		this method will return False when only the default filters are enabled,
		whereas ``hasFilters()`` will still return True.``"""
		self._log.nag('')
		filters = self.getSidebarFilters('hasDefaultFilters')
		user_limit = False
		if filters[c.t_users] and not filters[c.t_user_tasks_only]:
			user_limit = True
		if filters[c.t_default_projects]\
		   and not user_limit\
		   and not filters[c.t_steps_asset]\
		   and not filters[c.t_steps_shot]\
		   and not (qshot.beta.task_datefilters and filters[c.t_dates])\
		   and not filters[c.t_status]\
		   and not filters[c.sidebar_textSearch]:
			return True
		return False

	def hasFilters(self):
		return super(SideBar, self).hasFilters()

	# ==========================================================================
	def __load(self): pass
	# ==========================================================================

	def loadDefaults(self):
		stupidDefaults = {
		    c.t_showType_asset: False,  # loadDefaults
		    c.t_dates: {},              # loadDefaults
		    c.t_default_projects: False,  # loadDefaults
		    c.t_showType_other: False,  # loadDefaults
		    c.t_project: [],            # loadDefaults
		    c.t_showType_shot: False,   # loadDefaults
		    c.t_status: [],             # loadDefaults
		    c.t_workStatusesOnly:      True,   # loadDefaults
		    #c.t_work_only:      True,   # loadDefaults
		    c.t_steps_asset: [],          # loadDefaults
		    c.t_steps_shot: [],           # loadDefaults
		    c.sidebar_textSearch: '',   # loadDefaults
		    c.t_user_tasks_only: True,    # loadDefaults
		    c.t_users: []}
		with BlockAppSignals('TaskSideBar.loadDefaults'):
			self._loadFilterBoxes(stupidDefaults, 'loadDefaults', resizeBox=True)

		if not tsb_debug.THREADED_LOAD:
			self.gui._setBoxHeightsFromContent('loadDefaults')
			self._log.debug('task-SideBar.build done')
			self._emit_filters_changed()

	def loadBookmark(self, guiFilters):
		with BlockAppSignals('loadBookmark'):
			self.gui.show_what.setShowType(guiFilters)
			self.gui.show_what.setUserTasksOnly(guiFilters)

			self._loadFilterBoxes(guiFilters, caller='loadBookmark', restoringSettings=True)

		self.gui._setBoxHeightsFromContent('build')
		self._emit_filters_changed()

	def _loadFilterBoxes(self, guiValues, caller, forceSavedValues=None,
	                     restoringSettings=False, resizeBox=True):
		"""
		Update contents of filterboxes after selection has been changed in one
		of them.

		Normally, this will update all boxes *except* the one that was
		changed, so that the content of that one remains the same.

		When restoring saved settings, forcedValues is passed. Should explain that.

		This method is called in a few ways:

		* task_sidebar._afterSideBarBuild > loadDefaults - usually when building sidebar.
		  Eventually, we'll support loading bookmarks as well
		* show_my_tasks - checkbox callback
		* boxes - through ``signal_boxfilters2_changed`` signal
		* loadBookmark - when sidebar is built and when applying a bookbark/preset

		We then call ``loadTaskBox()`` on each box. This method creates a BoxLoader
		instance, which fetches data in a QThread and cleans it. When done,
		BoxLoader emits ``gotData``. This is picked up by ``Box.loadCallback``, which
		populates the box with the fetched data.
		"""

		# CALLS:

		# Buncha debug code to untangle the spaghetti
		if caller=='loadDefaults':
			# Sidebar._afterSideBarBuild > task.Sidebar._afterSideBarBuild > loadDefaults
			"""
			sidebar.py,       buildSidebar:        self._afterSideBarBuild()
			task_sidebar.py,  _afterSideBarBuild:  self.loadDefaults()
			task_sidebar.py,  loadDefaults:       self._loadFilterBoxes(stupidDefaults, 'loadDefaults', resizeBox=True)
			"""
			caller = 'box/%s' % caller
		elif caller=='show_my_tasks':
			# ShowWhatBoxes.showMyTasksToggled > task.SideBar.FILTERS_CHANGED
			"""
			task_sidebar_box.py,  in <lambda>:           self.show_my_tasks.clicked.connect(lambda state: self.showMyTasksToggled(state))
			task_sidebar_box.py,  in showMyTasksToggled: resize_boxes_after_load=True)
			task_sidebar.py,      in FILTERS_CHANGED:    self._loadFilterBoxes(guiValues, caller, forceSavedValues)
			"""
			pass
		elif caller in self.boxes.keys():
			"""
			view.py,             _mouseReleaseEvent:    self._emitSelectionChange('afterSelectionChanged', '_mouseReleaseEvent')
			view.py,             _emitSelectionChange:  self.signal_afterGridSelectionChanged.emit(args)
			task_sidebar_box.py, <lambda>: lambda *x:   self.signal_boxfilters2_changed.emit(self.what))
			task_sidebar.py,     FILTERS_CHANGED:       self._loadFilterBoxes(guiValues, caller, forceSavedValues)
			"""
			pass
		elif caller=='loadBookmark':
			"""
			main.py,         main()
			...
			task_sidebar.py,  __init__:           super(SideBar, self).__init__(*args, **kwargs)
			sidebar.py,       __init__:           self.buildSidebar(parent, objectName2018)
			sidebar.py,       buildSidebar:       self._afterSideBarBuild()
			task_sidebar.py,  _afterSideBarBuild: self.loadBookmark(self.sideBarGuiSavedPrefs['guiFilters'])
			task_sidebar.py,  loadBookmark:       self._loadFilterBoxes(guiFilters, caller='loadBookmark', restoringSettings=True)x
			"""
			pass

		elif caller not in ('ShowWhatBoxes',):
			qshot.RAISE_HELL('_loadFilterBoxes %s' % caller)

		self._log.info("SideBar.loadFilterBoxes - caller: '%s'" % caller)
		#print '     # ' + '\n     # '.join(qshot.lib.debug.simple_traceback()[-8:-1])

		assert forceSavedValues is None
		forceSavedValues = forceSavedValues or {}
		self._log.nag('')
		tm = time.time()
		for k in self.boxes.keys():
			if self.accordions[k].isCollapsed():
				# Todo: What about loading boxes when they're uncollapsed.
				# We'll just load them no matter what, but maybe should wait
				# until box is expanded
				pass

			if caller == k:
				# Current box is the one that requested the load. We won't
				# update it, so that its contents remain unchanged
				# Todo: Should still fetch count for each item in list
				# Tdoodelidoo 2019-01-20 - this part needs more work!
				##if k in forceSavedValues:
				##	self.boxes[k].loadTaskBox(guiValues, forceLoad=forceSavedValues[k])
				self._log.nag('Same box, abort')
				pass
			else:
				box = self.boxes[k]
				isinstance(box, taskbox.TaskFilterBox) # wing
				box.loadTaskBox(guiValues, resizeBox=resizeBox,
			                    restoringSettings=restoringSettings)
		if not tsb_debug.THREADED_LOAD:
			self._log.notice('Finished TaskFilterBox load in {0:.2f} sec'.format(time.time()-tm))
			##print('Finished TaskFilterBox load in {0:.2f} sec # 9981'.format(time.time()-tm))
			##print '-'*100

	def reloadBox(self, code):
		 # Reload individual box. Debug only
		self._log.nag('')
		box = self.boxes[code]
		guiValues = tsb_load.getGuiValues(self, 'reloadBox')
		box.loadTaskBox(guiValues, blockSignals=False)

	# ==========================================================================
	def __settings(self): pass
	# ==========================================================================
	def __sidebarSettings(self):
		settings = super(SideBar, self).sidebar_WHATTHEFUCK_Settings()
		if not sorted(settings.keys()) == ['conditions', 'gui', 'guiFilters']:
			warnings.warn('Task Sidebar settings wrong format') # some error 2017-11-12
			settings = {}
		return settings

	def appPrefs_sidebarGetState(self, caller=''): # Box2
		# get boxOrder, collapse state
		sidebar.SideBar.appPrefs_sidebarGetState # super
		save = super(SideBar, self).appPrefs_sidebarGetState(saveBoxes=False)

		# appPrefs_sidebarGetState normally calls getBoxSettings on each box.
		# This isn't implemented on Task boxes - we just get the gui values/conditions
		# and use that. Not sure which way is better...
		guiFilters = self.getSidebarFilters('appPrefs_sidebarGetState')
		del guiFilters['conditions']
		save['guiFilters'] = guiFilters

		if qshot.debug.PRINTING.sb_tasks_getPrefs:
			print '+=+=+=task.SideBar PREFS+=+=+=+=+=+=+=+=+=+=+=+=+=+==+=+=+=+=+=+ #039309348'
			for k,v in save.items():
				if k!='guiFilters' and v:
					if v:
						print k.ljust(18,'.')+str(v)
			print 'guiFilters:'
			for k,v in save['guiFilters'].items():
				if v:
					print '  ',k.ljust(18,'.')+str(v)
			print '+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+==+=+=+=+=+==+'
		return save

	def restoreSidebarSettings_2019(self, caller=''):
		return#self.loadBookmark(self.sideBarSavedPrefs['guiFilters'])

	def applySidebarSettings(self):
		# This is called by SideBar.build(), but at the moment, this is handled
		# by self._fillBoxesAfterBuild
		self.restoreSidebarSettings_2019('applySidebarSettings')

	def _setupBoxSignals(self):
		# Overrides the original SideBar method, which normally adds
		# signal_box_changed_2015, accordion.clear_selection
		self.SEARCH_FIELD_UGLY_HACK.funkyTextEditDone.connect(
	                            lambda x: self._onSidebarTextSearch())

if __name__ == '__main__':
	import qshot
	sidebar._demo(SideBar, qshot.sdict(**{'projectname': 'sabeltann',
	                                      'project': {'code':'sabeltann','id':1003,
	                                                  'technique':'3d'},
	                                      'name':'sabeltann',
	                                      'page_type':'Task'}))
