# -*- coding: utf-8-*-
import datetime as dt
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
NULL = qshot.NULL

import qshot.apps.sm_schedule.schedule_board.schedule_board as smboard

import qshot.qt.tank.playback_label as plb
from qshot.qt.QtGui import QColor
from qshot.configg.gui import look
COLORS = look['colors']['accordion']

class LinkedVersionButton(plb.ShotgunPlaybackButton):
	config = {'dayLabelHeight': 30,
		      'emptySucker': 20,
		      'shotBoxHeight': 105,
		      'shotBoxSpacing': 5,
		      'shotBoxWidth': 138,
		      'shotSpacing': 15,
		      'showThumbnails': True,
		      'thumbnailHeight': 72}

	def __init__(self, parent):
		super(LinkedVersionButton, self).__init__(parent)
		self._version = None
		self.setFixedHeight(105)

	def load(self, version):
		#thumbnail = version['thumbnail']
		#self.setText(version['code'])
		self._version = version
		self._version = version
		#self.repaint()

	CALLED = 0
	def paintEvent( self, event ):
		if not self._version:
			return
		self.CALLED += 1

		painter = QtGui.QPainter()
		painter.begin(self)

		RECT = self.rect()
		x, y, w, h = RECT.x(), RECT.y(), RECT.width(), RECT.height()
##		roundness = 4

		self._paintShotName(painter, x, y, w)#, height_offset, h, roundness)

		# draw border around title rect
		#if COLORS['show_border']:

		if self.config['showThumbnails']:
			thumbnail = self._version['thumbnail']
			if thumbnail and thumbnail['thumbnail_path']:
				img = thumbnail['thumbnail_path']
				if '%' in img:
					img = img % 64
				pixmap = QtGui.QPixmap(img)
				painter.drawPixmap(x + self.config['shotBoxSpacing'],
								   y + self.config['shotBoxSpacing'],
								   pixmap)
			else:
				self
		#self._paintBorder(painter, x, y, w)

		if self._hover:
			try:
				# set up semi transparent backdrop
				painter.setRenderHint(QtGui.QPainter.Antialiasing)

				# draw image
				painter.translate((painter.device().width() / 2) - (self._play_icon.width()/2),
					              (painter.device().height() / 2) - (self._play_icon.height()/2) - 10)

				if QtGui.QApplication.mouseButtons() == Qt.LeftButton:
					painter.drawPixmap( QtCore.QPoint(0, 0), self._play_icon)
				else:
					painter.drawPixmap( QtCore.QPoint(0, 0), self._play_icon_inactive)

			except:
				pass

		painter.end()
		super(LinkedVersionButton, self).paintEvent(event)


	def thumbnailRect(self, rect=None, upperEnd=False):
		rect = rect or self.rect()
		return QtCore.QRect(rect.x() + self.config['shotBoxSpacing'],
				        rect.x() + self.config['shotBoxSpacing'],
				        128, [77,20][upperEnd])

	def playRect(self):
		rect = self.rect()
		return QtCore.QRect(rect.x() + (self.width() / 2) - (self._play_icon.width()/2),
				            rect.y() + (self.height() / 2) - (self._play_icon.height()/2) - 10,
				            41, 41)



	def _paintBorder(self, painter, x, y, w):
		pen = QtGui.QPen(QColor(40,40,40),1)
		painter.setPen(pen)
		yb = y+self.config['shotBoxHeight'] - 4
		r = w-1
		painter.drawLine(x,  y, r,  y) # top
		painter.drawLine(x, yb, r, yb) # bottom
		painter.drawLine(x, y, x, yb) # left
		painter.drawLine(r, y, r, yb) # right


	def _paintShotName(self, painter, x, y, w):
		cnf = self.config
		rect = QtCore.QRect( x+1, y+1, w-1, y+cnf['shotBoxHeight']-5)
		painter.fillRect(rect, QColor(*COLORS['headerColor']))
