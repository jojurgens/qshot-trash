import warnings
import qshot
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.widgets.splitterWidget import SplitterWidget
from qshot.qt.widgets.misc import FlatHoverButt
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons2
import qshot.config as CONFIG
import qshot.lib.helpers as h
import qshot.loggers2 as loggers2
import qshot.config.tasks as config_tasks
import qshot.reader2 as qr
import qshot.gui.widgets as widgets
import sidebar
import sidebar_box2


class Gui(object):
	def __getitem__(self, key):
		return self.__dict__[key]
	def __setitem__(self, key, value):
		self.__dict__[key] = value


class Box_SeqList(sidebar_box2.Box2):
	"""
	A box containing a QListWidget and a few buttons and stuff.

	The list widget is a SeqListWidget by default. This can be overridden by
	setting ``Box_SeqList.listWidgetClass``.

	Loading of the list widgets contents is done by the listwidget class
	"""
	_boxType = 'entityList'

	def __init__(self, *args, **swallow):
		self.gui = Gui()
		super(Box_SeqList, self).__init__(*args, **swallow)
		self.setToolTip('%s (Box2) - %s' % (self, __file__))

		if self._appPrefsPassToBox and self._appPrefsPassToBox.get('selected'):
			self.appPrefs_boxApplyState()
		else:
			self._appPrefsPassToBox = {'order_by': 'name', 'step': 'all','selected': []}
			self.content.loadListWidget(None, self._appPrefsPassToBox['step'],
				                        self._appPrefsPassToBox['order_by'])
		self._log.nag("Box2/%s.__init__ DONE" % self.__class__.__name__)

		# Normally we won't load sequences until the widget is shown, but if
		# preferences have a saved selection, we need to load them right away.
		# Otherwise the widget won't return the correct filters. (Should be easy to
		# fix by just having getGuiValues return saved prefs until box is built)
		# EDIT: Just load right away. Too much hassle otherwise
		##if self._appPrefsPassToBox and self._appPrefsPassToBox.get('selected'):
		##	self.appPrefs_boxApplyState()
		##	self._boxInited = True
		##else:
		##	self._appPrefsPassToBox = {'order_by': 'name', 'step': u'all','selected': []}
        ##
		##	def showEvent(self, event):
		##		super(Box_SeqList, self).showEvent(event)
		##		if not self._boxInited:
		##			self.content.loadListWidget(None, settings['step'], settings['order_by'])

	def buildBox(self):
		self._log.nag('')
		sidebar_box2.Box2.buildBox(self) # super

		settings = self._appPrefsPassToBox
		step = settings.get('step', 'all') or 'all'
		order_by = settings.get('order_by', 'name') or 'name'

		listWidgetClass = getattr(self, 'listWidgetClass', SeqListWidget)
		self.content = listWidgetClass(self, config_page=self.config_page)
		self.content.entitylist_selectionChanged.connect(self.onChanged)
		self.content._previousSelection = settings.get('selected')

		gui = self.gui
		if self.mainLayout is not None:
			gui['mainLayout'] = self.mainLayout
			gui['mainLayout'].addWidget(self.content)
			gui['mainLayout'].setSpacing(0)
			gui['mainLayout'].setContentsMargins(9,9,9,0) # ltrb

		gui['bottomButtons'] = SeqListButtons(self, step, order_by, self.config_page)
		selectMenu = gui['bottomButtons'].selectMenu
		isinstance(selectMenu, SelectionMenu)

		
		#self.content.seqListLoaded.connect(lambda seqs: m.setSequences(seqs))
		#m.setSequences(self.get_sequences())
		
		#gui['bottomButtons'].connect(self.selectSequences2019)
		gui['mainLayout'].addWidget(gui['bottomButtons'])
		self.content.seqListLoaded.connect(selectMenu.setSequences)
		selectMenu.seqSelectionMenuChanged.connect(self.selectSequences2019)
		self.content.seqListLoaded.connect(selectMenu.setSequences)		

		gui['button_resize'] = SplitterWidget(self, self.objectName()+'/resizeButton')
		gui['mainLayout'].addWidget(self.gui['button_resize'])
		self._buildDebugBar()

	# --------------------------------------------------------------------------
	def __load(): pass

	def getGuiValues(self):
		"""Gathers up all data from gui that is needed in order to save/restore
		settings and build filters"""
		selected = [{'id': int(x['id']),
		                  'code': x['code'],
		                  'entity_type': 'Sequence'}
		                 for x in self.content.selectedEntities()]
		values = {
		    'selected': selected,
		    'step': self.content.seqlistStep,
		    'order_by': self.content.seqlistOrderBy,
		    'condition': {'operator': 'all',
		                  'conditions': [['sequence', 'is', selected]]}
		}
		return values

	def getBoxFilters(self): # kind'a redundant
		slected = self.getGuiValues()['selected']
		if slected:
			return [['sequence', 'is', slected]]
		return []

	def extraFilterData(self):
		return {qshot.constants.JOIN_PATH: 'sequence.Sequence.id'}

	def __get_set(): pass

	def selectSequences2019(self, what):
		if what=='all':
			self.selectAll()
		elif what=='clear':
			self.clearSelection()
		else:
			seqType = what.split(':')[1]
			seqs = [q['code'] for q in self.content.sequences 
			        if q['sequence_type']==seqType]
			if seqs:
				self.content.selectSequences(seqs)
				self.content.repaint()
				self.onChanged()
			else:
				self.clearSelection()

	def selectAll(self, blockSignals=False):
		self._log.debug('')
		self.content.blockSignals(True)
		self.content.selectAll()
		self.content.blockSignals(False)
		if not blockSignals:
			self.onChanged()

	def clearSelection(self, whateverArgumentTestThis=None, blockSignals=False):
		self._log.debug('')
		if whateverArgumentTestThis is not None:
			whateverArgumentTestThis # breakpoint
		if not self.content.selectedIndexes():
			# 2.3.7 Maybe fixed double load error (when clearing seqlist in shotpage)
			return
		self.content.clearSelection(blockSignals=True)
		if not blockSignals:
			self.onChanged()

	def _getSettingsData(self):
		"""
		Gets the selected step (in the bottom combo) and sorting.
		Saving/restoring selected list items is handled by SeqListWidget."""
		self._log.debug('Get prefs on %s' % self)
		settings = {
		    'selected': [x['id'] for x in self.content.selectedEntities()],
		    'step': self.content.seqlistStep,
		    'order_by': self.content.seqlistOrderBy
		}
		return settings

	def appPrefs_boxApplyState(self, settings=None, blockSignals=True, caller=''): # Box_SeqList
		settings = settings or self._appPrefsPassToBox
		assert isinstance(settings, (type(None), dict))
		assert isinstance(blockSignals, bool)
		assert isinstance(caller, basestring)

		if not settings:
			settings['step'] = 'all'
			settings['order_by'] = 'name'
		self._log.debug(unicode(settings))

		self.gui.bottomButtons.setSortButton(settings['order_by'])
		self.gui.bottomButtons.button_step.setText(settings['step'].capitalize())

		# Do actual load
		self.content.loadListWidget(None, settings['step'], settings['order_by'])

		# Select or deselect items in list
		if settings.get('selected'):
			self.content.selectSequences(settings['selected'])
		elif self.content.selectedEntities():
			self.content.clearSelection()
		if not blockSignals:
			self.onChanged()
		self._HACKFUCK_appPrefs_boxApplyState_called = caller # this method is being called too many times!

	def load(self):
		qshot.RAISE_HELL('load')

	def changeLoadPref(self, key, value):
		self._appPrefsPassToBox[key] = value
		self.appPrefs_boxApplyState()

	def saveBoxSettings(self, caller=''): # Box2
		raise qshot.RAISE_HELL('saveBoxSettings')


