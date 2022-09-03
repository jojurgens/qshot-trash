# -*- coding: utf-8-*-

from __future__ import division
import os
import subprocess
import warnings
import qshot
from qshot import Path, api, loggers, constants as c
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.projectpaths.fix_paths as fix_paths
import qshot.projectpaths.hacks as prp_hacks
import qshot.gui.pages.entity_page as entity_page
import qshot.gui.widgets.filepath_widgets as filepath_widgets
import qshot.entities.assetfile.page.assetfile_menu as assetfile_menu
import qshot.entities.assetfile.page.assetfile_actions as assetfile_actions
from qshot.qsix import reload

# Removed a LOT of ugly old code from here - last seen in 9f467554407f0e1c774631a66b58b07a9b273bcb

class Page(entity_page.EntityPage):
	page_type = 'Assetfile'

	_config_overrides = {
	    c.PAGE_CLASSES: {
	        c.QGRID_MENU: assetfile_menu.ViewContextMenu
	    },
	    'pageConfig2017': {
	        'has_right_sidebar': True,
	        'has_sidebar': True,
	        'sidebar_width': 300
	    },
	    'gridConfig2017': {
	        'initialView': 'boxView'
	    }
	}
	_log = loggers.getLogger(__name__+'.Page')

	def __init__(self, *args, **kwargs):
		self._log.debug('')
		self.subtab = kwargs.pop('subtab', None)
		self.config_page = kwargs.pop('config_page', None) # fix stupid hack
		self._parentEntities = []
		super(Page, self).__init__(*args, **kwargs)
		self.step = ''

	def buildPage(self, subtabNameHack=False):
		super(Page, self).buildPage(subtabNameHack=subtabNameHack)
		signal = self.gui.toolBar.signal_assetfile_filters_changed
		# Caller argument is important here!
		signal.connect(lambda: self._loadGalleryPage(self._parentEntities,
		                                             caller='toolbar.signal_assetfile_filters_changed'))

	def _initialLoad(self, **swallow):
		"""Called by _after_page_selected() and by MainWindow._afterShow()"""
		self._logload.debug('EntityPage._initialLoad')
		self._on_sidebar_filters_changed('_initialLoad')
		self._internal['initialLoadDone'] = True

	def _on_sidebar_filters_changed(self, caller=''):
		if self.sidebar and not self.sidebar.sideBarWidget.isEnabled():
			return
		self._loadGalleryPage(self._parentEntities,
							  clear = True,
							  caller = caller)

	def _getGalleryPageFilters(self, caller='?'):
		self._log.debug('')
		self._logload.debug('AssetFilePage._getGalleryPageFilters')
		caller += '/AssetFilePage._getGalleryPageFilters'
		# The main Gallery page has filters in the sidebar, while the ToolBar
		# only has the entity_type combo. When used in subtabs, on the other
		# hand, we only get filters from the toolbar
		toolbarFilters = self.toolBar.get_filters(caller)
		#assert toolbarFilters['link_type'] == 'Asset' # why the hell
		extraFilters = [
		    ['link_type', 'is', 'Asset'],
		    ['project_id', 'is', self.project['id']]]
		return self.sidebar.getSidebarFilters(caller, extraFilters=extraFilters)

	@qshot.catch_errors
	def _loadGalleryPage(self,
	                     entities=None,
	                     clear=True,
	                     #force=False,
	                     #inject=None,
	                     #maintain_selection=True,
	                     caller='Assetfile-page',
	                     #step=''
	                     ):
		if (self.config_page['is_subtab']
		    and not entities
		    and caller=='toolbar.signal_assetfile_filters_changed'):
			entities = self.HACKSHIT_EntityTabWidget_Page._pageSelectedEntities()
		self._parentEntities = entities
		if clear:
			# fixMe: @3038309230 - why are we doing this here? Causes troube if filters haven't changed?
			self.pageGrid._clearGrid()

		import qshot.entities.assetfile.page.assetfile_scratch as scr
		return scr._loadGalleryPage(self, entities, 'Assetfile-page._loadGalleryPage')

	def reloadGrid(self, *args, **kwargs):
		self._loadGalleryPage(self._parentEntities, force=True)

	def _onDataLoaded(self, sourcedata):
		# update Version combo with names of currently loaded versions
		# todo: Call it something else
		versions = [e['version'] for e in sourcedata if e['version']]
		versions = sorted(set(versions), key=lambda x: x.lower())
		if hasattr(self.toolBar, 'filter_version'):
			self.toolBar.filter_version.refresh(versions)

	def	_set_toolbar(self):
		self._log.debug('')
		toolbar = super(Page, self)._set_toolbar()
		toolbar.signal_assetfile_filters_changed.connect(
		    lambda: self._loadGalleryPage(self._parentEntities,
		                      caller='toolbar.signal_assetfile_filters_changed'))
		return toolbar

	def get_filters(self, caller='?'):
		return self.toolBar.getGalleryToolbarFilters()

	def _taskpage_bugfix(self):
		"""Dropping on Gallery panel in Task page is broken - and in different
		ways too in 2x and 3. Not sure how it used to work"""
		self._log.debug('')
		if hasattr(self, 'HACKSHIT_EntityTabWidget_Page')\
		   and self.HACKSHIT_EntityTabWidget_Page.page_type == 'Task':
			return self.HACKSHIT_EntityTabWidget_Page._pageSelectedEntities()
		else:
			return self._parentEntities

	def receivedDrop(self, view, cell, dropped):
		"""Handle dropped thumbnail"""
		try:
			self._log.info('Handle drop of %s' % dropped)
		except Exception as err:# FIXME UnicodeError
			self._log.RAISE(err)

		# FIXME: Complete chaos with how the different dragdrop methods are called
		if isinstance(dropped, dict):
			#self._log.warn('`dropped` argument is dict; expected list of strings')
			dropped = dropped['droppedFiles']
		##else:
		##	self._log.warn('`dropped` argument is list of strings - usually get dict')

		if not dropped:
			self._log.warn('%sPage received drop, but it was empty' % self.page_type)
			return

		if prp_hacks.is_unc_path(dropped[0]):
			self.app18.gui((r"Can't use UNC paths (\\qfile02, etc). "
			                 "Only drive letter paths (C:, N:, etc) allowed"), 'Error')
			return
		link_type = self.get_filters('receivedDrop').get('link_type')

		if not self.config_page['is_subtab']\
		   and not (link_type == 'Project'\
		            or self.widget.topLevelWidget().currentPage().page_type == 'Overview'):
			things = ['images','movies'][any([x in dropped[0].lower()
			                                  for x in ('.mov','.mp4','.m4v','.mpg','mpeg','.avi')])]
			message =  ('Cannot add %s to the main Gallery page, since Qshot needs \n'
			            'to know what entity to add it to.\n\n'
			            'Please go to the Asset or Task page and add %s to\n'
			            'the item they should belong to') % (things,things)
			self.app18.gui(message, 'Error')
			return

		if (not self._parentEntities or len(self._parentEntities) != 1)\
		   and not link_type == 'Project':
			ent = self.page_type.lower()
			message =  ('No %s' % ent) if len(self._parentEntities)==1 else ('Multiple %ss'%ent)
			message += (' selected.\n'
			            'Select a single %s before adding files') % ent
			self.app18.gui.show_error(message, 'Can\'t add item')
			return

		if link_type=='Project':
			entity = self.HACKSHIT_EntityTabWidget_Page._pageSelectedEntities()[0]
			##if isinstance(self.config_page['project'], dict):
			##	entity = self.config_page['project'].copy()
			##else:
			##	entity = self.config_page['project'].__dict__.copy()
			##entity.update({'entity_type': 'Project',
			##               'projectname': entity['name']})
		else:
			entity = self._taskpage_bugfix()[0]
		self._log.debug('Entity: %s' % qshot._entity_hash(entity))

		added, exists, message = \
		    api.gallery.create_galleryitem(entity, dropped,
		                                   type=self.step.capitalize(),
										   errors='report',
		                                   caller='GalleryPage.receivedDrop > ')
		self._deprecated_showPopup([message])

		if self.step:
			# when loaded from TaskPage, we automatically set step (NO, type for now)
			# to parent task's step. We add the current step to AssetFileTypes so that
			# it'll show up in filter combo and contextmenu
			# TODO: Absurd to do this here
			self._log.debug('Auto set step')
			import qshot.entities.assetfile.page.assetfile_types as assetfile_types
			assetfile_types.AssetFileTypes.add_item(
			    entity['projectname'], self.step.capitalize())

		# Load from new and updated entities and inject into grid
		if added:
			# Inject the new item, using the standard reader methods for the Assetfile
			# page. We need to fetch a few linked columns as well - as defined by
			# the grid schema, so it's not sufficient to just inject the data
			# returned from `api.gallery.create`
			# Disabled: Crashy _updateRowsOnController
			from qshot.qgrid.config import CRASHY
			x = CRASHY.deprecateInjectGrid
			added_ids = [x['id'] for x in added]
			current_ids = [x['id'] for x in self.ENTITY_LIST2]
			cond = {
			    'conditions': {
			        'conditions': [['id', 'is', added_ids + current_ids]],
			        'operator': 'and'}}
			self.pageGrid.LOADER.load17(cond,
										injectRows2018=False, # crashes in 3.6.5...
										select_rows = added_ids, # ...so do a full reload and select new with this
			                            caller='galleryPage_receiveDrop')
		else:
			self._log.info('Nothing added')

	def _deprecated_showPopup(self, lines, timeout=4000):
		from qshot.qt.gpl.message import PopupMessageWidget
		if not getattr(self, 'popup', None):
			self.popup = PopupMessageWidget(self.widget)
		self.popup.showMessage('<br>'.join(lines), timeout=timeout)

		left_pos = (self.widget.width() // 2) - (self.popup.width() // 2)
		self.popup.updatePosition(QtCore.QPoint(left_pos, 40))
		return self.popup

	def _on_show_contextmenu(self, menu):
		super(Page, self)._on_show_contextmenu(menu)
		if hasattr(menu, 'showInNewWindow'):
			menu.showInNewWindow.connect(
				lambda currSelection: self.showViewer(currSelection, newWindow=True))

	def onDoubleClicked(self, view, index):
		from qshot import Path
		if self.pageGrid.viewManager.currentViewType == 'gridView':
			# dont show ImageViewer when double clicking editable cells
			col = index.internalPointer().columnConfig(index)
			if col.editable or col.code=='path_origin':
				return

		self._log.debug('%i/%i' % (index.row(),index.column()))
		currSelection = self._pageSelectedEntities()
		sel = currSelection[0]

		import qshot.scratch

		launch, path = qshot.scratch.openFileComand2016(sel, force_external_app=False)
		if launch=='missing':
			filepath_widgets.show_missing_file_warning(self.widget, path,
			                                           sel['format'], showing_cache=False)
			return
		elif launch:
			return

		self.showViewer(currSelection)

	def showViewer(self, currSelection, newWindow=False):
		if isinstance(currSelection, (list, tuple)):
			currSelection = currSelection[0]

		images, startAt = [], 0
		for i, row in enumerate(self.pageGrid.ENTITY_LIST2):
			img = row['path']
			#if Path(img).filetype != 'image':
			#	continue
			if row['path']==currSelection['path']:
				startAt = len(images)
			images.append(row)

		import qshot.entities.assetfile.page.gallery_viewer as gallery_viewer
		self._log.debug('load %i images in GalleryViewer' % len(images))

		if  QtGui.QApplication.keyboardModifiers() & Qt.AltModifier:
			gallery_viewer.showFloaters(self, [images[startAt]])
		else:
			viewer = gallery_viewer.load(self, images, startAt, newWindow=newWindow)
			viewer.signal_command.connect(self._command_delegator)
		self.app18.window.saveWindowSettings()

	def _command_delegator(self, what, args):
		self._log.debug(what)

		if what=='copyUrl':
			import qshot.scratch
			qshot.scratch.copyGalleryRvLinkShitHack(self._pageSelectedEntities()[0], self.widget)

		elif what==c.GALLERY_SET_TASK_STATUS:
			self.setTaskStatus(**args)

		elif what==c.MEDIAVIEWER_STATUSCHANGED:
			self.setItemStatus(**args)

		elif what==c.MEDIAVIEWER_INJECT_VALUE:
			self.injectValue(**args)
		else:
			super(Page, self)._command_delegator(what, args)

	def setTaskStatus(self, step, status, entity=None):
		args = {'link_type': entity['link_type'],
		        'link_id':   entity[entity['link_type'].lower()+'_id'],
		        'step':      step,
		        'status':    status.code,
				'callback':  self._on_imgviewer_set_task_value}
		super(Page, self)._command_delegator(c.GALLERY_SET_TASK_STATUS, args)

	def setItemStatus(self, status, entities):
		entities = assetfile_actions.set_value(entities, 'status', status)
		c.MEDIAVIEWER_STATUSCHANGED # ide navigation
		self.injectValue('status', entities)

	def injectValue(self, columnName, entities):
		import qshot.scratch
		reload(qshot.scratch)
		qshot.scratch.Assetfile_injectValue(self, columnName, entities)

	def _on_imgviewer_set_task_value(self, result, **kwargs):
		self._log.debug('')
		if hasattr(self, 'HACKSHIT_EntityTabWidget_Page'):
			page = self.HACKSHIT_EntityTabWidget_Page
			t = result[0]
			result = {t[t.link_type.lower()+'_id']: t.extract()}
			page.pageGrid.gridUpdater._updateChildTasks(result)
			page.pageGrid.view3().model().layoutChanged.emit()
		else:
			# guess this is the main Gallery page, so attempt to reload contents
			# of 'Related Tasks' tab
			subTab = self.sub_tabs.tabs['Task'].content
			if subTab:
				subTab.reloadGridFromPage()
