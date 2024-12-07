import qshot
from qshot import constants as c
##import qshot.gui.pages.entity_page as entity_page
##import qshot.gui.pages.playback as playback
from qshot.gui.pages.entity_grid_save_refactor import saveTask2018
import qshot.entities.playlist.page.playlist_scratch as scratch
import qshot.entities.playlist.page.playlist_version_form as version_form
##from qshot.qt import QtGui, QtCore, Qt, _PYQT4
import qshot.icons2 as qicons
from qshot.gui.pages import playback_page

from qshot import loggers
from qshot.qsix import reload


class Page(playback_page.PlaybackPage):
	__log = loggers.getLogger(__name__+'.Page')
	page_type = qshot.constants.PLAYLIST_PAGETYPE

	_config_overrides = {
	    c.PAGE_CLASSES: {c.QGRID_DEFAULT_MENU: qshot.gui.menus.ViewContextMenu},

	    'gridConfig2017': {
	        'thumbnailRatio': 1.77777777,
	        'gridConfig (page) hello': 398392,
	        'acceptDropXXX': True
	    },

	    'pageConfig2017': {
	        'sidebar_width': 300,
	        'has_sidebar': True,
	        'has_right_sidebar': True,
	        'auto_load': False,
	        'side_tabs': [
	            ('Form', {
					'class': version_form.Form,
					'trf_pageType': 'Version',
					'trf_hello': 'f3fqf',
					'code': 'version',
					'name': 'Version Data',
					'icon': 'qicons.actions.edit_document'
			})]
	    }
	}
	#_refactor_page_constructor = True

	def _buildRightPane(self):
		#qshot.RAISE_HELL('oooookay')
		super(Page, self)._buildRightPane()

		if qshot.qt._PYQT4:
			from PyQt4 import QtWebKit # type: ignore
			webWidget = QtWebKit.QWebView(self)
		elif qshot.qt._ENABLE_WEBVIEW:
			from qtpy.QtWebEngineWidgets import QWebEngineView
			webWidget = QWebEngineView(self)
		else:
			from qshot.qt import QWebViewPlaceHolder
			webWidget = QWebViewPlaceHolder(self)

		webWidget.setObjectName('assetWebView')
		self.rightPane.tabWidget.addTab(webWidget,
		                                qicons.icons.publish.getQIcon(),
		                                'Info')
		return self.sidePanel

	def receivedDrop(self, view, rowData, dropped):
		reload(scratch)
		scratch.pageReceivedDrop(self, view, rowData, dropped)

	def _command_delegator(self, what, args):
		if what == 'reorderPlaylist':
			self.reorderWidget = scratch.DragDropWidget(self.widget, self.entities())
			self.reorderWidget.updatedOrder.connect(self.reloadGridFromPage)
		elif what == 'removeFromPlayList':
			scratch.removeFromPlaylist(self, self.selectedEntities())
		elif what == 'renamePlaylist':
			scratch.renamePlaylist(self)
		elif what == 'deletePlaylist':
			scratch.deletePlaylist(self)
		elif what == 'createPlaylist':
			scratch.createPlaylist(self)
		elif what == 'playlistDefaultLayout':
			scratch.setDefaultLayout(self)

		elif what=='save_multiple_jan2017':
			if args['column'] != 'Task.status':
				raise Exception('kill me')

		#	scratch.setTaskStatus(
		#		self,
		#		currentTask = True,
		#		column = 'status',
		#		value = args['value'],
		#		tasks = [sel['task'] for sel in self.selectedEntities()],
		#	)

		elif what==c.grSave_saveTask:
			assert qshot.config.debug2.BETA.playlist_save_tasks
			if args['columns']==['artist']:
				self.showAppMessage(
					'warn', "Nope, can\'t do",
					"Can only change task status from here.\n"
					"Use the Task tab at the bottom of this page"
				)
				raise NotImplementedError('User tried to set artist from PlayList')

			saveTask2018(self, args)
			self.reloadGridFromPage()

			#if no_task:
			#	self.showAppMessage(
			#		'warn', 'Missing Tasks', (
			#			'Some of the selected items have no tasks for %s.'
			#			' Can only set task status when a task already exists'
			#		) % args['step']
			#	)

		elif what in (
			'save_multiple', 'save_multiple_sep2014',
			'save_multiple_jan2017', 'gridSave2018'
		):

			if what in (
				'save_multiple',
				'save_multiple_sep2014',
				'gridSave2018',
			):
				qshot._BREAKPOINT

			qshot.RAISE_HELL('BASJ')
			savedata = None
			selected = self.selectedEntities()
			if args.get('column') in ('Version.status', 'Task.status'):
				# If this is received from the Current Task Status column, args will
				# look something like this...
				#    {'column': 'Task.status',
				#     'entities': [{'code': u'00002', 'entity_type': 'PlayItem', 'id': 5893}],
				#     'value': 'rev'}
				#if 'column' in args:
				if args['column'] == 'Version.status':
					# reroute saves to version rather than playlistitem
					savedata = {
						'entity_type': 'Version',
						'column': 'status',
						'ids': [ent['version']['id'] for ent in selected],
						'value': args['value'],
					}
				else:
					# similar to lazy import qshot.gui.pages.entity_grid_save_refactor.saveTask2018
					##qshot._SPAGHETTI = 'save tasks need total refactor'
					##from qshot.api import task as api_task
					##tasks = api_task._deprecated_create_update(
					##	selected[0]['Version.step'],
					##	[ent['task'] for ent in selected],
					##	return_entities=True,
					##	status = va,
					##)
					savedata = {
						'entity_type': 'Task',
						'column': 'status',
						'ids': [ent['task']['id'] for ent in selected if ent['task']],
						'value': args['value'],
					}
			elif args.get('gridSaveTask2018'):
				qshot.RAISE_HELL('gridSaveTask2018')
				## ...While if this comes from one of the Task Summary columns, it looks like this:
				##   {'columns': ['status'],
				##    'entities': [{'entity_type': 'PlayItem', 'id': 5896L, 'status': 'hand'}],
				##    'step': 'light',
				##    'values': {'status': 'hand'}}
				#savedata = {
				#	'entity_type': 'Task',
				#	'column': args['columns'][0],
				#	'ids': [ent['task']['id'] for ent in selected if ent['task']],
				#	'value': args['values'][args['columns'][0]],
				#}
			if savedata:
				from qshot import api
				api.set_column_value(**savedata)

				self.pageGrid._gridUpdateRows(
					rowData=[
						{'id': ent['id'], args['column']: args['value']}
						for ent in self.selectedEntities()
					],
					highlight=len(selected) > 1,
					caller='playlist_page._command_delegator',
				)
				if args['column'] == 'Task.status':
					from qshot.entities.note.create_task_status_notes import showNoteDialog
					showNoteDialog(self, selected)
			else:
				super(Page, self)._command_delegator(what, args)

		else:
			super(Page, self)._command_delegator(what, args)

	def reload(self, *args, **kwargs):
		# avoiding a bug that started to happen - no filters so everythig gets loaded
		if not kwargs.get('filters') and not self.pageGrid.LOADER._currentFilters:
			# Initiate a fresh load instead
			kwargs['filters'] = self.getPageFilters()
		super(Page, self).reload(*args, **kwargs)

