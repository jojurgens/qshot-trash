import os, time
import warnings

from qshot.qt import QtCore, QtGui, Qt
import qshot.icons2 as qicons
import qshot.qt.widgets.stateful
import qshot.api as api
import qshot.api.db as db
from qshot import Path
from qshot.qt.widgets.misc import FlatHoverButt
import qshot.config.projects as config_projects
import qshot.loggers as loggers

from circlejerk import *
from  circlejerk import _SPLITTABWIDGET, _GALLERY, _TabWidget
from tabwidget import EntityTab
_LOGNAME = loggers.get_logname(__file__)

class QTakeTab(EntityTab):
	_widget_namex = 'Qtake'
	def __init__(self, parent, APPX, config_page):
		#self.__debug('')
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/QTakeTab'
		super(QTakeTab, self).__init__(parent, APPX, 'Shot', config_page)

	def build(self):
		import qshot.ui.take_panel_ui as take
		self.content = QtGui.QScrollArea(self)
		ui = take.Ui_ScrollArea()
		ui.setupUi(self.content)


class NoteTab(EntityTab):
	_widget_namex = 'NoteTab'
	def __init__(self, parent, APPX, config_page):
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/NoteTab'
		super(NoteTab, self).__init__(parent, APPX, 'NoteTab', parent_page_config=config_page)

	def build(self):
		pageType = self.parent_page_config.page_type
		if pageType == 'Cut':
			# the cut page shows notes for shots
			config_page = self.parent_page_config.copy()
			config_page['page_type'] = 'Shot'
		else:
			config_page = self.parent_page_config

		tm = time.time()

		import qshot.entities.note.note_application as note_application
		self.noteApp = note_application.NoteGuiApp(parent_app = self.appx,
		                                           parent_widget = self,
		                                           config_page = config_page,
		                                           projectname = config_page['projectname'])
		noteWidget = self.noteApp.build(self)
		noteWidget.setContentsMargins(9,4,9,9)# ltrb
		self.content = noteWidget

		if self.parent_page_config.page_type == 'Note':
			'''Hides the grid that is normally shown in the Note sidebar and
			rearrange the furniture slightly. This is just a quick hack to get the
			NodeSideBar to work with the minuimum of fuzz on the main Note page.'''
			#super(Page, self)._build_note_panel()
			noteWidget.GRID.CONTROLLER.gridView.hide() # need a method for this
			if hasattr(noteWidget, 'show_closed_notes_checkBox'):
				noteWidget._set_show_closed_notes_visibility(False)
			else:
				warnings.warn('Missing show_closed_notes_checkBox')

			def request_reload(ids, caller):
				print "NoteWidget requested refresh on %s. Emitted by '%s'" % (ids, caller)
				self.reloadGrid(caller, force_load=ids,
								emit_selection_changed=True)

			noteWidget.signal_note_saved.connect(request_reload)
			noteWidget.GRID.HACK_SHOW_CLOSED_NOTES = True
			noteWidget.signal_note_closed.connect(request_reload)
			noteWidget.signal_note_opened.connect(request_reload)

			### notebranch 3
			##def _onNoteUpdated(self, action, data):
			##	self.GRID.injectRows([x.extract() for x in data])
			##noteApp.signals.note_updated.connect(lambda *x: _onNoteUpdated(self, *x))


	def load(self, sourcedata):
		# TODO: Better testing of whether it's visible
		import qshot.entities.note.note_sidepanel_scratch as note_sidepanel_scratch
		if not sourcedata:
			self.page.notePanel().clearNotes()
##			note_sidepanel_scratch.PANEL_clear(self.page.note_widget)
			return

		#self.__log.info('call load on NotePanel')
		#self._loadlog('call load on NotePanel')
		if self.parent_page_config.page_type == 'Task':
			print 'TaskPage note linked_entity HACK'
			sourcedata['linked_entity'] = {}
			if sourcedata['shot_id']:
				sourcedata['linked_entity'] = {
					'entity_type': 'Shot',
					'id': sourcedata['shot_id']}
			elif sourcedata['asset_id']:
				sourcedata['linked_entity'] = {
					'entity_type': 'Asset',
					'id': sourcedata['asset_id']}

		note_sidepanel_scratch.PANEL_load_notes(self.content,
				                                self.parent_page_config,
				                                sourcedata[0])

	def clear(self):
		#self.__debug('clear notes')
		if self._built:# bug737 lazy showEvent buyild not working
			self.content.clearNotes()

