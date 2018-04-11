import warnings
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.lib.helpers as h
import qshot.loggers as loggers
import qshot.icons2 as qicons2
import qshot.gui.pages.sidebar as sidebar
import qshot.gui.pages.sidebar_box2 as sidebar_box2
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
import qshot.config_tasks as config_tasks
import qshot.reader2 as qr
import qshot.gui.widgets as widgets
from qshot.qt.widgets.splitterWidget import SplitterWidget
from qshot.qt.widgets.misc import FlatHoverButt


class Gui(object):
	def __getitem__(self, key):
		return self.__dict__[key]
	def __setitem__(self, key, value):
		self.__dict__[key] = value


class Box_SeqList(sidebar_box2.Box2):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.Box_SeqList')
	_boxType = 'entityList'

	def __init__(self, parent, name, config_page, appPrefsPassToBox=None, **swallow):
		self._debug2('')
		self.gui = Gui()
		self._boxInited = False
		super(Box_SeqList, self).__init__(parent, name, config_page,
		                                  appPrefsPassToBox=appPrefsPassToBox)

	def buildBox(self):
		self._debug2('')
		super(Box_SeqList, self).buildBox()

		settings = self._appPrefsPassToBox
		step = settings.get('step', 'all') or 'all'
		order_by = settings.get('order_by', 'name') or 'name'

		self.content = SeqListWidget(self, config_page=self.config_page)
		self.content.entitylist_selectionChanged.connect(self.onChanged)
		self.content._previousSelection = settings.get('selected')

		gui = self.gui

		if self.mainLayout is not None:
			gui['mainLayout'] = self.mainLayout
			gui['mainLayout'].addWidget(self.content)
			gui['mainLayout'].setSpacing(0)
			gui['mainLayout'].setContentsMargins(9,9,9,0) # ltrb

		gui['bottomButtons'] = SeqListButtons(self, step, order_by, self.config_page)
		gui['mainLayout'].addWidget(gui['bottomButtons'])

		gui['button_resize'] = SplitterWidget(self, self.objectName()+'/resizeButton')
		gui['mainLayout'].addWidget(self.gui['button_resize'])

		self._buildDebugBar()

	def showEvent(self, event):
		if not self._boxInited:
			self.appPrefs_boxApplyState(None, setGuiOptions=True)
		self._boxInited = True
		super(Box_SeqList, self).showEvent(event)
	# --------------------------------------------------------------------------
	def __load(): pass

	def getGuiValues(self):
		"""Gathers up all data from gui that is needed in order to save/restore
		settings and build filters"""
		values = {
		    'selected': [{'id': int(x['id']),
		                  'code': x['code'],
		                  'entity_type': 'Sequence'}
		                 for x in self.content.selectedEntities()],
		    'step': self.content.step,
		    'order_by': self.content.order_by
		}
		return values

	def getBoxFilters(self): # kind'a redundant
		slected = self.getGuiValues()['selected']
		if slected:
			return [['sequence', 'is', slected]]
		return []

	def extraFilterData(self):
		return {'join_path': 'sequence.Sequence'}

	def __get_set(): pass

	def selectAll(self, blockSignals=False):
		self._debug('')
		self.content.blockSignals(True)
		self.content.selectAll()
		self.content.blockSignals(False)
		if not blockSignals:
			self.onChanged()

	def clearSelection(self, whateverArgumentTestThis=None, blockSignals=False):
		self._debug('')
		if whateverArgumentTestThis is not None:
			whateverArgumentTestThis # breakpoint
		if not self.content.selectedIndexes():
			# 2.3.7 Maybe fixed double load error (when clearing seqlist in shotpage)
			return
		self.content.clearSelection(blockSignals=True)
		if not blockSignals:
			self.onChanged()

	def applyBoxSettings(self, setGuiOptions=False): # Box_SeqList
		self.appPrefs_boxGetState()
