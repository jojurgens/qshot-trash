from qshot.qsix import basestring, unicode, long, map2

import qshot
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.widgets.splitterButton import SplitterButton
from qshot.qt.widgets.misc import FlatHoverButt
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons2
import qshot.lib.helpers as h
from qshot import loggers
import qshot.config.tasks as config_tasks
import qshot.gui.readers as rd

if __name__=='__main__':
	from qshot.gui.sidebar import sidebar_seqlist2 as this
	this._demo()

from . import sidebar_box2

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

		settings = self._appPrefsPassToBox or {}
		step = settings.get('step', 'all') or 'all'
		order_by = settings.get('order_by', 'name') or 'name'

		listWidgetClass = getattr(self, 'listWidgetClass', SeqListWidget)
		self.content = listWidgetClass(
		    self, config_page=self.config_page,
		    show_omit=settings.get('show_omit')
		) # type: SeqListWidget
		self.content.entitylist_selectionChanged.connect(self.onChanged)
		self.content.selectByType.connect(self.selectByType)
		self.content._previousSelection = settings.get('selected')
		self.content.toggleOmit.connect(lambda x: self.changeLoadPref('show_omit', x))

		gui = self.gui
		if self.mainLayout is not None:
			gui['mainLayout'] = self.mainLayout
			gui['mainLayout'].addWidget(self.content)
			gui['mainLayout'].setSpacing(0)
			gui['mainLayout'].setContentsMargins(9,9,9,0) # ltrb

		butt = gui['bottomButtons'] = SeqListButtons(self, step, order_by, self.config_page)
		butt.changeLoadPref.connect(lambda x, y: self.changeLoadPref(x, y))
		butt.seqSelectionMenuChanged.connect(lambda x: self.selectByType(x))
		selectMenu = gui['bottomButtons'].selectMenu
		isinstance(selectMenu, SelectionMenu)

		gui['mainLayout'].addWidget(gui['bottomButtons'])
		self.content.seqListLoaded.connect(selectMenu.setSequences)
		self.content.changeLoadPref.connect(lambda *x: self.changeLoadPref(*x))

		gui['button_resize'] = SplitterButton(self, self.objectName()+'/resizeButton')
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
			return [['sequence', 'is', [x['id'] for x in slected]]]
		return []

	def extraFilterData(self):
		return {qshot.constants.JOIN_PATH: 'sequence.Sequence.id'}

	def __get_set(): pass

	def selectByType(self, what):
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
			return
		self.content.clearSelection(blockSignals=True)
		if not blockSignals:
			self.onChanged()

	def _getSettingsData(self):
		"""
		Gets the selected step (in the bottom combo) and sorting.
		Saving/restoring selected list items is handled by SeqListWidget."""
		self._log.nag('Get prefs on %s' % self)
		settings = {
		    'selected': [x['id'] for x in self.content.selectedEntities()],
		    'step': self.content.seqlistStep,
		    'order_by': self.content.seqlistOrderBy,
		    'show_omit': self.content._show_omit
		}
		return settings

	def appPrefs_boxApplyState(self, settings=None, blockSignals=True, caller=''): # Box_SeqList
		settings = settings or self._appPrefsPassToBox

		if qshot.debug.PRINTING.applyPrefs:
			if settings:
				print('-'*100)
				print('\nApply preferences to SeqList box <%s> # 034h3' % self.objectName())
				print(settings)
				print('.'*100)
			else:
				print('\nNo preferences for ComboFilterBox <%s> # 034h3' % self.objectName())

		assert isinstance(settings, (type(None), dict))
		assert isinstance(blockSignals, bool)
		assert isinstance(caller, basestring)

		if not settings:
			settings['step'] = 'all'
			settings['order_by'] = 'name'
			settings['show_omit'] = False
		self._log.debug(unicode(settings))

		self.gui.bottomButtons.setSortButton(settings['order_by'])
		self.gui.bottomButtons.stepButton.setText(settings['step'].capitalize())
		self.content._show_omit = settings.get('show_omit')

		# Do actual load
		self.content.loadListWidget(None, settings['step'], settings['order_by'])

		# Select or deselect items in list
		if settings.get('selected') and not self.content.selectedEntities():
			self.content.selectSequences(settings['selected'])
		#elif self.content.selectedEntities():
		#	self.content.clearSelection()
		if not blockSignals:
			self.onChanged()
		self._HACKFUCK_appPrefs_boxApplyState_called = caller # this method is being called too many times!

	def changeLoadPref(self, key, value):
		self._appPrefsPassToBox[key] = value
		self.appPrefs_boxApplyState()

	def setProject(self, project): # 2023
		self.project = project
		self.content.setProject(project)
		self.gui['bottomButtons'].stepMenu.populate(self.project['code'])


