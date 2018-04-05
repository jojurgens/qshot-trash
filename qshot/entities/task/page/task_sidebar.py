# -*- coding: utf-8 -*-
import os, sys, time
import datetime as dt
import itertools
from functools import partial
import pprint
import warnings
# ------------------------------------------------------------------------------
# set sys.path
import imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------
from qshot import constants as c
from qshot.qt import QtGui, QtCore, Qt, BlockAppSignals
if __name__=='__main__':
	_qapp = QtGui.QApplication([])

import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets as qtw
import qshot.qt.widgets.accordion as accordion
accordion.AccordionWidget.NoDragDrop = True

import qshot.icons2 as qicons
import qshot.config2.color as colorconf
from qshot import odict
import qshot.lib.debug
import qshot.gui.pages.sidebar as sidebar
import qshot.entities.task.page.task_sidebar_box as taskbox
import qshot.entities.task.page.task_sidebar_load as sb_load
from qshot.entities.task.page import BOXNAMES

import qshot.loggers as _loggers
import qshot._timing
_timing = qshot._timing.MAIN_TIMING['taskSideBar']

MYTASKS_ONLY = True
SHOW_DEBUG_BOX = False
THREADED_LOAD = True


class SideBarGui(sidebar.SideBarGui):
	_log = _loggers.register_logger('SIDEBAR.SideBarGui(Task)')

	def __init__(self, *args, **kwargs):
		super(SideBarGui, self).__init__(*args, **kwargs)
		isinstance(self.DADDY, SideBar)

	def build(self):
		with BlockAppSignals('SideBarGui.build'):
			super(SideBarGui, self).build()
			self.SEARCH_FIELD_UGLY_HACK.textChanged.connect(
				lambda text: self._searchTextChanged(text))


	def _addItems2017(self):
		self._log.nag('')
		self.loading = False

		settings = self.savedSideBarSettings
		collapse = settings.get('collapse',{})

		boxes = odict()
		boxes[BOXNAMES.projects]    = (BOXNAMES.projects,   'Projects',     None, collapse.get(BOXNAMES.projects))
		boxes[BOXNAMES.users]       = (BOXNAMES.users,      'Assignees',    200,  collapse.get(BOXNAMES.users))
		boxes[BOXNAMES.status]      = (BOXNAMES.status,     'Status',       None, collapse.get(BOXNAMES.status))
		boxes[BOXNAMES.dates]       = (BOXNAMES.dates,      'Date',         None, collapse.get(BOXNAMES.dates))
		boxes[BOXNAMES.steps_asset] = (BOXNAMES.steps_asset,'Asset Steps',  None, collapse.get(BOXNAMES.steps_asset))
		boxes[BOXNAMES.steps_shot]  = (BOXNAMES.steps_shot, 'Shot Steps',   None, collapse.get(BOXNAMES.steps_shot))

		for code in settings.get('box_order', boxes.keys()):
			code, title, height, boxCollapse  = boxes[code]
			self._addBox(code, title, height, boxCollapse)

		self._addShowWhatCheckBoxes()
		self._addClearFilterButton()
		self.accordions[BOXNAMES.dates].setCollapsed(True)

		for acc in self.accordions.values():
			acc.setMinimumWidth(210)
			acc.setMaximumWidth(210)

		if SHOW_DEBUG_BOX:
			self._debugBox = _DebugBox(self.DADDY)
			self._debugBox.setMaximumWidth(210)
			self.mainLayout.addWidget(self._debugBox)


	def _addBox(self, code, label, height=None, collapsed=False):
		self._log.nag('')
		DADDY = self.DADDY

		if code==BOXNAMES.projects:
			self.boxes[code] = taskbox.ProjectBox(DADDY, what=BOXNAMES.projects,
						                          APPX=self.appx)

		if code == BOXNAMES.users:
			self.boxes[code] = taskbox.UserBox(DADDY, what=BOXNAMES.users,
			                                   height=height,
						                       APPX=self.appx)
		elif code==BOXNAMES.dates:
			self.boxes[code] = taskbox.DateBox(DADDY, what=BOXNAMES.dates,
						                       APPX=self.appx)
		elif code==BOXNAMES.status:
			self.boxes[code] = taskbox.StatusBox(DADDY, what=BOXNAMES.status,
						                         APPX=self.appx)
		elif code.startswith('step'):
			self.boxes[code] = taskbox.StepBox(DADDY, what=code,
						                       APPX=self.appx)

		BOX = self.boxes[code]
		self.accordions[code] = \
			self.accordion_widget.addItem(code, label, BOX, collapsed)

		# signals
		BOX.signal_reloadBox.connect(lambda x: DADDY.reloadBox(code))

		if isinstance(BOX, taskbox.TaskFilterBox)\
		   or code==BOXNAMES.dates:
			BOX.signal_boxfilters2_changed.connect(DADDY.FILTERS_CHANGED)
			BOX.signal_box_is_dirty.connect(
				lambda dirty: self._showAccordionClearButton(self.accordions[code], dirty))
			self.accordions[code].clear_selection.connect(BOX.clearSelection)
			self.accordions[code].clear_selection.connect(self._setBoxHeightsFromContent)

			if code==BOXNAMES.status:
				def load_statuses2():
					gui_values = self.get_gui_values()
					BOX.loadTaskBox(gui_values)
					self._setBoxHeightsFromContent()

					# move this somewhere else: Reload grid if NO statuses already
					# selected in box
					if not self.boxes[BOXNAMES.status].get_selected_text():
						self.FILTERS_CHANGED('load_statuses2', True)

				BOX.signal_show_work_steps.connect(load_statuses2)
				self.accordions[code].clear_selection.connect(self._setBoxHeightsFromContent)

		elif code != 'notes':
			self.accordions[code].clear_selection.connect(BOX.listWidget.clearSelection)
			BOX.listWidget.signal_selection_changed.connect(DADDY.FILTERS_CHANGED)

	def _addClearFilterButton(self):
		self._log.nag('')
		DADDY = self.DADDY
		self.clearFiltersButton = \
		    qtw.PushButton(DADDY, 'Clear Filters',
		                   objectName = self.DADDY.objectName()+'/clearFiltersButton',
		                   namedStyleSheet = 'blueButton',
		                   APPX = self.appx,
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
		saved_settings = self.appx.global_config['pages']['Task'].get('filters',{})
		saved_settings = saved_settings or {}
		self.show_what = taskbox.ShowWhatBoxes(DADDY, self.accordions,
				                               self.boxes,
				                               DADDY.FILTERS_CHANGED,
				                               self._setBoxHeightsFromContent,
				                               saved_settings)
		self.mainLayout.insertWidget(0, self.show_what)


	# gui
	def _buildDebugWidget(self):
		self._log.nag('')
		button = qtw.PushButton(DADDY, '',
		                        icon = qicons.icons.bug,
		                        tip = 'Timing',
		                        fixedSize = (20,20),
		                        parentLayout = lay1,
		                        namedStyleSheet='greyButton2')
		DADDY = self.DADDY
		def set_debug_printing(state):
			self._debug_printing = state
			for box in self.boxes.values():
				box._debug_printing = state

		lay1 = QtGui.QHBoxLayout()
		lay1.setContentsMargins(20,1,40,20) # ltrb
		lay2 = QtGui.QHBoxLayout()

		debug_printing = QtGui.QCheckBox('Print')
		debug_printing.clicked[bool].connect(set_debug_printing)
		lay1.addWidget(debug_printing)

		def reloadBox():
			guiValues = sb_load.getGuiValues(DADDY, caller='reloadBox')
			self.DADDY._loadFilterBoxes(guiValues, caller='reloadBox')
		self._reloadButton = qtw.PushButton(DADDY, 'Reload',  APPX=self.appx,
				                            clicked=reloadBox, parentLayout=lay1,
		                                    namedStyleSheet='greyButton2')

		import qshot.lib.debug as libdebug
		libdebug.build_reload_button(DADDY, lay1)
		libdebug.build_wing_button(DADDY, lay1)

		def printTiming():
			import qshot._timing
			qshot._timing.printTiming2016(None)

		timingButton = qtw.PushButton(DADDY, '',
				                      clicked = printTiming,
				                      icon = qicons.qshot.shot_retime.QIcon,
				                      tip = 'Timing',
				                      fixedSize = (20,20),
				                      parentLayout = lay1,
		                              namedStyleSheet='greyButton2')

		lay2.setContentsMargins(20,1,40,20) # ltrb
		self.mainLayout.insertLayout(1, lay1)
		self.mainLayout.insertLayout(2, lay2)
		qtw.PushButton(DADDY, 's',
				       parentLayout=lay2,
				       #fixedSize=(25,25),
		               tip = 'appPrefs_sidebarGetState',
				       clicked=DADDY.appPrefs_sidebarGetState,
		               namedStyleSheet='greyButton2')
		qtw.PushButton(DADDY, 'r',
				       parentLayout=lay2,
				       #fixedSize=(25,25),
		               tip = 'restoreSidebarSettings_2019',
				       clicked=DADDY.restoreSidebarSettings_2019,
		               namedStyleSheet='greyButton2')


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


class SideBar(sidebar.SideBar):
	page_type = 'Task'
	_guiClass = SideBarGui
	_log = _loggers.register_logger('SIDEBAR.SideBar(Task)')

	def __init__(self, *args, **kwargs):
		self.loading = False
		super(SideBar, self).__init__(*args, **kwargs)

	def _afterBuild(self):
		#with BlockAppSignals('TaskSideBar._afterBuild'):
		#self._fillBoxesAfterBuild()
		if self.sideBarSavedPrefs.get('guiFilters'):
			self.loadBookmark(self.sideBarSavedPrefs['guiFilters'])
		else:
			self.loadDefaults()
			#qth.addWidgetToolTips(self)


	def __getattr__(self, key):
		if key not in self.__dict__ and 'gui' in self.__dict__:
			return self.gui.__dict__[key]

	# ==========================================================================
	def __filters(self): pass
	# ==========================================================================

	def FILTERS_CHANGED(self, caller='', resize_boxes_after_load=False,
		                forceSavedValues=None):#, changed_what):
		self._log.debug('caller:'+caller)

		# Set self.loading to True, to avoid multiple loads. Use a timer to
		# reset this, in case something goes wrong
		if self.loading:
			return
		if BlockAppSignals._state:
			return

		self.loading = True
		QtCore.QTimer.singleShot(2000, lambda: setattr(self, 'loading', False))

		guiValues = sb_load.getGuiValues(self, 'FILTERS_CHANGED')
		filters = self.getSidebarFilters(caller='taskSideBar.filtersChanged') #'TaskSideBar.FILTERS_CHANGED')

		self.gui._setClearButtonVisibility()

		if self._debug_printing:
			print '\n' + ('='*80)
			print pprint.pformat(filters)

		# Emit sidebar_filters_changed. This initiates main grid loading
		self._log.debug('call _emit_filters_changed')
		self._emit_filters_changed()

		# Update the filter boxes
		self._log.debug('guiValues: %s' % guiValues)
		self._log.debug('filters: %s' % filters)
		self._log.debug('Load FilterBoxes')
		with BlockAppSignals('FILTERS_CHANGED'):
			self._loadFilterBoxes(guiValues, caller, forceSavedValues)

		self.loading = False
		if resize_boxes_after_load:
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
			guiValues = sb_load.getGuiValues(self, caller+'/getSidebarFilters')
		return sb_load.getSidebarFilters(guiValues, caller=caller)


	def hasDefaultFilters(self):
		"""
		Usually equivalent to ``hasFilters()``, but in cases where a sidebar has
		a default set of filters (active projects on the Task page, for example),
		this method will return False when only the default filters are enabled,
		whereas ``hasFilters()`` will still return True.``"""
		self._log.nag('')
		filters = self.getSidebarFilters('hasDefaultFilters')
		user_limit = False
		if filters[BOXNAMES.users] and not filters[BOXNAMES.user_tasks_only]:
			user_limit = True
		if filters[BOXNAMES.default_projects]\
		   and not user_limit\
		   and not filters[BOXNAMES.steps_asset]\
		   and not filters[BOXNAMES.steps_shot]\
		   and not filters[BOXNAMES.dates]\
		   and not filters[BOXNAMES.status]\
		   and not filters[BOXNAMES.text_search]:
			return True
		return False

	def hasFilters(self):
		return super(SideBar, self).hasFilters()

	# ==========================================================================
	def __load(self): pass
	# ==========================================================================

	def loadDefaults(self):
		stupidDefaults = {'asset_only': False,
		                  'dates': {},
		                  'default_projects': False,
		                  'other_only': False,
		                  'project': [],
		                  'shot_only': False,
		                  'status': [],
		                  'status_work_only': True,
		                  'steps_asset': [],
		                  'steps_shot': [],
		                  'text_search': '',
		                  'user_tasks_only': True,
		                  'users': []}
		with BlockAppSignals('TaskSideBar.loadDefaults'):
			self._loadFilterBoxes(stupidDefaults, 'loadDefaults')
		if not THREADED_LOAD:
			self.gui._setBoxHeightsFromContent('loadDefaults')
			self._log.debug('task-SideBar.build done')
			self._emit_filters_changed()


	def loadBookmark(self, guiFilters):
		#settings = self.sidebarSettings()
		#_printSettings('restoreSidebarSettings_2019', settings)
		with BlockAppSignals('loadBookmark'):
			self.gui.show_what.setShowType(guiFilters)
			self.gui.show_what.setUserTasksOnly(guiFilters)

			self._loadFilterBoxes(guiFilters,
				                  caller='loadBookmark',
				                  restoringSettings=True)

		self.gui._setBoxHeightsFromContent('build')
		self._emit_filters_changed()

##	def _loadBlocked(self, guiValues, caller, restoringSettings=False):
##		with BlockAppSignals('_loadBlocked'):
##			self._loadFilterBoxes(guiValues, caller, restoringSettings=restoringSettings)

	def _loadFilterBoxes(self, guiValues, caller,
	                     forceSavedValues=None, restoringSettings=False):
		"""
		Update contents of filterboxes after selection has been changed in one
		of them.

		Normally, this will update all boxes *except* the one that was
		changed, so that the content of that one remains the same.

		When restoring saved settings, forcedValues is passed. Should explain that"""
		print ' ** SideBar.loadFilterBoxes() start'
		#print '     # ' + '\n     # '.join(qshot.lib.debug.simple_traceback()[-8:-1])

		assert forceSavedValues is None
		forceSavedValues = forceSavedValues or {}
		self._log.nag('')
		tm = time.time()
		for k in self.boxes.keys():
			if self.accordions[k].isCollapsed():
				# Todo: What about loading boxes when they're uncollapsed.
				# Perhaps should just load them no matter what
				pass
			else:
				if caller == k:
					# Current box is the one that requested the load. We won't
					# update it, so that its contents remain unchanged
					# Todo: Should still fetch count for each item in list
					##if k in forceSavedValues:
					##	self.boxes[k].loadTaskBox(guiValues, forceLoad=forceSavedValues[k])
					pass
				else:
					self.boxes[k].loadTaskBox(guiValues, restoringSettings=restoringSettings,
					                          threaded=THREADED_LOAD)
		if not THREADED_LOAD:
			print ' ** SideBar.loadFilterBoxes() -  %s sec:' % round(time.time()-tm, 3)
			print '-'*100


	def reloadBox(self, code):
		self._log.nag('')
		box = self.boxes[code]
		guiValues = sb_load.getGuiValues(self, 'reloadBox')
		box.loadTaskBox(guiValues, blockSignals=False)

	# ==========================================================================
	def __settings(self): pass
	# ==========================================================================

	def sidebarSettings(self):
		settings = super(SideBar, self).sidebarSettings()
		if not sorted(settings.keys()) == ['conditions', 'gui', 'guiFilters']:
			warnings.warn('Task Sidebar settings wrong format') # some error 2017-11-12
			settings = {}
		return settings

	def appPrefs_sidebarGetState(self, caller=''): # Box2
		save = sidebar.SideBar.appPrefs_sidebarGetState(self, caller='task appPrefs_sidebarGetState')
		guiFilters = self.getSidebarFilters('appPrefs_sidebarGetState')
		del save[c.sidebar_boxes], guiFilters['conditions']
		save['guiFilters'] = guiFilters

		print '+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+==+=+=+=+=+=+ #039309348'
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
		self.SEARCH_FIELD_UGLY_HACK.textEditDone.connect(
	                            lambda x: self._onSidebarTextSearch())



#  print ' '.join([x[3].lower()+x[4:] for x in sorted(dir(QtGui.QHBoxLayout)) if x.startswith('set')])
class Layout(object):
	"""Just a test - using context to make code more readable"""
	def __init__(self, parent, direction='vertical', contentsMargins = None,
	             #alignment = None,
	             #contentsMargins = None,
	             #direction = None,
	             #enabled = None,
	             #geometry = None,
	             #margin = None,
	             #menuBar = None,
	             #objectName = None,
	             #parent = None,
	             #sizeConstraint = None,
	             #spacing stretch = None,
	             #stretchFactor):
	             ):
		self._parent = parent
		self._direction = direction.lower()
		self._layout = None
		self._contentsMargins = None

	def __enter__(self):
		if self._direction.startswith('v'):
			self._layout = QtGui.QVBoxLayout(self._parent)
		else:
			self._layout = QtGui.QHBoxLayout(self._parent)

		if isinstance(self._contentsMargins, int):
			m = self._contentsMargins
			self._layout.setContentsMargins(m, m, m, m)
		elif isinstance(self._contentsMargins, (list, tuple)):
			self._layout.setContentsMargins(*self._contentsMargins)
		return self._layout

	def __exit__(self, exc_type, exc_val, exc_tb):
		if exc_type or exc_val or exc_tb:
			self

class _DebugBox(QtGui.QWidget):
	def __init__(self, parent):
		super(_DebugBox, self).__init__(parent)
		##self.setStyleSheet('background-color:brown')
		DADDY = self.DADDY = parent

		with Layout(self, 'vertical', 0) as self.mainLayout:
			self.setLayout(self.mainLayout)

			with Layout(None, 'horizontal', 0) as self._lay1:
				self.mainLayout.addLayout(self._lay1)

				self._debug_printing = QtGui.QCheckBox('Print')
				self._debug_printing.clicked[bool].connect(self.set_debug_printing)
				self._lay1.addWidget(self._debug_printing)

				import qshot.lib.debug as libdebug
				libdebug.build_reload_button(DADDY, self._lay1)
				libdebug.build_wing_button(DADDY, self._lay1)

				timingButton = qtw.PushButton(DADDY, '',
					                          clicked = self.printTiming,
					                          icon = qicons.qshot.shot_retime.QIcon,
					                          tip = 'Timing',
					                          fixedSize = (20,20),
					                          parentLayout = self._lay1,
					                          namedStyleSheet='greyButton2')

			with Layout(None, 'horizontal', 0) as self._lay2:
				self.mainLayout.addLayout(self._lay2)

				self._reloadButton = qtw.PushButton(DADDY, 'Reload',
						                            APPX=DADDY.appx,
						                            clicked=self.reloadBox,
						                            parentLayout=self._lay2,
				                                    namedStyleSheet='greyButton2')
				qtw.PushButton(DADDY, 's',
					           parentLayout=self._lay2,
					           #fixedSize=(25,25),
					           tip = 'saveSidebarSettings_2019',
					           clicked=DADDY.saveSidebarSettings_2019,
					           namedStyleSheet='greyButton2')
				qtw.PushButton(DADDY, 'r',
					           parentLayout=self._lay2,
					           #fixedSize=(25,25),
					           tip = 'restoreSidebarSettings_2019',
					           clicked=DADDY.restoreSidebarSettings_2019,
					           namedStyleSheet='greyButton2')



####		#self._lay1 = QtGui.QHBoxLayout()
####		self._lay2 = QtGui.QHBoxLayout()
####		self._lay1.setContentsMargins(0,0,0,0) # ltrb
####		self._lay2.setContentsMargins(0,0,0,0) # ltrb
####
####		self._lay2.setContentsMargins(20,1,40,20) # ltrb
##		self._mainLayout.addLayout(self._lay1)
##		self._mainLayout.insertLayout(2, self._lay2)
##
##		#for i in range(1,6):
##		#	qtw.PushButton(DADDY, str(i), parentLayout=self._lay2, fixedSize=(25,25),
##		#	               clicked=self.restoreSidebarSettings_2019)
##		#qtw.PushButton(DADDY, '', parentLayout=self._lay2, fixedSize=(25,30),
##		#               icon=qicons.icons.bookmark.QIcon)



		with Layout(self, 'horizontal', 0) as self._lay3:
			self.mainLayout.addLayout(self._lay3)
			for name in ('Ku', 'So', 'Ass'):
				qtw.PushButton(self, name,
					           clicked=partial(self.set_bookmark, name),
					           namedStyleSheet='greyButton2',
					           parentLayout=self._lay3,
					           objectName='bookmarkButton%s' % name)

	def set_bookmark(self, name):
		bookmarks = {
	        'Ku': {'asset_only': False,
	               'dates': {},
	               'default_projects': False,
	               'other_only': False,
	               'project': [u'kutoppen', u'solan3'],
	               'shot_only': False,
	               'status': ['rdy', 'smhld', 'rev', 'rej'],
	               'status_work_only': True,
	               'steps_asset': ['design'],
	               'steps_shot': [],
	               'text_search': u'',
	               'user_tasks_only': False,
	               'users': [u'Are', u'Carl', u'Eva', u'Henrik']},
	        'So': {'asset_only': False,
	               'dates': {},
	               'default_projects': False,
	               'other_only': False,
	               'project': [u'solan3'],
	               'shot_only': False,
	               'status': ['ip'],
	               'status_work_only': True,
	               'steps_asset': [],
	               'steps_shot': ['comp'],
	               'text_search': u'',
	               'user_tasks_only': False,
	               'users': [u'Alvaro', u'Torbjorn']},
	        'Ass': {'asset_only': True,
	                'dates': {},
	                'default_projects': False,
	                'other_only': False,
	                'project': [u'kutoppen'],
	                'shot_only': False,
	                'status': ['rev', 'apr'],
	                'status_work_only': True,
	                'steps_asset': ['look'],
	                'steps_shot': [],
	                'text_search': u'',
	                'user_tasks_only': False,
	                'users': [u'Borja', u'Randi']}
	    }
		self.DADDY.loadBookmark(bookmarks[name])

	def reloadBox(self):
		guiValues = sb_load.getGuiValues(self.DADDY, caller='reloadBox')
		self.DADDY._loadFilterBoxes(guiValues, caller='reloadBox')

	def set_debug_printing(self, state):
		self._debug_printing = state
		for box in self.DADDY.boxes.values():
			box._debug_printing = state

	def printTiming(self):
		import qshot._timing
		qshot._timing.printTiming2016(None)

def _demo():
	from qshot.qt.window import MainWindow
	import qshot.gui.main_config
	from qshot.core import Application
	sideBarDemoApp = Application(id_2018=[qshot.__id2__,
	                                      'SideBarDemo-Task'])

	settings = qshot.gui.main_config.GuiConfig(None, sideBarDemoApp)
	from qshot.gui.widgets.searchField import SearchField

	class Demo(MainWindow):
		_app_id = ('x', 'y')
		def __init__(self, parent):
			super(Demo, self).__init__(parent)

		def resizeEvent(self, e):
			print self.width(), self.height()
			super(Demo, self).resizeEvent(e)

		def setupUi(self, parent):
			widget = QtGui.QWidget()
			self.setCentralWidget(widget)
			uglySearchWidgetHack = SearchField(self)
			self.sidebar = SideBar(self,
			                       APPX = sideBarDemoApp,
			                       SEARCH_FIELD_UGLY_HACK = uglySearchWidgetHack,
			                       config_page={'projectname':
			                                    'test', 'name':'sidebarDemo',
			                                    'config_global': settings,
			                                    'page_type':'sidebarDemo',})
			widget.setLayout(self.sidebar.mainLayout)
			self.sidebar.mainLayout.insertWidget(0, QtGui.QLabel(''))

			self.sidebar.SEARCH_FIELD_UGLY_HACK = SearchField(self.sidebar)
			self.sidebar.mainLayout.insertWidget(1, QtGui.QLabel(''))

		def sequence_selected(self, selected):
			print 'sequence_selected', map(str, selected)

		def showEvent(self, event):
			super(Demo, self).showEvent(event)
			self.resize(245, 1040)
			self.move(22,22)

	Demo.launch(None, dark=True)

if __name__ == '__main__':
	_demo()
