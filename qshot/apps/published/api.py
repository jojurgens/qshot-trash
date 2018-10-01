__all__ = ['asset_main_files', 'create_reference', "load_sequence_assets"]

import qshot
import qshot.api as api
import qshot.apps.published.application as application
from qshot.apps.published.constants import HOOKS, BUGFIX

#qshot._QGRID_ENTITY = True

##def asset_main_pubfileed(projectname, assetname, step):
##	ent = api.find_one('Asset', code=assetname,
##		               projectname=projectname)
##
##	APP = application.PublishApp(projectname=projectname)
##
##	context = APP.set_context(ent, step=step)
##	return context.paths2.main_pubfile(step)
##
##
##def asset_master_dev(projectname, assetname, step):
##	ent = api.find_one('Asset', code=assetname,
##		               projectname=projectname)
##
##	APP = application.PublishApp(projectname=projectname)
##
##	context = APP.set_context(ent, step=step)
##	return context.paths2.main_pubfile(step)

def asset_main_files(projectname, assetname, step):
	ent = api.find_one('Asset', code=assetname,
		               projectname=projectname)

	APP = application.PublishApp(projectname=projectname)

	context = APP.set_context(ent, step=step)
	return [
	    context.paths2.main_workfile(step),
	    context.paths2.main_pubfile(step)]


def _execute_integrator(operation, projectname, assetname, step='rig'):
	from qshot.qt import QtGui
	qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
	ent = api.find_one('Asset', code=assetname,
		               projectname=projectname)

	APP = application.PublishApp(projectname=projectname)
	APP._install_commands(qt_parent=qapp)

	context = APP.set_context(ent, step=step)

	result = APP.execute_command(operation,
	                             {'filepath': context.paths2.main_pubfile(step),
	                              BUGFIX.pass_context_to_integrator: True,
	                              BUGFIX.pass_filepath_to_integrator: True,
	                              'context': context})
	return result


def create_reference(projectname, assetname, step='rig'):
	return _execute_integrator(HOOKS.reference_pubfile,
	                           projectname, assetname, step='rig')

def load_sequence_assets(projectname, seqname, preview=False):
	from qshot.qt import QtGui
	from qshot.sql.model import Shot
	from qshot.apps.published.lib import is_referenced_in_hostapp

	qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
	APP = application.PublishApp(projectname=projectname)
	APP._install_commands(qt_parent=qapp)

	shots = Shot.find(Shot.projectname==projectname,
	                  Shot.seqname==seqname,
	                  joined_load=['assets'])
	assets = {}
	for shot in shots:
		assets.update(dict((('%s/%s' % (x.type, x.code)).lower(), x)
		                   for x in shot.assets))
	assets = [assets[k] for k in sorted(assets)]

#	things = []
	result = {
	    'referenced': [],
	    'create_reference': [],
	    'missing': []
	}
	for ass in assets:
		assdata = ass.extract()
		ctx = APP.set_context(assdata, step='rig')
		filepath = ctx.paths2.main_pubfile('rig')

		if not filepath.exists():
			result['missing'].append([ctx, filepath])
		elif is_referenced_in_hostapp(filepath):
			result['referenced'].append([ctx, filepath])
		else:
			result['create_reference'].append([ctx, filepath])

	def createReferences():
		for context, filepath in result['create_reference']:
			args = {
			    'operation': HOOKS.reference_pubfile,
			    'args': {
			        'filepath': filepath,
			        BUGFIX.pass_context_to_integrator: True,
			        BUGFIX.pass_filepath_to_integrator: True,
			        'context': context
			    }}
			APP.execute_command(**args)

	if preview:
		text = []
		if result['create_reference']:
			assetnames = [ctx.entity['code'] for ctx, fp in result['create_reference']]
			text.append('<b>Create Reference:</b><br>%s' % ', '.join(assetnames))
		if result['missing']:
			assetnames = [ctx.entity['code'] for ctx, fp in result['missing']]
			text.append('<b>Missing files:</b><br>%s' % ', '.join(assetnames))
		if result['referenced']:
			assetnames = [ctx.entity['code'] for ctx, fp in result['referenced']]
			text.append('<b>Already Referenced:</b><br>%s' % ', '.join(assetnames))

		import qshot.qt.widgets.dialogs as dialogs
		from qshot.qt import getWindowParent
		parent = getWindowParent()
		dlg = dialogs.TextDialog(parent, title='Loading Assets...',
		                         text='<br><br>'.join(text), html=True,
		                         headerText='The following changes will be made:',
		                         acceptedCallback=createReferences)
		dlg.show()

##	if preview:
##		return things
##
##	for context, filepath in things:
##		#: if filepath in current_references....
##		if not filepath.exists():
##
##			args = {
##			    'operation': HOOKS.reference_pubfile,
##			    'args': {
##			        'filepath': filepath,
##			        BUGFIX.pass_context_to_integrator: True,
##			        BUGFIX.pass_filepath_to_integrator: True,
##			        'context': context }}
##			APP.execute_command(**args)


##	for asset, context, filepath in things:
##		#print('{asset[type]:<5} {asset[code]:.<25}...{filepath}'.format(**locals()))
##		if not filepath.exists():
##			print '   MISSING', filepath


	#assets = sorted(assets, key=lambda x: (x.type, x.code)) # ('%s/%s' % (x.type, x.code)).lower())
	#[item for sublist in l for item in sublist]


if __name__=='__main__':
	load_sequence_assets('sabeltann', 'q005.0')
	#create_reference('sabeltann', 'langemann')
