<<<<<<< HEAD
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.lib.helpers as h
import qshot.loggers as loggers
import qshot.icons2 as qicons2
import qshot.gui.pages.sidebar as sidebar
import qshot.gui.pages.sidebar_box2 as sidebar_box2
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
import qshot.reader2 as qr
import qshot.gui.widgets as widgets
from qshot.qt.widgets.splitterWidget import SplitterWidget
from qshot.qt.widgets.misc import FlatHoverButt
from qshot.config_tasks import STEPS3


class Gui(object):
	def __getitem__(self, key):
		return self.__dict__[key]
	def __setitem__(self, key, value):
		self.__dict__[key] = value


# TODO 2015-06-03
# - Standalone doesnt save sequence selction *would be useful for testing)
# - SeqLsit box is only that doesnt use standard applyStating to restore state
class Box_SeqList(sidebar_box2.Box2):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.Box_SeqList')
	_boxType = 'entityList'
	_fistFuck = False

	def __init__(self, parent, name, config_page, **swallow):
		self._debug2('')
		self.gui = Gui()
		super(Box_SeqList, self).__init__(parent, name, config_page)


	def build(self):
		self._debug2('')
		super(Box_SeqList, self).build()

		settings = self.boxSettings()
		step = settings.get('step', 'all')
		if step == 'all' and self.config_page['projectname'] == 'solan2':
			step = 'shoot'
		order_by = settings.get('order_by', 'name')

		self.content = SeqListWidget(self,
		                             config_page=self.config_page,
		                             order_by = order_by,
		                             step = step)
		self.content.entitylist_selectionChanged.connect(self.onChanged)
		self.content._previousSelection = settings.get('selected')

		gui = self.gui

		if self.mainLayout is not None:
			gui['mainLayout'] = self.mainLayout
			gui['mainLayout'].addWidget(self.content)
			gui['mainLayout'].setSpacing(0)
			gui['mainLayout'].setContentsMargins(9,9,9,0) # ltrb

		gui['bottomButtons'] = BootomButtonsBababab(self, step, order_by)
		gui['mainLayout'].addWidget(gui['bottomButtons'])

		gui['button_resize'] = SplitterWidget(self, self.objectName()+'/resizeButton')
		gui['mainLayout'].addWidget(self.gui['button_resize'])

		self._buildDebugBar()


	# --------------------------------------------------------------------------
	def __load(): pass

	def load(self, key, value):
		self._debug('')
		if key=='step':
			self.gui.bottomButtons.button_step.setText(value.capitalize())
			self.content.step = value
		else:
			self.gui.bottomButtons.button_sort.setText(value.capitalize())
			self.content.order_by = value
		self.content.load()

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

	def getBoxFilters(self):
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


	def applyBoxSettings(self): # Box_SeqList
		settings = self.boxSettings()
		if settings.get('selected'):
			self.content.selectEntListShit(settings['selected'])
		elif self.content.selectedEntities():
			self.content.clearSelection()


class BootomButtonsBababab(QtGui.QWidget):
	def __init__(self, parent, step, order_by):
		super(BootomButtonsBababab, self).__init__(parent)
		self.DADDY = parent
		self.setContentsMargins(0,0,0,0)
		self.buttonLayout = QtGui.QHBoxLayout(self)
		self.buttonLayout.setMargin(0)
		self.buttonLayout.setSpacing(0)

		self.button_selectAll = self._makeButton('Select All', 60,
		                                         lambda *x: self.DADDY.selectAll(),
		                                         tip='Select all sequences in list')

		self.button_clear = self._makeButton('Clear', 35,
		                                     lambda *x: self.DADDY.clearSelection(),
		                                     'Clear list selection')

		self.buttonLayout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum))

		self.button_step = self._buildStepButton(step)
		self.buttonLayout.addWidget(self.button_step)

		self.button_sort = self._buildSortButton(order_by)
		self.buttonLayout.addWidget(self.button_step)


	def _buildStepButton(self, step):
		#self._debug2('')
		butt = self._makeButton(step.capitalize(), 55, None,
		                        'Set what statuses to show')
		menu = QtGui.QMenu(self)
		steps = ('Layout','Block','Anim','Sim','Focus',
		         'Light','Render', 'Vfx','Comp') # haha, hack bitch
		if self.DADDY.config_page['projectname'] == 'solan2':
			steps = ('Xsheet','Shoot','Cleanup','Vfx','Comp')
			qth.makeAction(menu, 'All', lambda *x: self.DADDY.load('step', 'shoot'))
		else:
			qth.makeAction(menu, 'All', lambda *x: self.DADDY.load('step', 'all'))
		menu.addSeparator()
		for st in steps:
			qth.makeAction(menu, st,
			               lambda x, step=st: self.DADDY.load('step', step.lower()),
			               STEPS3.Shot.get(st.lower()).icon)
		butt.setMenu(menu)
		return butt
