#!/usr/bin/python
# -*- coding: utf-8-*-

from qshot.qt import QtGui, QtCore
import qshot.icons2 as qicons

class _NoteEditArea_base(QtGui.QScrollArea):
	signal_request_reload = QtCore.Signal(int)
	signal_reply_saved = QtCore.Signal(int, int, str)
##	signal _note_saved = QtCore.Signal(list, str)
##	signal _note_closed = QtCore.Signal(list, str)
##	signal _note_opened = QtCore.Signal(list, str)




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


def set_step(self, note, step):
	import qshot.api.note as note_api
	note_api.set_step(note, step)
	self.signal_request_reload.emit(note['id'])

def set_step_multi(menu, notes, step):
	assert isinstance(notes, (list,tuple))
	import qshot.api.note as note_api
	note_api.set_step(notes, step)
	menu.signal_entitymenu_saved.emit(notes)



def filepath_unicode_check(widget, path):
	"""Check if path contains none-ASCII characters. Displays a QMessageBox
	error if ``widget`` is passed, otherwise raises an exception"""
	try:
		str(path)
	except:
		if any([x in path.lower() for x in (u'æ',u'ø',u'å')]):
			message =  u'The imågæ ør følder påth cøntåins illægål chåråctærs'
		else:
			message =  (u'The image or folder path contains illegal characters.<br>'
			            'Only use A to Z, underscore, hyphen and numbers')

		try:
			chars = []
			for x in path:
				try:
					str(x)
					chars.append(x)
				except:
					chars.append(u'<font color=orange>%s</font>'%x)
			message += '<br><br>' + ''.join(chars)
		except:
			pass

		if widget:
			QtGui.QMessageBox.critical(widget, "You KNOW that's not allowed!",
				                       message, QtGui.QMessageBox.Ok)
		else:
			raise ValueError('Illegal characters inb path')
		return False
	return True


def STEP_MENU_GRID_refresh(menu, notes):
	menu.clear()
	if not all([x['projectname'] == notes[0]['projectname']
	            for x in notes])\
	   or not all([x['linked_entity_type'] == notes[0]['linked_entity_type']
	               for x in notes]):
		qth.makeAction(menu, ('Can only set step when all selected notes '
		                      'belong to same project and to same entity '
		                      'type (Shot or Asset, etc)'))
		return
	note = notes[0]
	if 'project' in note:
		projectname = note['project']['code']
	else:
		projectname = note['projectname']

	steps = config_tasks.get_steps3(note['linked_entity_type'], projectname)

	menu.add_items(steps, 'name', first_empty=False)
	menu.signal_entitymenu_changed.connect(
	    lambda step: set_step_multi(menu, notes, step))
	return menu


def __STEP_MENU_refresh(self, note):
##	entity_ = note['step']
	if 'project' in note:
		projectname = note['project']['code']
	else:
		projectname = note['projectname']

	steps = config_tasks.get_steps3(note['linked_entity_type'], projectname)
	current_step = [st for st in steps if st.code == note['step']]

	if current_step:
		current_step = current_step[0]

	menu = entity_widgets.EntityMenu(self.gui.step_button)
	menu.add_items(steps, 'name', True, current_step)
	self.gui.step_button.setMenu(menu)
	_set_step_button_icon(self, steps, current_step)

	menu.signal_entitymenu_changed.connect(lambda step: set_step(self, note, step))
	menu.signal_entitymenu_changed.connect(lambda step: _set_step_button_icon(self, steps, step))


def _set_step_button_icon(self, steps, current_step):
	if not current_step:
		self.gui.step_button.setIcon(qicons.gui.transparent.getQIcon())
	else:
		icons = [st.icon for st in steps if st.code == current_step['code']]
		if icons:
			self.gui.step_button.setIcon(icons[0].getQIcon())
		else:
			self.gui.step_button.setIcon(qicons.gui.transparent.getQIcon())



_textedit_grow = 15
def TEXTEDIT_on_textedit_sizechange(textedit):
	#LOG('')
	doc_height = textedit.document().size().height()
	grow = 18
##		if doc_height==1:
##			doc_height = 2
##		elif doc_height < 4:
##			grow = 17
##		if doc_height > 10:
##			grow = 14
##		if doc_height > 30:
##			grow = 13
	if doc_height==1:
		doc_height = 2
	elif doc_height < 4:
		grow = 20
	if doc_height > 10:
		grow = 15
	if doc_height > 30:
		grow = 14
	new_height = doc_height * grow
##	if self.heightMin <= docHeight <= self.heightMax:
##	self.box.gui.f_created_at.setText(str('g:%i, d:%i, n:%i' % (grow, doc_height, new_height)))
	textedit.setFixedHeight(new_height + textedit.contentsMargins().top()*2)