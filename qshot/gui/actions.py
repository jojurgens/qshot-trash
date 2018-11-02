from warnings import warn
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons2
import qshot.gui.widgets as widgets
from qshot import Path
import qshot.config as CONFIG
import qshot.loggers2 as _loggers
LOG = _loggers.getLogger(_loggers.getLogName(__file__))


class SetSails(QtGui.QDialog):
	def __init__(self, parent):
		super(SetSails, self).__init__(parent)
		from qshot.ui.sabeltann_sails_ui import Ui_Dialog
		self.ui = Ui_Dialog()
		self.ui.setupUi(self)
		self.show()

def showSetSailsWindow(mainWindow):
	dlg = SetSails(mainWindow)
	mainWindow.CHILD_WINDOWS_this_is_it_FUCK_YEAH_dictDAMNIT['setSails'] = dlg
	dlg.show()


class showScheduleWindow(qshot.Command):
	"""
	Combines shot_actions.showScheduleBoard() and actions.show_task_status_window()
	"""
	def __init__(self, parent, entity_type='', projectname='', forceTab=False, lazy=False):
		super(showScheduleWindow, self).__init__(parent, lazy=True)
		LOG.info('showScheduleWindow - %s/%s' % (entity_type, projectname))
		self.entity_type = entity_type
		self.projectname = projectname
		self.forceTab = forceTab
		self.window = None
		if not lazy:
			self.main()

	def main(self):
		mainWindow = self.parent

		mainWindow.setCursor(Qt.BusyCursor) # no workie
		QtCore.QTimer.singleShot(5000, lambda: mainWindow.setCursor(Qt.ArrowCursor))
		import qshot.apps.taskstatus.app as app
		taskStatusApp = app.StatusApp()
		window = taskStatusApp.build_gui(parent=mainWindow)

		#window = ts.main(mainWindow, show=False)
		self.registerGuiToMainWindow('TaskStatus', window)

		# TaskStatus signals
		window.afterSelectionChanged.connect(
			lambda *x: mainWindow._command_delegator(
		        'TaskStatuSelectionChanged', x)) # @2qr2-1

		window.signal_loadShot.connect(lambda x: self.shotBoxSelected(x))
		window.signal_shotUpdated.connect(lambda x: self.shotUpdated(x))

		if self.entity_type:
			window.selectTab(self.entity_type, self.projectname, self.forceTab)

		window.show()
		mainWindow.setCursor(Qt.ArrowCursor) # no workie
		self.window = window
		return window

	def shotPage(self):
		page = self.parent.page()
		if page.page_type == 'Shot' and page.projectname == 'hakkebakke':
			return page

	def shotBoxSelected(self, shots):
		shot = shots[0]
		if not shot:
			return
		page = self.parent.page()
		if page.page_type == 'Shot' and page.projectname == 'hakkebakke'\
			and shot['id'] in [x['id'] for x in page.ENTITY_LIST2]:
				page.pageGrid.select_rows_by_id([shot['id']],
				                             emit_selection_changed=True)

		else:
			args = {'sequences': [shot.seqname],
			        'shot_ids': [shot.id]}
			self.parent._command_delegator('jump_to', args)

	def shotUpdated(self, args):
		shotPage = self.shotPage()
		if shotPage:
			shotPage.pageGrid.gridUpdater.injectColumn2017('sched_date', {args['id']: args['sched_date']},
			                                               'showScheduleWindow.shotUpdated')
			shotPage.pageGrid.gridUpdater.injectColumn2017('sched_unit', {args['id']: args['sched_unit']},
			                                               'showScheduleWindow.shotUpdated')


def makeCommandButton(parent, text, callback, icon=None, toolTip='', flat=True, objectName=''):
	# Functionality is similar to makeAction, but instead of an action, it
	# makes a... you know... button
	LOG.debug('makeCommandButton - %s/%s, %s' % (text, callback, toolTip))
	if flat:
		b = widgets.FlatHoverButt(parent)
	else:
		b = QtGui.QPushButton()
	b.clicked.connect(callback)
	#b.setFlat(True)
	b.setText(text)
	if toolTip:
		b.setToolTip(toolTip)
		b.setStatusTip(toolTip)
	if icon:
		b.setIcon(icon)
	if parent and hasattr(parent, 'addWidget'):
		parent.addWidget(b)
	if objectName:
		b.setObjectName(objectName)
	return b


