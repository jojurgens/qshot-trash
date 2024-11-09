"""Various shot related commands. All of these are mean to be run in a gui,
and takes a QWidget as their first argument"""

# -*- coding: utf-8-*-
import six

import os, sys
import qshot
from qshot import Path, C
from qshot import api
from qshot.qt import QtGui, QtCore
import qshot.filesys.open_dir as opendir_actions
import qshot.filesys.open_dir_2021 as opendir_actions_2021
import qshot.icons2 as qicons
import qshot.icons2 as qicons2
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets2 as qtw

from qshot import loggers
from qshot.qsix import unicode
from qshot.qsix import basestring
from qshot.qsix import range2
from qshot.qsix import reload
LOG = loggers.getLogger(__name__)


def split_shot(parent, shot):
	"""Split shot and open dialog for naming new shot."""
	LOG.info('')
	import qshot.editorial.modify_shots as modify_shots
	import qshot.qt.qthelpers as qth
	import qshot.gui.ui.shot_split_ui
	new_shotname = ''
	if shot['code'].endswith('.0'):
		from qshot.api.find import _fnd
		dot_5 = _fnd('Shot', code=shot['code'][:-1]+'5',
		             project_id=shot['project_id'])
		if not dot_5['records']:
			new_shotname = shot['code'][:-1] + '5'

	class SplitShotDialog(QtGui.QDialog):
		"""Dialog to set start frame and name for a new split shot."""
		shotCreated = QtCore.Signal(object)
		def __init__(self, parent, shot, new_name=''):
			"""Initialize dialog, setup GUI, and set shot data."""
			super(SplitShotDialog, self).__init__(parent)
			LOG.info('')
			self.shot = shot
			self.gui = qshot.gui.ui.shot_split_ui.Ui_Dialog()
			self.gui.setupUi(self)

			self.gui.l_source_shot.setText('Split Shot %s' % shot['code'])
			self.gui.w_shotname.setText(new_name)
			self.gui.w_startframe.setValue(-1)
			if shot.get('version_latest'):
				self.gui.w_version_id.setValue(shot['version_latest']['id'])

		def accept(self):
			"""Validate input and create a new split shot."""
			LOG.info('')
			code = qth.getValue(self.gui.w_shotname)
			startframe = qth.getValue(self.gui.w_startframe)
			versions = qth.getValue(self.gui.w_version_id)
			try:
				shot = modify_shots.split_shot(self.shot['project'], self.shot,
					                           second_shot_startframe = startframe,
					                           second_shot_name = code,
					                           versions = versions)
			except Exception as err:
				QtGui.QMessageBox.critical(self, 'Error', str(err),
										   QtGui.QMessageBox.Ok)
				six.reraise(*sys.exc_info())

			self.shotCreated.emit(shot)
			self.close()

	dialog = SplitShotDialog(parent, shot, new_shotname)
	dialog.setModal(False)
##	def callback(new_shot):
##		"""Emit signal to reload page with new shot."""
##		{'select_rows': [shot['id'], new_shot['id']]})
##	dialog.shotCreated.connect(callback)
	parent._split_shot_dialog = dialog
	dialog.show()