##        self.button_step.setIcon(qicons2.qshot.sg_task.QIcon)


	def _buildSortButton(self, order_by):
		#self._debug2('')
		butt = self._makeButton(order_by.capitalize(), 55, None,
		                        'Order list by name or status')
		menu = QtGui.QMenu(self)
		qth.makeAction(menu, 'Name',
		               lambda *x: self.DADDY.load('order_by', 'name'),
		               qicons2.actions.sort_az)
		qth.makeAction(menu, 'Status',
		               lambda *x: self.DADDY.load('order_by', 'status'),
		               qicons2.actions.sort_az)
		butt.setMenu(menu)
		return butt
##        self.button_sort.setIcon(qicons2.actions.sort_az.QIcon)


	def _makeButton(self, label, width, callback, tip=''):
		#self._debug2('')
		stylesheet = """QPushButton {color: rgb(180,180,180);}
	                    QPushButton::hover {color: orange;}"""
		butt = FlatHoverButt(label, width=width)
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
	             step = 'all',
	             order_by = 'name',
	             height = None):
		self._debug('INIT SeqListWidget')
		super(SeqListWidget, self).__init__(parent)
		self.DICT = self.__dict__
		self.step = step or ''
		self.order_by = order_by or ''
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

		self.load(step=step, order_by=order_by)


##    def selectedNames(self):
##		self.__debug('')
##        return map(x['code'], self.selectedItems())

	def selectedEntities(self, allData=True):
		self._debug2('')
		if allData:
			return [x.DATA for x in self.selectedItems()]
		else:
			slected = []
			for x in self.selectedItems():
				slected.append({
				    'entity_type': self.config_page['page_type'],
				    'code': x.DATA['code'],
				    'id': x.DATA['id']})
			return slected
	selected_entities = selectedEntities


	def selectionChanged(self, *x):
		self._debug('')
		mouse_state = QtGui.QApplication.instance().mouseButtons()
		super(SeqListWidget, self).selectionChanged(*x)
		if mouse_state==Qt.LeftButton:
			# user is probably drag selecting, so dont emit anything
##            super(SeqListWidget, self).selectionChanged(*x)
			return
		slected = self.selectedEntities(False)
		self.entitylist_selectionChanged.emit([x['code'] for x in slected])


	def mouseReleaseEvent(self, event):
		'''Fired when selection is changed. We use ``mouseReleaseEvent`` instead
		of ``selectionChanged`` to avoid firing while the user is drag selecting
		multiple rows.'''
		self._debug('mouseReleaseEvent - emit entitylist_selectionChanged')
		super(SeqListWidget, self).mouseReleaseEvent(event)
##        self.selectionChanged()
		slected = self.selectedEntities(False)

##        # goddamn double load if SELECT ALL true and then we click
##        slected_names = [x['code'] for x in slected]
##        if self._previousEmit != slected_names: # self._previousEmit, [x['id'] for x in slected]
		self.entitylist_selectionChanged.emit(slected)