class SelectionMenu(QtGui.QMenu):
	seqSelectionMenuChanged = QtCore.Signal(str)
	def __init__(self, parent):
		super(SelectionMenu, self).__init__(parent)
		self.setObjectName(parent.objectName()+'/SelectionMenu')

	def showEvent(self, event):
		self.clear()
		qth.makeAction(self, 'Select All', 
		               lambda: self.seqSelectionMenuChanged.emit('all'))
		self.addSeparator()

		#import qshot.config.dbconfig as dbconfig
		#sequenceTypes = dbconfig.sequence_types.
		seqTypes = sorted(set([q['sequence_type'] 
		                       for q in self._sequences 
		                        if q['sequence_type']!='production']))

		qth.makeAction(self, 'Select Production Sequences', 
		               lambda: self.seqSelectionMenuChanged.emit('type:production'))		

		for seqType in seqTypes:
			typeName = 'Omitted' if seqType.lower()=='omit' else seqType.capitalize()
			qth.makeAction(self, 'Select %s Sequences' % typeName, 
			               lambda x, q=seqType: self.seqSelectionMenuChanged.emit('type:%s' % q))	
		self.addSeparator()
		qth.makeAction(self, 'Clear Selection', 
		               lambda: self.seqSelectionMenuChanged.emit('clear'))

	def setSequences(self, sequences):
		self._sequences = sequences