def create_subshots(parent, shot):
	"""Create subshots of a given shot. This was used on Solan 3 but is no longer supported"""
	class CreateSubshotDialog(QtGui.QDialog):
		"""Dialog to specify new subshot names."""
		ok = QtCore.Signal(list)

		def __init__(self, parent):
			"""Initialize dialog to input names for new subshots."""
			super(CreateSubshotDialog, self).__init__(parent)
			LOG.info('')
			lay = QtGui.QVBoxLayout(self)
			self.setLayout(lay)

			self.label = QtGui.QLabel(('Enter the names for the shots you want to create.\n'
			                           'You can use q001.0_s001.0b, q001.0_s001.0c, etc'), self)
			lay.addWidget(self.label)
			self.shotLineEdits = []
			for i in range2(4):
				self.shotLineEdits.append(QtGui.QLineEdit(self))
				lay.addWidget(self.shotLineEdits[-1])

			self.buttonBox = QtGui.QDialogButtonBox(self)
			self.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Ok |  QtGui.QDialogButtonBox.Cancel)
			self.buttonBox.accepted.connect(self.accept)
			self.buttonBox.rejected.connect(self.reject)
			lay.addWidget(self.buttonBox)

		def accept(self):
			"""Collect subshot names and emit creation signal."""
			LOG.info('')
			childnames = [w.text() for w in self.shotLineEdits if w.text()]
			if not childnames:
				QtGui.QMessageBox.critical(self, 'Buuuaaargggh',
					                       'Enter some names, you bozo',
					                       QtGui.QMessageBox.Ok)
			else:
				self.ok.emit(childnames)

	def do_it(parent, shot, childnames):
		"""Create subshots in the database."""
		LOG.info('')
		import qshot.api
		try:
			qshot.api.shot.create_subshots(shot, childnames)
		except Exception as err:
			if isinstance(err, (qshot.exc.UserError, qshot.exc.ArgumentError, qshot.exc.UniqueNameError)):
				QtGui.QMessageBox.critical(parent, err.__class__.__name__,
				                           unicode(err), QtGui.QMessageBox.Ok)
				return
			else:
				QtGui.QMessageBox.critical(parent, 'Error', repr(err),
				                           QtGui.QMessageBox.Ok)
				six.reraise(*sys.exc_info())

		QtGui.QMessageBox.information(parent, 'Done',
		                              'Created %i subshots' % len(childnames),
			                           QtGui.QMessageBox.Ok)
		parent.signal_reloadData.emit()

	dialog = CreateSubshotDialog(parent)
	dialog.setWindowTitle(shot['code'])
	dialog.setWindowIcon(qicons.shotgun.Shot_duplicate.getQIcon())
	dialog.ok.connect(lambda x: do_it(parent, shot, x))

	dialog.setModal(False)
	parent._create_subshots_dialog = dialog
	dialog.show()


def apply_audio(menu):
	"""Dialog to apply audio to selected entities."""
	LOG.info('')

	class Dialog(QtGui.QDialog):
		"""Dialog to input path of audio file."""
		goBaby = QtCore.Signal(dict)

		def __init__(self, parent):
			"""Initialize dialog for audio file input."""
			super(Dialog, self).__init__(parent)
			layout = QtGui.QVBoxLayout(self)
			self.inputField = QtGui.QLineEdit()
			self.butt = QtGui.QPushButton('Apply')
			self.butt.clicked.connect(self.save)
			layout.addWidget(self.inputField)
			layout.addWidget(self.butt)
			self.setLayout(layout)

		def save(self, *x):
			"""Apply audio path to selected entities."""
			path = self.inputField.text()
			if not Path(path).exists():
				QtGui.QMessageBox.critical(menu.parent(), 'Error',
				                              '%s could not be found' % path,
				                              QtGui.QMessageBox.Ok)
			api.shot.apply_audio(menu.selectedEntities(), path)
			self.close()

	dialog = Dialog(menu.parent())
	pos = QtGui.QCursor.pos()
	dialog.move(pos)
	dialog.setModal(True)
	dialog.show()

