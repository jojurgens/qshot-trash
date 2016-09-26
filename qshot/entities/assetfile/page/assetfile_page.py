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

	__debug = register_logger(_LOGNAME+'.Page').debug
	__signal = register_logger(_LOGNAME+'.Page.signals').warn
	__critical = register_logger(_LOGNAME+'.Page').critical

	def __init__(self, *args, **kwargs):
		self.subtab = kwargs.pop('subtab', None)
		self.config_page = kwargs.pop('config_page', None) # fix stupid hack
		self.current_entities = []
		super(Page, self).__init__(*args, **kwargs)
		self.imageViewer = None
		self.step = ''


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
		self.__critical("%s.load() - caller: %s" % (self.__class__.__name__, caller))

		# Current entities are whichever entities were selected in the parent grid.
		# If this is on the task page, it'll be the linked entity; not the task itself.

		if entities:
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
		self.__debug('')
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
		"""Dropping on Gallery panel in Task page is broken - and in diffenent
		ways too in 2x and 3. Not sure how it used to work"""
		if hasattr(self, 'HACKSHIT_EntityTabWidget_Page')\
		   and self.HACKSHIT_EntityTabWidget_Page.page_type == 'Task':
			return self.HACKSHIT_EntityTabWidget_Page.selectedEntities()
		else:
			return self.current_entities

	def _on_received_drop(self, view, cell, dropped):
		"""Handle dropped thumbnail"""
		import qshot.config as CONFIG
		import qshot.api.gallery as api_gallery

		if not dropped:
			raise qshot.ArgumentError('dropped is %s' % dropped)

		if not api_gallery.check_unc(dropped[0]):
			self.show_error((r"Can't use UNC paths (\\qfile01, etc). "
			                 "Only drive letter paths (C:, N:, etc) allowed"), 'Error')
			return
		link_type = self.get_filters('_on_received_drop').get('link_type')

		if not self.config_page['is_subtab']\
		   and not (link_type == 'Project'\
		            or self.widget.topLevelWidget().current_page().page_type == 'Overview'):
			things = ['images','movies'][any([x in dropped[0].lower()
			                                  for x in ('.mov','.mp4','.m4v','.mpg','mpeg','.avi')])]
			message =  ('Cannot add %s to the main Gallery page, since Qshot needs \n'
			            'to know what entity to add it to.\n\n'
			            'Please go to the Asset or Task page and add %s to\n'
			            'the item they should belong to') % (things,things)
			self.show_error(message, 'Error')
			return

		if (not self.current_entities or len(self.current_entities) != 1)\
		   and not link_type == 'Project':
			message =  ['No asset','Multiple assets'][len(self.current_entities)>1] + ' selected.\n'
			message += 'Select a single asset before adding files'
			self.show_error(message, 'Nope, can\'t do, sorry')
			return
		try:
			self.__signal(unicode(dropped))
		except:
			self.__signal('')
		# todo: receive cell or index?

		if link_type=='Project':
			entity = self.config_page['project'].copy()
			entity.update({'entity_type': 'Project',
			               'projectname': entity['name']})
		else:
			entity = self._taskpage_bugfix()[0]

		added, exists, message = api_gallery.create(entity, dropped,
	                                                type=self.step.capitalize(),
				                                    errors='strict')
		if self:
			self.show_info_popup([message])

		if self.step:
			# when loaded from TaskPage, we automatically set step (NO, type for now)
			# to parent task's step. We add the curent step to AssetFileTypes so that
			# it'll show up in filter combo and contextmenu
			# TODO: Absurd to do this here
			import qshot.entities.assetfile.page.assetfile_types as assetfile_types
			assetfile_types.AssetFileTypes.add_item(
			    entity['projectname'], self.step.capitalize())

		self.load(self.current_entities, force=True, clear=False)
		self.GRID.select_rows_by_id([x.id for x in added], emit_selection_changed=True)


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


	def on_double_clicked(self, view, index):
		if self.CONTROLLER.viewManager.currentViewType == 'gridView':
			# dont show ImageViewer when double clicking editable cells
			col = index.internalPointer().columnConfig(index)
			if col.editable or col.code=='path_origin':
				return

		self.__signal('%i/%i' % (index.row(),index.column()))
		current_selection = self.get_selected_entities()
		sel = current_selection[0]

		import qshot.scratch
		reload(qshot.scratch)
		launch, path = qshot.scratch.openFileComand2016(sel, force_external_app=False)
		if launch=='missing':
			filepath_widgets.show_missing_file_warning(self.widget, path,
			                                           sel['format'], showing_cache=False)
			return
		elif launch:
			return


		images, startAt = [], 0
		for i, row in enumerate(self.GRID.ENTITY_LIST2):
			img = row['path']
			#if Path(img).filetype != 'image':
			#	continue
			if row['path']==sel['path']:
				startAt = len(images)
			images.append(row)

		import qshot.entities.assetfile.page.gallery_viewer as viewer
		self.__debug('load %i images in ImageViewer' % len(images))

##		self.sub_tabs._SAVE_HACKETI = {
##		    'tabs_geo': self.sub_tabs.saveGeometry(),
##		    'splitter': self.page_layout._splitter_center,
##		    'splitter_geo': self.page_layout._splitter_center.saveGeometry(),
##		    'splitter_state': self.page_layout._splitter_center.saveState(),}

		viewer.load(self, self, images, startAt)
		self.APP.window.settingsWrite()

##	def _load_imageViewer(self, images, startAt):
##		if not self.imageViewer:
##			import qshot.qt.imageviewer as imageviewer
##
##			self.imageViewer = imageviewer.MainWindow(None, images, startAt,
##				                                      closeOnEscapePressed=True)
##			self.imageViewer.show()
##		else:
##			#self.imageViewer.jumpTo(startAt)
##			self.imageViewer.images = images
##			self.imageViewer.startAt = startAt
##			self.imageViewer.jumpTo(startAt)
##			self.imageViewer.raise_()
##			self.imageViewer._imageViewer.fitToWindow(force=True)
##			self.imageViewer.show()


	def get_info(self):
		text = super(Page, self).get_info()
		return text.replace('assetfile', 'item')

	def _command_delegator(self, what, args):
		#self.__log.debug(what)
		if what=='set_task_value':
			self._set_task_value(**args)
		else:
			super(Page, self)._command_delegator(what, args)

	def _set_task_value(self, **kwargs):
		#super(Page, self)._command_delegator('set_task_value', kwargs)
		saved_tasks = self.APP.set_task_value(**kwargs)
		if hasattr(self, 'HACKSHIT_EntityTabWidget_Page'):
			page = self.HACKSHIT_EntityTabWidget_Page
			page.GRID.inject_task(saved_tasks, kwargs['step'], 'status', kwargs['status'])
			page.view2().model().layoutChanged.emit()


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