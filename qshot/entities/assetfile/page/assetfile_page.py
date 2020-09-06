# -*- coding: utf-8-*-

import os
import subprocess
import warnings
import qshot
from qshot import constants as c
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
from qshot import Path
import qshot.projectpaths.fix_paths as fix_paths
import qshot.gui.pages.entity_page as entity_page
import qshot.entities.assetfile.page.assetfile_menu as assetfile_menu
import qshot.entities.assetfile.page.assetfile_actions as assetfile_actions
import qshot.gui.widgets.filepath_widgets as filepath_widgets
from qshot.loggers2 import getLogName, getLogger
_LOGNAME = getLogName(__file__)

# Removed a LOT of ugly old code from here - last seen in 9f467554407f0e1c774631a66b58b07a9b273bcb

class Page(entity_page.EntityPage):
	page_type = 'Assetfile'

	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': assetfile_menu.ViewContextMenu,
	        'GridContextMenuX_module': assetfile_menu
	    },
	    'pageConfig2017': {
	        'has_right_sidebar': True,
	        'has_sidebar': True,
	        'sidebar_width': 300
	    },
	    'gridConfig2017': {
	        'initialView': 'boxView',
	        'acceptDropXXX': True,
	        #'thumbnailRatio': 1,
	        #'defaultGrouping': 'category'
	    }
	}
	_log = getLogger(_LOGNAME+'.Page')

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
			self.pageGrid.clear()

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

	def _on_received_drop(self, view, cell, dropped):
		"""Handle dropped thumbnail"""
		self._log.debug('')
		from qshot.gui.pages.qgrid_dragdrop import galleryPage_receiveDrop
		galleryPage_receiveDrop(self, view, cell, dropped)

	def _deprecated_showPopup(self, lines, timeout=4000):
		from qshot.qt.gpl.message import PopupMessageWidget
		if not getattr(self, 'popup', None):
			self.popup = PopupMessageWidget(self.widget)
		self.popup.showMessage('<br>'.join(lines), timeout=timeout)

		left_pos = (self.widget.width()/2) - (self.popup.width()/2)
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
		self.app18.window.settingsWrite()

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
			result = {t.link_type.lower()+'_id': t.extract()}
			page.pageGrid.gridUpdater._injectTasksAfterSave(result, kwargs['step'],
			                                                'status', kwargs['status'])
			page.pageGrid.view3().model().layoutChanged.emit()
		else:
			# guess this is the main Gallery page, so attempt to reload contents
			# of 'Related Tasks' tab
			self.sub_tabs.tabs['Task'].content.reloadGridFromPage()