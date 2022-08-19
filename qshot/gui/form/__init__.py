import qshot
if qshot._ENTITY_FORM == 1:
	from .entity_form_old import Form
else:
	from .entity_form import Form

if __name__=='__main__':
	import os,sys, imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()
	del(imp, startup)

	import qshot.qt._build_ui
	qshot.qt._build_ui.build(__file__)