# dont need this class
class LinkedShotsTab(EntityTab):
	_widget_namex = 'LinkedShotsTab'
	__debug = loggers.register_logger(_LOGNAME+'.LinkedShotsTab').debug

	def __init__(self, parent, APPX, config_page):
		self.__debug('')
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/LinkedShotsTab'
		super(LinkedShotsTab, self).__init__(parent, APPX, 'Shot', config_page)


	def load(self, entities):
		# VERSION TAB REFACTOR THIS, MAN!
		filters = {'conditions': {
			'conditions': [['sequence_id', 'is', [d['id'] for d in entities]]],
			'operator': 'and'}}
		self.content.loadManager.load(filters, clear=False, caller='LinkedShotsTab')


class SeqList_on_AssPage(EntityTab):
	_widget_namex = 'Linked_Asset_to_Seqs'
	__debug = loggers.register_logger(_LOGNAME+'.SeqList_on_AssPage').debug

	def __init__(self, parent, APPX, config_page):
		self.__debug('')
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/SeqList_on_AssPage'
		super(SeqList_on_AssPage, self).__init__(parent, APPX, 'Sequence', config_page)


	def load(self, data):
		# VERSION TAB REFACTOR THIS, MAN!
		ids = map(str, [x['id'] for x in data])
		if data[0]['projectname'] in config_projects.link_asset_seq:
			SHITTY_HACK = """
			    SELECT Asset.id AS asset_id,
			           Asset.code AS asset_code,
			           Sequence_1.code AS sequence_code,
			           Sequence_1.id AS sequence_id
			    FROM `Asset`
			    LEFT OUTER JOIN `x_Sequence_Asset` AS `x_Sequence_Asset_1` ON `Asset`.id = `x_Sequence_Asset_1`.`Asset_id`
			    LEFT OUTER JOIN `Sequence` AS `Sequence_1` ON `Sequence_1`.id = `x_Sequence_Asset_1`.`Sequence_id`
			    WHERE `Asset`.retired = 0
			      AND `Asset`.id IN (%s)
			      AND `Sequence_1`.retired = 0""" % ', '.join(ids)
		else:
			SHITTY_HACK	= """
				SELECT Asset.id AS asset_id,
				       Asset.code AS asset_code,
				       Shot_1.seqname AS seqname,
				       Shot_1.sequence_id AS sequence_id
				FROM `Asset`
				LEFT OUTER JOIN `x_Shot_Asset` AS `x_Shot_Asset_1` ON `Asset`.id = `x_Shot_Asset_1`.`Asset_id`
				LEFT OUTER JOIN `Shot` AS `Shot_1` ON `Shot_1`.id = `x_Shot_Asset_1`.`Shot_id`
				WHERE `Asset`.retired = 0
				  AND `Asset`.project_id = %s
				  AND `Asset`.id IN (%s)
			      AND `Shot_1`.retired = 0
			      AND `Shot_1`.sequence_id IS NOT NULL
				GROUP BY Shot_1.sequence_id, `Asset`.id""" % (data[0]['project_id'], ', '.join(ids))
		SHITTY_HACK_result = db.execute(SHITTY_HACK)
		seq_ids = [d['sequence_id'] for d in SHITTY_HACK_result]
		filters = {'conditions': {'conditions': [['id', 'is', seq_ids]],
				                  'operator': 'and'}}
		self.content.loadManager.load(
			filters, clear=False, caller='Linked_Asset_to_Seqs')



