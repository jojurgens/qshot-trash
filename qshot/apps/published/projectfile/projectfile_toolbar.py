from qshot.entities.shot.page.shot_toolbar import *
from qshot.qt.widgets.lineEdit import ClearableLineEdit
import qshot.qt.qtwidgets as qtw
import qshot.lib.debug
import qshot.gui.misc
_LOGNAME = get_logname(__file__)

class ToolBar(ToolBar):
	"""This is NOT the main toolbar that has the Create, Open, Reference etc
	buttons. This one has debug buttons, and will have combo for setting work
	context"""
	page_type = 'Config'
	filters_changed = QtCore.Signal(dict)

	__debug = register_logger(_LOGNAME+'.ToolBar').debug
	__signal = register_logger(_LOGNAME+'.ToolBar.signals').warn


##	def __init__(self, *args, **kwargs):
##		super(ToolBar, self).__init__(*args, **kwargs)
##		self.randomWidgets = []

	def add_items(self):
		lay = self.mainLayout
		lay.setContentsMargins(0,0,0,0)

		if 'qshot-devxxxx' in __file__:
			self.searchLine = ClearableLineEdit(self)
			self.searchLine.setDelay(0.1)
			self.searchLine.setPlaceholderText('')
			self.searchLine.setMaximumWidth(220)
			self.searchLine.textEditedDelayed.connect(self._emitChanged)
			#self.searchLine.setEnabled(False)
			#self.searchLine.hide()
			lay.addWidget(self.searchLine)

			lay.addWidget(QtGui.QLabel('  Show: '))
			self.combo = QtGui.QComboBox(self)
			for code, label in (['latest_workFiles', 'Latest WorkFiles' ],
				                ['all_workFiles',    'All WorkFiles'    ],
				                ['all_releases',     'All Releases'     ],
				                ['latest_releases',  'Latest Releases'  ],
				                ['public',           'Public'           ]):
				#item = QtGui.QStandardItem(label)
				#item.CODE = code
				self.combo.addItem(label)

			lay.addWidget(self.combo)
			self.combo.currentIndexChanged.connect(lambda *x: self.filters_changed.emit({}))
			#self.combo.hide()

##			self.contextCombo = QtGui.QComboBox(self)
##			for label in ['Asset','Animate','Light','Comp']:
##				self.contextCombo.addItem(label)
##
##			self._contextLabel = QtGui.QLabel('  Context:', self)
##			lay.addWidget(self._contextLabel)
##			lay.addWidget(self.contextCombo)
			lay.addWidget(QtGui.QLabel(' '))

##		self._saveButton = qtw.PushButton(self, text='Save Snapshot',
##		                                  clicked = self.saveSnapshot,
##		                                  #fixedSize=(20,20),
##		                                  icon=qicons.actions.save_grey.QIcon)
##		lay.addWidget(self._saveButton)
##		lay.addWidget(QtGui.QLabel(' '))
##
##		self._publishButton = qtw.PushButton(self, text='Publish',
##		                                     #fixedSize=(20,20),
##		                                     icon=qicons.qshot.qpublish16.QIcon)
##		lay.addWidget(self._publishButton)


		if 'qshot-dev' in __file__:
			self.reloadButton = qshot.lib.debug.build_reload_button(self)
			lay.addWidget(self.reloadButton)

			self.wingButton = qshot.lib.debug.build_wing_button(self)
			lay.addWidget(self.wingButton)

			self.restartButton = qtw.PushButton(self, '',
			                                    qicons.actions.undo_grey_16.QIcon,
			                                    flat=True, fixedSize=(20,20),
			                                    parentLayout=lay,
			                                    clicked=lambda: self.signal_command2.emit('restart'))
			#lay.addWidget(self.restartButton)

			self.debugButton =  qtw.PushButton(self, '',
				                               qicons.icons.firebug_16.QIcon,
				                               flat=True, fixedSize=(20,20),
				                               parentLayout=lay)

	def saveSnapshot(self):
		import qshot.apps.published.actions as ac
		reload(ac)

		def dialogCallback(files):
			print files[-1]

		ac.showSnapshotDialog(self, "", dialogCallback)


	def add_items_first(self):
		pass
	def add_last(self):
		pass

	def getFilters(self):
		return {}
##		return {'loadWhat': self.combo.currentText().lower().replace(' ','_')}

	def _emitChanged(self, *x):
		text = self.searchLine.text()
		columns = self.searchColumnsCombo.currentText().lower()
		if columns == 'all':
			columns = None
		if columns=='project':
			columns = 'projectname'
		filters = {'column': None, 'text': None}
		if text:
			filters = {
			    'column':  columns,
			    'text':     self.searchLine.text()
		}
		self.filters_changed.emit(filters)
