import qshot
if qshot._ENTITY_FORM:
	from qshot.gui.form import entity_form2 as entity_form
else:
	from qshot.gui.form import entity_form
from qshot.entities.slate.form import slate_form_ui # from .


class Form(entity_form.Form):
	entity_type = 'Slate'
	uiClass = slate_form_ui.Ui_Frame

	_comboColumns = ['animator',
	                 'lighting_camera',
	                 'camera_assistant',
	                 'setup',
	                 'hdri',
	                 'camera',
	                 'lens',
	                 'aperture']

if __name__=='__main__':
	entity_form._demo(Form)