from qshot.qt import QtGui
import qshot.gui.pages.details_widgets as details_widgets
import qshot.gui.pages.details_scratch as scratch
import qshot.gui.tagEditor2 as tagEditor2
import qshot.qt.widgets.auto_resizing_text_edit as auto_resizing_text_edit


# TODO: Different widgets have slightly diferent signals and behaviour.

# For example, LineEdit has both valueChanged and looseFocus. I'm not sure
# _onTextChanged > is even called

def connectWidgetToSave(self, name, widget):
	"""Adapted from messy ugly ShotDetails `_obfuscate_ShotDetails__connect_editSignal_to_setDirty`.
	TRying to clean up this damn mess"""
	#for name, widget in self.widgets().items():
	#if 'thumbnail' in name:
	#	continue

##	if self.pconfig.HOTKEYS:
##		hotkey = self.pconfig.CONFIG.get(name,
##	                    self.pconfig.CONFIG.get('f_'+name, {})).get('hotkey')
##
##		if hotkey:
##			def focusBunny(widget):
##				widget.setFocus()
##			action = QtGui.QAction(DADDY)
##			action.setShortcut(hotkey)
##			action.triggered[bool].connect(lambda x, w=widget: focusBunny(w)) # pyobfuscate
##			DADDY.addAction(action)

	if isinstance(widget, details_widgets.ComboBox):
		# The ComboBox custom widgets emits signals for changes to lineEdit as well.
		# Use this for all editable combos
		# do we need editFinished or does it emit currentIndexChanged
		print 'Connect form combo', widget.objectName()
		widget.valueChanged.connect(lambda *x: self.emitChanged())

	elif isinstance(widget, QtGui.QComboBox):
		print 'Connect standard combo', widget.objectName()
		widget.currentIndexChanged[str].connect(lambda *x: self.emitChanged())

	elif isinstance(widget, (details_widgets.CompletionTextEdit,
                             details_widgets.LineEdit)):
		print 'Connect custom lineEdit', widget.objectName()
		widget.looseFocus.connect(lambda: self.emitChanged())

	elif isinstance(widget, (QtGui.QCheckBox)):
		print 'Connect custom checkBox', widget.objectName()
		widget.toggled[bool].connect(lambda *x: self.emitChanged())

	elif isinstance(widget, (tagEditor2.TagEditor)):
		print 'Connect custom TagEditor', widget.objectName()
		widget.valueChanged.connect(lambda *x: self.emitChanged())

	else:#f isinstance(QtGui.QWidget) and hasattr(widget, 'setText'):
		print TypeError("98981 - unsupported widget type: '%s' (%s)" \
	                    % (name, str(widget)))

def emitBadaBing(self, saved_changes):
	for k, v in saved_changes.items():
		if k!= 'id':
			args = {'column': {'code': k},
			        'rowdata': self.current_entity,
			        'value': v,
			        'highlight': True}
			self.widget.formSaved.emit(args)

##	self.GRID._on_data_edited({'column': {'code':colname},
##			                   'rowdata': self.current_entity,
##			                   'value':
##
##                              rowdata = {
##                                  'entity_type': 'Shot',
##                                  'id': int(self.gui.f_id.text())},
##                              value = value,
##                              highlight = True)