##	def setCurrentTaskStatus(
##		self,
##		column, # type: str
##		entities, # type: list[dict],
##		value, # type: str
##		**swallow
##	):
##
##	#def setTaskStatus(
##	#	self,
##	#	#currentTask,
##	#	column, # type: str
##	#	entities, # type: list[dict],
##	#	value, # type: str
##	#	**swallow
##	#):
##		{'column': 'Task.status',
##		 'entities': [{'code': '00007',
##					   'entity_type': 'PlayItem',
##					   'id': 9892,
##					   'name': 'q025.0_s009.0/2024-05-11 20:58:59',
##					   'projectname': 'sabeltann2'}],
##		 'hello': 3038,
##		 'value': 'rej'}
##
##		# or
##		self.setTaskStatus(
##			column = 'status',
##			value = value,
##			tasks = [sel['task'] for sel in self.selectedEntities()],
##
##
##		)
##
##		{'columns': ['status'],
##		 'entities': [{'__debug': ('q061.0_s017.0_light', 'light', '302jh230'),
##					   'entity_type': 'Task',
##					   'id': 355631,
##					   'status': 'view'}],
##		 'gridSaveTask2018': 'e3od3owk',
##		 'step': 'light',
##		 'values': {'status': 'view'}}
##
##
##		selected = self.selectedEntities()
##		if currentTask:
##			savedata = {
##				'entity_type': 'Task',
##				'column': 'status',
##				'ids': [ent['task']['id'] for ent in selected if ent['task']],
##				'value': value,
##			}
##		else:
##			fittetryne
##
##		from qshot import api
##		api.set_column_value(**savedata)
##
##		self.pageGrid._gridUpdateRows(
##			rowData=[
##				{'id': ent['id'], column: value}
##				for ent in self.selectedEntities()
##			],
##			#highlight=len(entities) > 1,
##			caller='playlist_page._command_delegator',
##		)
##		from qshot.entities.note.create_task_status_notes import showNoteDialog
##		showNoteDialog(self, selected)
##
##
##
##	def setTaskStatus(
##		self,
##		currentTask, # type: bool
##		tasks, # type: list[dict],
##		column, # type: str # usually `status` or `user`
##		value, # type: str
##		**swallow
##	):
##
##		from qshot import api
##		api.set_column_value(
##			entity_type = 'Task',
##			column = 'status',
##			value = value,
##			ids = [t['id'] for t in tasks]
##		)
##		if currentTask:
##			self.pageGrid._gridUpdateRows(
##				rowData=[
##					{'id': ent['id'], column: value}
##					for ent in self.selectedEntities()
##				],
##				#highlight=len(entities) > 1,
##				caller='playlist_page._command_delegator',
##			)
##			from qshot.entities.note.create_task_status_notes import showNoteDialog
##			showNoteDialog(self, selected)
##
##
##"""
##
##		{'column': 'Task.status',
##		 'entities': [{'code': '00007',
##					   'entity_type': 'PlayItem',
##					   'id': 9892,
##					   'name': 'q025.0_s009.0/2024-05-11 20:58:59',
##					   'projectname': 'sabeltann2'}],
##		 'hello': 3038,
##		 'value': 'rej'}
##
##		# or
##
##		{'columns': ['status'],
##		 'entities': [{'__debug': ('q061.0_s017.0_light', 'light', '302jh230'),
##					   'entity_type': 'Task',
##					   'id': 355631,
##					   'status': 'view'}],
##		 'gridSaveTask2018': 'e3od3owk',
##		 'step': 'light',
##		 'values': {'status': 'view'}}
##
##
####		selected = self.selectedEntities()
####		if currentTask:
####			savedata = {
####				'entity_type': 'Task',
####				'column': 'status',
####				'ids': [ent['task']['id'] for ent in selected if ent['task']],
####				'value': value,
####			}
####		else:
####			fittetryne
##"""
