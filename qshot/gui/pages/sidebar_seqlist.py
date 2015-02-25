from qshot.entities.shot.page.shot_sidebar import *
_LOGNAME = loggers.get_logname(__file__)
import qshot.gui.widgets as widgets
from qshot.qt.widgets.splitterWidget import SplitterWidget



class EntityListWidget(QtGui.QListWidget):
	entitylist_selectionChanged = QtCore.pyqtSignal(list)
	__debug = qshot.loggers.register_logger(_LOGNAME+'.EntityListWidget').debug

	def __init__(self, parent, projectname='', height=None, config_page=None, **swallow):
		self.__debug('')
		super(EntityListWidget, self).__init__(parent)
		self.DICT = self.__dict__
		self.config_page = config_page
		CONFIG._set_tooltip(self, '0653 - EntityListWidget')

		if height:
			self.setMinimumSize(QtCore.QSize(0, height))
			self.setMaximumSize(QtCore.QSize(6666, height))
		self.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)

		self.setMouseTracking(True)

	def fill(self, items):
		pass

	def get_previously_selected(self):
		self.__debug('')
		# Remember EntityList selection hack @38k39x
		cnf = self.config_page
		qsettings = QtCore.QSettings(*qshot.__id__)
		previously_selected = qsettings.value('entitylist_selections', {})
		key = (cnf['project']['id'], cnf['page_type'])
		previously_selected = previously_selected.get(key)
		if previously_selected is not None:
			# @29393: Avoid auto selecting first sequence unless this is the FIRST time ever
			# that this page is shown
			self._shit_has_been_selected_hack = True
		return previously_selected

	def selectedNames(self):
		self.__debug('')
		return map(unicode, self.selectedItems())

	def selected_entities(self):
		self.__debug('')
		return [x.DATA for x in self.selectedItems()]

	def selectionChanged(self, *x):
		mouse_state = QtGui.QApplication.instance().mouseButtons()
		if mouse_state==Qt.LeftButton:
			# user is probably drag selecting, so shouldnt update nowm but deal w that later
			print 'Qt.LeftButton', Qt.LeftButton

		#self.setCurrentRow(self.selectedIndexes()[0].row())
		super(EntityListWidget, self).selectionChanged(*x)
		self.entitylist_selectionChanged.emit(self.selectedNames())

	def clear_selection(self, blockSignals=False):
		self.__debug('')
		self.blockSignals(blockSignals)
		self.setCurrentIndex(self.rootIndex())
		self.blockSignals(False)
		if not blockSignals:
			self.entitylist_selectionChanged.emit([])

	def mouseMoveEvent(self, event):
		item_under_mouse = self.itemAt(event.pos())
		if item_under_mouse:
			self.setStatusTip(item_under_mouse.text())
			self.setToolTip(item_under_mouse.text())
		super(EntityListWidget, self).mouseMoveEvent(event)

##	def mouseReleaseEvent(self, event):
##		'''Fired when selection is changed. We use ``mouseReleaseEvent`` instead
##		of ``selectionChanged`` to avoid firing while the user is drag selecting
##		multiple rows.'''
##		self.__debug('emit entitylist_selectionChanged')
##		super(EntityListWidget, self).mouseReleaseEvent(event)
##		self.entitylist_selectionChanged.emit(self.selectedNames())

	def wheelEvent(self, event):
		'''Cancel scrolling when user reaches end of list, to avoid scrolling parent page'''
		# this sucks
		verticalScrollBar = self.verticalScrollBar()
		minimum = verticalScrollBar.minimum()
		maximum = verticalScrollBar.maximum()
		value = verticalScrollBar.value()

		if value >= maximum and event.delta()==-120:
			return

		super(EntityListWidget, self).wheelEvent(event)


class Box_SeqList(sidebar.Box):
	__debug = loggers.register_logger(_LOGNAME+'.Box_SeqList').debug
	#signal_box2_is_dirty = QtCore.Signal(bool)
	def __init__(self, *args, **kwargs):
		super(Box_SeqList, self).__init__(*args, **kwargs)

	def build(self):
		self.__debug('')
		super(Box_SeqList, self).build()
		if NEW_THANHG:
			self.content = setupView(self)
		else:
			self.content = SeqListWidget(self, self._projectname,
			                             config_page=self.config_page, **self._kwargs)
			self.content.entitylist_selectionChanged.connect(self.onChanged)