class SelectionMenu(QtGui.QMenu):
	seqSelectionMenuChanged = QtCore.Signal(str)

	def __init__(self, parent, clearOnShow=False):
		super(SelectionMenu, self).__init__(parent)
		self.setObjectName(parent.objectName()+'/SelectionMenu')
		self._clearOnShow = clearOnShow

	def showEvent(self, event):
		if self._clearOnShow:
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

class ContextMenu(SelectionMenu):
	changeLoadPref = QtCore.Signal(str, str)
	reloadFromMenu = QtCore.Signal()
	refreshSeqStatuses = QtCore.Signal()
	toggleOmit = QtCore.Signal(bool)

	def __init__(self, parent, projectname, sequences, show_omit):
		super(ContextMenu, self).__init__(parent)
		self._sequences = sequences
		self.projectname = projectname
		self._show_omit = show_omit

	def showEvent(self, event):
		qth.makeAction(self, "Reload", lambda *x: self.reloadFromMenu.emit())
		qth.makeAction(self, "Show Omitted",
		               lambda x: self.toggleOmit.emit(x),
		               checkable=True,
		               checked=self._show_omit)
		self.addSeparator()
		super(ContextMenu, self).showEvent(event)

		stepMenu = StepMenu(self, self.projectname)
		stepMenu.setTitle('Show Step Statuses')
		stepMenu.changeLoadPref.connect(lambda *x: self.changeLoadPref.emit(*x))
		stepMenu.setIcon(qicons2.qshot.sg_task.QIcon)
		self.addMenu(stepMenu)

		sortMenu = SortMenu(self)
		sortMenu.changeLoadPref.connect(lambda *x: self.changeLoadPref.emit(*x))
		sortMenu.setTitle('Sorting')
		sortMenu.setIcon(qicons2.actions.sort_az.QIcon)
		self.addMenu(sortMenu)
		self.addSeparator()
		qth.makeAction(
		    self, "Refresh Statuses",
		    lambda *x: self.refreshSeqStatuses.emit()
		)

class SeqListButtons(QtGui.QWidget):
	changeLoadPref = QtCore.Signal(str, str)
	seqSelectionMenuChanged = QtCore.Signal(str)

	def __init__(self, parent, step, order_by, config_page):
		super(SeqListButtons, self).__init__(parent)
		self.setObjectName(parent.objectName()+'/SeqListButtons')
		self.DADDY = parent
		self.config_page = config_page
		if config_page:
			self.project = config_page['project']
		else:
			self.project = None

		self.setContentsMargins(0,0,0,0)
		self.buttonLayout = QtGui.QHBoxLayout(self)
		self.buttonLayout.setMargin(0)
		self.buttonLayout.setSpacing(0)

		self.selectionButton = self.buildSelectionButton()
		self.buttonLayout.addWidget(self.selectionButton)
		self.buttonLayout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
		                                            QtGui.QSizePolicy.Minimum))

		self.stepButton = self._buildStepButton(step)
		self.buttonLayout.addWidget(self.stepButton)

		self.button_sort = self._buildSortButton(order_by)
		self.buttonLayout.addWidget(self.button_sort)

	def buildSelectionButton(self):
		butt = self._makeButton('Select', 60, None,
		                        tip='Select sequences in list',
		                        objectName=self.objectName()+'/selectAllButton')
		self.selectMenu = SelectionMenu(self, clearOnShow=True)
		self.selectMenu.seqSelectionMenuChanged.connect(
		    lambda x: self.seqSelectionMenuChanged.emit(x))
		butt.setMenu(self.selectMenu)
		return butt

	def _buildStepButton(self, step):
		name = self.objectName()+'/stepButton'
		butt = self._makeButton(step.capitalize(), 65, None,
		                        'Set what statuses to show', name)
		butt.setIcon(qicons2.qshot.sg_task.QIcon)

		self.stepMenu = StepMenu(self, name+'/menu')
		if self.project:
			self.stepMenu.populate(self.project['code']) # 2023
		self.stepMenu.changeLoadPref.connect(lambda *x: self.changeLoadPref.emit(*x))
		butt.setMenu(self.stepMenu)
		return butt

	def _buildSortButton(self, x):
		name = self.objectName()+'/sortButton'
		butt = self._makeButton('state not applied', 70, None,
		                        'order_by_tip',
		                        name)
		butt.setIcon(qicons2.actions.sort_az.QIcon)

		self.sortMenu = SortMenu(self, name+'/menu')
		self.sortMenu.changeLoadPref.connect(lambda *x: self.changeLoadPref.emit(*x))

		butt.setMenu(self.sortMenu)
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