####        print 'mouseReleaseEvent', self._previousEmit, slected_names
##        self._previousEmit = slected_names

	def clearSelection(self, blockSignals=False):
		self._debug('')
		self.blockSignals(True) # emit afterwards, if blockSIgnals is False
		self.setCurrentIndex(self.rootIndex())
		self.blockSignals(False)
		if not blockSignals:
			self.entitylist_selectionChanged.emit([])


	def fill(self, sequences):
		if 'qshot-dev' in __file__:
			raise DeprecationWarning('SeqList.fill() has been deprecated') # breakpoint
		#self.load(sequences)


	def fetchSequences(self, step='', order_by='', show_omit=False):
		self._debug('call reader.get_seqnames()')
		step = step.lower() or self.step
		order_by = order_by.lower() or self.order_by
		self.sequences = qr.get_seqnames(self.config_page['projectname'],
		                                 task_status = step,
		                                 order_by = order_by,
		                                 show_omit = show_omit,
		                                 caller='SeqListWidget.fetch')

		nicesort = h.natural_sort([x['code'] for x in self.sequences])
		seqs = dict((q['code'], q) for q in self.sequences)
		self.sequences = [seqs[q] for q in nicesort]
		return self.sequences


	def load(self, sequences=None, step='', order_by=''):
		self._debug('load 1')
		import qshot.config_tasks as cnf
		c = cnf.STATUS_COLORS
		step = step or self.step
		order_by = order_by or self.order_by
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

			color = cnf.get_status_color(status, self.config_page['projectname'])
			item.setForeground(QtGui.QColor(*color))

			if c['show_status_icons'] and status:
				item.setIcon(cnf.STATUSES.get(status).icon.QIcon)

			self.items.append(item)

			if seq['title']:
				self.item(i).setText('%s - %s' % (seq['code'], seq['title']))
			else:
				self.item(i).setText(seq['code'])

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
			# top = self.indexAt(self.rect().topLeft()).row()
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
		# this sucks
		verticalScrollBar = self.verticalScrollBar()
		minimum = verticalScrollBar.minimum()
		maximum = verticalScrollBar.maximum()
		value = verticalScrollBar.value()

		if value >= maximum and event.delta()==-120:
			self._debug2('')
			return
		super(SeqListWidget, self).wheelEvent(event)

	def refreshSeqStatuses(self):
		#from qshot import Path
		#bat = Path().tempfile(suffix='_qshot.bat')
		command = (r'%s %s/sql/_maintenance/set_seq_tasks.py %s' \
		           % (qshot.PYTHON, qshot.ROOT, self.config_page['projectname']))
		import os
		os.system(command)
		self.reload()



if __name__ == '__main__':
	import qshot.entities.shot.page.shot_sidebar as shot_sidebar
	import qshot.gui.pages.sidebar as sidebar
	sidebar._demo(shot_sidebar.SideBar,{'projectname': 'solan2',
	                                    'project': {'code':'solan2','id':408},
	                                    'name':'solan2',
	                                    'page_type':'Shot'})
##    sidebar.SideBar, {'projectname': 'solan2',
##                                    'project': {'code':'solan2','id':408},
##                                    'name':'solan2',
##                                    'page_type':'Shot'})
=======
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.lib.helpers as h
import qshot.icons2 as qicons2
import qshot.gui.pages.sidebar as sidebar
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
import qshot.reader2 as qr
from qshot.qt.widgets.splitterWidget import SplitterWidget
from qshot.config_tasks import STEPS3

import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)
import qshot.gui.widgets as widgets


class Gui(object):
	def __getitem__(self, key):
		return self.__dict__[key]
	def __setitem__(self, key, value):
		self.__dict__[key] = value


