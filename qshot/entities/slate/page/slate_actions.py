import qshot
from qshot.api import slate as api_slate
from qshot.lib.qdebug import widgets as qdebug_widgets
from qshot.qt import QtGui
import qshot.qt.qtwidgets2 as qtw
from qshot import api

def remove_shot(page, shots):
	slatePage = page.HACKSHIT_EntityTabWidget_Page
	slates = slatePage.selectedEntities()
	if len(slates)>1:
		page.showAppMessage('warn', 'Please select only one slate')
		return

	api_slate.remove_entities(slates[0], shots)
	slatePage.reloadGridFromPage(emit_selection_changed=True)



def merge_slates(parent, slates):
	try:
		merged = api_slate.merge_slates(slates)
	except Exception as err:
		if 'Cannot merge slates' in str(err):
			QtGui.QMessageBox.warning(parent, 'Error', str(err), QtGui.QMessageBox.Ok)
		else:
			qdebug_widgets.showTracebackDialog(parent)
		return False
	return merged


def create_slate_dialog(parent, shots, callback=None):
	def show_create_dialog(code='', try_again=False, validated_code=True):
		if try_again:
			msg = 'A slate with this name already exists.\nPlease choose another name'
		elif not validated_code:
			msg = ("Invalid Slate name. The name can't have more than one"
				   "\nunderscore, and no dots or funky letters. Please try again")
		else:
			msg = 'Enter slate name.\nLeave blank to have Qshot set default name'
		code, ok = QtGui.QInputDialog.getText(parent, 'Create Slate', msg,
												 QtGui.QLineEdit.Normal, code)
		return code, ok

	def run():
		code, ok, try_again, validate_code = '', True, False, True
		while 1:
			if not ok:
				return
			code, ok = show_create_dialog(code, try_again, validate_code)

			if not ok:
				return

			validate_code = api_slate.validate_code(code)
			if not validate_code:
				continue

			existing = api.find('Slate', project_id=shots[0]['project_id'], code=code)
			if existing:
				try_again = True
				continue

			slate = api.slate.create_slate(shots[0]['project'], shots, code=code,
											naming=1 if code else 2)
			if callback:
				callback(slate)
			break
		return slate

	class CreatedSlateDialog(QtGui.QDialog):
		def __init__(self, parent):
			super(CreatedSlateDialog, self).__init__(parent)
			with qtw.VBoxLayout(self) as lay:
				self.setLayout(lay)
				lab = qtw.Label('Created Slate %s' % slate.code)
				with qtw.HBoxLayout(self) as lay2:
					qtw.PushButton(self, 'Okay', clicked=self.close)
					qtw.PushButton(self, 'Show Slate', clicked=self.goToSlate)

		def keyPressEvent(self, event):
			if event.key() in [QtCore.Qt.Key_Enter, QtCore.Qt.Key_Return]:
				self.close()
			else:
				super(CreatedSlateDialog, self).keyPressEvent(event)

		def goToSlate(self):
			parent.signal_command.emit('goToPage',
									   {'page': 'Slate',
										'project': shots[0]['project'],
										'textSearch': slate.code})
			self.close()

	slate = run()
	if slate:
		dlg = CreatedSlateDialog(parent)
		dlg.exec_()


def rename_slate_dialog(parent, slate, callback=None):
	def show_name_dialog(code='', try_again=False, validated_code=True):
		if try_again:
			msg = 'A slate with this name already exists.\nPlease choose another name'
		elif not validated_code:
			msg = ("Invalid Slate name. The name can't have more than one"
				   "\nunderscore, and no dots or funky letters. Please try again")
		else:
			msg = 'Enter slate name'
		code, ok = QtGui.QInputDialog.getText(parent, 'Create Slate', msg,
											  QtGui.QLineEdit.Normal, code)
		return code, ok

	if slate['takecount']:
		reply = QtGui.QMessageBox.question(parent, "Careful!",
										   ('It looks like this slate already has takes.'
											'\nRenaming slates that have takes can lead to'
											'\ninfinite amounts of pain and suffering.'
											'\nAre you sure you want to continue?'),
										   QtGui.QMessageBox.Ok | QtGui.QMessageBox.Cancel,
										   QtGui.QMessageBox.Ok)
		if reply==QtGui.QMessageBox.Cancel:
			return

	code, ok, try_again, validate_code = slate['code'], True, False, True
	while 1:
		if not ok:
			return
		code, ok = show_name_dialog(code, try_again, validate_code)

		if not ok:
			return

		validate_code = api.slate.validate_code(code)
		try_again = len(api_slate._slates_with_code(slate, code)) != 0

		if not validate_code:
			continue

		if try_again:
			continue

		api_slate.set_code(slate, code)
		if callback:
			callback(slate)
		break
	return slate