def _create_take_action(menu):
	"""Add actions to menu for handling shot versions and folders."""
	import qshot.filesys.open_dir_2021 as opdir

	is_shot = menu.first.sourcedata['entity_type']=='Shot' # not Cut or something - CutPage hack 38292
	if menu.first.sourcedata['entity_type']=='Slate':
		return
	def emit_command(what):
		menu.signal_command.emit(what, {})

	versions = [row['sourcedata']['version_latest'] \
	            for row in menu.selected if row['sourcedata']['version_latest']]

	qth.makeAction(menu, 'Open Shot Folder',
	               lambda *x: emit_command('open_dir'),
                   qicons.actions.nounproject_folder_open.getQIcon())

	from qshot.apps.sm import _GRINI_MOVIES
	if menu.first.sourcedata['projectname'] in _GRINI_MOVIES:
		qth.makeAction(menu, 'Open Dragon Project Folder',
						lambda *x: opdir.open_slatefolder(menu),
						qicons.apps.dragon_framefolder_16)
	else:
		qth.makeAction(menu, 'Open Slate Folder',
						lambda *x: opdir.open_slatefolder(menu),
						qicons.apps.dragon_framefolder_16)

	ac, _ = opendir_actions_2021.makeVersionFolderActions(menu, versions, imseqOnly=True)
	ac.setText('Open Current Version')
	menu.addSeparator()


	if is_shot:
		def createSlate():
			import qshot.entities.slate.page.slate_actions as slate_actions
			slate_actions.create_slate_dialog(parent = menu,
											  shots = menu.selectedEntities(),
											  callback = lambda sl: menu.signal_reloadData.emit())

		qth.makeAction(menu, 'Create Slate', createSlate,
					   qicons.film.camera_negative)
	menu.addSeparator()

def errorMessage(parent, error):
	LOG.debug(error)
	if isinstance(error, Exception):
		error = repr(error)
	if isinstance(error, (list,tuple)):
		error = '\n'.join(error)
	QtGui.QMessageBox.critical(parent, 'Error', error)


def validateSelection(daddy, daddyWidget=None):
	"""Validate if any entities are selected in gui."""
	LOG.debug('')
	daddyWidget = daddyWidget or daddy
	slected = daddy.selectedEntities()
	if not slected:
		errorMessage(daddyWidget, "Nothing selected")
		return False
	return True


def move_to_sequence(daddy, daddyWidget=None):
	"""Move selected shots to a specified sequence."""
	LOG.info('')
	import qshot.entities.shot.shot_commands as shot_commands

	daddyWidget = daddyWidget or daddy
	slected = daddy.selectedEntities()
	if not validateSelection:
		return

	project_id = set([x['project_id'] for x in slected])
	if len(project_id)>1:
		errorMessage(daddyWidget, "Selected shots belong to more than one project")
		return

	text, ok = QtGui.QInputDialog.getText(daddy, 'Move to Sequence', 'Sequence Name:')
	if not ok:
		return

	happy = shot_commands.move_to_sequence(list(project_id)[0], text, slected,
	                                       error_callback = lambda x: errorMessage(daddyWidget, x))
	if happy:
		QtGui.QMessageBox.information(daddyWidget, 'Happy sucker',
		                              ('Moved shots.\nPlease rename/renumber them now.'))
		daddy.signal_reloadData.emit()


def set_sequence_prefix(daddy, daddyWidget=None, showWarning=True):
	"""Set sequence prefix on shots based on parent sequence."""
	LOG.info('')
	import qshot.entities.shot.shot_commands as shot_commands

	daddyWidget = daddyWidget or daddy
	entities = daddy.entities()
	app = qshot.get_app(daddyWidget)
	seq_id = set([x['sequence_id'] for x in entities])
	if len(seq_id)>1:
		errorMessage(daddyWidget, "Currently displayed shots belong to more than one sequence")
		return

	reply = QtGui.QMessageBox.question(
		app.window, "Careful!",
		'Are you certain you want to set the sequence prefix on each shot '
		'name to match the parent sequence? Please ensure that this does '
		'not result in any duplicate shot names!'
	)
	if reply==QtGui.QMessageBox.No:
		return

	result = shot_commands.set_sequence_prefix(entities)
	if isinstance(result, basestring):
		errorMessage(daddyWidget, result)
	else:
		daddy.signal_reloadData.emit()