class Box_SeqList(sidebar.Box):
	__debug = loggers.register_logger(_LOGNAME+'.Box_SeqList').debug

	def __init__(self, *args, **kwargs):
		self._built = False
		self.gui = Gui()
		super(Box_SeqList, self).__init__(*args, **kwargs)

	def build(self):
		self.__debug('')
		super(Box_SeqList, self).build()

		settings = self.Xsettings()
		step = settings.get('step')
		if not step:
			step = 'all'
		if step == 'all' and self.config_page['projectname'] == 'solan2':
			step = 'shoot'

		self.content = SeqListWidget(self,
	                                 config_page=self.config_page,
		                             select = settings.get('selected'),
		                             order_by = settings.get('order_by'),
		                             step = step)
		self.content.entitylist_selectionChanged.connect(self.onChanged)
		self.content._previousSelection = settings.get('selected')

		gui = self.gui
		gui['mainLayout'] = self.mainLayout
		gui['mainLayout'].addWidget(self.content)
		gui['mainLayout'].setSpacing(0)
		gui['mainLayout'].setContentsMargins(9,9,9,0) # ltrb

		gui['buttonLayout'] = QtGui.QHBoxLayout()
		gui['buttonLayout'].setMargin(0)
		gui['mainLayout'].addLayout(gui['buttonLayout'])

		gui['button_selectAll'] = self._makeButton('Select All', 60,
		                                           lambda *x: self.select_all(),
		                                           tip='Select all sequences in list')

		gui['button_clear'] = self._makeButton('Clear', 35,
		                                       lambda *x: self.clear_selection(),
		                                       'Clear list selection')

		gui['buttonLayout'].addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum))

		self._buildStepButton(settings.get('step', step))
		self._buildSortButton(settings.get('order_by', 'name'))

		gui['button_resize'] = SplitterWidget(self, self.objectName()+'/resizeButton')
		gui['mainLayout'].addWidget(self.gui['button_resize'])


	def _buildStepButton(self, step):
		self.gui['button_step'] = self._makeButton(step.capitalize(), 55, None,
		                                           'Set what statuses to show')
		menu = QtGui.QMenu(self)
		steps = ('Layout','Block','Anim','Sim','Focus',
		         'Light','Render', 'Vfx','Comp')
		if self.config_page['projectname'] == 'solan2':
			steps = ('Xsheet','Shoot','Cleanup','Vfx','Comp')
			qth.makeAction(menu, 'All', lambda *x: self.load('step', 'shoot'))
		else:
			qth.makeAction(menu, 'All', lambda *x: self.load('step', 'all'))
		menu.addSeparator()
		for st in steps:
			qth.makeAction(menu, st,
		                   lambda x, step=st: self.load('step', step.lower()),
		                   STEPS3.Shot.get(st.lower()).icon)
		self.gui['button_step'].setMenu(menu)
##		self.gui['button_step'].setIcon(qicons2.qshot.sg_task.QIcon)


	def _buildSortButton(self, order_by):
		self.gui['button_sort'] = self._makeButton(order_by.capitalize(), 55, None,
		                                    'Order list by name or status')
		menu = QtGui.QMenu(self)
		qth.makeAction(menu, 'Name',
		               lambda *x: self.load('order_by', 'name'),
		               qicons2.actions.sort_az)
		qth.makeAction(menu, 'Status',
		               lambda *x: self.load('order_by', 'status'),
		               qicons2.actions.sort_az)
		self.gui['button_sort'].setMenu(menu)
##		self.gui['button_sort'].setIcon(qicons2.actions.sort_az.QIcon)


	def _makeButton(self, label, width, callback, tip=''):
		stylesheet = """QPushButton {color: rgb(180,180,180);}
	                    QPushButton::hover {color: orange;}"""
		butt = widgets.FlatHoverButt(label, width=width)
		butt.setStyleSheet(stylesheet)
		if callback:
			butt.clicked.connect(callback)
		if tip:
			butt.setToolTip(tip)
			butt.setStatusTip(tip)
		self.gui['buttonLayout'].addWidget(butt)
		return butt

	# --------------------------------------------------------------------------
	def __load(): pass

	def load(self, key, value):
		if key=='step':
			self.gui['button_step'].setText(value.capitalize())
			self.content.step = value
		else:
			self.gui['button_sort'].setText(value.capitalize())
			self.content.order_by = value
		self.content.load()

	def __get_set(): pass

	def set_value(self, seqs, blockSignals=True):
		self.__debug('')
		self.content.select_items(seqs, blockSignals)

	def get_sequences(self):
		self.__debug('')
		return self.content.sequences

	def select_all(self, blockSignals=False):
		self.__debug('')
		self.content.blockSignals(True)
		self.content.selectAll()
		self.content.blockSignals(False)
		if not blockSignals:
			self.onChanged()

	def clear_selection(self, whateverArgumentTestThis=None, blockSignals=False):
		self.__debug('')
		if whateverArgumentTestThis is not None:
			whateverArgumentTestThis # breakpoint
		if not self.content.selectedIndexes():
			# 2.3.7 Maybe fixed double load error (when clearing seqlist in shotpage)
			return
		self.content.clearSelection(blockSignals=True)
		if not blockSignals:
			self.onChanged()

	def __misc(): pass


	def has_filters(self):
		return len(self.content.selectedItems())>0


	def saveSettings(self):
		"""Saves the selected step (in the bottom combo) and sorting.
		Saving/restoring selected list items is handled by SeqListWidget."""
		values = {
		    'selected': [x['id'] for x in self.content.selectedEntities()],
		    'step': self.content.step,
		    'order_by': self.content.order_by
		}
		super(Box_SeqList, self).saveSettings(values)

	def save_settings(self):
		self.saveSettings() # breakpoint

	def applySettings(self):
		# does nothing, that shit is all done by build() when building SeqListWidget
		pass