class DragDropToAsset(qshot.Command):
	def __init__(self, parent, asset_id, dropped, lazy=False):
		LOG.nag('DragDropToAsset %s - %s' % (asset_id, dropped))
		self.parent = parent
		self.set_path_root = False
		self.set_path_ref = False
		self.asset = None
		self.asset_id = asset_id
		self.dropped = dropped

		self.popArgs = {'message': "Added '%s' to asset '%s'",
		                'timeout': 10000,
		                'closable': True,
		                'undoable': True,
		                'undo_callback': self.undo}
		if not lazy:
			self.main()

	def main(self):
		dropped = self.dropped
		if not Path(dropped[0]).isdir()\
		   and not any([dropped[0].endswith(x)
		                for x in ('.ma','.mb','.blend','.obj','.ztl')]):
			LOG.nag('Dropped file is not a 3d file - abort')
			return False

		LOG.nag('Handle dropped file')
		asset = self.get_asset(self.asset_id)
		if Path(dropped[0]).isdir():
			self.set_path_root = True
			asset.path_root = Path(dropped[0])
			self.popArgs['message'] = self.popArgs['message'] \
			    % (asset.path_root.name, asset.code)
		else:
			self.set_path_ref = True
			asset.path_ref = Path(dropped[0]).name

			if not asset.path_root:
				self.set_path_root = True
				asset.path_root = Path(dropped[0]).parent

			self.popArgs['message'] = self.popArgs['message'] \
			    % (asset.path_ref, asset.code)

		self.asset.commit()
		self.showPopupThing(self.popArgs)
		self.reloadGrid('_on_received_drop', select_rows=[self.asset_id])
		return True

	def undo(self):
		if self.set_path_root:
			self.asset.path_root = ''
		if self.set_path_ref:
			self.asset.path_ref = ''
		self.asset.commit()
		self.reloadGrid('_on_received_drop_undo')

	def get_asset(self, id):
		from qshot.sql.model import Asset
		self.asset = Asset.find_one(Asset.id==id)
		return self.asset

	def reloadGrid(self, message, **kwargs): # move to new Command
		self.parent.reloadGrid(message, **kwargs)

	def showPopupThing(self, args): # move to new Command
		self.parent.widget.signal_command.emit('showPopupThing', args)

def showCarlosWindow(parent):
	import qshot.projects.solan3.carlos_thumbnails as carlos
	shots = parent.appx.page().ENTITY_LIST2
	shots = [x['id'] for x in shots]
	parent._carlosWindow = carlos._showInQshot(parent, shots)
	#parent._carlosWindow.show()

def extractXsheetDialogue():
	import os
	os.startfile(qshot.ROOT + '/programs/dragon/xsheeet_extract.py')

def createEntity(what, app, parent):
	import qshot.application
	assert isinstance(app, qshot.application.QshotApp)

	import create_entities as cr
	if what=='User':
		widget = cr.CreateUsers(parent, app)
	elif what=='Asset':
		widget = cr.CreateAsset(parent, app, app.projectname)
	elif what=='Sequence':
		widget = cr.CreateSequence(parent, app, app.projectname)
	elif what=='Task':
		widget = cr.CreateConfig(parent, app, app.projectname)
	elif what=='Project':
		import qshot.entities.project.page.project_details as prj
		widget = prj.Demo(parent)

	elif what=='Shot':
		page = app.page()
		if page.page_type != 'Shot':
			app.gui.show_warning('Shots can only be created on the Shot page')
			return
		sequences = sorted(set([x['sequence_id'] for x in page.ENTITY_LIST2]))
		if not sequences:
			app.gui.show_warning('No sequence selected')
			return
		elif len(sequences) > 1:
			app.gui.show_warning('More than one sequence loaded')
			return

		widget = cr.CreateShots(parent, app, app.projectname, sequences[0])

	widget.show()
	return widget