def rename_shots(daddy, daddyWidget=None):
	"""Rename and renumber shots in the sequence."""
	LOG.info('')
	import qshot.entities.shot.shot_commands as shot_commands

	daddyWidget = daddyWidget or daddy
	view = daddy.parent()
	entities = view.CONTROLLER.sourceData()
	app = qshot.get_app(daddyWidget)

	seq_id = set([x['sequence_id'] for x in entities])
	if len(seq_id)>1:
		errorMessage(daddyWidget, "Currently displayed shots belong to more than one sequence")
		return

	reply = QtGui.QMessageBox.question(
		app.window, "Careful!",
		'<h3>DANGER!</h3>'
		'Are you sure you want to rename the shots in sequence %s?<br><br>'
		'All shots wil be renumbered and prefixed with the '
		'sequence name according to the order they are <i>currently</i>. '
		'shown - so make sure you sort correctly them by name, cut point, '
		'or any other column first.<br><br>'
		'Please, only do this if you fully understand how this works '
	   ' and know how to fix it if something goes wrong!'
	   ) % (entities[0]['seqname']
	)
	if reply==QtGui.QMessageBox.No:
		return

	happy = shot_commands.rename_shots(entities, daddyWidget)
	if happy:
		daddy.signal_reloadData.emit()


def apply_shot_lengths(parent, shots, callback=None):
	"""Apply new in/out points to shots based on 'Frames' values."""
	from qshot.editorial import tools
	msg = (
		"This will set new in/out points on the shots\n"
		"in the current sequence, based on the 'Frames'\n"
		"value on each selected shot."
	)

	class Dialog(QtGui.QDialog):
		"""Dialog for setting start frame for shot lengths."""

		def __init__(self, parent, shots):
			"""Initialize dialog for start frame input and preview."""
			super(Dialog, self).__init__(parent)
			self.shots = shots
			with qtw.VBoxLayout(self) as lay:
				self.setLayout(lay)
				qtw.Label(msg)
				with qtw.HBoxLayout():
					qtw.Label('Start Frame', self)
					self.startFrame = qtw.SpinBox(self, minimum=0, maximum=99999,
												  value=shots[0]['cut_in'] or 0,
												  valueChanged=self.refreshPreview)
				self.preview = qtw.TextBrowser(self)
			self.buttonBox = QtGui.QDialogButtonBox(self)
			self.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Ok | QtGui.QDialogButtonBox.Cancel)
			self.buttonBox.accepted.connect(self.accept)
			self.buttonBox.rejected.connect(self.reject)
			lay.addWidget(self.buttonBox)
			self.refreshPreview()

		def refreshPreview(self, *x):
			"""Refresh the preview with updated shot length info."""
			reload(tools)
			text = tools.apply_shot_lengths(self.startFrame.value(), self.shots, preview=True)
			self.preview.setPlainText(text)

		def accept(self):
			"""Apply shot length changes."""
			self.hide()
			reload(tools)
			changes = tools.apply_shot_lengths(self.startFrame.value(), self.shots, preview=False)
			if callback:
				callback()
			super(Dialog, self).accept()

	dlg = Dialog(parent, shots)
	dlg.show()