class SeqListWidget(QtGui.QListWidget):
	entitylist_selectionChanged = QtCore.pyqtSignal(list)
	__debug = qshot.loggers.register_logger(_LOGNAME+'.SeqListWidget').debug

	def __init__(self, parent,
	             config_page = None,
	             step = 'all',
	             order_by = 'name',
	             select = None,
	             height = None):
		self.__debug('')
		super(SeqListWidget, self).__init__(parent)
		self.DICT = self.__dict__
		self.step = step or ''
		self.order_by = order_by or ''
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

		self.load(step=step, order_by=order_by)
		if select:
			self.select(select)


##	def selectedNames(self):
##		self.__debug('')
##		return map(x['code'], self.selectedItems())

	def selectedEntities(self, allData=True):
		self.__debug('')
		if allData:
			return [x.DATA for x in self.selectedItems()]
		else:
			slected = []
			for x in self.selectedItems():
				slected.append({
				    'entity_type': self.config_page['page_type'],
				    'code': x.DATA['code'],
				    'id': x.DATA['id']})
			return slected
	selected_entities = selectedEntities


	def selectionChanged(self, *x):
		mouse_state = QtGui.QApplication.instance().mouseButtons()
		super(SeqListWidget, self).selectionChanged(*x)
		if mouse_state==Qt.LeftButton:
			# user is probably drag selecting, so dont emit anything
##			super(SeqListWidget, self).selectionChanged(*x)
			return
		slected = self.selectedEntities(False)
		self.entitylist_selectionChanged.emit([x['code'] for x in slected])


	def mouseReleaseEvent(self, event):
		'''Fired when selection is changed. We use ``mouseReleaseEvent`` instead
		of ``selectionChanged`` to avoid firing while the user is drag selecting
		multiple rows.'''
		self.__debug('mouseReleaseEvent - emit entitylist_selectionChanged')
		super(SeqListWidget, self).mouseReleaseEvent(event)
##		self.selectionChanged()
		slected = self.selectedEntities(False)

##		# goddamn double load if SELECT ALL true and then we click
##		slected_names = [x['code'] for x in slected]
##		if self._previousEmit != slected_names: # self._previousEmit, [x['id'] for x in slected]
		self.entitylist_selectionChanged.emit(slected)
