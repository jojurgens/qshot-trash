from __future__ import print_function
__all__ = ['ButtonMenu', 'DroppableFrame',
           'ClosedNotesCheckBox', '_Splitter', '_NoteScrollArea _NoteWidget',
           '_NoteButton', '_NoteRadioButton', '_NoteComboBox', 'show_popup_message',
           '_widgetOrQGroup_GROUP', '_widgetOrQGroup_WIDGET']

import qshot
import qshot.qt

from qshot.qt import QtCore, QtGui
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
import qshot.qt.spyder.icon_manager as ima
import qshot.config_tasks as config_tasks
import qshot.entities.note as note_init
from qshot.entities.note.page.note_cell import _ICONS2

from qshot.loggers import register_logger
_LOGNAME = note_init.get_logname(__file__)

import qshot.config as CONFIG


##		text = self.toPlainText()
##		placeHolderText = 'Add Reply' # temp fix, need to implement properly on AutoSizeTextEdit
##		print (text, placeHolderText, (placeHolderText in text and len(text)-len(placeHolderText)==1))
##		print( len(text), len(placeHolderText), len(text)-len(placeHolderText))
##		if (placeHolderText in text and len(text)-len(placeHolderText)==1):
##			self.setPlainText(text.replace(placeHolderText,''))
##		return eventResult


##	def focusOutEvent(self, event):
##		self._nag('')
##		if not self.__dict__.get('CREATING_NOTE_HACK'):
##			self.setBorder(False)
##		super(AutoSizeTextEdit, self).focusOutEvent(event)

##	def setStyleSheet(self, x):
##		super(AutoSizeTextEdit, self).setStyleSheet(x)


class StepStatusTypeButtons(QtGui.QWidget):
	"""Buttons with icon and menus for showing and setting note type, status, step"""
	menuValueChanged = QtCore.Signal(str, str)
	_log = register_logger(_LOGNAME+'.StepStatusTypeButtons')
	_nag = _log.nag if note_init.LOTSALOG else lambda *x: x

	def _setupButtonMenus(self, pageType, button_status, button_type, button_step):
		#def callback(what, value):
		#	parent.updateNote(key=what, value=value)
		self._nag('%s %s %s %s' % (pageType, button_status, button_type, button_step))
		self.button_status = button_status
		if not note_init.ENABLE_NOTE_STATUS:
			button_status.hide()

		self.button_type = button_type
		self.button_step = button_step

		for what in ('status', 'type', 'step'):
			button = getattr(self, 'button_'+what)

			menu = ButtonMenu(self, what, pageType)
			button.setMenu(menu)
			menu.menuValueChanged.connect(
				lambda key, value: self.menuValueChanged.emit(key, value))
			setattr(self, 'menu_'+what, menu)

	def refreshMenus(self, note):
		self._log.debug('')
		import qshot.entities.note.page.note_cell as note_cell
		stylesheet = """QPushButton::menu-indicator {
							subcontrol-origin: padding;
							subcontrol-position: right center;
							left:21px; /* push ugly pulldown arrow out of the way */
						}"""
		icon_type, icon_status = None, None

		def setEmpty(button):
			button.setIcon(qicons.gui.transparent.getQIcon())
			button.setStyleSheet('')

		if note:
			# FIXME: Type and
			icon_type = note_cell._ICONS['type'].get(note['type'])
			icon_status = dict((x.code, x.icon.QIcon)
		                       for x in config_tasks.get_statuses('Note', ''))
			icon_status = icon_status.get(note['status'])

		if icon_type:
			self.button_type.setIcon(icon_type.getQIcon())
		else:
			self.button_type.setIcon(QtGui.QIcon())

		if icon_status:
			self.button_status.setIcon(icon_status)
			self.button_status.setStyleSheet(stylesheet)
		else:
			setEmpty(self.button_status)

		if not note:
			# Why this here? Probably rendundant. User probably cancelled writing new note
			return

		if 'project' in note:
			projectname = note['project']['code']
		else:
			projectname = note['projectname']

		# Set step button icon and menu contents
		steps = config_tasks.get_steps3(note['linked_entity_type'], projectname)

		if not note['step']:
			setEmpty(self.button_step)
			current_step = ''
		else:
			current_step = [st for st in steps if st.code == note['step']]
			current_step = current_step[0] if current_step else ''

			if not current_step:
				setEmpty(self.button_step)
			else:
				icons = [st.icon for st in steps if st.code == current_step['code']]
				if icons:
					self.button_step.setIcon(icons[0].getQIcon())
					self.button_step.setStyleSheet(stylesheet)
				else:
					setEmpty(self.button_step)

		# Refresh step menu - we're creating a new one each time, since the note's
		# link_type/project may change. Perhaps we should store them for reuse
		self.menu_step.refreshStepMenu(steps, current_step)
		#menu = entity_widgets.EntityMenu(self.button_step)
		#menu.add_items(steps, 'name', True, current_step)
		#self.button_step.setMenu(menu)
		#note_scratch._set_step_button_icon(self, steps, current_step)

		#menu.signal_entitymenu_changed.connect(lambda step: note_scratch.set_step(self, note, step))
		#menu.signal_entitymenu_changed.connect(lambda step: note_scratch._set_step_button_icon(self, steps, step))


