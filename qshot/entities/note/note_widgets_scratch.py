from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
import qshot.config_tasks as config_tasks
import qshot.gui.widgets as entity_widgets

from qshot.loggers import get_logname, register_logger
_logger = register_logger(get_logname(__file__))
LOG = _logger.debug
"""
def THUMBNAIL_onClicked(self):
	#if not self.imageViewer:
	LOG('')
##	def dialog_closed():
##		self.imageViewer = None
##	if not self.imageViewer:
	images, startAt = [], 0
	for i, img in enumerate(self.THUMBNAILSSSS):
		if img == self.THUMBNAIL:
			startAt = i
		images.append(img[-1]['thumbnail_source'])

	import qshot.qt.imageviewer as imageviewer
	self.imageViewer = imageviewer.load(None, self, images, startAt,
	                                    closeOnEscapePressed=True)
##		self.imageViewer.show()
##		self.imageViewer.closed.connect(dialog_closed)
##	else:
##		# todo: set image in list
##		self.imageViewer.switchImage(self.THUMBNAIL[-1]['path'])
"""

def THUMBNAIL_resizeThumbnail(self):
	# BUG: When resizing Note panel, only the FIRST picture box is called, so
	# the remaining boxes arent resized. Just skip this for now.
	if not hasattr(self, 'PIXMAP'):
		return
	pixmap = self.PIXMAP
	w, h = pixmap.width(), pixmap.height()
	if (w,h) == (0,0):
		print 'Image has no size'
		return
	aspect = w/h
	frame_width = self.parent().width()
	max_width = frame_width - 20
	scale_factor = float(w) / float(max_width)
	max_height = float(h) / scale_factor
	max_width, max_height = map(int, (max_width, max_height))
##	prinxt max_width, max_height, '-', scale_factor
##	if w < 300:
	if max_width > 320:
		max_width = 320
	if max_height > 320:
		max_height = 320
##	if max_width < 220:
##		max_width = 220
##	if max_height < 220:
##		max_height = 220
	self.setFixedWidth(max_width)
	self.setFixedHeight(max_height)
	self.setIconSize(QtCore.QSize(max_width, max_height))
	self._dimensions = {
	    'thumbnail': (w, h),
	    'pixmap': (max_width, max_height),
	    'button': (self.width(),self.height()),
	    'result': (max_width, max_height)
	}
##	print max_height, max_height, self.THUMBNAIL[-1]['thumbnail_path']

"""
def THUMBNAIL_mousePressEvent(self, event):
	LOG('')
	pos = event.pos()
	x, y = pos.x(), pos.y()
	rect = self.rect()
	w,y = rect.width(), rect.y()
##	prinxt (pos.x(),  rect.width()-20, pos.x() >= rect.width()-20),\
##	      (pos.y(), rect.height()-20,  pos.y() >= rect.height()-20)

	if pos.x() >= rect.width()-20 and pos.y() <= rect.height()+20:
		self.scribble()
	else:
		THUMBNAIL_onClicked(self)
"""

"""
def THUMBNAIL_scribble(self):
	LOG('')
	import qshot.qt.scribble as scribble
	#re load(scribble)
	sourcefile = self.THUMBNAIL[-1]['thumbnail_source']#self.THUMBNAIL[-1].get('source', self.THUMBNAIL[-1]['path'])
	self.scribbleWindow = scribble.ScribbleWindow(None, sourcefile, doSaveFile=False)
	self.scribbleWindow.show()
	self.scribbleWindow.signal_saveFile.connect(self.save_annotated_image)
"""

_textedit_grow = 15
def TEXTEDIT_on_textedit_sizechange(textedit):
	LOG('')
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



def STEP_MENU_refresh(self, note):
	#seriously? Recreating whole menu every time
##	entity_ = note['step']

	if not note['linked_entity_type']:
		steps = [] #config_tasks.get_steps_all().values()
	else:
		if 'project' in note:
			projectname = note['project']['code']
		else:
			projectname = note['projectname']

		steps = config_tasks.get_steps3(note['linked_entity_type'],
			                            projectname)

	current_step = [st for st in steps if st.code == note['step']]
	if current_step:
		current_step = current_step[0]

	menu = entity_widgets.EntityMenu(self.gui.step_button)
	menu.add_items(steps, 'name', True, current_step)
	self.gui.step_button.setMenu(menu)
	_set_step_button_icon(self, steps, current_step)

	menu.signal_entitymenu_changed.connect(lambda step: set_step(self, note, step))
	menu.signal_entitymenu_changed.connect(lambda step: _set_step_button_icon(self, steps, step))
##	menu.show()

def STEP_MENU_GRID_refresh(menu, notes):
	menu.clear()
	if not all([x['projectname']==notes[0]['projectname'] for x in notes])\
	   or not all([x['linked_entity_type']==notes[0]['linked_entity_type'] for x in notes]):
		qth.makeAction(menu, 'Can only set step when all selected notes belong to same project and to samme entity type (Shot or Asset, etc)')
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


def set_step(self, note, step):
	import qshot.api.note as note_api
	note_api.set_step(note, step)
	self.signal_request_reload.emit(note['id'])

def set_step_multi(menu, notes, step):
	assert isinstance(notes, (list,tuple))
	import qshot.api.note as note_api
	note_api.set_step(notes, step)
	menu.signal_entitymenu_saved.emit(notes)


def _set_step_button_icon(self, steps, current_step):
	if not current_step:
		self.gui.step_button.setIcon(qicons.gui.transparent.getQIcon())
	else:
		icons = [st.icon for st in steps if st.code == current_step['code']]
		if icons:
			self.gui.step_button.setIcon(icons[0].getQIcon())
		else:
			self.gui.step_button.setIcon(qicons.gui.transparent.getQIcon())


def droppableFrame_dropEvent(self, e):
	LOG('')

	mime = e.mimeData()
	if mime.hasUrls():
		urls = map(unicode, [url.toLocalFile() for url in e.mimeData().urls()])
		print 'DROPEVENT', map(unicode, urls)
		for url in urls:
			self.receivedDrop.emit(url)
	elif mime.hasFormat('application/qgrid_dragdrop'):
		import cPickle
		sourcedata = cPickle.loads(mime.data('application/qgrid_dragdrop').data())
		print 'DROPEVENT application/qgrid_dragdrop'
		import pprint
		print pprint.pformat(sourcedata)

		e.ignore()
	super(self.__class__, self).dropEvent(e)



def IMAGEVIEWER_do_load_shitbang(self, startAt, images):
	LOG('')
	"""Note: Just setting self.imageViewer=None after closing caused crashing. So we
	preserve the existing widget for reuse"""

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