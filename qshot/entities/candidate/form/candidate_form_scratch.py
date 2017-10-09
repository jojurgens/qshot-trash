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
		widget.valueChanged.connect(
	        lambda combo, value, key=name: scratch.save(DADDY, combo, key, value))

	elif isinstance(widget, QtGui.QComboBox):
		print 'Connect standard combo', widget.objectName()
		widget.currentIndexChanged[str].connect(
	        lambda value, n=name, w=widget: scratch.save(DADDY, w, n, value))

	elif isinstance(widget, (details_widgets.CompletionTextEdit,
                             details_widgets.LineEdit)):
		print 'Connect custom lineEdit', widget.objectName()
		widget.valueChanged.connect(lambda w=widget: self.set_dirty(True, w))
		widget.looseFocus.connect(lambda *x: self._on_widget_lost_focus(*x))

	elif isinstance(widget, (QtGui.QCheckBox)):
		print 'Connect custom checkBox', widget.objectName()
		widget.toggled[bool].connect(lambda x, w=widget: DADDY.save(w, x))

	elif isinstance(widget, (tagEditor2.TagEditor)):
		print 'Connect custom TagEditor', widget.objectName()
		widget.valueChanged.connect(lambda *x: self._on_widget_lost_focus(*x))

	else:#f isinstance(QtGui.QWidget) and hasattr(widget, 'setText'):
		print TypeError("98981 - unsupported widget type: '%s' (%s)" \
	                    % (name, str(widget)))