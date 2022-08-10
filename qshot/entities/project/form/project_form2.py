from qshot.gui.form import entity_form2
from .ui import project_form_ui


class VeryNewForm(entity_form2.Form):
	uiClass = project_form_ui.Ui_Form

	##def __init__(self, parent, app, fittePiss):
	##	self.appx = app
	##	from qshot.sql.schema import SCHEMA
	##	self.schema = SCHEMA[self.entity_type]
	##	self.current_entity = None # is this used?
	##	self._initialValues = None
	##	self._columns = {}
	##	self.formValues = {}
    ##
	##	self.widget = fittePiss
	##	self.widget.formChanged.connect(lambda x: self.saveForm(x))
	##	self.populateWidgets()