class ButtonMenu(QtGui.QMenu):
	_log = register_logger(_LOGNAME+'.ButtonMenu')
	menuValueChanged = QtCore.Signal(str, str) # these signals should all be named the same

	def __init__(self, parent, what, page_type):
		QtGui.QMenu.__init__(self, parent)
		self._log.nag('')
		self.what = what
		self.page_type = page_type
		self.DICT = self.__dict__

		if what == 'step':
			# Do NOT fill the menu at this point. The contents change depending on
			# entity type and project, so there is no point doing it until the user
			# selects a note
			return
		elif what=='status':
			data = config_tasks.get_statuses('Note', '')
			self.values = [(x.code, x.name, x.icon.QIcon) for x in data]
		elif what=='type':
			self.values = _ICONS2['type']
		else:
			raise qshot.ArgumentError(what)

		if what != 'type':
			self.values.insert(0, ['', '', None])

		for code, name, icon in self.values:
			callback = lambda x, code=code: self.valueChanged(code)
			qth.makeAction(self, name, callback, icon)

		if CONFIG.debug['show_menu_labels']:
			qth.makeAction(self, 'm-4456')

	def refreshStepMenu(self, steps, select_step):
		self._log.debug('')
		self.clear()
		##if self.page_type in ('Note', 'Task'):
		##	# Step button is disabled on Note and Task pages. They ought
		##	# to be enabled, but then we must show the correct steps for
		##	# whichever entity_type/project is selected - BUT WE ARE, YOU SHITHEAD
		##	return
		##data = config_tasks.get_steps3(self.page_type, projectname)
		self.values = [['','',None]] + [(x.code, x.name, x.icon.QIcon) for x in steps]

		for code, name, icon in self.values:
			callback = lambda x, code=code: self.valueChanged(code)
			if isinstance(select_step, basestring):
				if select_step=='':
					checkable = checked = False # checkBox with no icon looks ugly
				else:
					checkable = code != ''
					checked = select_step==code
			else:
				checkable = code != ''
				checked = code==select_step.code

			qth.makeAction(self, name, callback, icon,
			               checkable = checkable,
			               checked = checked)

	def valueChanged(self, code):
		self._log.debug(code)
		#try:
		#icons = dict((s[0], s[2]) for s in self.values)
		#self.button.setIcon(icons[code])
		self.menuValueChanged.emit(self.what, code)


class CreateNoteDialog(QtGui.QDialog):
	_log = register_logger(_LOGNAME+'.CreateNoteDialog')

	def __init__(self, parent, shot, task):
		super(CreateNoteDialog, self).__init__(parent)
		self._log.nag('')
		import qshot.entities.note.ui.create_note_dialog_ui as ui
		self.gui = ui.Ui_Dialog()
		self.gui.setupUi(self)
		self.shot = shot
		self.task = task

	def accept(self):
		self._log.debug('')
		if qshot.USERNAME.lower() == 'unit':
			user = None
		else:
			try:
				user = qshot.LoggedInUser.user
			except Exception as err:
				print('USERNAME ERROR:',repr(err))
				user = None
		import qshot.api.note as api_note
		subject, content = self.gui.f_subject.text(), self.gui.f_content.toPlainText()
		if subject or content:
			api_note.create(subject, content, author = user,
				            type = ('comment' if self.gui.button_type_info.isChecked()\
			                        else ('todo' if self.gui.button_type_todo.isChecked()\
			                              else 'sticky')),
			                step = 'shoot',
			                shots = [self.shot],
			                tasks = [self.task],
			                project = self.shot['project'],
			                commit = True)
		super(CreateNoteDialog, self).accept()