##		self.content.signal_box2_is_dirty.connect(lambda x: self.signal_box2_is_dirty.emit(x))
		self.mainLayout.addWidget(self.content)
		self.mainLayout.setSpacing(0)
		self.mainLayout.setContentsMargins(9,9,9,0) # ltrb

		self.buttonLayout = QtGui.QHBoxLayout()
		self.buttonLayout.setMargin(0)
		self.mainLayout.addLayout(self.buttonLayout)

		self.button_selectAll = self._makeButton('Select All', 60,
		                                         lambda *x: self.select_all(),
		                                         tip='Select all sequences in list')

		self.button_clear = self._makeButton('Clear', 35,
		                                     lambda *x: self.clear_selection(),
		                                     'Clear list selection')

		self.buttonLayout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum))

		self._build_showWhatButton()
		self._build_sortButton()

		self.button_resize = SplitterWidget(self, self._WIDGETNAMEX+'/resizeButton')
		self.mainLayout.addWidget(self.button_resize)


	def _build_showWhatButton(self):
		self.button_show = self._makeButton('Layout', 55, None,
		                                    'Set what statuses to show')
		menu = QtGui.QMenu(self)
		if self.config_page['projectname'] == 'solan2':
			for st in ('Xsheet','Shoot','Clean','Vfx','Comp'):
				qth.makeAction(menu, st)
		else:
			qth.makeAction(menu, 'All')
			menu.addSeparator()
			for st in ('Layout','Block','Anim','Sim','Focus',
			           'Light','Render', 'Vfx','Comp'):
				qth.makeAction(menu, st)
		self.button_show.setMenu(menu)
		#self.button_show.setIcon(qicons2.qshot.sg_task.QIcon)

	def _build_sortButton(self):
		self.button_sort = self._makeButton('Status', 55, None, 'Order list by name or status')
		menu = QtGui.QMenu(self)
		qth.makeAction(menu, 'Name')
		qth.makeAction(menu, 'Status')
		self.button_sort.setMenu(menu)
		#self.button_sort.setIcon(qicons2.actions.sort_az.QIcon)


	def _makeButton(self, label, width, callback, tip=''):
		stylesheet = """QPushButton {color: rgb(180,180,180);}
	                    QPushButton::hover {color: orange;}"""
		butt = StatefulMenuButton(label, width=width)
		butt.setStyleSheet(stylesheet)
		if callback:
			butt.clicked.connect(callback)
		if tip:
			butt.setToolTip(tip)
			butt.setStatusTip(tip)
		self.buttonLayout.addWidget(butt)
		return butt

	def __get_set(): pass

	def set_value(self, seqs, blockSignals=True):
		self.__debug('')
		self.content.select_items(seqs, blockSignals)

	def get_sequences(self):
		self.__debug('')
		return self.content.sequences

	def select_all(self, blockSignals=False):
		self.__debug('')
		self.content.selectAll()
		if not blockSignals:
			self.onChanged()
##		self.signal_box2_is_dirty.emit(True)

	def clear_selection(self, whateverArgumentTestThis=None, blockSignals=False):
		self.__debug('')
		if whateverArgumentTestThis is not None:
			whateverArgumentTestThis # breakpoint
		self.content.clearSelection()
		if not blockSignals:
			self.onChanged()
##		self.signal_box2_is_dirty.emit(False)

	def has_filters(self):
		return len(self.content.selectedItems())>0


	def saveSettings(self):
		"""Saves the selected status (in the bottom combo) and sorting.
		Saving/restoring selected list items is handled by SeqListWidget."""
		self
	save_settings = saveSettings

	def applySettings(self):
		self



class SeqListWidget(EntityListWidget):
	__debug = loggers.register_logger(_LOGNAME+'.SeqListWidget').debug

	def __init__(self, *args, **kwargs):
		self.__debug('')
		super(SeqListWidget, self).__init__(*args, **kwargs)
		self.DICT = self.__dict__
		self.items = []
		self.sequences = []

	def fill(self, sequences):
		import qshot.config_tasks as cnf
		c = cnf.status_colors

		self.__debug('')
		self.clear()
		self.sequences =  sequences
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
		select = self.get_previously_selected()
		if select:
			self.select_items([x['code'] for x in select])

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

	def reload(self):
		sequences = qshot.reader2.get_seqnames(self.config_page['projectname'],
		                                       status=True,
		                                       title=True,
		                                       caller='SeqlistWidget.reload')
		self.clear()
		self.fill(sequences)
		self.clearSelection()

	def contextMenuEvent(self, event):
		menu = QtGui.QMenu(self)
		qth.makeAction(menu, "Reload", lambda *x: self.reload())
		menu.exec_(event.globalPos())


class LinkLabel(QtGui.QLabel):
	linkColor = 'rgb(200,200,200)'
	def __init__(self, parent, url, text, width):
		super(LinkLabel, self).__init__(parent)
		self._selected = False
		#self.setAttribute(Qt.WA_Hover)
		self.setMouseTracking(True)
		#self.linkActivated.connect(self.magickLINKSclickeddd)
		self._url = url
		self._text = text
		self._currentColor = None
		self.setText()
		self.setMaximumWidth(width)
		#self.setFlat(True)

	def setText(self, color=None):
		if self._url == 'clear':
			color = 'yellow'
		elif self._currentColor:
			color = self._currentColor
		else:
			color = color or self.linkColor
		#decoration = ('decoration:none','')[color=='lightBlue']
		super(LinkLabel, self).setText('<a href="%s" style="color:%s;">%s</a>' \
		                               % (self._url,color,self._text))# background-color:blue

	def mousePressEvent(self,event):
		super(LinkLabel, self).mousePressEvent(event)
		self._currentColor = 'orange'
		self.setText()

	def enterEvent(self,event):
		super(LinkLabel, self).enterEvent(event)
		self.setText('lightBlue')

	def leaveEvent(self,event):
		super(LinkLabel, self).enterEvent(event)
		self.setText()

	def setActive(self, state):
		self._currentColor = 'orange'
		self.setText()


class StatefulMenuButton(widgets.FlatHoverButt):
	pass
if __name__ == '__main__':
	sidebar._demo(SideBar, {'projectname': 'knutsen',
	                        'project': {'code':'solan2','id':408},
	                        'name':'solan2',
	                        'page_type':'Shot'},
	              )