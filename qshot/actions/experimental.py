from qshot import constants, icons2 as qicons
from qshot.qt import QtCore, QtGui, QtWidgets as QtWdg, Qt
import qshot.qt.qthelpers as qth

if 0:
	from qshot.entities.shot.page.shot_actions import open_slatefolder, open_takefolder, launch_dragonframe

def showShotEditor(parent, project=None, sequence=None,
				   entities=None, page=None, **xx):
	import qshot.entities.shot.editor.shot_editor_gui as gui

	if not sequence and entities:
		sequence = entities[0]['seqname']

	dialog = gui.run(parent, project, sequence)

	def selectSequenceOnShotPage(seq):
		page.setSelectedSequences([seq])

	dialog.createdSequence.connect(selectSequenceOnShotPage)
	dialog.selectedSequence.connect(selectSequenceOnShotPage)


class ActionJackson(object):
	@classmethod
	def happyAction(cls, parent,
					commandCallback = None,
					label = '', icon = '',
					tooltip = '',
					enabled = True,
					checkable = False,
					checked = False,
					visible = True,
					actionGroup=None,
					actionName=None,
					shortcut = '',
					shortcut_tooltip = True,
					objectName = '',
					noBool = None, **kwargs):
		if not checkable and noBool is None:
			noBool = True

		if commandCallback is None:
			commandCallback = findCallback(parent)

		label = label or getattr(cls.label, '') or ''
		icon = icon or getattr(cls, 'icon', None)

		if isinstance(icon, qicons.Icon):
			icon = icon.QIcon

		args = locals().copy()
		[args.pop(k) for k in ('cls', 'commandCallback', 'label', 'parent', 'kwargs')]

		action = qth.makeAction(parent, label,
								lambda: commandCallback(cls.executeAction, **kwargs),
								**kwargs)

def findCallback(widget):
	if hasattr(widget, 'commandCallback'):
		return widget.commandCallback
	elif hasattr(widget, '_commandCallback'):
		return widget._commandCallback
	else:
		return findCallback(widget)


class ShowShotEditorDialog(ActionJackson):
	name = constants.DLG_SHOT_EDITOR
	label = 'Create/Edit Shots'
	icon = qicons.actions.new

	@classmethod
	def executeAction(cls, parent, project=None, sequence=None,
					  entities=None, page=None, **xx):

		import qshot.entities.shot.editor.shot_editor_gui as gui

		if not sequence and entities:
			sequence = entities[0]['seqname']

		dialog = gui.run(parent, project, sequence)

		def selectSequenceOnShotPage(seq):
			page.setSelectedSequences([seq])

		dialog.createdSequence.connect(selectSequenceOnShotPage)
		dialog.selectedSequence.connect(selectSequenceOnShotPage)


class ShowLinkEntitiesWindow(ActionJackson):
	assert constants.DLG_LINK_ENTITIES

	@classmethod
	def executeAction(cls, parent, project, entity_type, guiMessage='', **swallow):

		parent.__dict__.setdefault('entityPageDialogs', {})
		key = (entity_type, project['code'])

		if key not in parent.entityPageDialogs:
			import qshot.application
			#app = qshot.core.application.get_app_from_parent(parent)
			func = getattr(qshot.application.EntityWindow, entity_type.lower())
			dlg  =  func(
				parent = parent,
				projectname = project['code'],
				has_sidebar = True,
				auto_load = True,
				hideOnClose = True,
				width = 900, height = 1000,
				exec_ = False
			)

			if guiMessage:
				label = QtWdg.QLabel(guiMessage)
				label.setStyleSheet('color:yellow;font-size:12px')
				dlg.page.gui.page_layout.grid_mainLayout.insertWidget(0, label)

			#dlg.setModal(True)
			#dlg.setWindowTitle('Add %ss' % args['entity_type'].lower())
			parent.entityPageDialogs[key] = dlg
		parent.entityPageDialogs[key].show()

	@classmethod
	def happyAction(cls, parent, commandCallback, entity_type, dragWhat, dropOn):
		guiMessage = ('Drag {dragWhat} from this window and drop on the {dropOn}'
					  ' you want to add them to').format(**locals())

		return qth.makeAction(parent,
							  'Add %s (new style)' % dragWhat.capitalize(),
							  lambda: commandCallback(cls.executeAction, addEntityArgs),
							  qicons.actions.link.QIcon,
							  objectName=parent.objectName()+'/'+constants.DLG_LINK_ENTITIES,
							  noBool=True)


