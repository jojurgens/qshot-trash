from qshot.api import GigaCache
import qshot.config.projects as pconfig
from qshot.gui.form import entity_form
from .ui import project_form_ui


class VeryNewForm(entity_form.Form):
	entity_type = 'Project'
	uiClass = project_form_ui.Ui_Form

	def populateWidgets(self):
		for column, values in [
			('status', pconfig.statuses()),
			('technique', pconfig.techniques()),
			('project_type', pconfig.project_types()),
			('year', pconfig.years()),
			('resolution', pconfig.resolutions()),
			('fps', pconfig.fps())
			]:
			combo = self.widget.widgets[column]
			combo.populate(values)

		super(VeryNewForm, self).populateWidgets()