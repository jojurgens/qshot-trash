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