class ClosedNotesCheckBox(QtGui.QCheckBox):
	def show(self):
		if self._alwaysHide:
			super(ClosedNotesCheckBox, self).setVisible(False)
		else:
			super(ClosedNotesCheckBox, self).show()

	def setVisible(self, state):
		if self._alwaysHide:
			super(ClosedNotesCheckBox, self).setVisible(False)
		else:
			super(ClosedNotesCheckBox, self).setVisible(state)

	def hideHack(self, state):
		if state:
			self.setStyleSheet('QCheckBox::indicator{image: url(:/x.png);}')
			self.setText('')
			self.setFixedWidth(0)
		else:
			self.setStyleSheet('')
			self.setFixedWidth(120)

	def setText(self, text):
		if text.startswith('Show 0'):
			self.hideHack(True)
		else:
			self.hideHack(False)
			super(ClosedNotesCheckBox, self).setText(text)


class CopyPasteMenu(QtGui.QMenu):
	def __init__(self, parent, app, junior=False):
		super(CopyPasteMenu, self).__init__(parent)
		self.NoteApp = qshot.connect_app2018(self, app)
		if junior:
			qth.makeAction(self, 'Paste as New Note',
				           lambda: parent.note_signal.emit('paste_note', {}),
				           icon = ima.icon2('fa.paste'))
		else:
			qth.makeAction(self, 'Copy Note',
				           lambda: parent.note_signal.emit('copy_note', {}),
				           icon = ima.icon2('fa.copy'))
			qth.makeAction(self, 'Paste as New Note',
				           lambda: parent.note_signal.emit('paste_note', {}),
			               enabled = self.NoteApp._i_haz_paste_lol(),
				           icon = ima.icon2('fa.paste'))
			self.addSeparator()
			qth.makeAction(self, 'Paste Image',
				           lambda: parent.note_signal.emit('paste_image_with_warning', {}),
				           icon = ima.icon2('fa.image'))
			self.addSeparator()
			qth.makeAction(self, 'Refresh App',
				           lambda: parent.note_signal.emit('restart_app', {}),
				           icon = ima.icon2('fa.repeat'))


##		frames = ('1 frame' if self._version['length'] ==1 \
##		          else '%i frames' % self._version['length'])
##		painter.drawText(x, y+36, w, ht,
##				         Qt.AlignLeft | Qt.AlignTop,
##				         frames)


from qshot.gui.widgets import EntityCombo
class NoteStepCombo(EntityCombo):
	def populate(self, context):
		"""
		Populate the StepCombo (the one in the CreateNote form, not EditNote) with
		the steps for current entity. Entity steps are project dependent, so the
		combo will show different steps depending on entity type and project.
		"""
		ctx = context
		if not ctx.entity:
			self.clear()
			self._log.nag("No entity - clear steps")
			return
		link_type = ctx.get_link_type()

		steps = config_tasks.get_steps3(ctx.get_link_type(), ctx.projectname)
		stepcodes = [x['code'] for x in steps]
		#self._log.important('fillStepCombo: %s' % ','.join([x.code for x in steps]))

		self.add_items(steps, display_key='name', first_empty=True)

		if ctx.entity_type in ('Assetfile', 'Version', 'Task'):
			step = ctx.entity['step']
			if not step and ctx.entity_type=='Assetfile':
				# Backw compatibility - not all Assetfiles have step set,
				# but they may have a type matching available steps
				if ctx.entity['type'].lower() in stepcodes:
					self._log.nag("Set Assetfile step from type: '%s'/%s" % (step, stepcodes))
					step = ctx.entity['type'].lower()
			if step:
				self.set_value(step)
		else:
			# FixMe: Set step to previous value
			step = ''
		self._log.debug("Populate steps: '%s'/%s" % (step, stepcodes))

# ******************************************************************************

def __QtWidgets(): pass

class _Splitter(QtGui.QSplitter):
	def createHandle(self):
		class SplitterHandle(QtGui.QSplitterHandle):
			def __init__(self, orientation,  parent):
				super(SplitterHandle, self).__init__(orientation, parent)
				palette = self.palette()
				palette.setBrush(QtGui.QPalette.Window, QtGui.QBrush(QtGui.QColor(199,199,199)))
				self.setPalette(palette)
		return SplitterHandle(self.orientation(), self)