class SeqTab_Linked_Assets(EntityTab):
	_widget_namex = 'SeqTab_Linked_Assets'
	__debug = loggers.register_logger(_LOGNAME+'.SeqTab_Linked_Assets').debug

	def __init__(self, parent, APPX, config_page):
		self.__debug('')
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/SeqTab_Linked_Assets'
		super(SeqTab_Linked_Assets, self).__init__(parent, APPX, 'Asset', config_page)


	def load(self, data):
		# VERSION TAB REFACTOR THIS, MAN!
		if data[0]['projectname'] not in ('knutsen','elias'): # if track_assets_on=='Sequence'
			warnings.warn('knutsen/elias dont have asset/shot')
			return

		ids = map(str, [x['id'] for x in data])
		SHITTY_HACK	= """
	        SELECT Asset.id AS asset_id,
	               Asset.code AS asset_code,
	               Shot_1.seqname AS seqname,
	               Shot_1.sequence_id AS sequence_id
	        FROM Asset
	        LEFT OUTER JOIN x_Shot_Asset AS x_Shot_Asset_1 ON Asset.id = x_Shot_Asset_1.Asset_id
	        LEFT OUTER JOIN Shot AS Shot_1 ON Shot_1.id = x_Shot_Asset_1.Shot_id
	        WHERE Asset.retired = 0
	          AND Asset.project_id = %s
	          AND Shot_1.sequence_id IN (%s)
	        GROUP BY Shot_1.sequence_id, Asset.id""" % (data[0]['project_id'], ', '.join(ids))

		SHITTY_HACK_result = db.execute(SHITTY_HACK)
		filters = {'conditions': {
		                'conditions': [['id', 'is', [d['asset_id'] for d in SHITTY_HACK_result]]],
		                'operator': 'and'}}
		self.content.loadManager.load(filters, clear=False, caller='Linked_Asset_to_Seqs')


class ShotList_on_AssPage(EntityTab):
	_widget_namex = 'ShotList_on_AssPage'
	__debug = loggers.register_logger(_LOGNAME+'.ShotList_on_AssPage').debug

	def __init__(self, parent, APPX, config_page):
		self.__debug('')
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/ShotList_on_AssPage'
		super(ShotList_on_AssPage, self).__init__(parent, APPX, 'Shot', config_page)


	def load(self, data):
		# VERSION TAB REFACTOR THIS, MAN!
		ids = map(str, [a['id'] for a in data])
		SHITTY_HACK = '''SELECT `Asset`.id AS asset_id, Asset.code AS asset_code, Shot_1.code AS shot_code, Shot_1.id AS shot_id
FROM `Asset` LEFT OUTER JOIN `x_Shot_Asset` AS `x_Shot_Asset_1` ON `Asset`.id = `x_Shot_Asset_1`.`Asset_id`
LEFT OUTER JOIN `Shot` AS `Shot_1` ON `Shot_1`.id = `x_Shot_Asset_1`.`Shot_id`
WHERE `Asset`.retired = 0
	AND `Asset`.id IN (%s)''' % ', '.join(ids)
		SHITTY_HACK_result = db.execute(SHITTY_HACK)
		if not SHITTY_HACK_result \
		   or all([a['shot_id'] is None for a in SHITTY_HACK_result]):
			self.content.clear()
			return
		filters = {'conditions': {
		             'conditions': [['id', 'is', [d['shot_id'] for d in SHITTY_HACK_result]]],
		             'operator': 'and'}}
		self.content.loadManager.load(filters, clear=False, caller='ShotList_on_AssPage')



SHOW_SUBPANEL = True
class LinkedVersionsTab(EntityTab):
	_widget_namex = TABNAMES['version']
	__debug = loggers.register_logger(_LOGNAME+'.LinkedVersionsTab').debug
	signal_subTabSelectionChanged = QtCore.Signal(object, object, object, list) # @d939 Subtab change NotePanel etc

	def __init__(self, parent, APPX, config_page):
		self.__debug('')
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/' + TABNAMES['version']
		super(LinkedVersionsTab, self).__init__(parent, APPX, TABNAMES['version'], config_page)

		if SHOW_SUBPANEL:
			self.sub_panel = VersionSubPanel(self, config_page)
			#self.sub_panel.setContentsMargins(35,35,35,35)

			self.addWidget(self.content.widget)
			self.addWidget(self.sub_panel)

			self.content.widget.load_media_from_versionpage.connect(
				self.sub_panel.load)

	def load(self, data):
		super(LinkedVersionsTab, self).load(data)

	def build(self):
		super(LinkedVersionsTab, self).build()
		self.content.GUI.toolBar.signal_toolbar_step_selected\
			.connect(self._on_steps_changed)

		# @d939 Subtab change NotePanel etc
		self.content.widget.signal_afterGridSelectionChanged\
		    .connect(lambda *x: self.signal_subTabSelectionChanged.emit(self, *x))

	def _on_steps_changed(self, steps):
		#if hasattr(self.content, 'SUBTAB_PARENT_ENTITIES_HACK'):
		parentPageSelected = self.parentSelectedEntities()
		if parentPageSelected:
			self.load(parentPageSelected)


