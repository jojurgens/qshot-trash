# -*- coding: utf-8-*-

from qshot.qt import QtGui, QtCore
import qshot.icons2 as qicons


def set_step(self, note, step):
	import qshot.api.note as note_api
	note_api.set_step(note, step)
	self.signal_request_reload.emit(note['id'])

def set_step_multi(menu, notes, step):
	assert isinstance(notes, (list,tuple))
	import qshot.api.note as note_api
	note_api.set_step(notes, step)
	menu.signal_entitymenu_saved.emit(notes)


def get_step_from_text(text, steps):
	if not steps\
	   or (' ' not in text and ':' not in text):
		return '', None

	if ' ' not in text and ':' not in text:
		return '', None
	firstword = firstword2 = text.strip().split(' ')[0].split(':')[0].lower()
	if firstword=='clean':
		firstword2 = 'cleanup'
	if firstword=='edit':
		firstword2 = 'editorial'

	if firstword2 in [x['code'] for x in steps]:
		return firstword, [x for x in steps if x['code']==firstword2][0]
	return '', None


def _set_step_button_icon(self, steps, current_step):
	if not current_step:
		self.gui.step_button.setIcon(qicons.gui.transparent.getQIcon())
	else:
		icons = [st.icon for st in steps if st.code == current_step['code']]
		if icons:
			self.gui.step_button.setIcon(icons[0].getQIcon())
		else:
			self.gui.step_button.setIcon(qicons.gui.transparent.getQIcon())