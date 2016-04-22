# -*- coding: utf-8-*-

import os
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.gui.pages.entity_page
import qshot.entities.assetfile.page.assetfile_menu as assetfile_menu
from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)

class GalleryLoadManager(qshot.gui.pages.entity_page.LoadManager):
	def load(self,
	         entities=None,
	         projectname='',
	         clear=True,
	         force=False,
	         inject=None,
		     maintain_selection=True,
	         caller='Assetfile-page',
	         step='',
	         load_secret='',
	         MEGALOAD = ''):

		# Current entities are whichever entities were selected in the parent grid.
		# If this is on the task page, it'll be the linked entity; not the task itself.

		if entities:
			if entities[0]['entity_type']=='Task':
				self.PAGEDADDY.step = entities[0]['step']
				self.PAGEDADDY.current_entities = []
				step = []
				for e in entities:
					id_key = e['link_type'].lower()+'_id'
					self.PAGEDADDY.current_entities.append(
						{'entity_type': e['link_type'],
						 'project_id': e['project_id'],
						 'projectname': e['projectname'],
						 'id': e[id_key]})
			else:
				self.PAGEDADDY.step = ''
				self.PAGEDADDY.current_entities = entities
				self.currentEntities = entities

		conditions = self.buildQuery()
		self.page.GRID.LOADER.load(conditions,
		                           clear = clear,
		                           force = force,
		                           inject = inject,
		                           load_secret = 'sdkj233',
		                           caller = caller)
		self.page.widget.setCursor(Qt.ArrowCursor)
		return entities # emit on loaded


	def buildQuery(self):
		filters = self.PAGEDADDY.get_filters('Assetfile_build_query')
		currentEntities = self.PAGEDADDY.current_entities
		if currentEntities: # self.config_page['is_subtab']
			entity_type = currentEntities[0]['entity_type']
			if entity_type=='Assetfile':
				# show related images (other items belonging to the same entity as the selected one)
				link_type = currentEntities[0]['link_type']
				link_id_column = link_type.lower()+'_id'
				ids = [e[link_id_column] for e in currentEntities]
				conditions = [[link_id_column, 'is', ids]]
			else:
				ids = [e['id'] for e in currentEntities]
				conditions = [[entity_type.lower()+'_id', 'is', ids]]
				if entity_type=='Project':
					conditions.append(['show_in_project_gallery', 'is', [True]])
				else:
					conditions.append(['link_type', 'is', [entity_type]])
		else:
			conditions =  [
				['projectname', 'is', [self.pageConfig['projectname']]]]
			# This is *probably* the project wide Gallery page
			if filters.get('link_type')=='Project':
				conditions.append(['show_in_project_gallery', 'is', [True]])
			elif 'link_type' in filters and filters['link_type']!='All':
				conditions.append(['link_type', 'is', [filters['link_type']]])


		if filters.get('type'):
			if filters['type']==[u'(none)']:
				conditions.append(['type', 'is', None])
			else:
				conditions.append(['type', 'is', filters['type']])

		if filters.get('date_added'):
			conditions.append(['created_at', '>=', filters['date_added']])

		if filters.get('shot_id') and filters['link_type']=='Shot':
			conditions.append(['shot_id', 'is', filters['shot_id']])

	##		if filters.get('version'):
	##			conditions.append(['version', 'is', filters['version']])

		if filters.get('status'):
			conditions.append(['status', 'is', filters['status']]) # todo (none)

		if filters.get('path'):
			conditions.append(['path_origin', 'contains', filters['path']])

		if filters.get('comment'):
			conditions.append(['comment', 'contains', filters['comment']])


		#self.__log.debug(str(conditions))

		conditions = {
			'conditions': {
			    'operator': 'and',
			    'conditions': conditions
			    },
			'show_latest_version': self.PAGEDADDY.toolBar.show_latest_version.isChecked()
		}
		return conditions

