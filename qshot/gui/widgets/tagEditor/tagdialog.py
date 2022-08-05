import qshot
from qshot.constants import TAG_SEPARATOR as SEPARATOR
from qshot.qt import QtGui as QtGui, QtCore as QtCore
# Tageditor12 really IS tageEditor 1 here!
from . import TagEditor1, TagEditor4


class TagDialog(QtGui.QDialog):
	"""Dialog for editing tags (usually on multiple selected grid rows),
	with Add, remove and Replace radioButtons"""
	tagDialogValueChanged = QtCore.Signal(str, list)

	def __init__(self, parent, APPX,
	             column = None,
	             entity_type = None,
	             project_id = None,
	             dataClass = None,
	             setDefaultCompleter = True, **kwargs):
		super(TagDialog, self).__init__(parent)
		if APPX is None:
			# FixMe: Do we actually need app here? It's being passed to TagEditor4
			APPX = qshot.core.get_app_from_parent(self)
		self.appx = qshot.core.connect_to_app2(self, APPX, 'TagDialog')

		self.resize(197, 143)
		self.setWindowTitle('Edit Tags')
		self.verticalLayout = QtGui.QVBoxLayout(self)
		self.horizontalLayout = QtGui.QHBoxLayout()
		self.verticalLayout.addLayout(self.horizontalLayout)

		self.f_add = QtGui.QRadioButton(self)
		self.f_add.setText('Add')
		self.f_add.setChecked(True)
		self.horizontalLayout.addWidget(self.f_add)

		self.f_replace = QtGui.QRadioButton(self)
		self.f_replace.setText('Replace')
		self.horizontalLayout.addWidget(self.f_replace)

		self.f_remove = QtGui.QRadioButton(self)
		self.f_remove.setText('Remove')
		self.horizontalLayout.addWidget(self.f_remove)

		self.f_clear = QtGui.QRadioButton(self)
		self.f_clear.setText('Clear')
		self.horizontalLayout.addWidget(self.f_clear)

		from . import BETA1
		if BETA1 or column in ('var_groom', 'var_look'):
			# Cheap hack while we still have a whole bunch of differnt versons of the TagEditor
			self.tagEdit = TagEditor4(self)
			self.tagEdit.setObjectName('TagDialog/TagEditor1')

			# Arguments that are passed to the QCompleter and used by the loader
			loaderArgs = {
				'column': column,
				'entity_type': entity_type,
				'project_id': project_id
			}
			self.tagEdit.setCompleter(loaderArgs=loaderArgs)

		else:
			self.tagEdit = TagEditor1(self, self.appx)
			self.tagEdit.setObjectName('TagDialog/TagEditor1')
			self.tagEdit.setCompleterClass(None, column=column,
										   instaLoad=True,
										   entity_type=entity_type,
										   project_id=project_id)

		self.verticalLayout.addWidget(self.tagEdit)
		self.buttonBox = QtGui.QDialogButtonBox(self)
		self.buttonBox.setOrientation(QtCore.Qt.Horizontal)
		self.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Cancel | QtGui.QDialogButtonBox.Ok)
		self.verticalLayout.addWidget(self.buttonBox)
		self.buttonBox.accepted.connect(self.accept)
		self.buttonBox.rejected.connect(self.reject)

		def _enableTagEdit(*x):
			self.tagEdit.setDisabled(self.f_clear.isChecked())
		for w in (self.f_clear, self.f_remove, self.f_add, self.f_replace):
			w.clicked.connect(_enableTagEdit)

	def accept(self, *x):
		for k in ('f_add', 'f_replace', 'f_remove', 'f_clear'):
			if getattr(self, k).isChecked():
				operation = k[2:]
		# bug: If user clicks Ok, but the editor is active, we may not get hold of that tag
		tg = self.tagEdit
		#QtGui.QApplication.processEvents()
		self.f_remove.setFocus()
		self.tagDialogValueChanged.emit(operation, self.tagEdit.tags())
		super(TagDialog, self).accept(*x)


def showTagDialog(menu, entities, column, caller):
	"""Multi edit dialog, available when right clicking multiple rows in grid"""

	def editorCallback(menu, operation, tags, entities):
		#print operation, tags, len(entities)
		import qshot.api._base as api
		tags = [t.strip() for t in tags]

		for e in entities:
			# hacky ha ha
			if operation=='clear':
				tagstr = ''
			elif operation == 'replace':
				tagstr = SEPARATOR.join([t.strip() for t in tags if t])
			else:
				taglist = [t.strip() for t in (e[column] or '').split(SEPARATOR) if t]
				for t in tags:
					if operation == 'add' and t not in taglist:
						taglist.append(t)
					elif operation == 'remove' and t in taglist:
						taglist.pop(taglist.index(t))
				tagstr = SEPARATOR.join(taglist)

			if tagstr != e[column]:
				menu.signal_command.emit('save_multiple_sep2014',
					                     {'entities':[(e['entity_type'], e['id'])],
					                      'key':column,
					                      'value': tagstr,
					                      'hello': 'tagDialog/editorCallback-2e13'})

		##try:
		##	afterDelegateSetValue(menu.parent(), taglist)
		##except Exception as err:
		##	print(repr(err))

	entities = [ x.sourcedata for x in menu.selected ]
	app = getattr(menu, 'APP', getattr(menu, 'APP_HACK'))
	project_id = None if entities[0]['entity_type']=='Computer' else entities[0]['project_id']
	widget = menu.tagEditor = TagDialog(menu, app, column,
										entities[0]['entity_type'],
										project_id)
	widget.tagDialogValueChanged.connect(lambda operation,
										 tags: editorCallback(menu, operation, tags, entities))
	widget.show()
	#menu.tagEditor.tagEdit.setFocus()

	editItem = widget.tagEdit.createItem()
	if editItem:
		widget.tagEdit.setCurrentItem(editItem)
		widget.tagEdit.editItem(editItem)


##def afterDelegateSetValue(view, tags):
##	qshot.RAISE_HELL('This IS used')
##	return
##	boxes = view.topLevelWidget().currentPage().sidebar.boxes
##	if 'tags' not in boxes:
##		return
##	box = boxes['tags']
##	currentTags = box.listWidget.values
##	currentTagsLen = len(currentTags)
##	#if any([t not in currentTags for t in tags]):
##	for t in tags:
##		currentTags.append(t)
##	currentTags = sorted(set(currentTags))
##	if len(currentTags) != currentTagsLen:
##		# this won't remove tags
##		view.topLevelWidget().currentPage().sidebar.boxes['tags'].load(currentTags)