##		settings = self._appPrefsPassToBox
##		if settings.get('selected'):
##			self.content.selectEntListShit(settings['selected'])
##		elif self.content.selectedEntities():
##			self.content.clearSelection()

	def appPrefs_boxApplyState(self, settings=None, setGuiOptions=True): # Box_SeqList
		settings = settings or self._appPrefsPassToBox
		if not settings:
			settings['step'] = 'all'
			settings['order_by'] = 'name'
		#if settings['order_by']=='status':
		#	self.load('status', '')
		#else:
		#self.load(settings['order_by', '')
		#
		#self.load(step=settings.get('step'),
		#          order_by=settings.get('order_by'))
		#

		self.gui.bottomButtons.setSortButton(settings['order_by'])
		self.gui.bottomButtons.button_step.setText(settings['step'].capitalize())

		#self.content.step = step
		#self.content.order_by = order_by
		self.content.load(None, settings['step'], settings['order_by'])

##		self.loadBox(settings['step'], settings['order_by'])

		if settings.get('selected'):
			self.content.selectEntListShit(settings['selected'])
		elif self.content.selectedEntities():
			self.content.clearSelection()
##		if setGuiOptions:
##			self.loadBox(settings['step'], settings['order_by'])
##			#self.gui.bottomButtons.setSortButton(settings['order_by'])

	def load(self):
		qshot.RAISE_HELL('load')

	def changeLoadPref(self, key, value):
		self._appPrefsPassToBox[key] = value
		self.appPrefs_boxApplyState()

##	def loadBox(self, order_by, step):
##		self._debug('')
##		self.content.step = step
##		self.content.order_by = order_by
##		self.gui.bottomButtons.setSortButton(order_by)
####		if order_by=='step':
####			#self.gui.bottomButtons.button_step.setText(value.capitalize())
####			self.content.step = value
####		else:
####			self.gui.bottomButtons.setSortButton(value)
####			#if value=='production_order':
####			#	self.gui['bottomButtons'].button_sort.setText('Prod')
####			#else:
####			#	self.gui['bottomButtons'].button_sort.setText(value.capitalize())
####			self.content.order_by = value
##		self.content.load(sequences=None, step='anim', order_by='status')

	def appPrefs_boxGetState(self):
		"""Saves the selected step (in the bottom combo) and sorting.
		Saving/restoring selected list items is handled by SeqListWidget."""
		values = {
		    'selected': [x['id'] for x in self.content.selectedEntities()],
		    'step': self.content.step,
		    'order_by': self.content.order_by
		}
		return values

	def qsettings(self, values=False):
		return None

	def boxSettings(self): # rename
		return None

	def saveBoxSettings(self, caller=''): # Box2
		return None


class SeqListButtons(QtGui.QWidget):
	def __init__(self, parent, step, order_by, config_page):
		super(SeqListButtons, self).__init__(parent)
		self.setObjectName(parent.objectName()+'/SeqListButtons')
		self.DADDY = parent
		self.config_page = config_page

		self.setContentsMargins(0,0,0,0)
		self.buttonLayout = QtGui.QHBoxLayout(self)
		self.buttonLayout.setMargin(0)
		self.buttonLayout.setSpacing(0)

		self.button_selectAll = self._makeButton('Select All', 60,
		                                         lambda *x: self.DADDY.selectAll(),
		                                         tip='Select all sequences in list',
		                                         objectName=self.objectName()+'/selectAllButton')

		self.button_clear = self._makeButton('Clear', 35,
		                                     lambda *x: self.DADDY.clearSelection(),
		                                     'Clear list selection',
		                                     objectName=self.objectName()+'/clearSelevctionButton')

		self.buttonLayout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
		                                            QtGui.QSizePolicy.Minimum))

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
	entitylist_selectionChanged = QtCore.pyqtSignal(list)

	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.SeqListWidget')

	def __init__(self, parent,
	             config_page = None,
##	             step = 'all',
##	             order_by = 'name',
	             height = None):
		assert parent is not None
		self._debug('INIT SeqListWidget')
		super(SeqListWidget, self).__init__(parent)
		self.DICT = self.__dict__