class SeqListButtons(QtGui.QWidget):
	seqSelectionMenuChanged = QtCore.Signal(str)
	
	def __init__(self, parent, step, order_by, config_page):
		super(SeqListButtons, self).__init__(parent)
		self.setObjectName(parent.objectName()+'/SeqListButtons')
		self.DADDY = parent
		self.config_page = config_page

		self.setContentsMargins(0,0,0,0)
		self.buttonLayout = QtGui.QHBoxLayout(self)
		self.buttonLayout.setMargin(0)
		self.buttonLayout.setSpacing(0)

		self.button_selectAll = self._makeButton('Select', 60, None,
		                                         tip='Select sequences in list',
		                                         objectName=self.objectName()+'/selectAllButton')

		self.buttonLayout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
		                                            QtGui.QSizePolicy.Minimum))
		
		m = self.selectMenu = SelectionMenu(self)
		m.seqSelectionMenuChanged.connect(self.seqSelectionMenuChanged)
		self.button_selectAll.setMenu(m)

		self.button_step = self._buildStepButton(step)
		self.buttonLayout.addWidget(self.button_step)

		self.button_sort = self._buildSortButton(order_by)
		self.buttonLayout.addWidget(self.button_step)

	def __buildSelectionButton(self):
		butt = self._makeButton('Select', 45, None)

		menu = QtGui.QMenu(self)
		qth.makeAction(menu, 'Select All',
		               lambda *x: self.select_all())
		qth.makeAction(menu, 'Clear Selection',
		               lambda *x: self.clear_selection())
		qth.makeAction(menu, 'Production Seqs')
		qth.makeAction(menu, 'In Progress Seqs')
		butt.setMenu(menu)
		self.gui['button_select'] = butt

	def _buildStepButton(self, step):
		name = self.objectName()+'/stepButton'
		butt = self._makeButton(step.capitalize(), 65, None,
		                        'Set what statuses to show', name)
		butt.setIcon(qicons2.qshot.sg_task.QIcon)

		menu = QtGui.QMenu(self)
		menu.setObjectName(name+'-menu')

		steps = config_tasks.STEPS3.get('Shot', self.config_page['projectname'])
		steps = [x for x in steps
		         if x['name'] not in ('Animatic','Editorial','Denoise','Textless')]


		if self.config_page['project']['technique'] == 'Stop Motion':
			steps = [st for st in steps if st.code in ('xsheet','shoot','cleanup','comp')] # dbconfig
			qth.makeAction(menu, 'All',
			               lambda *x: self.DADDY.changeLoadPref('step', 'shoot'),
			               objectName=name+'show_all_action')
		else:
			qth.makeAction(menu, 'All',
				           lambda *x: self.DADDY.changeLoadPref('step', 'all'),
				           objectName=name+'show_all_action')
		menu.addSeparator()
		for st in steps:
			qth.makeAction(menu, st.capitalize(),
			               lambda x, step=st: self.DADDY.changeLoadPref('step', step.code.lower()),
			               st.icon,
			               objectName=name+'show_step_action:'+st.code)
		butt.setMenu(menu)
		return butt

	def _buildSortButton(self, x):
		name = self.objectName()+'/sortButton'
		butt = self._makeButton('sate not applied', 70, None,
		                        'order_by_tip',
		                        name)
		butt.setIcon(qicons2.actions.sort_az.QIcon)

		menu = QtGui.QMenu(self)
		menu.setObjectName(name+'-menu')

		qth.makeAction(menu, 'Name',
		               lambda *x: self.DADDY.changeLoadPref('order_by', 'name'),
		               qicons2.actions.sort_az,
		               objectName=name+'-order_by_name_action')
		qth.makeAction(menu, 'Status',
		               lambda *x: self.DADDY.changeLoadPref('order_by', 'status'),
		               qicons2.actions.sort_az,
		               objectName=name+'-order_by_status_action')
		qth.makeAction(menu, 'Production Order',
	                   lambda *x: self.DADDY.changeLoadPref('order_by', 'production_order'),
	                   qicons2.actions.sort_az)
		butt.setMenu(menu)
		self.sortButton = butt
		return butt

	def setSortButton(self, value, blockSignals=True):
		value = value or 'name'
		if value=='production_order':
			label = 'Prod'
		else:
			label = value.capitalize()
		tip = 'Order list by name, status or production order'
		self.sortButton.setText(label)
		self.sortButton.setToolTip(tip)
		self.sortButton.setStatusTip(tip)

	def _makeButton(self, label, width, callback, tip='', objectName=''):
		stylesheet = """QPushButton {color: rgb(180,180,180);}
	                    QPushButton::hover {color: orange;}"""
		butt = FlatHoverButt(label, width=width,
		                     objectName=objectName)
		butt.setStyleSheet(stylesheet)
		if callback:
			butt.clicked.connect(callback)
		if tip:
			butt.setToolTip(tip)
			butt.setStatusTip(tip)
		self.layout().addWidget(butt)
		return butt


