import qshot
from qshot import constants as c
import qshot.gui.pages.entity_page as entity_page
import qshot.gui.pages.playback as playback
import qshot.entities.playlist.page.playlist_scratch as scratch
import qshot.entities.playlist.page.playlist_version_form as version_form
from qshot.qt import QtGui, QtCore, Qt, _PYQT4

import qshot.icons2 as qicons
import qshot.gui.pages.entity_page as entity_page

from qshot import loggers
from qshot.qsix import reload


class Page(entity_page.EntityPage, playback.PlaybackMixin):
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
	            ('Form', {'class': version_form.Form,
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

		elif what in (
			'save_multiple', 'save_multiple_sep2014',
			'save_multiple_jan2017', 'gridSave2018', c.grSave_saveTask,
			):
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