class ShowLinkEntitiesWindow(ActionJackson):
	assert constants.DLG_LINK_ENTITIES

	@classmethod
	def executeAction(cls, parent, project, entity_type, guiMessage='', **swallow):
		parent.__dict__.setdefault('entityPageDialogs', {})
		key = (entity_type, project['code'])

		if key not in parent.entityPageDialogs:
			import qshot.application
			#app = qshot.core.application.get_app_from_parent(parent)
			func = getattr(qshot.application.EntityWindow, entity_type.lower())
			dlg  =  func(
				parent = parent,
				projectname = project['code'],
				has_sidebar = True,
				auto_load = True,
				hideOnClose = True,
				width = 900, height = 1000,
				exec_ = False
			)

			if guiMessage:
				label = QtWdg.QLabel(guiMessage)
				label.setStyleSheet('color:yellow;font-size:12px')
				dlg.page.gui.page_layout.grid_mainLayout.insertWidget(0, label)

			#dlg.setModal(True)
			#dlg.setWindowTitle('Add %ss' % args['entity_type'].lower())
			parent.entityPageDialogs[key] = dlg
		parent.entityPageDialogs[key].show()

	@classmethod
	def happyAction(cls, parent, commandCallback, entity_type, dragWhat, dropOn, label=''):
		addEntityArgs = {
			'entity_type': entity_type,
			'guiMessage': ('Drag {dragWhat} from this window and drop on the {dropOn}'
						   ' you want to add them to').format(**locals())
			}

		return qth.makeAction(parent,
							  label or 'Add %s (new style)' % dragWhat.capitalize(),
							  lambda: commandCallback(cls.executeAction, addEntityArgs),
							  qicons.actions.link.QIcon,
							  objectName=parent.objectName()+'/'+constants.DLG_LINK_ENTITIES,
							  noBool=True)


# This is actually a bit too complicated maybe for simple actions
class ShowCarlosWindow(ActionJackson):

	@classmethod
	def executeAction(cls, parent, entities, **swallow):
		import qshot.projects.solan3.carlos_thumbnails as carlos
		shots = [x['id'] for x in entities]
		parent._carlosWindow = carlos._showInQshot(parent, shots)


class ExportEditorialMovs(QtCore.QObject):
	assert constants.EXPORT_EDITORIAL_MOV

	@classmethod
	def executeAction(cls, parent, entities, selectedEntities, **xx):
		import qshot.apps.export_versions_to_mov.submit_version as sub

		if entities[0]['entity_type']=='Version':
			versions = [x['id'] for x in selectedEntities]
		else:
			versions = []
			for shot in cls.selectedEntities():
				if shot['version_latest'] != 'deferred_load':
					versions.append(shot['version_latest']['id'])

		name = 'QShot Editorial Movs (%s)' % dt.datetime.now().strftime('%b %d, %H:%M')
		result = sub.run(None, versions=versions, batch_name=name, force=True)

		if result:
			import qshot.qt.widgets.dialogs as dlgs
			joblines = []
			for job in result:
				joblines.append('<br><font color=lightgrey>{_id}:</font> '
								'<br><font color=lightblue>{Props[Name]}</font>'
								.format(**job))
			message = ('Submitted {count} Deadline jobs to batch'
					   ' <font color=yellow>{batchname}</font>'
					   '<br>{jobs}').format(count=len(result),
											batchname=job['Props']['Batch'],
											jobs='<br>'.join(joblines))
			dlg = dlgs.TextDialog2(parent,
								   title='How very efficient Qshot can be',
								   text=message,
								   icon=qicons.apps.deadline.QIcon,
								   html=True, width=666, height=230)
			dlg.exec_()

	def happyAction(cls, callback):
		pass


def actionFactory(parent, label, icon, commandCallback, function):
	return qth.makeAction(parent, label,
						  lambda: commandCallback(function),
						  icon, )