class SeqListWidget(QtGui.QListWidget):
	seqListLoaded = QtCore.pyqtSignal(list)
	entitylist_selectionChanged = QtCore.pyqtSignal(list)

	_log = loggers2.getLogger('SIDEBAR.SeqListWidget')

	def __init__(self, parent,
	             config_page = None,
	             height = None):
		assert parent is not None
		super(SeqListWidget, self).__init__(parent)
		self._log.debug('INIT SeqListWidget')

		self.DICT = self.__dict__
		self.items = []
		self.sequences = []
		self.config_page = config_page
		self._previousSelection = None
		self._previousEmit = None
		CONFIG._set_tooltip(self, '0653 - SeqListWidget')

		if height:
			self.setMinimumSize(QtCore.QSize(0, height))
			self.setMaximumSize(QtCore.QSize(6666, height))

		self.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)
		self.setMouseTracking(True)

	def selectedEntities(self):
		self._log.nag('')
		entities = [x.DATA for x in self.selectedItems()]
		for i, e in enumerate(entities):
			entities[i] = qshot._entity_hash(e, update_entity=False)
		return entities

	def selectionChanged(self, *x):
		self._log.debug('')
		super(SeqListWidget, self).selectionChanged(*x)
		if QtGui.QApplication.instance().mouseButtons()==Qt.LeftButton:
			# Left mouse button is still down, whichmeans that user is probably
			# drag selecting, so don't emit anything
			return
		slected = self.selectedEntities()
		self.entitylist_selectionChanged.emit([x['code'] for x in slected])

	def mouseReleaseEvent(self, event):
		'''Fired when selection is changed. We use ``mouseReleaseEvent`` instead
		of ``selectionChanged`` to avoid firing while the user is drag selecting
		multiple rows.'''
		self._log.debug('mouseReleaseEvent - emit entitylist_selectionChanged')
		super(SeqListWidget, self).mouseReleaseEvent(event)
		slected = self.selectedEntities()
		self.entitylist_selectionChanged.emit(slected)

	def clearSelection(self, blockSignals=False):
		self._log.debug('')
		self.blockSignals(True) # emit afterwards, if blockSIgnals is False
		self.setCurrentIndex(self.rootIndex())
		self.blockSignals(False)
		if not blockSignals:
			self.entitylist_selectionChanged.emit([])

	def fetchEntities(self, seqlistStep='', seqlistOrderBy='', show_omit=False):
		self._log.debug('call reader.get_seqnames()')
		if not self.config_page.get('projectname')\
		   and not self.config_page.get('project'):
			self.sequences = []
			return []
		seqlistStep = seqlistStep.lower() or self.seqlistStep
		seqlistOrderBy = seqlistOrderBy.lower() or self.seqlistOrderBy
		self.sequences = qr.get_seqnames(self.config_page['project'],
		                                 task_status = seqlistStep,
		                                 order_by = seqlistOrderBy,
		                                 show_omit = show_omit,
		                                 caller='SeqListWidget.fetch')

		if seqlistOrderBy in ('code','','name'):
			nicesort = h.natural_sort([x['code'] for x in self.sequences])
			seqs = dict((q['code'], q) for q in self.sequences)
			self.sequences = [seqs[q] for q in nicesort]
		return self.sequences

	def loadListWidget(self, sequences, seqlistStep, seqlistOrderBy):
		self._log.debug('loadListWidget 1')
		import qshot.qt.style.config.gui as guiconfig3 # circular import
		c = guiconfig3.colors.task_status

		self.seqlistStep = seqlistStep
		self.seqlistOrderBy = seqlistOrderBy

		sequences = sequences or self.fetchEntities(seqlistStep, seqlistOrderBy)
		self._previousSelection = self.selectedEntities()

		self._log.debug("Load %i seqs, seqlistStep='%s', seqlistOrderBy='%s'" % (len(sequences), seqlistStep, seqlistOrderBy))
		self.blockSignals(True)
		self.clear()
		self.items = []
		for i, seq in enumerate(sequences):
			item = QtGui.QListWidgetItem(self)
			item.DATA = seq
			status = seq.get('status')

			color = config_tasks.get_status_color(status, self.config_page['projectname'])
			item.setForeground(QtGui.QColor(*color))

			if c['show_status_icons'] and status:
				item.setIcon(config_tasks.STATUSES.get(status).icon.QIcon)

			self.items.append(item)
			
			text = self.displayText(seq)
			self.item(i).setText(text)

		# remember EntityList selection hack 38k39x
		if self._previousSelection:
			self.selectSequences(self._previousSelection)
		self.blockSignals(False)
		self.seqListLoaded.emit(self.sequences)
		self._log.debug('loadListWidget 3 done')

	def displayText(self, ent):
		if ent['title']:
			text = ('%s - %s' % (ent['code'], ent['title']))
		else:
			text = ent['code']
		return text

	def selectSequences(self, sequences, blockSignals=True, saveSelection=True):
		self._log.debug('')
		if blockSignals:
			self.blockSignals(True)

		if isinstance(sequences[0], dict):
			sequences = [q['code'] for q in sequences]
		elif sequences and isinstance(sequences[0], (int,long)):
			seqs_by_id = dict((q['id'],q) for q in self.sequences)
			codes = []
			for seq_id in sequences:
				if seq_id in seqs_by_id:
					codes.append(seqs_by_id[seq_id]['code'])
			sequences = codes
		sequences = map(unicode, sequences)

		items = []
		for item in self.items:
			text = unicode(item.text()).split(' ')[0]
			item.setSelected(text in sequences)
			if text in sequences:
				items.append(item)

		if not sequences or sequences==['']:
			self.clearSelection()
		elif items:
			# todo: dont scroll if already visible