##		self.step = step or ''
##		self.order_by = order_by or ''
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

##		self.load(step=step, order_by=order_by)

##    def selectedNames(self):
##		self.__debug('')
##        return map(x['code'], self.selectedItems())

	def selectedEntities(self):
		self._debug2('')
		entities = [x.DATA for x in self.selectedItems()]
		for i, e in enumerate(entities):
			entry = e.copy()
			for k, v in entry.items():
				if hasattr(v, '_ID'):
					entry[k] = v['_ID']
			entities[i] = entry
		return entities

	def selectionChanged(self, *x):
		self._debug('')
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
		self._debug('mouseReleaseEvent - emit entitylist_selectionChanged')
		super(SeqListWidget, self).mouseReleaseEvent(event)
		slected = self.selectedEntities()
		self.entitylist_selectionChanged.emit(slected)

	def clearSelection(self, blockSignals=False):
		self._debug('')
		self.blockSignals(True) # emit afterwards, if blockSIgnals is False
		self.setCurrentIndex(self.rootIndex())
		self.blockSignals(False)
		if not blockSignals:
			self.entitylist_selectionChanged.emit([])

	def fetchSequences(self, step='', order_by='', show_omit=False):
		self._debug('call reader.get_seqnames()')
		if not self.config_page.get('projectname')\
		   and not self.config_page.get('project'):
			self.sequences = []
			return []
		step = step.lower() or self.step
		order_by = order_by.lower() or self.order_by
		self.sequences = qr.get_seqnames(self.config_page['project'],
		                                 task_status = step,
		                                 order_by = order_by,
		                                 show_omit = show_omit,
		                                 caller='SeqListWidget.fetch')

		if order_by in ('code','','name'):
			nicesort = h.natural_sort([x['code'] for x in self.sequences])
			seqs = dict((q['code'], q) for q in self.sequences)
			self.sequences = [seqs[q] for q in nicesort]
		return self.sequences

	def load(self, sequences, step, order_by):
		self._debug('load 1')
		import qshot.config2.gui as guiconfig3 # circular import
		c = guiconfig3.colors.task_status

		self.step = step
		self.order_by = order_by

		sequences = sequences or self.fetchSequences(step, order_by)
		self._previousSelection = self.selectedEntities()

		self._debug("Load %i seqs, step='%s', order_by='%s'" % (len(sequences), step, order_by))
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

			if seq['title']:
				text = ('%s - %s' % (seq['code'], seq['title']))
			else:
				text = seq['code']
			##if order_by=='production_order':
			##	text += (' - %s' % (seq['production_order'] or 0))
			self.item(i).setText(text)

		# remember EntityList selection hack 38k39x
		if self._previousSelection:
			self.selectEntListShit(self._previousSelection)
		self.blockSignals(False)
		self._debug('load 3 done')


	def selectEntListShit(self, sequences, blockSignals=True, saveSelection=True):
		self._debug('')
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
##            print text in sequences, text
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
		self._debug('')
		self.fetchSequences(show_omit=show_omit)
		self.clear()
		self.load(self.sequences)
		#self.clearSelection()

	def contextMenuEvent(self, event):
		self._debug('')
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
		if qshot._QT5:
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
		           % (qshot.PYTHON, qshot.ROOT, self.config_page['projectname']))
		import os
		os.system(command)
		self.reload()



##if __name__ == '__main__':
##	app = QtGui.QApplication([])
##	widget = SeqListWidget(None, config_page={'projectname': 'elias',
##	                                          'page_type':'Sequence'})
##	widget.show()
##	app.exec_()


if __name__ == '__main__':
	import qshot.entities.shot.page.shot_sidebar as shot_sidebar
	import qshot.gui.pages.sidebar as sidebar
	from qshot import sdict
	conf = sdict(**{'projectname': 'solan2',
	                'project': {'code':'solan2','id':408,
	                            'technique':'Stop Motion'},
	                'name':'solan2',
	                'page_type':'Shot'})
	sidebar._demo(shot_sidebar.SideBar, conf)