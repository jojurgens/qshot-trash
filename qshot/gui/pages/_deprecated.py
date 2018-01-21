class CustomTabNavigation:
	"""Deprecated old custom tab navigation. Never worked all that great, and now completely broken"""
	class _QshotWindow:
		def _setupHotkeys(self):
			if CONFIG.debug2.tab_navigation:
				# Control-tab navigation between pages. Don't do it while gui is
				# disabled (meaning another page is already loading).
				def cyclePages(direction):
					if self.gui._active:
						self.pages.cyclePages(direction)
				self._hotkeyActions.extend([
					('Ctrl+Tab',       lambda: cyclePages(1),'Cycle pages'),
					('Ctrl+Shift+Tab', lambda: cyclePages(-1),'Cycle pages')])


	class _EntityPage_Gui:

		def _afterBuild(self): # signal?
			self.__log.debug('')
			#self._after_build__apply_settings()
			#self._init_slots()
			if CONFIG.debug2.tab_navigation:
				try:
					self._setCustomTabOrder()
				except:
					pass

		def _setCustomTabOrder(self):
			if hasattr(self.sidebar, 'SEARCH_FIELD_UGLY_HACK') \
			   and self.page_type == 'Shot':
				self.widget.setTabOrder(self.sidebar.SEARCH_FIELD_UGLY_HACK,
				                        self.sidebar.boxes['seqlist'].content)
				self.widget.setTabOrder(self.sidebar.boxes['seqlist'].content,
				                        self.GRID.view())
				subTabWhat = self.sub_tabs.mainShitWidget()
				if subTabWhat:
					kuk = self.GRID.view()
					fitte = self.sub_tabs.mainShitWidget()
					self.widget.setTabOrder(self.GRID.view(),
					                        self.sub_tabs.mainShitWidget())
					#except:
					#	pass # fixme

		def focused(self):
			mainShit = self.sub_tabs.mainShitWidget()
			if mainShit and mainShit.hasFocus():
				return mainShit
			elif hasattr(self.sidebar, 'SEARCH_FIELD_UGLY_HACK')\
			     and self.sidebar.SEARCH_FIELD_UGLY_HACK.hasFocus():
				return self.sidebar.SEARCH_FIELD_UGLY_HACK
			elif self.GRID.view().hasFocus():
				return self.GRID.view()
			else:
				mainShit = self.sub_tabs.mainShitWidget()
				if mainShit and mainShit.hasFocus():
					return self.sub_tabs.mainShitWidget()

		def _buildSubTabs(self):
			if CONFIG.debug2.tab_navigation:
				sub_tabs.currentChanged.connect(self._setCustomTabOrder)


	class _EntityTabs:
		def _setCustomTabOrder(self):
			"""Some tab navigation hack"""
			if hasattr(self.sidebar, 'SEARCH_FIELD_UGLY_HACK') \
			   and self.page_type == 'Shot':
				self.widget.setTabOrder(self.sidebar.SEARCH_FIELD_UGLY_HACK,
					                    self.sidebar.boxes['seqlist'].content)
				self.widget.setTabOrder(self.sidebar.boxes['seqlist'].content,
					                    self.GRID.view())
				subTabWhat = self.sub_tabs.mainShitWidget()
				if subTabWhat:
					kuk = self.GRID.view()
					fitte = self.sub_tabs.mainShitWidget()
					self.widget.setTabOrder(self.GRID.view(),
						                    self.sub_tabs.mainShitWidget())

		def focused(self):
			mainShit = self.sub_tabs.mainShitWidget()
			if mainShit and mainShit.hasFocus():
				return mainShit
			elif hasattr(self.sidebar, 'SEARCH_FIELD_UGLY_HACK')\
				 and self.sidebar.SEARCH_FIELD_UGLY_HACK.hasFocus():
				return self.sidebar.SEARCH_FIELD_UGLY_HACK
			elif self.GRID.view().hasFocus():
				return self.GRID.view()
			else:
				mainShit = self.sub_tabs.mainShitWidget()
				if mainShit and mainShit.hasFocus():
					return self.sub_tabs.mainShitWidget()





class __DETAILS_WIDGETS: pass
# some old stupidity from Solan2 for drag dropping shot data to buttons - I think
class DragDataBitch(Qg.QPushButton):
	def __init__(self, parent, DADDY_PANEL):
		super(DragDataBitch, self).__init__(parent)
		self.DADDY_PANEL = DADDY_PANEL
		self.setText('Drag Shit')
		self.setStyleSheet("""QPushButton {padding: 7px; font-weight: bold;
		background: #4479BA; color:  white; border: solid 1px #20538D; border-radius: 4px;}
		QPushButton::hover {background: orange; color: black;}""")

	def mouseMoveEvent(self, e):
		if e.buttons() != Qc.Qt.LeftButton:
			return
		mimeData = Qc.QMimeData()
		mimeData.setText('Drag to the button, you butthole')
		ent = self.DADDY_PANEL.current_entity
		if ent:
			mimeData.setData('entity', str(ent['id']))
			pixmap = Qg.QPixmap.grabWidget(self)
			painter = Qg.QPainter(pixmap)
			painter.setCompositionMode(painter.CompositionMode_DestinationIn)
			painter.fillRect(pixmap.rect(), Qg.QColor(0, 0, 0, 127))
			painter.end()

			drag = Qg.QDrag(self)
			drag.setMimeData(mimeData)
			drag.setPixmap(pixmap)
			drag.setHotSpot(e.pos())
			if drag.exec_(Qc.Qt.CopyAction | Qc.Qt.MoveAction) == Qc.Qt.MoveAction:
				pass


