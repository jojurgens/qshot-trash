import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.lib.helpers as h
import qshot.icons2 as qicons2
import qshot.gui.pages.sidebar as sidebar
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
import qshot.config_tasks as config_tasks
import qshot.config_tasks as config_tasks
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
##		if step == 'all' and self.config_page['projectname'] == 'solan2':
##			step = 'shoot'

##		self._solan3hack = settings.get('solan3hack')
####		self._solan3hack = False
##		if self.config_page['projectname']=='solan3' and not self._solan3hack:
##			step = 'shoot'
##		else:
##			step = settings.get('step', step)

		self.content = SeqListWidget(self,
	                                 config_page=self.config_page,
		                             select = settings.get('selected'),
		                             order_by = settings.get('order_by'),
		                             step = step)
		self.content.entitylist_selectionChanged.connect(self.onChanged)
		self.content._previousSelection = settings.get('selected')

		gui = self.gui
		gui['mainLayout'] = self.mainLayout
		self.mainLayout.addWidget(self.content)
		self.mainLayout.setSpacing(0)
		self.mainLayout.setContentsMargins(9,9,9,0) # ltrb

		gui['buttonLayout'] = QtGui.QHBoxLayout()
		gui['buttonLayout'].setMargin(0)
		self.mainLayout.addLayout(gui['buttonLayout'])

		gui['button_selectAll'] = self._makeButton('Select All', 60,
		                                           lambda *x: self.select_all(),
		                                           tip='Select all sequences in list')

		gui['button_clear'] = self._makeButton('Clear', 35,
		                                       lambda *x: self.clear_selection(),
		                                       'Clear list selection')

##		self._buildSelectionButton()
		gui['buttonLayout'].addItem(
		    QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum))

		self._buildStepButton(step)
		order_by = settings.get('order_by', 'name') or 'name'
		self._buildSortButton(order_by)

		gui['button_resize'] = SplitterWidget(self, self.objectName()+'/resizeButton')
		self.mainLayout.addWidget(self.gui['button_resize'])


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
		butt = self._makeButton(step.capitalize(), 65, None,
		                        'Set what statuses to show')
		steps = [x['name'] for x in config_tasks.get_steps3('Shot', self.config_page['projectname'])
		         if x['name'] not in ('Animatic','Editorial','Denoise','Textless')]
		#default_step = 'shoot' if self.config_page['project']['technique']=='Stop Motion' else 'all'

		menu = QtGui.QMenu(self)
		qth.makeAction(menu, 'All', lambda *x: self.load('step', 'all'))
		menu.addSeparator()
		for st in steps:
			stepConfig = STEPS3.Shot.get(st.lower())
			stepIcon = stepConfig.icon if stepConfig else None
			qth.makeAction(menu, st,
		                   lambda x, stp=st: self.load('step', stp.lower()),
		                   stepIcon)
		butt.setMenu(menu)
		butt.setIcon(qicons2.qshot.sg_task.QIcon)
		self.gui['button_step'] = butt


	def _buildSortButton(self, order_by):
		butt = self._makeButton(order_by.capitalize(),
		                                           70, None,
		                                           'Order list by name or status')
		menu = QtGui.QMenu(self)
		qth.makeAction(menu, 'Name',
		               lambda *x: self.load('order_by', 'name'),
		               qicons2.actions.sort_az)
		qth.makeAction(menu, 'Status',
		               lambda *x: self.load('order_by', 'status'),
		               qicons2.actions.sort_az)

		#if self.config_page['projectname'] == 'kutoppen': # dbconfig
		qth.makeAction(menu, 'Production Order',
	                   lambda *x: self.load('order_by', 'production_order'),
	                   qicons2.actions.sort_az)

		butt.setMenu(menu)
		butt.setIcon(qicons2.actions.sort_az.QIcon)
		self.gui['button_sort'] = butt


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
			if value=='production_order':
				self.gui['button_sort'].setText('Prod')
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
		    'solan3hack': True,
		    'order_by': self.content.order_by or 'name'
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
		assert parent is not None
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
		if not self.config_page.get('projectname')\
		   and not self.config_page.get('project'):
			self.sequences = []
			return []
		step = step.lower() or self.step
		order_by = order_by.lower() or self.order_by
		self.sequences = qr.get_seqnames(self.config_page['projectname'],
		                                 task_status = step,
		                                 order_by = order_by,
		                                 show_omit = show_omit,
		                                 caller='SeqListWidget.fetch')

		if order_by == 'production_order':
			self.sequences.reverse()
		elif order_by in ('code','','name'):
			nicesort = h.natural_sort([x['code'] for x in self.sequences])
			seqs = dict((q['code'], q) for q in self.sequences)
			self.sequences = [seqs[q] for q in nicesort]
		return self.sequences


	def load(self, sequences=None, step='', order_by=''):
		c = config_tasks.STATUS_COLORS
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

			color = config_tasks.get_status_color(status, self.config_page['projectname'])
			item.setForeground(QtGui.QColor(*color))

			if c['show_status_icons'] and status:
				item.setIcon(config_tasks.STATUSES.get(status).icon.QIcon)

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



##if __name__=='__main__':
##	app = QtGui.QApplication([])
##	widget = SeqListWidget(None, config_page={'projectname': 'elias',
##	                                          'page_type':'Sequence'})
##	widget.show()
##	app.exec_()


if __name__ == '__main__':
	import qshot.entities.shot.page.shot_sidebar as shot_sidebar
	import qshot.gui.pages.sidebar as sidebar
	sidebar._demo(shot_sidebar.SideBar,{'projectname': 'solan2',
	                                    'project': {'code':'solan2','id':408,
	                                                'technique':'Stop Motion'},
	                                    'name':'solan2',
	                                    'page_type':'Shot'})
##	sidebar.SideBar, {'projectname': 'solan2',
##	                                'project': {'code':'solan2','id':408},
##	                                'name':'solan2',
##	                                'page_type':'Shot'})