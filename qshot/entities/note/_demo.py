from __future__ import print_function

import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.style as qtstyle
import qshot.qt.qthelpers as qth
from qshot.application import QshotApp
import qshot.icons2 as qicons
import qshot.entities.note.note_application as note_app


class _NoteDemoDialog(QtGui.QDialog):
	def __init__(self, parent=None):
		super(_NoteDemoDialog, self).__init__(parent)
		lay = QtGui.QVBoxLayout(self)
		self.gui = _NoteDemoWindow(self)
		lay.addWidget(self.gui)


class _NoteDemoWindow(QtGui.QWidget):
	_showDebugWidget = False
	def __init__(self, parent=None, app=None, config_page=None, showToc=True):
		super(_NoteDemoWindow, self).__init__(parent)
		self.appOld = note_app.NoteGuiApp(parent_widget=self, config_page=config_page,
										  projectname='kutoppen',
										  id_2018=[qshot.__id2__, 'NoteDemo'])
		try:
			self.appOld.gui.window = self
		except AttributeError:
			self.appOld.window = self

		self.config_page = config_page

		self.noteWidget = self.appOld.build(self)

		lay = QtGui.QHBoxLayout(self)
		if showToc:
			self.addToc()
			lay.addWidget(self.tocWidget)
		lay.addWidget(self.noteWidget)
		#self.appOld.restoreSettings()
		self.setWindowTitle('Note Browser')

		for hotkey, callback in [
	        ('Ctrl+S',      'Save Note'),
	        ('Ctrl+N',      'Create Note'),
	        ('Ctrl+K',      'Close Note'),
	        ('Ctrl+R',      'Reply'),
	        ('Ctrl+G',      'Focus Grid'),
	        ('Ctrl+E',      'Focus Subject Line')]:
			action = QtGui.QAction(self)
			action.setShortcut(hotkey)
			action.triggered.connect(lambda x, k=hotkey:
		                             self.noteWidget._on_hotkey_pressed(k))
			self.addAction(action)

	def addToc(self):
		import qshot.qt.projexui.demos.xtree_assetlist as xtree
		self.tocWidget = xtree.assetList(self, self.config_page['projectname'],
										 cached=False)
		self.tocWidget.setMinimumWidth(150)
		self.tocWidget.setMaximumWidth(200)
		self.tocWidget.itemClicked.connect(self.onTocClicked)

	def onTocClicked(self, item, colnum):
		print(item.text(colnum))
		entity = item.data(0, 0)
		self.appOld.set_context(entity, refresh_gui=True)

def demoWindow():
	config_page = {'app_id': (qshot.__id2__, 'Demo/NoteApp'),
	               'gridConfig': {'enableDragXXX': True,
	                              'initialView': '',
	                              'thumbnailRatio': 1.7777777699999999},
	               'name': 'NotePanel',
	               'page_type': 'Shot',
	               'projectname': 'qshot_test_project',
	               'objectName2018': '3ie39w3uidj'
	               }

	def on_note_updated(action, note):
		print('on_note_updated', action, note)
		dhdh = 1021

	qapp = QtGui.QApplication.instance() or QtGui.QApplication([])

	demoWidget = _NoteDemoWindow(None, config_page=config_page)
	demoWidget.resize(500,1000)
	demoWidget.move(100,50)
	demoWidget.appOld.signals.note_updated.connect(lambda *x: on_note_updated(*x))
	qth.addWidgetToolTips(demoWidget)
	qtstyle.applyQshotStyle(demoWidget)
	demoWidget.show()
	qapp.exec_()

COVERAGE = False
if __name__=='__main__':
	if COVERAGE:
		import coverage
		from qshot import Path
		cov_dir = Path(r'C:\qvisten_pipeline\qshot_dump\coverage\notes')
		cov_dir.mkdir()
		cov = coverage.coverage()
		cov.start()
	demoWindow()
	if COVERAGE:
		cov.stop()
		cov.html_report(directory=cov_dir)
		(cov_dir / '_qvisten_pipeline_qshot-dev_qshot_lib_qpath_qpath_backslash_py.html').startfile()



"""
# How to interact with app is a bit all over the place, Im afraid.
# But quite doable to clean it up
import datetime as dt
NOW = dt.datetime.now().strftime('%Y-%m-%d %H.%M.%S')

import qshot
import note_application
note_application.REFRESH_CONTEXT_REFACTOR_1 = True

if __name__=='__main__':
	from qshot.config.projects import default_projects
	app = note_application.NoteApplication(
		id_2018=[qshot.__id2__,'Demo/NoteAppDemo'])
	ctx = app.set_context({'entity_type':'Task',
		                   'id': 105645,
		                   'code': 'q015.5_s047.0_vfx_3d',
						   'project': default_projects['solan3'],
		                   'projectname': 'solan3'})
	note = ctx.notes[0]
	ctx.set_current_note(note)


	ctx0 = app.context
	ctx0_currnote = app.context.current_note

	ctx1_saveNote = app.SAVE(id=note['id'], subject='subject %s' % NOW, content='content %s' % NOW)
	ctx1_saveNote_context = app.context
	ctx1_saveNote_context_currnote = app.context.current_note

	REPLY_TEXT = 'reply %s' % NOW
	ctx2_saveReply = app.save_reply(note['id'], content=REPLY_TEXT)
	ctx2_saveReply_context = app.context
	ctx2_saveReply_context_currnote = app.context.current_note
	ctx2_saveReply
"""