##		#painter.fillRect(rect, QColor('red'))
##		if cnf['showThumbnails']:
##			y = y + cnf['thumbnailHeight'] + cnf['shotBoxSpacing'] * 2
##		else:
##			y += cnf['shotBoxSpacing']

		#if self._version['_SHOOT_TASK:
		#	if 	self._version['_SHOOT_TASK.status:
		#		status = STATUSES.get(self._version['_SHOOT_TASK.status)
		#		if status:
		#			pixmap = status.icon.getQPixmap()
		#			icon_y = y+5
		#			if self.config['showThumbnails']:
		#				icon_y = y + cnf['thumbnailHeight'] + cnf['shotBoxSpacing'] * 2
		#			painter.drawPixmap(x + cnf['shotBoxSpacing'], icon_y, pixmap)

		pen = QtGui.QPen(QColor(*COLORS['textColor'])) # QtGui.QPalette.Shadow
		painter.setPen(pen)

		font = QtGui.QFont()
		font.setBold(True)
		painter.setFont(font)
		#if cnf['showThumbnails']:
		labelRect = self.labelRect()
		painter.drawText(labelRect,
				         Qt.AlignLeft | Qt.AlignTop, self._version['code'])

##		# draw seconds
##		font = QtGui.QFont()
##		painter.setFont(font)
##		pen = QtGui.QPen(QColor(150,150,150)) # QtGui.QPalette.Shadow
##		painter.setPen(pen)
##		#if cnf['showThumbnails']:
##		painter.drawText(rect.x()+rect.width()-35,
##				         labelRect.y(), 30, 30,
##				         Qt.AlignRight | Qt.AlignTop,
##				         self._version['seconds'][:-4])

	def labelRect(self, rect=None):
		rect = rect or self.rect()
		cnf = self.config
		if cnf['showThumbnails']:
			y = rect.y() + cnf['thumbnailHeight'] + cnf['shotBoxSpacing'] * 2
		else:
			y = rect.y() + cnf['shotBoxSpacing']
		return QtCore.QRect(rect.x() + cnf['shotBoxSpacing'] + 16, y,  self.width(),  16)

	def play(self):
		pass
		#import qshot.gui.main_config as main_config
		#import qshot.programs.rv.rv as rv
		#import qshot.reader2 as read2
	#
		#self.config_global = main_config.Config(self)
		#self.page_type = 'Shot'
	#
		#shotlist = [self._version['extract().copy()]
		#read2.add_master_version_to_shot(shotlist, inject=True)
	#
		#playback, playlist = rv.get_playlist_from_shotlist(self, shotlist)
		#rv.Rv(playlist).play()



def APP_save(self,
             id = None,
             link_type = NULL,
             link_ids = None,
             subject = NULL,
             content = NULL,
             status = NULL,
             step = NULL,
             type = NULL,
             author = NULL,
             save_reply = False,
             auto_create_tasks  =  True,
             all_steps_hack = None,
             callback  =  None,
             refresh_context = True,
             caller = ''):
	if caller:
		caller = " - caller: '%s'"

	if save_reply:
		self.log.debug(u'App save reply on note: %i%s' % (id,caller))
	elif id:
		self.log.debug(u'App save note: %i %s' %  (id,caller))
	else:
		self.log.debug(u'App save new note%s' % caller)

	import qshot # stupid Python
	from qshot.sql.model import Reply, Note
	import qshot.api.note as api_note

	NOTE = None
	SAVED_ENTITY = None
	if save_reply:
		reply = Reply(code = str(dt.datetime.now()),
				      content = content,
				      author = qshot.LoggedInUser.name.capitalize())

		NOTE = self.find_one(id, joinedload=['replies'])
		NOTE.replies.append(reply)
		NOTE.commit()
		if 'replies' not in NOTE.__dict__:
			# 2017-03-09 strange new bug - suddenly replies are removed from note when committing
			NOTE.replies
		SAVED_ENTITY = NOTE

		if not refresh_context:
			# Oh man, if you have any idea how long it took to get all this to work...
			reply_data = reply.extract()
			self.context._append_reply_to_note(None, reply_data)
	else:
		creating_new = id is None
		loc = locals()
