from qshot.gui.form import entity_form
from . import slate_form_ui


class Form(entity_form.Form):
	entity_type = 'Slate'
	_uiClass = slate_form_ui.Ui_Frame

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