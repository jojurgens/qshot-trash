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

class GalleryLoadManager(qshot.gui.pages.entity_page.LoadManager):
	def gigaLoad(self,
	             filters = None,
	             FILTER_GETTER_HACK = None,
	             parentEntities=None,
	             clear=True,
	             force=False,
	             inject=None,
	             maintain_selection=True,
	             caller='Assetfile-page',
	             injectRows2018 = False,
	             step=''):
		#qshot.RAISE_HELL('GalleryLoadManager.gigaLoad')
		kwargs = locals()
		import qshot.entities.assetfile.page.assetfile_scratch as scr
		reload(scr)
		return scr.gigaLoad(**kwargs)
		"""
		if injectRows2018:
			raise qshot.exc.ArgumentError('injectRows2018 not supported by this method. Call grid loader method directly')

		toolbarFilters = self.PAGEDADDY.get_filters('Assetfile_build_query')
		ugly_old_toolbar = toolbarFilters['link_type']!='Asset' or _parentEntitiesXXX

		# Ugly hacking:
		# Current _parentEntitiesXXX are whichever _parentEntitiesXXX were selected in the parent grid.
		# If this is on the task page, it'll be the linked entity; not the task itself.
		if _parentEntitiesXXX:
			if _parentEntitiesXXX[0]['entity_type']=='Task':
				self.PAGEDADDY.step = _parentEntitiesXXX[0]['step']
				self.PAGEDADDY._parentEntitiesX2231222 = []
				step = []
				for e in _parentEntitiesXXX:
					id_key = e['link_type'].lower()+'_id'
					# man, this makes no sense
					self.PAGEDADDY._parentEntitiesX2231222.append(
						{'entity_type': e['link_type'],
						 'project_id': e['project_id'],
						 'projectname': e['projectname'],
						 'id': e[id_key]})
			else:
				self.PAGEDADDY.step = ''
				# man, this makes no sense
				self.PAGEDADDY._parentEntitiesX2231222 = _parentEntitiesXXX
				self.currentEntities = _parentEntitiesXXX

		thisIsStupidShit = self.PAGEDADDY._parentEntitiesX2231222

		# pass step, _parentEntitiesXXX, etc to query builder. This is just grotesque incompetence
		if ugly_old_toolbar:
			conditions = get_gallery_conditions(step = self.PAGEDADDY.step,
				                                currentEntities = thisIsStupidShit,
				                                filters = filters,
				                                project_id = self.pageConfig.project['id'],
				                                show_latest_version = self.PAGEDADDY.toolBar.show_latest_version.isChecked(),
				                                ugly_old_toolbar = ugly_old_toolbar)
		else:
			assert filters is None
			# Ugly hack - call SideBar's getFilters method here, rather than
			# having caller do it. This makes it easier to set a breakpoint and
			# debug this mess
			try:
				conditions = FILTER_GETTER_HACK()
			except:
				conditions = {'conditions':{'conditions': [['link_type', 'is', 'Asset']]}} # idiot
				self._loadlog.error('FILTER_GETTER_HACK')

		self.page.pageGrid.LOADER.load17(conditions,
		                                 clear = clear,
		                                 force = force,
		                                 inject = inject,
		                                 caller = caller)
		self.page.widget.setCursor(Qt.ArrowCursor)
		return _parentEntitiesXXX # emit on loaded
		"""

def get_gallery_conditions(step, parentEntities, filters, project_id,
                           show_latest_version, ugly_old_toolbar):
	if parentEntities: # self.config_page['is_subtab']
		entity = parentEntities[0]
		entity_type = entity['entity_type']
		conditions = []
		if entity_type==qshot.constants.GALLERY:
			# Show related images (other items belonging to the same Assetfile
			# as the selected one, perhaps also step)
			link_type = entity['link_type']

			if link_type=='Project':
				# Appearently this belongs to Project gallery, in which case we'll
				# want to load related images for the shot or asset this item belongs
				# to - where available
				if entity['asset_id']:
					conditions.append(['asset_id', 'in', [e['asset_id'] for e in parentEntities]])
				elif entity['shot_id']:
					conditions.append(['shot_id', 'in', [e['shot_id'] for e in parentEntities]])
				else:
					conditions.append(['id','is',-1])
			else:
				link_id_column = link_type.lower()+'_id'
				ids = [e[link_id_column] for e in parentEntities]
				conditions = [[link_id_column, 'is', ids]]
		else:
			ids = [e['id'] for e in parentEntities]
			conditions = [[entity_type.lower()+'_id', 'is', ids]]
			if entity_type=='Project':
				conditions.append(['show_in_project_gallery', 'is', [True]])
			else:
				conditions.append(['link_type', 'is', [entity_type]])

	elif ugly_old_toolbar:
		filters = filters or {}
		conditions =  [# projectname
		    ['project_id', 'is', project_id]]
		# This is *probably* the project wide Gallery page
		if filters.get('link_type')=='Project':
			conditions.append(['show_in_project_gallery', 'is', True])
		elif 'link_type' in filters and filters['link_type']!='All':
			conditions.append(['link_type', 'is', filters['link_type']])

		if filters.get('type'):
			if filters['type']==[u'(none)']:
				conditions.append(['type', 'is', None])
			else:
				conditions.append(['type', 'is', filters['type']])

		if filters.get('date_added'):
			conditions.append(['created_at', 'larger_or_equal', filters['date_added']])

		if filters.get('shot_id') and filters['link_type']=='Shot':
			conditions.append(['shot_id', 'is', filters['shot_id']])

		if filters.get('status'):
			conditions.append(['status', 'is', filters['status']]) # todo (none)

		if filters.get('step'):
			conditions.append(['step', 'is', filters['step']]) # todo (none)

		if filters.get('path'):
			conditions.append(['path_origin', 'contains', filters['path']])

		if filters.get('comment'):
			conditions.append(['comment', 'contains', filters['comment']])

	conditions = {
		'conditions': {
		    'operator': 'and',
		    'conditions': conditions
		    },
		'show_latest_version': show_latest_version
	}
	return conditions

