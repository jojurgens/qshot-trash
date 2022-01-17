import qshot.entities.version.page.form.version_form as version_form

class Form(version_form.Form):
	entity_type = 'PlayItem'

	def loadForm(self, rows, **xx):
		if len(rows) == 1:
			self.widget.populate(rows[0]['version'])
			self.current_entity = rows[0]['version']
			self.widget.setEnabled(True)
		else:
			self.widget.clearFormWidget()
			self.current_entity = None
			self.widget.setEnabled(False)

class FormWidget(version_form.FormWidget):
	_titleColumn = 'code'
Form._formWidgetClass = FormWidget