class Page(qshot.gui.pages.entity_page.EntityPage):
	page_type = 'Assetfile'
	_loadManagerClass = GalleryLoadManager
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
		self.subtab = kwargs.pop('subtab', None)
		self.config_page = kwargs.pop('config_page', None) # fix stupid hack
		self.current_entities = []
		super(Page, self).__init__(*args, **kwargs)
		self.imageViewer = None
		self.step = ''


	def load2(self,
	         entities=None,
	         projectname='',
	         clear=True,
	         force=False,
	         inject=None,
		     maintain_selection=True,
	         caller='Assetfile-page',
	         step=''):
		self.__log.info("%s.load() - caller: %s" % (self.__class__.__name__, caller))
		args = locals().copy(); del(args['self'])
		
		# 2.6 refactor
		# 'stupid_tasknote_hack':
		entities = self.loadManager.load(**args)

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


	def _taskpage_bugfix(self):
		"""Dropping on Gallery panel in Task page is broken - and in diffenernt 
		ways too in 2x and 3. Not sure how it used to work"""
		if hasattr(self, 'HACKSHIT_EntityTabWidget_Page')\
		   and self.HACKSHIT_EntityTabWidget_Page.page_type == 'Task':
			return self.HACKSHIT_EntityTabWidget_Page.selectedEntities()
		else:
			return self.current_entities

	def _on_received_drop(self, view, cell, dropped):
		"""Handle dropped thumbnail"""
		# todo 2015-06-18: Extract this; shouldnt be grid dependent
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
		            or self.widget.topLevelWidget().currentPage().page_type == 'Overview'):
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
			self.__log.info(unicode(dropped))
		except:
			self.__log.info('')
		# todo: receive cell or index?

		if link_type=='Project':
			entity = self.config_page['project'].__dict__.copy()
			entity.update({'entity_type': 'Project',
			               'projectname': entity['name']})
		else:
			entity = self._taskpage_bugfix()[0]

		added, exists, message = api_gallery.create(entity, dropped,
	                                                type=self.step.capitalize(),
				                                    errors='strict',
		                                            caller='GalleryPage._on_received_drop > ')
		self.show_info_popup([message])

		if self.step:
			# when loaded from TaskPage, we automatically set step (NO, type for now)
			# to parent task's step. We add the current step to AssetFileTypes so that
			# it'll show up in filter combo and contextmenu
			# TODO: Absurd to do this here
			import qshot.entities.assetfile.page.assetfile_types as assetfile_types
			assetfile_types.AssetFileTypes.add_item(
			    entity['projectname'], self.step.capitalize())

		#self.load(self.current_entities, force=True, clear=False)
		self.loadManager.megaLoad(force=True, clear=False, load_secret='ked9e3jd')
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
		from qshot import Path
		if self.CONTROLLER.viewManager.currentViewType == 'gridView':
			# dont show ImageViewer when double clicking editable cells
			col = index.internalPointer().columnConfig(index)
			if col.editable or col.code=='path_origin':
				return

		self.__log.info('%i/%i' % (index.row(),index.column()))
		current_selection = self.get_selected_entities()
		if current_selection[0]['format'] == 'document'\
		   or (current_selection[0]['format']=='movie' \
		       and self.config_global['playback']['quicktime_in_rv']==False):
			self.__log.debug('open file')
			os.startfile(current_selection[0]['path'])
			return

		if str(current_selection[0]['format']) in ('imseq','movie'):
			self.__log.debug('start rv')
			import qconfig.environment as qenv
			rv = qenv.get_rv()
			import subprocess
			path = current_selection[0]['path_origin']
			if not path:
				# imseq sorrows;
				# u'N /knutsen/asset/char/rasputin/output/output_render/V001_turnaround_hair/turnaround-beauty.0001.png')
				path = current_selection[0]['path']
			if Path(path).exists():
				subprocess.Popen('"%s" "%s"' % (rv, path))
			else:
				subprocess.Popen('"%s" "%s"' % (rv, current_selection[0]['path']))
			return

		images, startAt = [], 0
		for i, row in enumerate(self.GRID.ENTITY_LIST2):
			img = row['path']
			if Path(img).filetype != 'image':
				continue
			if img==current_selection[0]['path']:
				startAt = len(images)
			images.append(img)

		import qshot.qt.imageviewer as imageviewer
		self.__log.debug('load %i images in ImageViewer' % len(images))
		imageviewer.load(None, self, images, startAt)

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


if __name__=='__main__':
	from qshot import Path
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