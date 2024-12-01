import time
import qshot
import qshot.sql.model as m
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.qtwidgets as qtw
import qshot.gui.pages.tabs as tabs
from qshot import loggers
from qshot.core import _timing

from . import explorer_config as ex
from .explorer_config import _x
from .explorer_widget import ExplorerWidget
from .entity_types.asset_explorer import AssetExplorerWidget
from .entity_types.shot_explorer import ShotExplorerWidget
from .entity_types.version_explorer import VersionExplorerWidget


class ExploreTab(tabs.PagePanel):
	_log = loggers.getLogger(ex._LOGNAME+'.ExploreTab'+_x)
	signal_subtab_to_parent_2019 = QtCore.Signal(str, dict)

	def __init__(self, *args, **kwargs):
		super(ExploreTab, self).__init__(*args, **kwargs)

	def parent(self):
		# type: () -> qshot.gui.pages.tabs.tabwidget.EntityTabWidget
		return super(ExploreTab, self).parent()

	def buildPanel(self):
		self._log.debug('')
		if qshot.DEBUGMODE:
			self.DICT = self.__dict__
		self._qtw = {}
		tm = time.time()

		self.mainLayout = QtGui.QVBoxLayout(self)
		self.mainLayout.setMargin(0)
		self.setLayout(self.mainLayout)

		if self.trf_parentPageConfig.page_type=='Asset':
			self.content = AssetExplorerWidget(
				parent = self,
				SUBTAB_ARGS = self.trf_parentPageConfig,
				parentPageEvilHack = self.HACKSHIT_EntityTabWidget_Page,
				objectName = self.objectName()+'/Expl*rerWidget'+_x
			)
		elif self.trf_parentPageConfig.page_type=='Shot':
			self.content = ShotExplorerWidget(
				self,
				SUBTAB_ARGS = self.trf_parentPageConfig,
				parentPageEvilHack = self.HACKSHIT_EntityTabWidget_Page,
				objectName = self.objectName()+'/Expl*rerWidget'+_x
			)
		elif self.trf_parentPageConfig.page_type in ('Version', 'PlayItem'):
			self.content = VersionExplorerWidget(
				self,
				SUBTAB_ARGS = self.trf_parentPageConfig,
				parentPageEvilHack = self.HACKSHIT_EntityTabWidget_Page,
				objectName = self.objectName()+'/Expl*rerWidget'+_x
			)
		elif self.trf_parentPageConfig.page_type=='Task':
			self.content = TaskExplorerStackedWidget(
				parent = self,
				SUBTAB_ARGS = self.trf_parentPageConfig,
				parentPageEvilHack = self.HACKSHIT_EntityTabWidget_Page,
				objectName = self.objectName()+'/Expl*rerWidget'+_x
			)
		else:
			self.content = ExplorerWidget(
				parent = self,
				SUBTAB_ARGS = self.trf_parentPageConfig,
				parentPageEvilHack = self.HACKSHIT_EntityTabWidget_Page,
				objectName = self.objectName()+'/Expl*rerWidget'+_x
			)

		self.content.signal_subtab_to_parent_2019.connect(
		    lambda *x: self.signal_subtab_to_parent_2019.emit(*x))
		self.content.explorerOpen.connect(
			lambda args: self.signal_subtab_to_parent_2019.emit('explorerOpen', args))

		self.mainLayout.addWidget(self.content)
		_timing.timing('Build', 'EntTab built ExploreTab'+_x, tm)

		if ex._CONTEXT_LABEL:
			self.contextLabel = qtw.Label(self, 'contextLabel', text=' ')
			self.content.mainLayout.addWidget(self.contextLabel)
			self.contextLabel.setFixedHeight(20)
			self.content.treewidget.on_selection_changed\
				                   .connect(self._resolveContextTest)

	def clear(self):
		self.content.hide_widgets()

	if ex._CONTEXT_LABEL:
		def _resolveContextTest(self, files):
			if not files:
				self.contextLabel.setText(' ')
				return
			import qshot.core.context as ctx
			try:
				context = ctx.context_from_path(files[0])
				if not context:
					css = 'color:yellow'
					text = 'None'
				else:
					css = 'color:orange' if not context.step else 'color:lightgrey'
					text = context.text() or 'none'
			except Exception as err:
				css = 'color:red'
				text = repr(err)
				#self.appx.raise_exception(err)
			self.contextLabel.setStyleSheet(css)
			self.contextLabel.setText('context: '+text)

	def loadPanel(self, page_type, parentPageData, what):
		if what:
			qshot.RAISE_HELL('I guess we DO need the what arg then')

		def LOAD(*args, **kwargs): # breakpoint hack
			self.content.set_path(*args, **kwargs)
		data = parentPageData

		if page_type=='Task':
			if data[0]['link_type']=='Shot':
				if data[0]['shot_id']:
					# so fokking ugly - query for every click
					shotdata = qshot.api.find_one(
						'Shot', id=data[0]['shot_id'], map_entity=False
					)
				self.current_sequence = shotdata['seqname']

				LOAD('Shot',
					 step = data[0]['step'],
					 what = None,
					 data = [shotdata],
					 projectname = shotdata['project']['code'],
					 seqname = shotdata['seqname'],
					 shotname = shotdata['code'],
					 set_button = True
				)

			elif data[0]['link_type']=='Asset':
				if data[0]['asset_id']:
					# so fokking ugly - query for every click
					assetdata = qshot.api.find(
						'Asset', id=data[0]['asset_id'], map_entity=False
					)
					LOAD('Asset', None, assetdata, step=data[0]['step'])

		elif page_type=='Sequence':
			LOAD('Sequence', what, data,
				 projectname=self.trf_parentPageConfig['projectname'],
				 seqname=data[0]['code'])

		elif page_type == 'Shot':
			if not data:
				# when a sequence is selected in gui, this is called from
				# Page.set_sequence with just project and seq names
				# seqname = seqname or self.current_sequence')
				seqname = seqname or self.current_sequence
				self.current_sequence = seqname

				LOAD('Shot', what, data,
					 projectname=self.SUBTAB_ARGS.get('projectname'),
					 seqname=seqname)
			else:
				self.current_sequence  = data[0]['seqname']
				LOAD('Shot', what, data,
					 projectname = data[0]['projectname'],
					 seqname = data[0]['seqname'],
					 shotname = data[0]['code'])

		else:
			LOAD(page_type, None, data)