##		args = dict((x, loc[x]) for x in loc
##			        if x not in ('creating_new','self', 'id', 'link_type', 'all_steps_hack',
##		                         'loc', 'SAVED_ENTITY', 'refresh_context', 'caller', 'link_ids',
##		                         'auto_create_tasks', '_strip_step_from_subject'))
		if link_ids: # If given link_ids create a new note
			##args[link_type.lower()+'s'] = link_ids
			##args['subject'] = _strip_step_from_subject(self, args['subject'],
			##                                           all_steps_hack)

			#SAVED_ENTITY = api_note.create_note(**args)
			CREATE_ARGS = dict(
				subject        = _strip_step_from_subject(self, subject, all_steps_hack),
				content        = '',
				#author         = '',
				#written_by     = '',
				#data           = None,
				#status         = '',
				#closed         = False,
				type           = type,
				step           = step,
				project        = self.context.project['ID'],
				#assets         = None,
				#sequences      = None,
				#shots          = None,
				#takes          = None,
				#versions       = None,
				##movies         = None,
				#assetfiles     = None,
				#tasks          = None,
				#
				#ticket         = False,
				auto_create_tasks = True, # project, shot, asset, task
				commit = True)
			# Add entity we're creating note on - for example `shots`, `assets`
			CREATE_ARGS[link_type.lower()+'s'] = link_ids

			"""For example:
			CREATE_ARGS = {'auto_create_tasks': True,
			               'commit': True,
			               'content': '',
			               'project': {'code': ''},
			               'step': None,
			               'subject': u'asdasdasd',
			               'type': 'todo',
			               'versions': 18338}"""

			# Do it!
			SAVED_ENTITY = api_note.create_note(**CREATE_ARGS)
			self.log.debug('api created note')
		else:
			args = locals().copy()
			del(args['loc'])
			SAVED_ENTITY = Note.find_one(Note.id==id)
			for k, v in args.items():
				if v is not qshot.NULL:
					SAVED_ENTITY[k] = v
			SAVED_ENTITY.commit()
			self.log.debug('SqlAlchemy updated note')
		NOTE = SAVED_ENTITY

	if callback:
		callback(SAVED_ENTITY)

	if refresh_context:
		notedata = NOTE.extract()
		self.set_context(self.context.entity, notedata)

	return SAVED_ENTITY


def _strip_step_from_subject(self, subject, steps):
	try:
		firstword, step = self._get_step_from_text(subject, steps)
		if step:
			if subject.lower().startswith(firstword+':'):
				subject = subject[len(firstword)+1:].strip()
		return subject
	except:
		return subject

def set_step(self, note, step):
	self.log.debug('Set step: %s' % step)
	import qshot.api.note as note_api
	note_api.set_step(note, step)
	self.signal_request_reload.emit(note['id'])

def set_step_multi(menu, notes, step):
	self.log.debug(step)
	assert isinstance(notes, (list,tuple))
	import qshot.api.note as note_api
	note_api.set_step(notes, step)
	menu.signal_entitymenu_saved.emit(notes)


def _set_step_button_icon(self, steps, current_step):
	self.log.debug(current_step)
	if not current_step:
		self.gui.button_step.setIcon(qicons.gui.transparent.getQIcon())
	else:
		icons = [st.icon for st in steps if st.code == current_step['code']]
		if icons:
			self.gui.button_step.setIcon(icons[0].getQIcon())
		else:
			self.gui.button_step.setIcon(qicons.gui.transparent.getQIcon())