def addAssets(page, targetRow, selectedRows, addEntities):
	"""Link entities to a target row."""
	# FixMe: maybe move this whole thing to Page? Or first part to api? Certainly doesnt belong here!
	# A bit similar to shotform_assetboxes.save(),
	# but that is being phased out, so we have another version here
	LOG.info('')
	import qshot.api as api
	if targetRow['id'] in [x['id'] for x in selectedRows]:
		# Assign dropped entities on all selected rows
		targetEntities = selectedRows
	else:
		targetEntities = [targetRow]

	targetEntities = api.resolve(targetEntities[0]['entity_type'],
								 targetEntities, project=page.project)
	addEntities = api.resolve(addEntities[0]['entity_type'],
							  addEntities, project=page.project)

	updateRowData = []
	if targetEntities[0]['entity_type']=='Shot':
		for target in targetEntities:
			target.assets.extend(addEntities)
			#updateRowData[target.id] = {'assets': [x.extract() for x in target.assets]}
			#updateRowData.append({'assets': [x.extract() for x in target.assets]})
			updateRowData.append({
				'id': target['id'],
				qshot.RELX+'assets': [x.extract() for x in target.assets]})

	elif targetEntities[0]['entity_type']=='Asset' and addEntities[0]['entity_type']=='Shot':
		for target in targetEntities:
			target.shots.extend(addEntities)

	elif targetEntities[0]['entity_type']=='Slate':
		for target in targetEntities:
			qshot.api.slate.set_shots(target, target.shots + addEntities, commit=True)
			updateColumns = ('code', 'name', 'seqcount', 'seqnames', 'shortname',
							 'shotnames', 'shotcount', 'assetnames',
							 'updated_at', 'updated_by_str',
							 'updated_by_id', 'id', 'entity_type')
			newData = dict((k, getattr(target, k, None)) for k in updateColumns)
			updateRowData.append(newData)

	targetEntities[0].commit()

	# FixMe: This maybe belongs on page class
	# FixMe: Put updateRows and other imnportant update things on Page, so that
	# it's done simultaneously on main grid and form grid?
	assert C.QGRID_UPDATEROWS
	page.PANELS._mainGrid()._gridUpdateRows(updateRowData, highlight=True,
											caller='shot_actions.addAssets') # reloadRefactor

	detailsGrid = page.PANELS._detailsGrid()
	if detailsGrid:
		assert C.QGRID_UPDATEROWS
		detailsGrid._gridUpdateRows(updateRowData, highlight=True,
									caller='shot_actions.addAssets') # reloadRefactor
		details = page.PANELS._detailsTab()
		details._loadShotPanel(details.current_entity, force=True)

	# Reload LinkedAssetsTab subtab
	if targetEntities[0]['entity_type']=='Shot' and addEntities[0]['entity_type']=='Asset':
		from qshot.gui.pages.tabs import TABNAMES, LazyWidget
		tab = page.PANELS._bottomPane().tabs[TABNAMES.shotPage_linkedAssets]
		# No point reloading unless the target we added addEntities to is actually selected
		if not isinstance(tab, LazyWidget):
			if any([s['id']==target.id for s in page._pageSelectedEntities()]):
				tab.loadPanel(page._pageSelectedEntities())
	else:
		page.reloadGridFromPage(emit_selection_changed=True)


##def addAssets(page, targetRow, selectedRows, assets):
##	# A bit similar to shotform_assetboxes.save(),
##	# but that is being phased out, so we have another version here
##	LOG.info('')
##	import qshot.api as api
##	if targetRow['id'] in [x['id'] for x in selectedRows]:
##		# Assign dropped assets on all selected rows
##		shots = selectedRows
##	else:
##		shots = [targetRow]
##
##	shots = api.resolve('Shot', shots, project=page.project)
##	assets = api.resolve('Asset', assets, project=page.project)
##
##	updateRowArgs = {
##		'key': 'assets',
##		'new_data': {},
##		'caller': 'shot_actions.addAssets',
##		'highlight': True
##	}
##	for shot in shots:
##		shot.assets.extend(assets)
##		shot.commit()
##		updateRowArgs['new_data'][shot.id] = [x.extract() for x in shot.assets]
##
##	# All this refresh gui code all over the place...
##	page.PANELS._mainGrid().gridUpdater.injectColumn2017(**updateRowArgs)
##
##	detailsGrid = page.PANELS._detailsGrid()
##	if detailsGrid:
##		detailsGrid.gridUpdater.injectColumn2017(**updateRowArgs)
##		details = page.PANELS._detailsTab()
##		details._loadShotPanel(details.current_entity, force=True)
##
##	# Reload LinkedAssetsTab subtab
##	from qshot.gui.pages.tabs import TABNAMES, LazyWidget
##	tab = page.PANELS._bottomPane().tabs[TABNAMES.shotPage_linkedAssets]
##	# No point reloading unless the shot we added assets to is actually selected
##	if not isinstance(tab, LazyWidget):
##		if any([s['id']==shot.id for s in page._pageSelectedEntities()]):
##			tab.loadPanel(page._pageSelectedEntities())