SHOW_SUBPANEL = False
class LinkedTasksTab(EntityTab):
	_widget_namex = 'Task'
	__debug = loggers.register_logger(_LOGNAME+'.LinkedTasksTab').debug

	def __init__(self, parent, APPX, config_page):
		self.__debug('')
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/LinkedTasksTab'
		self.__debug(self._WIDGETNAMEX)
		self._last_loaded_data = None # 2.6.6
		super(LinkedTasksTab, self).__init__(parent, APPX, 'Task', config_page,
				                             initialView='gridView', sortBy='SORT_FIELD')

	def load(self, data):
		# todo: move these queries to reader, and use new style api.find
		self.__debug(self._WIDGETNAMEX)
		self._last_loaded_data = data
		from qshot.sql.model import Task, _or

		ids = [e['id'] for e in data]
		page_type = self.parent_page_config['page_type']
		if not ids:
			self.content.clear()
			return
		records = None

		if page_type==_GALLERY:
			data = data[0]
			if data['link_type'] in ('Project','Sequence'):
				self.content.clear()

			elif data['link_type'] == 'Asset':
				result = api.find('Task', ['asset_id','is',ids])

			elif data['link_type'] == 'Shot':
				result = api.find('Task', ['shot_id','is',ids])

		elif page_type=='Asset':
			result = api.find('Task', ['asset_id','is',ids])

		elif page_type=='Shot':
			result = api.find('Task', ['shot_id','is',ids])

		elif page_type=='Sequence': # 2.6.7 seq shottask tab
			from qshot.sql.model import Task
			import qshot.sql.helpers as sqh
			seq_ids  = [e['id'] for e in data]
			shot_ids = sqh.execute('SELECT id from Shot WHERE sequence_id IN (%s)' % ','.join(map(str, seq_ids)))
			shot_ids  = [e['id'] for e in shot_ids]

			query = Task.query().filter(Task.shot_id.in_(shot_ids))
			query = sqh.format_query(query)
			records = sqh.execute(query)

			for record in records:
				record['entity_type'] = 'Task'

		elif page_type=='Task':
			asset_ids = [e['asset_id'] for e in data if e['asset_id']]
			shot_ids = [e['shot_id'] for e in data if e['shot_id']]

			if asset_ids and shot_ids:
				result = api.find('Task', {'conditions':  [['shot_id','is',shot_ids],
				                                            ['asset_id','is',asset_ids]],
								            'operator': 'or'})

			elif asset_ids:
				result = api.find('Task', ['asset_id','is',asset_ids])

			elif shot_ids:
				result = api.find('Task', ['shot_id','is',shot_ids])

		elif page_type=='Movie':
			shot_ids = list(set([x['shot_id'] for x in data]))
			result = api.find('Task', ['shot_id','is',shot_ids])

		elif page_type=='Version':
			shot_ids = list(set([x['shot_id'] for x in data]))
			result = api.find('Task', ['shot_id','is',shot_ids])

		elif page_type=='Take':
			print 'Take page tasks disabled'
			return

		if not result.execute(True):
			self.content.clear()
			return
		result.sort_by(['link','step'], in_place=True)

# todo:
##		if CONFIG.TASK_TOTAL:
##			from qshot.api.find import QueryResult2
##			result = QueryResult2({
##			    'result':    result,
##			    'data':       extract
##			})
##			self.content.GRID.LOADER.fillGrid(result, caller='LinkedTasksTab.load')
##		else:
		self.content.GRID.LOADER.fillGrid(result, caller='LinkedTasksTab.load')

	def __reload(self): # 2.6.5
		self.load(self._last_loaded_data)


class TabBar(QtGui.QTabBar):
	pass

class AssetfileTab(EntityTab):
	_widget_namex = TABNAMES['gallery']
	signal_subTabSelectionChanged = QtCore.Signal(object, object, object, list) # @d939 Subtab change NotePanel etc

	def __init__(self, parent, APPX, config_page, link_type):
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/' + TABNAMES['gallery']
		self._link_type = link_type
		super(AssetfileTab, self).__init__(parent, APPX, TABNAMES['gallery'], config_page)

	def build(self): # bug737 lazy showEvent build not working
		super(AssetfileTab, self).build()
		self.content.link_type = self._link_type # hack hack hack

		# @d939 Subtab change NotePanel etc
		self.content.widget.signal_gridSelectionChanged\
		    .connect(lambda *x: self.signal_subTabSelectionChanged.emit(self, *x))
		#self.setAcceptDrops(True)

	def load(self, data):
		self.content.load2(data)

	def load_siblings(self, data):
		self.content.load2(data)