####		print 'mouseReleaseEvent', self._previousEmit, slected_names
##		self._previousEmit = slected_names

	def clearSelection(self, blockSignals=False):
		self.__debug('')
		self.blockSignals(True) # emit afterwards, if blockSIgnals is False
		self.setCurrentIndex(self.rootIndex())
		self.blockSignals(False)
		if not blockSignals:
			self.entitylist_selectionChanged.emit([])

	def clear_selection(self, blockSignals=False):
		self.clearSelection(blockSignals) # breakpoint


	def fill(self, sequences):
		print 'SeqList.fill() has been deprecated' # breakpoint
		#self.load(sequences)


	def fetchSequences(self, step='', order_by='', show_omit=False):
		step = step.lower() or self.step
		order_by = order_by.lower() or self.order_by
		self.sequences = qr.get_seqnames(self.config_page['projectname'],
		                                 task_status = step,
		                                 order_by = order_by,
		                                 show_omit = show_omit,
		                                 caller='SeqListWidget.fetch')

		nicesort = h.natural_sort([x['code'] for x in self.sequences])
		seqs = dict((q['code'], q) for q in self.sequences)
		self.sequences = [seqs[q] for q in nicesort]
		return self.sequences


	def load(self, sequences=None, step='', order_by=''):
		import qshot.config_tasks as cnf
		c = cnf.STATUS_COLORS
		step = step or self.step
		order_by = order_by or self.order_by
		sequences = sequences or self.fetchSequences(step, order_by)
		self._previousSelection = self.selectedEntities()

		self.__debug('')
		self.blockSignals(True)
		self.clear()
		self.items = []
		for i, seq in enumerate(sequences):
			item = QtGui.QListWidgetItem(self)
			item.DATA = seq
			status = seq.get('status')

			color = cnf.get_status_color(status, self.config_page['projectname'])
			item.setForeground(QtGui.QColor(*color))

			if c['show_status_icons'] and status:
				item.setIcon(cnf.STATUSES.get(status).icon.QIcon)

			self.items.append(item)

			if seq['title']:
				self.item(i).setText('%s - %s' % (seq['code'], seq['title']))
			else:
				self.item(i).setText(seq['code'])

		# remember EntityList selection hack 38k39x
		if self._previousSelection:
			self.select(self._previousSelection)
		self.blockSignals(False)


	def select_items(self, seqnames, blockSignals=True):
		self.__debug('')
		if blockSignals:
			self.blockSignals(True)
		if isinstance(seqnames[0], dict):
			seqnames = [q['code'] for q in seqnames]
		elif seqnames and isinstance(seqnames[0], (int,long)):
			seqs_by_id = dict((q['id'],q) for q in self.sequences)
			codes = []
			for seq_id in seqnames:
				if seq_id in seqs_by_id:
					codes.append(seqs_by_id[seq_id]['code'])
			seqnames = codes
		seqnames = map(unicode, seqnames)
		items = []
		for item in self.items:
			text = unicode(item.text()).split(' ')[0]
			item.setSelected(text in seqnames)
			if text in seqnames:
				items.append(item)
		if not seqnames or seqnames==['']:
			self.clear_selection()
		elif items:
			self.scrollToItem(items[0])
		self.blockSignals(False)


	def select(self, sequences, blockSignals=True, saveSelection=True):
		self.__debug('')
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
##			print text in sequences, text
			item.setSelected(text in sequences)
			if text in sequences:
				items.append(item)

		if not sequences or sequences==['']:
			self.clear_selection()
		elif items:
			# todo: dont scroll if already visible
			# top = self.indexAt(self.rect().topLeft()).row()
			self.scrollToItem(items[0])

		self.blockSignals(False)

	def reload(self, show_omit=False):
		self.fetchSequences(show_omit=show_omit)
		self.clear()
		self.load(self.sequences)
		#self.clearSelection()

	def contextMenuEvent(self, event):
		menu = QtGui.QMenu(self)
		qth.makeAction(menu, "Reload", lambda *x: self.reload())
		qth.makeAction(menu, "Show Omitted", lambda *x: self.reload(show_omit=True))
		qth.makeAction(menu, "Refresh Statuses",
		               lambda *x: self.refreshSeqStatuses())
		menu.exec_(event.globalPos())

	def wheelEvent(self, event):
		'''Cancel scrolling when user reaches end of list, to avoid scrolling parent page'''
		# this sucks
		verticalScrollBar = self.verticalScrollBar()
		minimum = verticalScrollBar.minimum()
		maximum = verticalScrollBar.maximum()
		value = verticalScrollBar.value()

		if value >= maximum and event.delta()==-120:
			return
		super(SeqListWidget, self).wheelEvent(event)

	def refreshSeqStatuses(self):
		#from qshot import Path
		#bat = Path().tempfile(suffix='_qshot.bat')
		command = (r'%s %s/sql/_maintenance/set_seq_tasks.py %s' \
		           % (qshot.PYTHON, qshot.ROOT, self.config_page['projectname']))
		import os
		os.system(command)
		self.reload()



if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = SeqListWidget(None, config_page={'projectname': 'elias',
	                                          'page_type':'Sequence'})
	widget.show()
	app.exec_()


if __name__ == '__main__':
	import qshot.entities.shot.page.shot_sidebar as shot_sidebar
	import qshot.gui.pages.sidebar as sidebar
	sidebar._demo(shot_sidebar.SideBar,{'projectname': 'solan2',
	                                    'project': {'code':'solan2','id':408},
	                                    'name':'solan2',
	                                    'page_type':'Shot'})
##	sidebar.SideBar, {'projectname': 'solan2',
##	                                'project': {'code':'solan2','id':408},
##	                                'name':'solan2',
##	                                'page_type':'Shot'})
>>>>>>> 2_3_3
