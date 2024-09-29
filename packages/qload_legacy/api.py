import os, sys, time

if __name__=='__main__':
	opd = os.path.dirname
	qshot_root = opd( opd(opd(__file__)))
	sys.path.insert(1, qshot_root)
	import _qshot_bootstrap

	import qshot
	import qload
	import qload.api as this
##	import qload_beta

	assets = [{
	   'code': u'lindworm',
	   'entity_type': 'Asset',
	   'id': 12932,
	   'type': 'Char',
	   'project': {
		   'id': 1509,
		   'code': 'pipepath',
		   'entity_type': 'Project',
		   'path_template': 2023,
		   'path_root': 'N:/sabeltann2/feature'
	   }
	}]
	foo = this.get_asset_variants(assets)
	ballz = this.get_all_assetversions('sabeltann2')
	ballz
import qshot
from . import load
from . import datatypes as dtyp


def get_asset_variants(assets, steps=None, get_versions=True):
	""" Returns something like this... ::

       [{'asset': <AssetData pipepath/lindworm/12932>,
         'step': 'model',
         'variant': <AssetVariant lindworm-model-default>,
         'versions': [Qpath('N:/sabeltann2/feature/asset/char/lindworm/model/default/pub/v001'),
                      ...
                      Qpath('N:/sabeltann2/feature/asset/char/lindworm/model/default/pub/v012')]},
        {'asset': <AssetData pipepath/lindworm/12932>,
         'step': 'rig',
         'variant': <AssetVariant lindworm-rig-default>,
         'versions': [Qpath('N:/sabeltann2/feature/asset/char/lindworm/rig/default/pub/v001'),
                      ...
                      Qpath('N:/sabeltann2/feature/asset/char/lindworm/rig/default/pub/v011')]},
        {'asset': <AssetData pipepath/lindworm/12932>,
         'step': 'rig',
         'variant': <AssetVariant lindworm-rig-layout>,
         'versions': [Qpath('N:/sabeltann2/feature/asset/char/lindworm/rig/layout/pub/v001')]}]
	"""
	# type: (list[dict], list[str]) -> list[dict]

	def _get_variant_versions(variant):
		pubdir = variant.pub['path'].up(2)
		if pubdir.exists():
			versions = pubdir.listdir('v*')
		else:
			versions = []
		return versions


	result = []
	for i, asset in enumerate(assets):
		#assert (asset['code'], asset['type'], asset['project']['path_root'], asset['project']['path_template'])
		#print('%i of %i: %s' % (i+1, len(assets), asset['code']))
		if isinstance(asset, dict):
			assetdata = dtyp.AssetData(asset)
		else:
			assetdata = asset
		variants = load.get_default_paths_2023(assetdata, steps) # type: list[load.AssetVariant|load.AssetMissingVariant]

		for var in variants:
			if var.exists:
				result.append({
					'asset': assetdata,
				    'variant': var,
				    'step': var.step,
				    'versions': _get_variant_versions(var) if get_versions else None
				})
	return result


def get_all_assetversions(projectname):
	"""Get mega giga listof ALL asset versions on a movie. This will take forever!"""
	tm = time.time()
	assets = qshot.api.find("Asset", projectname=projectname)
	data = get_asset_variants(assets)
	print('MegaBallz', time.time()-tm)
	from qshot import Path
	Path(r'C:\qvisten_pipeline\_VARIANTS.pickle').write(data, pickle=True)
	return data
##
##
##
##def get_assetversions(projectname, assetname, step, variant):
##	asset = qshot.api.find("Asset", projectname=projectname, code=assetname)
##	data = get_asset_variants()


"""
__all__ = ['asset_main_files', 'create_reference', "load_sequence_assets"]

import qshot
from qshot import api
from . import application
from . import requests
from .constants import HOOKS, BUGFIX
'''
context.paths2 = AssetContextPaths(self.entity)

class AssetContextPaths(object): # context.paths2
	def __init__(self, entity):
		self.entity = entity

	def assetdir(self):
		return qlpaths.path_from_entity(self.entity)

	def stepdir(self, step):
		return qlpaths.path_from_entity(self.entity, step)

	def default_folders(self, step):
		stepdir = self.stepdir(step)
		return qlpaths.default_assetdirs(stepdir, step, self.entity.code, safe=True)

	def default_files(self, step):
		stepdir = self.stepdir(step)
		return filesys.default_assetfiles2(self.entity, step)

	def main_pubfile(self, step):
		return self.default_files(step)['publish'][0]

	def main_workfile(self, step):
		return self.default_files(step)['dev'][0]

'''
def _execute_integrator(operation, projectname, assetname, step='rig'):
	from qshot.qt import QtGui
	qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
	ent = api.find_one('Asset', code=assetname,
		               projectname=projectname)

	APP = application.QloadApp(projectname=projectname)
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
	# NOT IN USE, DAMNIT
	from qshot.qt import QtGui
	from qshot.sql.model import Shot
	from qload.lib import is_referenced_in_hostapp

	qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
	APP = application.QloadApp(projectname=projectname)
	APP._install_commands(qt_parent=qapp)

	shots = requests.load_sequence_assets(projectname, seqname)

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
			assetnames = [ctx.first_entity['code'] for ctx, fp in result['create_reference']]
			text.append('<b>Create Reference:</b><br>%s' % ', '.join(assetnames))
		if result['missing']:
			assetnames = [ctx.first_entity['code'] for ctx, fp in result['missing']]
			text.append('<b>Missing files:</b><br>%s' % ', '.join(assetnames))
		if result['referenced']:
			assetnames = [ctx.first_entity['code'] for ctx, fp in result['referenced']]
			text.append('<b>Already Referenced:</b><br>%s' % ', '.join(assetnames))

		import qshot.qt.widgets.dialogs as dialogs
		from qshot.qt import getWindowParent
		parent = getWindowParent()
		dlg = dialogs.TextDialog(parent, title='Loading Assets...',
		                         text='<br><br>'.join(text), html=True,
		                         headerText='The following changes will be made:',
		                         acceptedCallback=createReferences)
		dlg.show()

if __name__=='__main__':
	load_sequence_assets('sabeltann', 'q005.0')
	#create_reference('sabeltann', 'langemann')
"""