class CopyPasteNote(object):
	def __init__(self, widget):
		self.widget = widget
		slef._copied_note = None

		#def _addCopyPasteButton(self):
		#self._log.debug2('')
		#widget = self.widget
		gui = widget.gui

		class CopyPasteMenu(QtGui.QMenu):
			copy_note = QtCore.pyqtSignal()
			paste_note = QtCore.pyqtSignal()
			def __init__(self, parent):
				super(CopyPasteMenu, self).__init__(parent)
				qth.makeAction(self, 'Copy Note', slef.copy_note)
				qth.makeAction(self, 'Paste as New Note', slef.paste_note)

		slef.menu = CopyPasteMenu(widget)
		slef.menu.copy_note.connect(slef.copy_note)
		slef.menu.paste_note.connect(slef.paste_note)
		gui.button_toolsMenu.setMenu(menu)
		gui.button_toolsMenu.setFlat(True)
		gui.button_toolsMenu.setIcon(qicons.actions.hammer_wrench.getQIcon())


	def copy_note(slef):
		#self._log.info('')
		widget = slef.widget
		gui = widget.gui
		import socket
		alvaro = socket.gethostname().lower() in ('sm05', 'stasjon70')

		def do_it():
			if not widget._note_values:
				QtGui.QMessageBox.information(widget, 'Nope', 'No note selected',
								              QtGui.QMessageBox.Ok)
				return
			slef._copied_note = {'subject': gui.f_subject_edit.text(),
						         'content': gui.f_content_edit.toPlainText(),
						         'type':   'todo',
						         'author': qshot.LoggedInUser.name.capitalize(),
						         'step':   gui.combo_step.get_value(),
						         'attachments': widget._note_values['attachment']}

			if gui.button_type_sticky.isChecked():
				slef._copied_note['type'] = 'sticky'
			elif gui.button_type_info.isChecked():
				slef._copied_note['type'] = 'comment'

			try:
				clipboard = QtGui.QApplication.clipboard()
				text = u'{subject}\n{content}'.format(**slef._copied_note)
				clipboard.setText(text)
			except:
				if alvaro:
					QtGui.QMessageBox.information(widget, 'Goddamn',
										          'Tell Jo that the clipboard error ocurred',
										          QtGui.QMessageBox.Ok)

			from qshot import Path
			copied_note = slef._copied_note.copy()
			if copied_note['step'] and not isinstance(copied_note['step'], basestring):
				# FIXED THAT GODDAMN COPY/PASTE BUG (i hope)
				copied_note['step'] = copied_note['step'].code
			pastefile = Path.gettempdir().mkfile('qshot_note_paste')\
				.write(copied_note, pickle=True)

			check_paste = pastefile.read(pickle=True)
			if check_paste != copied_note:
				qshot.DEBUG['copy_note'] = copied_note
				print Exception('saved paste doesnt match copied note')
		try:
			do_it()
		except Exception as err:
			if alvaro:
				qshot.lib.debug.show_stacktrace(widget, err)


	def paste_note(slef):
		#self._log.info('')
		widget = slef.widget
		gui = widget.gui

		import qshot.sql.model as m # lazy import

		def do_it():
			from qshot import Path, DEBUG
			debughack = []

			paste = Path.gettempdir() / 'qshot_note_paste'
			debughack.append(0)
			if not paste.exists():
				QtGui.QMessageBox.warning(widget, 'Paste what?',
								          'Could not find any paste data',
								          QtGui.QMessageBox.Ok)
				return
			data = paste.read(pickle=True)
			debughack.append(1); DEBUG['paste_note']= locals()

			import qshot.api.note as api_note
			attachments = data.pop('attachments')
			debughack.append(2); DEBUG['paste_note']=locals()

			data[widget.linked_entity['entity_type'].lower()+'s'] = [widget.linked_entity]
			debughack.append(3); DEBUG['paste_note']=locals()

			note = api_note.create(**data)
			debughack.append(4); DEBUG['paste_note']=locals()

			m.Note.commit()
			debughack.append(5); DEBUG['paste_note']=locals()

			step = ''
			if slef._copied_note:
				step = slef._copied_note['step']
			widget._reload_grid_after_save(True, note, step)
			debughack.append(6); DEBUG['paste_note']=locals()

			if attachments:
				for att in attachments:
					path = att[-1]['thumbnail_source']
					widget._on_received_drop(path)
					debughack.append(7); DEBUG['paste_note']=locals()

			widget.set_create_note_mode(False, 'paste_note', hide_reply_boxes=True)
			debughack.append(8); DEBUG['paste_note']=locals()

		try:
			do_it()
		except Exception as err:
			qshot.lib.debug.show_stacktrace(widget, err)