class LinkedAssetsTab(EntityTab):
	_widget_namex = 'LinkedAssetsTab'

	def __init__(self, parent, APPX, linked_entity_type, config_page):
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/LinkedAssetsTab'
		import qshot.entities.asset.page.linked_assets_toolbar as module
		self.linked_entity_type = linked_entity_type
		super(LinkedAssetsTab, self).__init__(parent, APPX, 'Asset', config_page,
				                              initialView='gridView',
				                              toolbar_module = module)

	def load(self, data):
		from qshot.sql.model import Asset,Shot,Sequence
		if self.linked_entity_type=='Sequence':
			if data[0]['entity_type'] == 'Shot':
				ids = [x['sequence_id'] for x in data]
				ids = list(set(ids))
			else:
				ids = [x['id'] for x in data]

			assets = Asset.query(Asset.id)\
				          .filter(Asset.sequences.any(Sequence.id.in_(ids))).all()
		else:
			ids = [d['id'] for d in data]
			assets = Asset.query(Asset.id)\
				          .filter(Asset.shots.any(Shot.id.in_(ids))).all()

		asset_id = [x[0] for x in assets]
		conndition = {'conditions': {'conditions': [['id', 'is', asset_id]],
		                             'operator': 'and'}}
		self.content.GRID.LOADER.load17(conndition)



class LinkedTakesTab(EntityTab):
	_widget_namex = 'LinkedTakesTab'
	__debug = loggers.register_logger(_LOGNAME+'.LinkedTakesTab').debug

	def __init__(self, parent, APPX, config_page):
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/LinkedTakesTab'
		#import qshot.entities.asset.page.linked_assets_toolbar as module
		super(LinkedTakesTab, self).__init__(parent, APPX, 'Take', config_page,
				                             initialView='gridView',
				                             toolbar_module = None)

	def load(self, entities):
		self.__debug('Load takes')
		# some kind of bug here, not always reproducible
		# seems after take is created, we may be passed the first row in shotlist,
		# not the actual one
		passed_id = entities[0]['id']
		parentPageSelection = self.HACKSHIT_EntityTabWidget.HACK_SHIT_daddy_Page.get_selected_entities()
		if parentPageSelection[0]['id'] != entities[0]['id']:
			entities = parentPageSelection
			raise Exception('Take tab AFTER CREATED mismatch')

		# stupid deprecated knerten hack>
		##if self.parent_page_config['projectname']=='knerten4':
		##	tb = self.content.toolBar
		##	if tb.KNERTEN_HACK_CUT.isChecked():
		##		fancyfilters = [['shots>#>Shot.id', 'is', [s['id'] for s in entities]]]
		##	elif tb.KNERTEN_HACK_NAME.isChecked():
		##		fancyfilters = [['name','is', [x['title'] for x in entities]],
		##		                ['status', 'is_not', 'omt']]
		##	else:
		##		fancyfilters = [['name','is', [x['title'] for x in entities]],
		##		                ['cut_in', 'smaller_or_equal', entities[0]['cut_in']],
		##		                ['cut_out', 'larger_or_equal', entities[0]['cut_out']],
		##		                ['shots>#>Shot.id', 'is', [s['id'] for s in entities]]]
		##else:
		# stupid bug: reload signal passed directly to grid, not through this tab
		fancyfilters = [['shots>#>Shot.id', 'is', [s['id'] for s in entities]],
	                    #['project_id','is', self.parent_page_config['project']['id']],
	                    ['status','is_not', 'planned']]
		print 'take fancyfilters #9e494', fancyfilters
		self.content.GRID.LOADER.load17(fancyfilters)

		##if self.parent_page_config['projectname']=='knerten4':
		##	tb = self.content.toolBar
		##	if tb.KNERTEN_HACK_CUT.isChecked():
		##		fancyfilters = [['shots>Shot.id', 'is', [s['id'] for s in data]]]
		##	elif tb.KNERTEN_HACK_NAME.isChecked():
		##		fancyfilters = [['name','is', [x['title'] for x in data]],
		##		                ['status', 'is_not', 'omt']]
		##	else:
		##		fancyfilters = [['name','is', [x['title'] for x in data]],
		##		                 ['shots>Shot.id', 'is', [s['id'] for s in data]]]
		##else:
		##	# stupid bug: reload signal passed directly to grid, not through this tab
		##	fancyfilters = [['shots>Shot.id', 'is', [s['id'] for s in data]],
		##		            #['project_id','is', self.parent_page_config['project']['id']],
		##		            ['status','is_not', 'planned']]
		####	if hasattr(self.content.toolBar, 'subtabLabel'):
		####		self.content.toolBar.subtabLabel.setText(
		####			','.join([x['code'] for x in data])[:100])
		##self.content.GRID.load(fancyfilters, LOAD_ID=LOAD_ID)

	def reload(self):
		raise Exception('reload')
		self.content.GRID.reload()