class StepMenu(QtGui.QMenu):
	changeLoadPref = QtCore.Signal(str, str)

	def __init__(self, parent, objectName=''):
		super(StepMenu, self).__init__(parent)
		self.setObjectName(objectName)

	def populate(self, projectname):
		self.clear()
		steps = config_tasks.STEPS3.get('Shot', projectname)
		steps = [x for x in steps
			     if x['name'] not in ('Animatic','Editorial','Denoise','Textless')]

		qth.makeAction(
		    self, 'All',
		    lambda *x: self.changeLoadPref.emit('step', 'all'),
		    objectName = self.objectName() + 'show_all_action'
		)
		self.addSeparator()
		for st in steps:
			qth.makeAction(
			    self, st.capitalize(),
			    lambda x, step=st: self.changeLoadPref.emit('step', step.code.lower()),
			    st.icon,
			    objectName = self.objectName() + 'show_step_action:' + st.code
			)


class SortMenu(QtGui.QMenu):
	changeLoadPref = QtCore.Signal(str, str)

	def __init__(self, parent, objectName=''):
		super(SortMenu, self).__init__(parent)
		self.setObjectName(objectName)

		qth.makeAction(self, 'Name',
			           lambda *x: self.changeLoadPref.emit('order_by', 'name'),
			           qicons2.actions.sort_az,
			           objectName=objectName+'-order_by_name_action')
		qth.makeAction(self, 'Status',
			           lambda *x: self.changeLoadPref.emit('order_by', 'status'),
			           qicons2.actions.sort_az,
			           objectName=objectName+'-order_by_status_action')
		qth.makeAction(self, 'Production Order',
		               lambda *x: self.changeLoadPref.emit('order_by', 'production_order'),
		               qicons2.actions.sort_az)

XTREE = True
if XTREE:
	from qshot.qt.projexui.widgets import xtreewidget
	class _ListBase(xtreewidget.XTreeWidget2):
		pass
else:
	class _ListBase(QtGui.QListWidget):
		pass


