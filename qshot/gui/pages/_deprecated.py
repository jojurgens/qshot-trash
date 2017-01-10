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

'''
##	def command(self, what):
##		import qshot.gui.titsEditor as tits
##		slected = self.parent().GRID.CONTROLLER.selectedData()
##		projectname = self.parent().projectname
##		window = self.parent().topLevelWidget()
##		pasteBuffer = window.pasteBuffer
##		pasteBuffer.setdefault(projectname, {})
##		pasteBuffer[projectname].setdefault('Shot', {})
##		pasteBuffer = pasteBuffer[projectname]['Shot']##
##		if what == 'copy_assets':
##			assets = []
##			if 'assets' not in slected[0]:
##				QtGui.QMessageBox.information(self, 'Error',
##				                              'No assets have been assigned to selected shot',
##				                              QtGui.QMessageBox.Ok)
##				return
##			for x in slected[0]['assets']:
##				assets.append({'code': x['code'], 'type': x['type'], 'id': x['id']})
##			pasteBuffer['assets'] = assets
##			print window.pasteBuffer
##
##		elif what.startswith('paste'):
##			if what=='paste_assets':
##				paste_assets = dict((x['id'],x)
##					                for x in pasteBuffer.get('assets'))
##			else:
##				typ = what.split('_')[1]
##				paste_assets = dict((x['id'],x)
##					                for x in pasteBuffer.get('assets')
##				                    if x['type'].lower().startswith(typ))
##
##			if not paste_assets:
##				QtGui.QMessageBox.warning(self, 'Error', 'Nothing to paste',
##				                          QtGui.QMessageBox.Ok)
##				return
##
##			for slectedShot in slected:
##				assets_on_shot = [x for x in slectedShot.get('assets', [])
##				                  if x['id'] not in paste_assets]
##				assets_on_shot.extend(paste_assets.values())
##
##				tits.save(window.current_page(),
##				          project_id = slectedShot['project_id'],
##				          shot_id = slectedShot['id'],
##				          assets = assets_on_shot,
##				          auto_create = False,
##				          commit = False,
##				          refreshGui=False)
##
##			from qshot.sql.model import Asset
##			Asset.commit()
##			tits.afterSave(self.parent())
##
##		elif what=='clear_assets':
##			tits.clear(self.parent(), [x['id'] for x in slected])


##		qth.makeAction(self, 'Copy Data',      lambda x: self.command.emit('copy'))
##		qth.makeAction(self, 'Paste Data',     lambda x: self.command.emit('paste'))
##		qth.makeAction(self, 'Clear Form',     lambda x: self.command.emit('clear'))
##		self.addSeparator()
##		qth.makeAction(self, 'Create Shot',    lambda x: self.command.emit('delete'))
##		qth.makeAction(self, 'Duplicate Shot', lambda x: self.command.emit('duplicate'))
##		qth.makeAction(self, 'Delete Shot',    lambda x: self.command.emit('delete'))
##		qth.makeAction(self, 'Split Shot',     lambda x: self.command.emit('delete'))
'''