class ShotCardTab(EntityTab):
	_widget_namex = 'ShotCardTab'
	def __init__(self, parent, APPX, config_page):
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/ShotCardTab'
		super(ShotCardTab, self).__init__(parent, APPX, 'ShotCard', config_page,
				                          initialView = None,
				                          toolbar_module = None)

	def build(self):
		class ShotcardToolbar(QtGui.QFrame):
			signal_tear_off = QtCore.pyqtSignal()
			signal_open_in_browser = QtCore.pyqtSignal()

			def __init__(self, parent):
				super(ShotcardToolbar, self).__init__(parent)
				lay = QtGui.QVBoxLayout(self)
				self.setLayout(lay)
				lay.setMargin(0)
				self.setContentsMargins(SPACE,SPACE,SPACE,SPACE)
				self.setMaximumWidth(30)

				butt3 = FlatHoverButt(self, width=25)
				butt3.clicked[bool].connect(lambda x: self.signal_open_in_browser.emit())
				butt3.setIcon(qicons.apps.chrome.getQIcon())
				lay.addWidget(butt3)

				butt2 = FlatHoverButt(self, width=25)
				butt2.setIcon(qicons.gui.open_in_new_window.getQIcon())
				lay.addWidget(butt2)
				butt2.hide()

				lay.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Minimum,
								              QtGui.QSizePolicy.Expanding))


		mainLayout = QtGui.QVBoxLayout(self)
		self.setLayout(mainLayout)
		widget = QtGui.QWidget(self)
		mainLayout.addWidget(widget)
		layout = QtGui.QHBoxLayout()
		widget.setLayout(layout)

		from qshot.qt.QtWebKit import QWebView
		self.content = QWebView(self)
		self.toolbar = ShotcardToolbar(self)
		layout.addWidget(self.content)
		layout.addWidget(self.toolbar)

		self.toolbar.signal_tear_off.connect(self.tear_off)
		self.toolbar.signal_open_in_browser.connect(self.open_in_browser)

	def load(self, data, dark_background=True):
		self.data = data
		html = self.get_html(self.data)
		self.content.setHtml(html)
		self.toolbar.show()

	def get_html(self, data, dark_background=True):
		import qshot.programs.dragon.shotcards.shotcard as shotcard
		html = shotcard.write(data)

		css_url = ('file:///' +  os.path.dirname(shotcard.__file__).replace('\\','/') +\
				   '/shotcard.css')
		html = html.replace('shotcard.css', css_url)

		if dark_background:
			html = html.replace(
				'<body style="font-family: Arial, Verdana, sans-serif; background-color:white">',
				'<body style="font-family: Arial, Verdana, sans-serif; background-color:rgb(88,88,88)">')
		return html

	def clear(self):
		self.content.setHtml('')

	def tear_off(self, *x):
		pass

	def open_in_browser(self):
		html = self.get_html(self.data, dark_background=False)
		page = Path().tempfile(suffix='.html')
		page.write(html)
		import webbrowser
		webbrowser.open_new_tab(page)

_base = qshot.qt.widgets.stateful.StatefulFrame
if _SPLITTABWIDGET:
	_base = _TabWidget

