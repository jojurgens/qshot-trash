import qshot
from qshot.qt import QtGui
import qshot.api.slate as sl

def remove_shot(page, shots):
	slatePage = page.HACKSHIT_EntityTabWidget_Page
	slates = slatePage.selectedEntities()
	if len(slates)>1:
		page.showAppMessage('warn', 'Please select only one slate')
		return

	updatedSlate = sl.remove_entities(slates[0], shots)

	slatePage.reloadWholeShit()


def merge_slates(parent, slates):
	import qshot.api.slate as api_slate
	reload(api_slate)
	try:
		merged = api_slate.merge_slates(slates)
	except Exception as err:
		if 'Cannot merge slates' in str(err):
			QtGui.QMessageBox.warning(parent, 'Error', str(err), QtGui.QMessageBox.Ok)
		else:
			app = qshot.core.get_app_from_parent(parent)
			app.gui.show_traceback(err, raise_exception=True)
		return False
	return merged