class Page(entity_page.EntityPage):
	page_type = 'Assetfile'
	_loadManagerClass = GalleryLoadManager
	_refactor_page_constructor = True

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
		isinstance(self.loadManager, GalleryLoadManager)

	def buildPage(self, subtabNameHack=False):
		super(Page, self).buildPage(subtabNameHack=subtabNameHack)
		signal = self.gui.toolBar.signal_assetfile_filters_changed
		# Caller argument is important here!
		signal.connect(lambda: self._loadGalleryPage(self._parentEntities,
		                                             caller='toolbar.signal_assetfile_filters_changed'))

	def _initialLoad(self, **swallow):
		"""Called by _after_page_selected() and by MainWindow._afterShow()"""
		self._loadlog.debug('EntityPage._initialLoad')
		self._on_sidebar_filters_changed('_initialLoad')
		self._internal['initialLoadDone'] = True

	def _on_sidebar_filters_changed(self, caller=''):
		if self.sidebar and not self.sidebar.isEnabled():
			return
		entities = self._loadGalleryPage(self._parentEntities,
		                                 clear = True,
		                                 caller = caller)

	def _getGalleryPageFilters(self, caller='?'):
		self._log.debug('')
		self._loadlog.debug('AssetFilePage.getPageFilters')
		caller += '/AssetFilePage.getPageFilters'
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
			entities = self.HACKSHIT_EntityTabWidget_Page.selectedEntities()
		self._parentEntities = entities
		if clear:
			self.pageGrid.clear()

		import qshot.entities.assetfile.page.assetfile_scratch as scr
		reload(scr)
		return scr._loadGalleryPage(self, entities, 'Assetfile-page._loadGalleryPage')
		"""
		self._log.info("%s.load() - caller: %s" % (self.__class__.__name__, caller))
		linkType = self._toggleLinkTypeHack()

		if linkType=='Asset':
			self.sidebar.setEnabled(True)
			self._on_sidebar_filters_changed('load2')

		entities = self.loadManager.gigaLoad(clear=True, force=force,
		                                     inject=inject, caller=caller,
		                                     parentEntities=entities)
		if entities:
			# PROJECTNAME_UGLY_HACK is used by Gallery's Type menu
			# the way that hash dict is set upstairs is very ugly
			if entities[0]['entity_type']=='Project':
				self.toolBar.filter_type.PROJECTNAME_UGLY_HACK = entities[0]['code']
			else:
				self.toolBar.filter_type.PROJECTNAME_UGLY_HACK = entities[0]['projectname']

		"""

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
			return self.HACKSHIT_EntityTabWidget_Page.selectedEntities()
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
		currSelection = self.get_selected_entities()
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
			qshot.scratch.copyGalleryRvLinkShitHack(self.selectedEntities()[0], self.widget)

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
	"""
	def setItemStatus(self, status, entities):
		# 2.7.2:	entities = assetfile_actions.set_value(entities, 'status', status)
		c.MEDIAVIEWER_STATUSCHANGED # ide navigation
		self.pageGrid.inject_update_records('status', entities)
		for e in entities:
			row = self.data().find_one('id', e['id'])
			cell = row.get('summary')
			cell.set_data()

	def setItemStatus(self, colName, entities):
		c.MEDIAVIEWER_STATUSCHANGED # ide navigation
		self.GRID.inject_update_records(colName, entities)
		for e in entities:
			row = self.data().find_one('id', e['id'])
			cell = row.get('summary')
			cell.set_data()
	"""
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
			self.sub_tabs.tabs['Task'].reloadShitHack()

	def _toggleLinkTypeHack(self):
		"""We still use ugly old toolbar for shots etc, so enable widgets
		depending on what type is selected"""
		# Silly: Page._toggleLinkTypeHack and Toolbar._on_link_type_changed does similar things
		if hasattr(self.toolBar, 'link_type'):
			linkType = self.toolBar.link_type.currentText()
			if self.sidebar:
				self.sidebar.setEnabled(linkType=='Asset')