import qshot.qt.qtwidgets as qtw
class ExploreTab(_base):
	_widget_namex = 'Explore'
	__debug = loggers.register_logger(_LOGNAME+'.ExploreTab').debug
	signal_subtab_to_parent_2019 = QtCore.Signal(str, dict)

	def __init__(self, parent, APPX, config_page):
		from qshot.gui.explorer_widget import ExplorerWidget

		self.__debug('')
		self.DICT = self.__dict__
		self._qtw = {}
		tm = time.time()
		self.NAME = self._WIDGETNAMEX = config_page['name']+'/ExploreTab'
		super(ExploreTab, self).__init__(parent)
		self.setObjectName(self.NAME)
		self.appx = qshot.core.connect_to_app2(self, APPX, 'ExploreTab')

		self._qtw['layout'] = QtGui.QVBoxLayout(self)
		self._qtw['layout'].setMargin(0)
		self.setLayout(self._qtw['layout'])

		self.content = ExplorerWidget(self, self.appx, SUBTAB_ARGS=config_page,
		                              objectName=self._WIDGETNAMEX)
		self.content.signal_subtab_to_parent_2019.connect(
		    lambda *x: self.signal_subtab_to_parent_2019.emit(*x))
		self._qtw['layout'].addWidget(self.content)
		loggers.timing('Build', 'EntTab built ExploreTab', tm)

		self.contextLabel = qtw.Label(self, 'contextLabel', text=' ',
		                              parentLayout=self._qtw['layout'])
		self.contextLabel.setFixedHeight(20)
		self.content.treewidget.on_selection_changed\
		                       .connect(self._resolveContextTest)

	def clear(self):
		self.content.hide_widgets()

	def _resolveContextTest(self, files):
		if not files:
			self.contextLabel.setText(' ')
			return
		import qshot.context as ctx
		#reload(ctx)
		tm = time.time()
		try:
			context = ctx.context_from_path(files[0])
			tmm = round(time.time()-tm, 3)
			if not context:
				css = 'color:yellow'
				text = 'None'
			else:
				css = 'color:orange' if not context.step else 'color:lightgrey'
				text = context.text()
		except Exception as err:
			css = 'color:red'
			text = repr(err)
			#self.appx.raise_exception(err)
		self.contextLabel.setStyleSheet(css)
		self.contextLabel.setText(text)


_base = QtGui.QWidget
if _SPLITTABWIDGET:
	_base = _TabWidget

class __ProjectUsersTab(_base):
	_widget_namex = 'ProjectUsers'
##	signal_subtab_to_parent_2019 = QtCore.Signal(str, dict)
##
##	def __init__(self, parent, page_type, projectname, app_id, config_global):
##		tm = time.time()
##		super(ProjectUsersTab, self).__init__(parent)
##
##		kwargs = {'projectname': projectname,
##				  'app_id': app_id,
##				  'config_global': config_global}
##
##		from qshot.entities.user.page.user_page import Page
##
##		# build the BASIC version of the user page. This is so hacky that it hurts
##		self.content = ProjectUserTabGui(self, **kwargs)
##		self.content.build(subtabNameHack=True)
##
##		layout = QtGui.QVBoxLayout(self)
##		self.setLayout(layout)
##		layout.setMargin(0)
##		layout.addWidget(self.content.widget)
##		loggers.timing('Build SubTabs', 'EntTab built %s' % self.objectName(), tm)
##
##	def load(self, project_id):
##		import qshot.sql.model as m
##		# linked='users'
##		query = m.Project.query().filter(m.Project.id==project_id)
##		query = query.options(m.sq.orm.joinedload('users'))
##		entity = query.one()
##		linked_entities = entity.users
##		linked_entities = [e.extract() \
##				           for e in sorted(linked_entities, key=lambda x: x.firstname)]
##		self.content.GRID.LOADER.fillGrid(linked_entities, caller='ProjectUsersTab.load')
##		self._setDebugLabelText(entities)
##
##	def clear(self):
##		self.content.GRID.clear()

##import qshot.entities.user.page.user_page
##class ProjectUserTabGui(qshot.entities.user.page.user_page.Page):
##	_USER_IN_PROJECT_PAGE_HACK___auto_load = False
##	_USER_IN_PROJECT_PAGE_HACK___basic_layout = True


class ProjectFileSizes(_base):
	_widget_namex = 'ProjectFileSizes'
	_WIDGETNAMEX = 'ProjectFileSizes'
	signal_subtab_to_parent_2019 = QtCore.Signal(str, dict)

	def __init__(self, parent, config_page):
		tm = time.time()
		super(ProjectFileSizes, self).__init__(parent)
		from qshot.qt.QtWebKit import QWebView
		self.webView = QWebView()
		self.webView.setUrl(QtCore.QUrl(
			'file:///S:/foldersizes_reports/feature/knerten_03/report_qshot.html'))

		lay = QtGui.QVBoxLayout(self)
		lay.addWidget(self.webView)
		loggers.timing('Build SubTabs', 'EntTab built %s' % self.objectName(), tm)

	def clear(self):
		self.webView.setUrl(QtCore.QUrl(
			'file:///S:/foldersizes_reports/feature/knerten_03/report_qshot.html'))

	def load(self, project):
		report = project['report']
		if os.getenv('USERDOMAIN', '')=='knut' and report:
			report = report.replace('R:/qshot/foldersizes_reports', 'S:/foldersizes_reports')
		if report:
			self.webView.setUrl(QtCore.QUrl('file:///'+report+'/report_qshot.html'))
		else:
			self.clear()