##			top = self.indexAt(self.rect().topLeft()).row()
			self.scrollToItem(items[0])
		self.blockSignals(False)

	def reload(self, show_omit=False):
		self._log.debug('')
		self.fetchEntities(show_omit=show_omit)
		self.clear()
		self.loadListWidget(self.sequences, self.seqlistStep, self.seqlistOrderBy)

	def contextMenuEvent(self, event):
		self._log.debug('')
		menu = QtGui.QMenu(self)
		qth.makeAction(menu, "Reload", lambda *x: self.reload())
		qth.makeAction(menu, "Show Omitted", lambda *x: self.reload(show_omit=True))
		qth.makeAction(menu, "Refresh Statuses",
		               lambda *x: self.refreshSeqStatuses())
		menu.exec_(event.globalPos())

	def wheelEvent(self, event):
		'''Cancel scrolling when user reaches end of list, to avoid scrolling parent page'''
		verticalScrollBar = self.verticalScrollBar()
		minimum = verticalScrollBar.minimum()
		maximum = verticalScrollBar.maximum()
		value = verticalScrollBar.value()

		# Usually, delta is 120 when scrolling upwards; -120 when scrolling down
		if qshot.qt._QT5:
			delta = event.angleDelta().y()
		else:
			delta = event.delta()

		#print 'v:%i, max:%i, min:%s, d:%s' % (value, maximum, minimum, delta)
		if value >= maximum and delta < 0\
		   or value<=minimum and delta > 0:
			return
		super(SeqListWidget, self).wheelEvent(event)


	def refreshSeqStatuses(self):
		command = (r'%s %s/sql/_maintenance/set_seq_tasks.py %s' \
		           % (qshot._PYTHON, qshot.ROOT, self.config_page['projectname']))
		import os
		os.system(command)
		self.reload()

	##@property
	##def step(self):
	##	return self.entListStep
    ##
	##@property
	##def order_by(self):
	##	return self.entListOrderBy



if __name__ == '__main__':
	import qshot.entities.shot.page.shot_sidebar as shot_sidebar
	import qshot.gui.sidebar.sidebar as sidebar
	from qshot import sdict
	conf = sdict(**{'projectname': 'sabeltann',
	                'project': {'code':'sabeltann','id':1003,
	                            'technique':'Stop Motion'},
	                'name':'sabeltann',
	                'page_type':'Shot'})
	sidebar._demo(shot_sidebar.SideBar, conf)