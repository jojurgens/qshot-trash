# -*- coding: utf-8-*-

try:
	import qtemplates
except:
	from qshot.lib import qtemplates

from qshot.qt import QtGui
from qshot.filesys.create_files import create_mayafile_from_template

def create_variation(widget, sourcefile, source_variation, step=''):
	name, ok = QtGui.QInputDialog.getText(app.window,
										  'Create Variantasjon',
										  (u"Please enter name of the new variant."
										  u"\nPlease no stupid stuff like æøå, spaces, hyphens etc!"
										  u"\nUse camelCase - For example: superWet - not super_wet or SuperWet"))
	if not ok:
		return
	sourcefile = source_variation.dev_path
	entity = source_variation['entity']
	step = step or source_variation['step']

	tpl_args = {
		'template':   entity['project']['path_template'],
		'asset':      entity['code'],
		'type':       entity['type'].lower(),
		'step':       source_variation['step'],
		'variation':  name,
		'version':    1,
		'projectdir': entity['project']['path_root']
	   }

	targetfile = qtemplates._get_value('asset_workfile', **tpl_args)
	if sourcefile.exists():
		sourcefile.copy(targetfile)
		# boo boo boo
		message = (
			'Copied the Maya scene for the default variant'
			'\n{sourcefile}\n to new variant:\n{targetfile}'
			.format(**locals()))
	else:
		result = create_mayafile_from_template(entity['project'],
											   entity,
											   step,
											   targetfile,
											   entity['project']['path_template'])
		message = (
			'No Maya scene exists for the the default variant,'
			' so created empty Maya scene:\n{targetfile}'
			.format(**locals()))

	app.window.showInfo(message)
	return targetfile


##afrikaans - variasie
##albanian - variacion
##armenian - variasiya
##hungarian - variáció
##icelandic - afbrigði
##latvian - variācija
##scottish gaelic - caochlaidheachd
##filippino  - pagkakaiba-iba
##maltese - varjazzjoni