import qshot.qt.qthelpers as qth

def form_isCreating(self, breakpoint=False):
	subject = self.DADDY.newNoteBox.f_subject.text()
	content = self.DADDY.newNoteBox.f_content.toPlainText()

	if subject != '' or content != '':
		self.gui.xx_label_dirty.setText('dirty')
		return True
	else:
		self.gui.xx_label_dirty.setText('')
		return False


def form_isEditing(self, breakpoint=False):
	gui, note = self.gui, self.NoteApp.context.current_note

	if not note:
		if gui._row4_noteTextWidgets.isVisible():
			raise Exception('fuck you')
		gui._row3_saveCancel_newNote.setStyleSheet('border: 1px solid rgb(40,40,40);')
		return False

	if qth.getComboValue(gui.combo_state) in ('no_entity','no_note','no_visible'):
		if gui._row4_noteTextWidgets.isVisible():
			raise Exception('fuck you')
		gui._row3_saveCancel_newNote.setStyleSheet('border: 1px solid rgb(40,40,40);')
		return False

	subject_gui  = gui.f_subject_edit.text()
	content_gui  = gui.f_content_edit.toPlainText()
	subject_note = note['subject']
	content_note = note['content']
	if breakpoint: # debug hack
		breakpoint

	if note and (not _equal(subject_gui, subject_note)  \
		         or not _equal(content_gui, content_note)):
		gui.xx_label_dirty.setText('dirty')
		gui._row3_saveCancel_newNote.setStyleSheet('border: 1px solid yellow;')
		return True
	else:
		gui.xx_label_dirty.setText('')
		gui._row3_saveCancel_newNote.setStyleSheet('border: 1px solid rgb(40,40,40);')
		return False



##def form_checkForUnsavedChanges(self, **kwargs):
##	if self.fuckDirty:
##		print 'FUCK DIRTY'
##		return False
##		reply = QtGui.QMessageBox.question(self,
##		                'New note not saved' if isCreating else 'Unsaved changes FUCK YOU',
##		                'Do you want to save your current note?',
##		                QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
##		                QtGui.QMessageBox.Yes)
##		return reply==QtGui.QMessageBox.Yes
##	return False
##
##	if self.JUST_SHUT_THE_FUCK_UP:
##		return False
##	if self.isCreating() or self.isEditing():
##		isCreating = form_isCreating(self, breakpoint=True) # debug
##		isEditing = form_isEditing(self, breakpoint=True) # debug
##
####		self.log.debug('isCreating:%s, isEditing:%s' % (__isCreating, __isEditing))
##		reply = QtGui.QMessageBox.question(self,
##	                                       'New note not saved' if isCreating else 'Unsaved changes FUCK YOU',
##	                                       'Do you want to save your current note?',
##	                                       QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
##	                                       QtGui.QMessageBox.Yes)
##
##		return reply==QtGui.QMessageBox.Yes
##	return False
##	return True
##		##self.DADDY.setBusy(True) # this not working?
##			self.JUST_SHUT_THE_FUCK_UP = True
##			def resetShutUp():
##				self.JUST_SHUT_THE_FUCK_UP = False
##			QtCore.QTimer.singleShot(2000, resetShutUp)
##
##		self.save_note(set_focus_to_grid=False, **kwargs) # creating_new?
##
##		# saving after something else is selected just turns into an endless mess
##		# so just clear selection and force user to reselect whatever note he just selected
##		##self.clearNoteEdit()
##		self.JUST_SHUT_THE_FUCK_UP = False
##		##self.DADDY.setBusy(False)
##		return False
##	else:
##		#self.DADDY.newNoteBox.cancelEdit('editBox.hasUn savedChanges')
##		#return True

def _equal(a,b):
	a = a or ''
	b = b or ''
	return a==b
