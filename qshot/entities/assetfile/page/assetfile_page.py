# -*- coding: utf-8-*-

import os
import subprocess
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
from qshot import Path
import qshot.projectpaths.fix_paths as fix_paths
import qshot.gui.pages.entity_page
import qshot.entities.assetfile.page.assetfile_menu as assetfile_menu
import qshot.gui.widgets.filepath_widgets as filepath_widgets
from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)


class Page(qshot.gui.pages.entity_page.EntityPage):
	page_type = 'Assetfile'
	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': assetfile_menu.ViewContextMenu,
	        'GridContextMenuX_module': assetfile_menu
	    },
	    'config': {
		        'auto_load': False,
		        'has_sidebar': False,
		        'has_details': False,
		        'has_subtabs': True,
	            'gridConfig': {
	                'initialView': 'boxView'
	            }
	    }
	}

	__log = register_logger(_LOGNAME+'.Page')

	def __init__(self, *args, **kwargs):
		self.__log.debug('')
		self.subtab = kwargs.pop('subtab', None)
		self.config_page = kwargs.pop('config_page', None) # fix stupid hack
		self.current_entities = []
		super(Page, self).__init__(*args, **kwargs)
		self.imageViewer = None
		self.step = ''


	@qshot.catch_errors
	def load(self,
	         entities=None,
	         projectname='',
	         clear=True,
	         force=False,
	         inject=None,
		     maintain_selection=True,
	         caller='Assetfile-page',
	         step='',
	         LOAD_ID = 'not implemented'):
		self.__log.debug("%s.load() - caller: %s" % (self.__class__.__name__, caller))

		# Current entities are whichever entities were selected in the parent grid.
		# If this is on the task page, it'll be the linked entity; not the task itself.
		if entities==qshot.NULL:
			raise Exception('qshot.NULL')
		elif entities:
			if entities[0]['entity_type']=='Task':
				self.step = entities[0]['step']
				self.current_entities = []
				step = []
				for e in entities:
					if e['link_type'] == 'stupid_tasknote_hack':
						pass
					else:
						id_key = e['link_type'].lower()+'_id'
						self.current_entities.append(
							{'entity_type': e['link_type'],
							 'project_id': e['project_id'],
							 'projectname': e['projectname'],
							 'id': e[id_key]})
			else:
				self.step = ''
				self.current_entities = entities

		conditions = self.build_query()
		self.GRID.load(conditions,
		               clear=clear,
		               force=force,
		               inject=inject,
		               caller=caller)
		self.widget.setCursor(Qt.ArrowCursor)

		if entities:
			# PROJECTNAME_UGLY_HACK is used by Gallery's Type menu
			# the way that hash dict is set upstairs is very ugly
			if entities[0]['entity_type']=='Project':
				self.toolBar.filter_type.PROJECTNAME_UGLY_HACK = entities[0]['code']
			else:
				self.toolBar.filter_type.PROJECTNAME_UGLY_HACK = entities[0]['projectname']


	def reloadGrid(self, *args, **kwargs):
		self.load(self.current_entities, force=True)


	def _onDataLoaded(self, sourcedata):
		# update Version combo with names of currently loaded versions
		# todo: Call it something else
		versions = [e['version'] for e in sourcedata if e['version']]
		versions = sorted(set(versions), key=lambda x: x.lower())
		if hasattr(self.toolBar, 'filter_version'):
			self.toolBar.filter_version.refresh(versions)


	def build_query(self):
		import qshot.scratch
		if 'qshot-dev' in __file__:
			reload(qshot.scratch)
		return qshot.scratch.Assetfile_build_query(self)


	def	_set_toolbar(self):
		self.__log.debug('')
		toolbar = super(Page, self)._set_toolbar()
		toolbar.signal_assetfile_filters_changed.connect(
		    lambda: self.load(self.current_entities,
		                      caller='toolbar.signal_assetfile_filters_changed'))
		return toolbar


	def get_filters(self, caller='?'):
		#x = self.get_standard_filters(caller)
		#if x['custom_search_filter']:
		#	return x
		return self.toolBar.get_filters()
