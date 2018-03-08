import time
import qshot
import qshot.sql.model as m
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.qtwidgets as qtw
from qshot.gui.explorer.explorer_widget import ExplorerWidget
from qshot.gui.pages.tabs.circlejerk import _TabWidget
from qshot.gui.pages.tabs import PagePanel
from qshot.gui.pages.tabs.tabwidget import EntityTab
import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)

class ExploreTab(PagePanel):
	__debug = loggers.register_logger(_LOGNAME+'.ExploreTab').debug
	signal_subtab_to_parent_2019 = QtCore.Signal(str, dict)

	def build(self):
		self.__debug('')
		self.DICT = self.__dict__
		self._qtw = {}
		tm = time.time()
##		self.NAME = self._WIDGETNAMEX = config_page['name']+'/ExploreTab'
##		super(ExploreTab, self).__init__(*args, **kwargs)
##		self.setObjectName(self.NAME)
##		self.appx = qshot.core.connect_to_app2(self, APPX, 'ExploreTab')

		self._qtw['layout'] = QtGui.QVBoxLayout(self)
		self._qtw['layout'].setMargin(0)
		self.setLayout(self._qtw['layout'])

		self.content = ExplorerWidget(self, self.appx,
		                              SUBTAB_ARGS=self.trf_parentPageConfig,
		                              objectName=self.objectName()+'/ExplorerWidget')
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

	def load(self, page_type, data, what):
		def LOAD(*args, **kwargs): # breakpoint hack
			self.content.set_shitfucker(*args, **kwargs)

		if page_type=='Task':
			if data[0]['link_type']=='Shot':
				if data[0]['shot_id']:
					# so fokking ugly - query for every click
					shot = m.Shot.find_one(m.Shot.id==data[0]['shot_id'])

					shotdata = shot.extract()
				self.current_sequence = shot['seqname']

				LOAD('Shot',
					 step = data[0]['step'],
					 what = None,
					 data = [shotdata],
					 projectname = shotdata['projectname'],
					 seqname     = shotdata['seqname'],
					 shotname    = shotdata['code'],
					 set_button = True)

			elif data[0]['link_type']=='Asset':
				if data[0]['asset_id']:
					# so fokking ugly - query for every click
					asset = m.Asset.find_one(m.Asset.id==data[0]['asset_id'])
					assetdata = asset.extract()
					_HELLO = 16
					if asset.path_root:
						LOAD('Asset', None, assetdata,
							 step=data[0]['step'])

		elif page_type=='Sequence':
			filters = {'conditions': {
				'conditions': [['sequence_id', 'is', [d['id'] for d in data]]],
				'operator': 'and'}}

			LOAD('Sequence', what, data,
				 projectname=self.SUBTAB_ARGS['projectname'],
				 seqname=data[0]['code'])

		elif page_type == 'Shot':
			if not data:
				# when a sequence is selected in gui, this is called from
				# Page.set_sequence with just project and seq names
				# seqname = seqname or self.current_sequence')
				seqname = seqname or self.current_sequence
				self.current_sequence = seqname

				LOAD('Shot', what, data,
					 projectname=self.SUBTAB_ARGS['projectname'],
					 seqname=seqname)
			else:
				self.current_sequence  = data[0]['seqname']
				LOAD('Shot', what, data,
					 projectname = data[0]['projectname'],
					 seqname = data[0]['seqname'],
					 shotname = data[0]['code'])

		else:
			LOAD(page_type, None, data)