class SeqListWidget(_ListBase):
	sequencesSelected = QtCore.Signal(list) # new goodness emits list of seq objects
	seqListLoaded = QtCore.pyqtSignal(list)
	entitylist_selectionChanged = QtCore.pyqtSignal(list) # old pooper emits list of strings
	selectByType = QtCore.Signal(str)
	changeLoadPref = QtCore.Signal(str, str)
	toggleOmit = QtCore.Signal(bool)

	_log = loggers.getLogger('SIDEBAR.SeqListWidget')

	def __init__(self, parent,
	             config_page = None,
	             height = None,
	             show_omit = None,
	             ):
		super(SeqListWidget, self).__init__(parent)
		self._log.debug('INIT SeqListWidget')

		self.DICT = self.__dict__
		self.items = []
		self.sequences = []
		self._config_page = config_page
		if config_page:
			self.project = config_page['project']
		else:
			self.project = None
		self._previousSelection = None
		self._previousEmit = None
		self._show_omit = show_omit

		if height:
			self.setMinimumSize(QtCore.QSize(0, height))
			self.setMaximumSize(QtCore.QSize(6666, height))

		self.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)
		self.setMouseTracking(True)
		self.header().hide()

	def setProject(self, project):
		self.project = project
		self.loadListWidget()

	def selectedEntities(self):
		self._log.nag('')
		entities = [x.DATA for x in self.selectedItems()]
		for i, e in enumerate(entities):
			entities[i] = qshot._entity_hash(e, update_entity=False)
		return entities

	def selectionChanged(self, *x):

		self._log.debug('')
		super(SeqListWidget, self).selectionChanged(*x)
		if QtGui.QApplication.mouseButtons()==Qt.LeftButton:
			# Left mouse button is still down, which means that user is probably
			# drag selecting, so don't emit anything
			return
		if QtGui.QApplication.mouseButtons()==Qt.RightButton:
			return

		slected = self.selectedEntities()
		if not self.signalsBlocked():
			self.entitylist_selectionChanged.emit([x['code'] for x in slected]) # old pooper
			self.sequencesSelected.emit(slected) # new goodness

	def mousePressEvent(self, event):
		if event.button()==Qt.RightButton:
			event.ignore()
		else:
			super(SeqListWidget, self).mousePressEvent(event)
			self.sequencesSelected.emit(self.selectedEntities())

	def mouseReleaseEvent(self, event):
		'''Fired when selection is changed. We use ``mouseReleaseEvent`` instead
		of ``selectionChanged`` to avoid firing while the user is drag selecting
		multiple rows.'''
		#qshot.RAISE_HELL('Ah, okay, this is reached after all')
		if event.button()==Qt.RightButton:
			return
		self._log.debug('mouseReleaseEvent - emit entitylist_selectionChanged')
		super(SeqListWidget, self).mouseReleaseEvent(event)

		slected = self.selectedEntities()
		self.entitylist_selectionChanged.emit(slected)
		self.sequencesSelected.emit(slected)

	def clearSelection(self, blockSignals=False):
		self._log.debug('')
		self.blockSignals(True) # emit afterwards, if blockSignals is False
		self.setCurrentIndex(self.rootIndex())
		self.blockSignals(False)
		if not blockSignals:
			self.entitylist_selectionChanged.emit([]) # old pooper
			self.sequencesSelected.emit([]) # new goodness

	def fetchEntities(self, seqlistStep='', seqlistOrderBy='', show_omit=None):
		self._log.debug('call reader.get_seqnames()')
		if getattr(self, 'config_page', None):
			# backwards compatibility with Qshot gui
			if not self._config_page.get('projectname')\
			   and not self._config_page.get('project'):
				self.sequences = []
				return []
		seqlistStep = seqlistStep.lower() or self.seqlistStep
		seqlistOrderBy = seqlistOrderBy.lower() or self.seqlistOrderBy
		self.sequences = rd.get_seqnames(self.project,
		                                 task_status = seqlistStep,
		                                 order_by = seqlistOrderBy,
		                                 show_omit = show_omit)

		if seqlistOrderBy in ('code','','name'):
			nicesort = h.natural_sort([x['code'] for x in self.sequences])
			seqs = {q['code']: q for q in self.sequences}
			self.sequences = [seqs[q] for q in nicesort]
		return self.sequences

	def loadListWidget(self, sequences=None, seqlistStep='all', seqlistOrderBy='name'):
		if not self.project:
			# 2023 - project not set yet
			return
		self._log.debug('loadListWidget 1')

		self.seqlistStep = seqlistStep
		self.seqlistOrderBy = seqlistOrderBy

		sequences = sequences or self.fetchEntities(seqlistStep, seqlistOrderBy,
		                                            self._show_omit)
		self._previousSelection = self.selectedEntities()

		self._log.debug("Load %i seqs, seqlistStep='%s', seqlistOrderBy='%s'"
		                % (len(sequences), seqlistStep, seqlistOrderBy))
		blocking = self.signalsBlocked()
		self.blockSignals(True)
		self.clear()
		self.items = []
		for i, seq in enumerate(sequences):
			if XTREE:
				item = xtreewidget.XTreeWidgetItem(self)
			else:
				item = QtGui.QListWidgetItem(self)
			item.DATA = seq
			status = seq.get('status')

			color = config_tasks.get_status_color(status,
			                                      self._config_page['projectname'],
			                                      qcolor=True)
			if qshot.qt._PYSIDE2:
				color = QtGui.QBrush(color)
			if XTREE:
				item.setForeground(0, color)
			else:
				item.setForeground(color)

			tip = (
			    u'<b>{code}</b> - {title}'
			    u'<br>{shot_count} shots, {seconds} sec'
			).format(**seq)
			item.setToolTip(0, tip)

			if status:
				if XTREE:
					item.setIcon(0, config_tasks.STATUSES.get(status).icon.QIcon)
				else:
					item.setIcon(config_tasks.STATUSES.get(status).icon.QIcon)
			self.items.append(item)

			text = self.displayText(seq)
			if XTREE:
				item.setText(0, text)
			else:
				self.item(i).setText(text)

		# remember EntityList selection hack 38k39x
		if self._previousSelection:
			self.selectSequences(self._previousSelection)
		if not blocking:
			self.blockSignals(False)
		self.seqListLoaded.emit(self.sequences)
		self._log.debug('loadListWidget 3 done')

	def displayText(self, ent):
		if ent['title']:
			text = ('%s - %s' % (ent['code'], ent['title']))
		else:
			text = ent['code']
		return text

	def selectSequences(self, sequences, blockSignals=True, forceReload=False):
		self._log.debug('')
		if blockSignals:
			self.blockSignals(True)
		if forceReload:
			self.reload(self._show_omit)

		if isinstance(sequences[0], dict):
			sequences = [q['code'] for q in sequences]
		elif sequences and isinstance(sequences[0], (int, long)):
			seqsById = {q['id']: q for q in self.sequences}
			codes = []
			for seq_id in sequences:
				if seq_id in seqsById:
					codes.append(seqsById[seq_id]['code'])
			sequences = codes
		sequences = map2(unicode, sequences) # huh?

		items = []
		for item in self.items:
			text = unicode(item.text(0)).split(' ')[0]
			if text in sequences:
				item.setSelected(True)
				items.append(item)

		if not sequences or sequences==['']:
			self.clearSelection()
		elif items:
			# fixme: dont scroll if already visible
			self.scrollToItem(items[0])
			self.entitylist_selectionChanged.emit(sequences)
		self.blockSignals(False)

	def _toggleOmit(self, value):
		self._show_omit = value
		self.toggleOmit.emit(self._show_omit)

	def reload(self, show_omit=False):
		self._log.debug('')
		self.fetchEntities(show_omit=show_omit)
		self.clear()
		import qshot
		if not qshot.DEBUGMODE:
			import qshot.sql.helpers
			qshot.sql.helpers.replace_sessions(caller='SeqListWidget.reload')
		self.loadListWidget(self.sequences, self.seqlistStep, self.seqlistOrderBy)

	def contextMenuEvent(self, event):
		self._log.debug('')
		menu = ContextMenu(self, self.project['code'],
		                   self.sequences, self._show_omit)
		menu.changeLoadPref.connect(lambda *x: self.changeLoadPref.emit(*x))
		menu.reloadFromMenu.connect(lambda *x: self.reload())
		menu.toggleOmit.connect(self._toggleOmit)
		menu.refreshSeqStatuses.connect(self.refreshSeqStatuses)
		menu.seqSelectionMenuChanged.connect(self.selectByType)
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
		from qshot.config.environment import PYTHON2
		command = (
		    r'%s %s/sql/maintenance/sequence_task_status.py %s' \
		    % (PYTHON2, qshot.ROOT, self.project['code'])
		)
		import os
		os.system(command)
		self.reload()