##		type = self.toolBar.filter_type.get_value()
##		status = self.toolBar.status_combo.get_value()
##		if type:
##			type = type['name']
##			type = type.split(' ')
##		if status:
##			status = status['code']
##		date_added = None
##		if self.toolBar.date_added_checkbox.isChecked():
##			date_added = self.toolBar.date_added_edit.date().toPyDate()
##
##		filters = {
##		    'type': type,
##			'path': self.toolBar.text_search_path.text(),
##			'comment': self.toolBar.text_search_code.text(),
##			'date_added': date_added,
##			'version': '',
##		    'status': status}
##
##		if not self.config_page['is_subtab']:
##			filters['link_type'] = self.toolBar.link_type.currentText()
##
####		if hasattr(self.toolBar, 'filter_version'):
####			filters['version'] = self.toolBar.filter_version.currentText()
##		return filters


	def _taskpage_bugfix(self):
		"""Dropping on Gallery panel in Task page is broken - and in different
		ways too in 2x and 3. Not sure how it used to work"""
		self.__log.debug('')
		if hasattr(self, 'HACKSHIT_EntityTabWidget_Page')\
		   and self.HACKSHIT_EntityTabWidget_Page.page_type == 'Task':
			return self.HACKSHIT_EntityTabWidget_Page.selectedEntities()
		else:
			return self.current_entities

	def _on_received_drop(self, view, cell, dropped):
		import qshot._compat.qgrid_dragdrop as dragdrop
		dragdrop.galleryPage_receiveDrop(self, view, cell, dropped)


	def show_info_popup(self, lines, timeout=4000):
		from qshot.qt.gpl.message import PopupMessageWidget
		if not getattr(self, 'popup', None):
			self.popup = PopupMessageWidget(self.widget)
		self.popup.showMessage('<br>'.join(lines), timeout=timeout)

		left_pos = (self.widget.width()/2) - (self.popup.width()/2)
		self.popup.updatePosition(QtCore.QPoint(left_pos, 40))
		return self.popup


	def hide_info_popup(self):
		if getattr(self, 'popup', None):
			self.popup.hide()

	def _on_show_contextmenu(self, menu):
		super(Page, self)._on_show_contextmenu(menu)
		menu.showInNewWindow.connect(
		    lambda currSelection: self.showViewer(currSelection, newWindow=True))

	def on_double_clicked(self, view, index):
		if self.CONTROLLER.viewManager.currentViewType == 'gridView':
			# dont show ImageViewer when double clicking editable cells
			col = index.internalPointer().columnConfig(index)
			if col.editable or col.code=='path_origin':
				return

		self.__log.debug('%i/%i' % (index.row(),index.column()))
		currSelection = self.get_selected_entities()
		sel = currSelection[0]

		import qshot.scratch
		reload(qshot.scratch)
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
		for i, row in enumerate(self.GRID.ENTITY_LIST2):
			img = row['path']
			#if Path(img).filetype != 'image':
			#	continue
			if row['path']==currSelection['path']:
				startAt = len(images)
			images.append(row)

		import qshot.entities.assetfile.page.gallery_viewer as gallery_viewer
		self.__log.debug('load %i images in GalleryViewer' % len(images))

		if  QtGui.QApplication.keyboardModifiers() & Qt.AltModifier:
			gallery_viewer.showFloaters(self, [images[startAt]])
		else:
			viewer = gallery_viewer.load(self, images, startAt, newWindow=newWindow)
			viewer.signal_command.connect(self._command_delegator)
		self.APP.window.settingsWrite()


	def get_info(self):
		text = super(Page, self).get_info()
		return text.replace('assetfile', 'item')

	def _command_delegator(self, what, args):
		self.__log.debug(what)
		if what=='set_task_value':
			self.setTaskStatus(**args)
		elif what==qshot.C.MEDIAVIEWER_STATUSCHANGED:
			self.setItemStatus(**args)
		elif what==qshot.C.MEDIAVIEWER_INJECT_VALUE:
			self.injectValue(**args)
		else:
			super(Page, self)._command_delegator(what, args)


	def setTaskStatus(self, step, status, entity=None):
##		#ent = self.selectedEntities()[0]
##		#assert ent is entity
##		from qshot.sql.model import TABLES
##		rel_column = entity['link_type'].lower()+'_id'
##		rel_id = entity[rel_column]
##		table = TABLES[]
##		ass = Asset.find_one(Asset.id==entity[rel_column])
##		print 'SET TASK STATUS ON', ass
		args = {'link_type': entity['link_type'],
		        'link_id':   entity[entity['link_type'].lower()+'_id'],
		        'step':      step,
		        'status':    status.code,
				'callback':  self._on_imgviewer_set_task_value}

		super(Page, self)._command_delegator('set_task_value', args)

	def setItemStatus(self, colName, entities):
		qshot.C.MEDIAVIEWER_STATUSCHANGED # ide navigation
		self.GRID.inject_update_records(colName, entities)
		for e in entities:
			row = self.data().find_one('id', e['id'])
			cell = row.get('summary')
			cell.set_data()

	def injectValue(self, columnName, entities):
		qshot.C.MEDIAVIEWER_INJECT_VALUE # ide navigation
		self.GRID.inject_update_records(columnName, entities)
		for e in entities:
			row = self.data().find_one('id', e['id'])
			cell = row.get('summary')
			cell.set_data()


	def _on_imgviewer_set_task_value(self, result, **kwargs):
		self.__log.debug('')
		if hasattr(self, 'HACKSHIT_EntityTabWidget_Page'):
			page = self.HACKSHIT_EntityTabWidget_Page
			page.GRID.inject_task(result, kwargs['step'], 'status', kwargs['status'])
			page.view2().model().layoutChanged.emit()
		else:
			# guess this is the main Gallery page, so attempt to reload contents
			# of 'Related Tasks' tab
			self.sub_tabs.tabs['Task'].reload()


if __name__=='__main__':
	from qshot.sql.model import Assetfile
	#files = Assetfile.find(Assetfile.path.like('%/design/%'))

	files = Assetfile.find(Assetfile.type=='design')
	for f in files:
		splat = f.path.split('esign/')[-1]
		#prinxt 'design/'+splat
		f.code = f.type+'/'+splat
		f.name = Path(f.path).stem
	Assetfile.commit()


	files = Assetfile.find(Assetfile.type=='reference')
	for f in files:
		splat = f.path.split('reference/')[-1].split('/ref/')[-1].split('/Ref/')[-1].split('/design/')[-1]
		#prinxt 'reference/'+splat
		f.code = 'reference/'+splat
		f.name = Path(f.path).stem
	Assetfile.commit()

	files = Assetfile.find(Assetfile.path.like('%/dailies/%'))
	for f in files:
		splat = f.path.split('dailies/')[-1]
		#prinxt 'design/'+splat
		f.code = 'dailies/'+splat
		f.name = Path(f.path).stem
	Assetfile.commit()