from qshot.lib import qdebug
class TaskExplorerStackedWidget(QtGui.QStackedWidget):

	sig_option_changed = QtCore.Signal(str, object)
	signal_subtab_to_parent_2019 = QtCore.Signal(str, dict)
	explorerOpen = QtCore.Signal(dict)

	def __init__(
		    self, parent,
			rootdir = '',
			name_filters = None, # type: list[str] | None
			valid_types = None, # type: list[str] | None
			show_all = False,
			show_cd_only = None, # type: bool | None  # show current directory only
			SUBTAB_ARGS = None,  # type: qshot.gui.pages.page_config.PageConfig | dict
			parentPageEvilHack = None, # type: qshot.gui.pages.entity_page.EntityPage
			objectName = ''
		):
		super(TaskExplorerStackedWidget, self).__init__(parent)
		self.setObjectName(objectName)
		self._args = qdebug.locals_to_dict(locals())

		self.shotExplorer = ShotExplorerWidget(
			parent = self,
			SUBTAB_ARGS = SUBTAB_ARGS,
			parentPageEvilHack = parentPageEvilHack,
			objectName = objectName+'/ShotExplorerWidget'
		)
		self.assetExplorer = AssetExplorerWidget(
			parent = self,
			SUBTAB_ARGS = SUBTAB_ARGS,
			parentPageEvilHack = parentPageEvilHack,
			objectName = objectName+'/AssetExplorerWidget'
		)
		for expl in (self.assetExplorer, self.shotExplorer):
			expl.signal_subtab_to_parent_2019.connect(
				lambda *x: self.signal_subtab_to_parent_2019.emit(*x))
			expl.explorerOpen.connect(self.explorerOpen.emit)
			expl.sig_option_changed.connect(self.sig_option_changed.emit)
			self.addWidget(expl)

	def set_path(self, entity_type, what, data, set_button=False, **kwargs):
		if entity_type == 'Shot':
			self.setCurrentWidget(self.shotExplorer)
			self.shotExplorer.set_path(
				entity_type, what, data, set_button=set_button,
				stepOverride2024=kwargs.pop('step'), **kwargs
			)
		elif entity_type == 'Asset':
			self.setCurrentWidget(self.assetExplorer)
			self.assetExplorer.set_path(entity_type, what, data, set_button=set_button, **kwargs)
		else:
			qshot.RAISE_HELL('Unknown entity type: '+entity_type)

	def hide_widgets(self, *args, **kwargs):
		self.shotExplorer.hide_widgets(*args, **kwargs)
		self.assetExplorer.hide_widgets(*args, **kwargs)