class _NoteScrollArea(QtGui.QScrollArea):
	def show(self):
		super(_NoteScrollArea, self).show()
	def hide(self):
		super(_NoteScrollArea, self).hide()
	def setVisible(self, state):
		super(_NoteScrollArea, self).setVisible(state)

##	def resizeEvent(self, event):
##		gui = self.parent().parent().gui
##		gui.f_created_at.setVisible(self.width()>225)
##		gui.f_author.setToolTip('%s/%s' % (self.width(), gui.f_author.width()))
##		return super(_NoteScrollArea, self).resizeEvent(event)


class _NoteWidget(QtGui.QWidget):
	def show(self):
		super(_NoteWidget, self).show()
	def hide(self):
		super(_NoteWidget, self).hide()
	def setVisible(self, state):
		super(_NoteWidget, self).setVisible(state)

	def setObjectName(self, name):
		super(_NoteWidget, self).setObjectName(name)
		if isinstance(self, QtGui.QGroupBox):
			self.setTitle(name)

	def setMinimumSize(self, size):
		if isinstance(self, QtGui.QGroupBox):
			size = QtCore.QSize(size.width(), size.height()+50)
		super(_NoteWidget, self).setMinimumSize(size)


class _NoteButton(QtGui.QPushButton):
	def show(self):
		super(_NoteButton, self).show()
	def hide(self):
		super(_NoteButton, self).hide()
	def setVisible(self, state):
		super(_NoteButton, self).setVisible(state)


class _NoteRadioButton(QtGui.QRadioButton):
	def show(self):
		super(_NoteRadioButton, self).show()
	def hide(self):
		super(_NoteRadioButton, self).hide()
	def setVisible(self, state):
		super(_NoteRadioButton, self).setVisible(state)


class _NoteComboBox(QtGui.QComboBox):
	def show(self):
		super(_NoteComboBox, self).show()
	def hide(self):
		super(_NoteComboBox, self).hide()
	def setVisible(self, state):
		super(_NoteComboBox, self).setVisible(state)


class _NoteLabel(QtGui.QLabel):
	def show(self):
		super(_NoteLabel, self).show()
	def hide(self):
		super(_NoteLabel, self).hide()
	def setVisible(self, state):
		super(_NoteLabel, self).setVisible(state)


def show_popup_message(parent, what, lines, timeout=4000):
	popupParent = parent
	popup = parent.NoteApp.showPopupThing('Step not set', parent=popupParent,
	                                  point=False, closable=True)

	subjectLine = parent.DADDY.newNoteBox.f_subject
	posSubjectLineGlobal = subjectLine.mapToGlobal(subjectLine.pos())
	#print('subjectLine global',posSubjectLineGlobal)

	posSubjectLineLocal = popupParent.mapFromGlobal(posSubjectLineGlobal)
	#print('subjectLine mapped to popupParent',posSubjectLineLocal)

	pos_x = posSubjectLineLocal.x() + subjectLine.width() -10 - popup.width()
	#print('pos_x', pos_x)
	pos = QtCore.QPoint(pos_x, posSubjectLineLocal.y()+15)
	#print('pos', pos)

	popup.updatePosition(point=pos)
	return popup


class _widgetOrQGroup_GROUP(QtGui.QGroupBox):
	def __init__(self, parent, name='', contentsMargin=False):
		super(_widgetOrQGroup_GROUP, self).__init__(parent)
		if name:
			self.setTitle(name)
			self.setObjectName(name)
		if contentsMargin:
			self.setContentsMargins(*contentsMargin)

class _widgetOrQGroup_WIDGET(QtGui.QWidget):
	def __init__(self, parent, name='', contentsMargin=False):
		super(_widgetOrQGroup_WIDGET, self).__init__(parent)
		if name:
			self.setObjectName(name)
		if contentsMargin:
			self.setContentsMargins(*contentsMargin)

	def setTitle(self, x):
		pass

if __name__=='__main__':
	from qshot.entities.note.widgets.text import AutoSizeTextEdit
	app = QtGui.QApplication([])
	widget = QtGui.QWidget()
	lay = QtGui.QVBoxLayout(widget)
	text = AutoSizeTextEdit(None)

	butt = QtGui.QPushButton('ButtonMenu')
	menu = ButtonMenu(None, 'status', butt, 'Shot', 'knutsen')
	butt.setMenu(menu)

	frame = qshot.attachments.DroppableFrame(None)

	lay.addWidget(text)
	lay.addWidget(butt)
	lay.addWidget(frame)

	widget.show()
	app.exec_()