if 1:
	def initNoteApp(self):
		import qshot.entities.note.note_application as note_application
		# hacky - when on note page, pass the main app, in order to do reload and stuff
		# maybe apps hould just be QObject and pass signals. Nooo
		#parentApp = parent_app = self.APP if self._NAME == 'HACK SHIT-Note' else None
		noteApp = note_application.NoteGuiApp(config_page = self.config_page,
			                                  parent_app = self.APP,
			                                  parent_widget = self.widget,
			                                  projectname = self.projectname)
		return noteApp

	# extracted some methods for easier merge to 3.0
	def buildNotePanel(self):
		# TOTAL GODDAMN REFACTOR 2016-09-14
		tm = time.time()
		if not hasattr(self, 'noteApp'):
			self.noteApp = initNoteApp(self)
		self.note_widget = self.noteApp.build(self.widget)
		loggers.time_build(tm, 'note widget')

		if self.page_type=='Note':
			def _onNoteUpdated(self, action, data):
				self.GRID.injectRows([x.extract() for x in data])
			self.noteApp.signals.note_updated.connect(lambda *x: _onNoteUpdated(self, *x))
		return self.note_widget

	def  buildFunkyMoviePanel(self, TAB):
		if not hasattr(self, 'HACKSHIT_EntityTab'):
			if config_projects.show_movie_panel(self.page_type,
				                                self.config_page['project']['id']):
				# Needs testing: Each page has a NoteApp belonging to the Notepanel
				# This is used by the InfoPanel as well. We also have a NoteApp
				# on the main App
				if not hasattr(self, 'noteApp'):
					self.noteApp = initNoteApp(self)

				from qshot.entities.movie.page.movie_widgets import MoviePanel
				panel = MoviePanel(self.widget, self.APP, self.noteApp,
					                         self.objectName()+'/MoviePanel')
				TAB.addTab(panel, qicons.apps.quicktime_grey.getQIcon(), 'Info')
				return panel


##def demo():
##	mainWidget = QtGui.QWidget(None)
##	layout = QtGui.QVBoxLayout(mainWidget)
##	tabWidget = EntityTabWidget(mainWidget, _WIDGETNAMEX='sdlsdkjsd')
##	tabWidget._WIDGETNAMEX = 'boing'
##	layout.addWidget(tabWidget)
##
##	#(self, parent, APPX, SUBTAB_ARGS, HACK_SHIT_daddy_Page=None,
##	#             tabConfig=None, **kwargs):
##	tabWidget.setContentsMargins(5,5,5,5)
##	if not _SPLITTABWIDGET:
##		tabBar = tabWidget.tabBar()
##		tabBar.setExpanding(True)
##
##	qwidget = QtGui.QWidget
##	if _SPLITTABWIDGET:
##		qwidget = _TabWidget
##	#widget.setDocumentMode(True)
##	for x in ('a','b','c','d','e'):
##		tab = qwidget(tabWidget)
##		tabWidget.addTab(tab, x)
##
##	ARGS = {'name': 'shotcard',
##		    'projectname': '',
##		    'project': {},
##		    'app_id':('qshit','xxx'),
##		    'config_global': {}}
##
##	args = ARGS.copy(); args['name'] = 'explore'
##	tab = ExploreTab(tabWidget, args)
##	tabWidget.addTab(tab, 'Explore')
##
##	args = ARGS.copy(); args['name'] = 'shotcard'
##	tab = ShotCardTab(tabWidget, args)
##	tabWidget.addTab(tab, 'ShotCards')
##
##	return mainWidget
##
##if __name__=='__main__':
##	qapp = QtGui.QApplication([])
##	from qshot.qt.darkscheme import applyScheme
##	mainWidget = demo()
##	applyScheme(mainWidget)
##	mainWidget.show()
##	mainWidget.move(100,100)
##	qapp.exec_()