class DroppableButt(Qg.QPushButton):
	receivedDrop = Qc.pyqtSignal(str)
	def __init__(self, parent, DADDY_FORM):
		self.DADDY_FORM = DADDY_FORM
		self.setText('Drop Shit')
		self.styleSheet = """QPushButton {padding: 7px; font-weight: bold; background: grey; color:  white; border: solid 1px #20538D; border-radius: 4px;}"""
		self.setStyleSheet(self.styleSheet)

	def dragEnterEvent(slef, e):
		mime = e.mimeData()
		if mime.text()=='Drag to the button, you butthole':
			e.accept()
		slef.setStyleSheet("""QPushButton {padding: 7px; font-weight: bold;background: pink; color:  black; border: solid 5px blue; border-radius: 4px;}""")
		#self.repaint()
		super(slef.__class__, slef).dragEnterEvent(e)

	def dragLeaveEvent(slef, e):
		e.accept()
		slef.setStyleSheet(slef.styleSheet)
		super(slef.__class__, slef).dragLeaveEvent(e)

	def dropEvent(self, e):
		data = e.mimeData().data('entity')
		data = eval(str(data))
		import qshot.gui.pages.details_scratch as scratch
		scratch.Form__drag_drop_solan_data(self.DADDY_FORM, data, self.DADDY_FORM.DADDY.current_entity['id'])
		self.setStyleSheet(self.styleSheet)


class DroppableLabel(QtGui.QLabel):
	signal_copyData = QtCore.Signal(int)
	def __init__(self, parent):
		super(DroppableLabel, self).__init__(parent)
		self.setAcceptDrops(True)
		self.setStyleSheet('background: yellow')

	def mouseMoveEvent(self, e):
		if e.buttons() != Qc.Qt.LeftButton:
			return
		mimeData = Qc.QMimeData()
		mimeData.setText('')
		ent = self.DADDY_PANEL.current_entity
		if ent:
			mimeData.setData('entity', str(ent['id']))
			mimeData.setData('DroppableLabel', str(self))

			pixmap = Qg.QPixmap.grabWidget(self)
			painter = Qg.QPainter(pixmap)
			painter.setCompositionMode(painter.CompositionMode_DestinationIn)
			painter.fillRect(pixmap.rect(), Qg.QColor(0, 0, 0, 127))
			painter.end()

			drag = Qg.QDrag(self)
			drag.setMimeData(mimeData)
			drag.setPixmap(pixmap)
			drag.setHotSpot(e.pos())
			if drag.exec_(Qc.Qt.CopyAction | Qc.Qt.MoveAction) == Qc.Qt.MoveAction:
				pass

	def dragEnterEvent(self, e):
		mime = e.mimeData()
		if str(mime.data('DroppableLabel')) not in (str(self), ''):
			self.setStyleSheet('background: yellow')
			self.repaint()
		super(DroppableLabel, self).dragEnterEvent(e)

	def dragLeaveEvent(self, e):
		e.accept()
		self.setStyleSheet('')
		super(DroppableLabel, self).dragLeaveEvent(e)

	def dropEvent(self, e):
		print 'DROP'
		#data = e.mimeData().data('entity')
		#data = eval(str(data))
		#import qshot.gui.pages.details_scratch as scratch
		#scratch.Form__drag_drop_solan_data(self.DADDY_FORM, data, self.DADDY_FORM.DADDY.current_entity['id'])
		self.setStyleSheet('')
		super(DroppableLabel, self).dropEvent(e)


def __setup_shot_completer(widget):
	class DictionaryCompleter(Qg.QCompleter):
		def __init__(self, words, parent):
	##        words = []
	##        try:
	##            f = open(r"C:\Users\joju\SkyDrive\pipeline\qscripts\qscripts_jj2\qscripts\packages\qshot\qshot_2_2\qshot\top10000en.txt","r")
	##            for word in f:
	##                words.append(word.strip())
	##            f.close()
	##        except IOError:
	##            print "dictionary not in anticipated location"
			Qg.QCompleter.__init__(words, parent)
			self.setCaseSensitivity(Qt.CaseInsensitive)


	from qshot.sql.helpers import execute
	class LoaderThread(Qc.QThread):
		found_shit = Qc.pyqtSignal(list)

		def run(self):
			from qshot.sql.helpers import execute
			shots = execute(("SELECT code from Shot WHERE projectname='solan2' AND retired=0"))
			self.found_shit.emit([s['code'] for s in shots])

	def on_found_shit(names):
		completer = DictionaryCompleter(names, widget)
		widget.setCompleter(completer)
		print 'Ready to fuck'

	thread = LoaderThread(widget)
	thread.found_shit.connect(on_found_shit)
	thread.start()

if __name__ == "__main__":
	app = Qg.QApplication([])
	te = CompletionTextEdit()
	__setup_shot_completer(te)
	te.setToolTip('Enter tags, separated by spaces.\n'
	              'Each tag must be a single word without spaces (use underscores).\n'
	              'Any tags that don\'t exist will be added automatically.')
	te.show()
	app.exec_()
