# -*- coding: utf-8-*-

from qshot.qt import QtGui, QtCore
import qshot.icons2 as qicons

class _NoteEditArea_base(QtGui.QWidget): # less errors when reloading live code
	signal_request_reload = QtCore.Signal(int)
	signal_reply_saved = QtCore.Signal(int, int, str)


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


def _set_step_button_icon(self, steps, current_step):
	if not current_step:
		self.gui.step_button.setIcon(qicons.gui.transparent.getQIcon())
	else:
		icons = [st.icon for st in steps if st.code == current_step['code']]
		if icons:
			self.gui.step_button.setIcon(icons[0].getQIcon())
		else:
			self.gui.step_button.setIcon(qicons.gui.transparent.getQIcon())



# REMOVED Dec 2, 2015 - from note_edit.py
"""
def __NOTEEDIT_cancel_create_note(self):
	qth.setValue(self.gui.f_subject_edit, '', True)
	qth.setValue(self.gui.f_content_edit, '', True)
	if self._last_shown_note_values:
		# TODO: Also select grid bang
		self.load_note_in_form(self._last_shown_note_values)
	else:
		self.hi de()
	self.set_create_note_mode(False)
	if CONFIG.SET_FOCUS_NOTE_GRID:
		self.DADDY.set_focus_to_grid()


def __on_double_clicked(self, parent, view, index):
	current_selection = self.get_selected_entities()
	if str(current_selection[0]['format']) in ('movie, document'):
		os.startfile(current_selection[0]['path'])
		return

	if current_selection[0]['format'] == 'imseq':
		import qconfig.environment as qenv
		rv = qenv.get_rv()
		import subprocess
		subprocess.Popen('"%s" "%s"' % (rv, current_selection[0]['path']))
		return

	images, startAt = [], 0
	for i, row in enumerate(self.GRID.ENTITY_LIST2):
		img = row['path']
		if Path(img).filetype != 'image':
			continue
		if img==current_selection:
			startAt = i
		images.append(img)

##	IMAGEVIEWER_do_load_shitbang(self, startAt, images)
def __load_imageViewer(self, images, startAt):
	if not self.imageViewer:
		import qshot.qt.imageviewer as imageviewer

		self.imageViewer = imageviewer.MainWindow(None, images, startAt,
		                                          closeOnEscapePressed=True)
		self.imageViewer.show()
	else:
##		self.imageViewer.jumpTo(startAt)
		self.imageViewer.images = images
		self.imageViewer.startAt = startAt
		self.imageViewer.jumpTo(startAt)
		self.imageViewer.raise_()
		self.imageViewer._imageViewer.fitToWindow(force=True)
		self.imageViewer.show()

def IMAGEVIEWER_do_load_shitbang(self, startAt, images):
	LOG('')
	""Note: Just setting self.imageViewer=None after closing caused crashing. So we
	preserve the existing widget for reuse""

	if not self.imageViewer:
		import qshot.qt.imageviewer as imageviewer

		self.imageViewer = imageviewer.MainWindow(None, images, startAt,
		                                          closeOnEscapePressed=True)
		self.imageViewer.show()
	else:
##		self.imageViewer.jumpTo(startAt)
		self.imageViewer.images = images
		self.imageViewer.startAt = startAt
		self.imageViewer.jumpTo(startAt)
		self.imageViewer.raise_()
		self.imageViewer._imageViewer.fitToWindow(force=True)
		self.imageViewer.show()


"""