class SeqListWidget2023(SeqListWidget):
	_log = loggers.getLogger('SIDEBAR.SeqListWidget2023')
	pass

class SeqBrowser2023(Box_SeqList):
	"""Modifying the good old Qshot seqlist so that it works outside Qshot"""
	listWidgetClass = SeqListWidget2023
	sequencesSelected = QtCore.Signal(list) # type: list[dict]

	def __init__(self, parent, objectname='SeqListWidget2023'):
		super(SeqBrowser2023, self).__init__(parent, objectname, config_page=None)
		#self.buildBox()

	def appPrefs_boxApplyState(self, *args, **kwargs):
		pass

	def buildBox(self, *args, **kwargs):
		super(SeqBrowser2023, self).buildBox(*args, **kwargs)
		self.gui['bottomButtons'].hide()
		self.content.sequencesSelected.connect(self.sequencesSelected)

	def setProject(self, project):
		self.project = project
		# stupid compatibility hack
		self.content._config_page = {
		    'project': project, 'projectname': project['code']
		}
		self.content.setProject(project)
SeqBrowser = SeqBrowser2023

def _demo():
	from qshot.qt.style.apply_style import applyStyle
	from qshot.config.projects import default_projects
	project = default_projects['sabeltann2']

	qapp = QtGui.QApplication([])
	applyStyle()

	box = SeqBrowser2023(None)
	box.setProject(project)
	box.content.loadListWidget()

	def sequencesSelected(x):
		print('sequencesSelected', x)

	box.sequencesSelected.connect(sequencesSelected)
	box.show()
	sys.exit(qapp.exec_())
