class __DETAILS_WIDGETS: pass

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
		if RELOAD: reload(scratch)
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
		#if RELOAD: reload(scratch)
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
