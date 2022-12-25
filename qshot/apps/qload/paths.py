try:
	import qtemplates as qtpl
except:
	import os, sys
	if os.path.exists(r'C:\qvisten_pipeline\qtemplates'):
		# one of them joju debug hakcs
		sys.path.append(r'C:\qvisten_pipeline\qtemplates')
	else:
		sys.path.append(r'S:\pipeline\qscripts\qtemplates\qtemplates-dev')
	import qtemplates as qtpl


from qshot import Path
import qshot.projectpaths.assetpath2 as assetpath

USE_QTEMPLATES = 'dev' in __file__.lower()
PRINT = 'dev' in __file__
UPPERCASE = False #'dev' in __file__

class PathsRefactorError(Exception):
	pass

def path_from_entity(entity,
                     step = '',
                     default_devfile = False,
                     default_pubfile = False,
					 db = True):
	if PRINT:
		print('pp: path_from_entity')
	result = ''
	if entity['entity_type'] == 'Asset':
		# Legacy old school
		prp_args = {
		    'asset': entity,
		    'step': step,
		    'default_devfile': default_devfile,
		    'default_pubfile': default_pubfile,
		    'db': db
		}
		prp_path = assetpath.assetpath_from_entity(**prp_args)

		if USE_QTEMPLATES:
			qtpl_args = {
			    'asset': entity['code'],
			    'type': entity['type'].lower(),
			    'step': step,
			    'projectdir': entity['project']['path_root']
			}
			what = 'assetdir'
			if step:
				if default_devfile:
					what = 'asset_devfile'
				elif default_pubfile:
					what = 'asset_pubfile'
				else:
					what = 'asset_stepdir'

			# The new funky
			qtp_path = qtpl._get_value(what, **qtpl_args)
			if qtp_path != prp_path:
				print('Mismatch: %s - old: %s' % (what, prp_path))
				print('Mismatch: %s - new: %s' % (what, qtp_path))
				raise PathsRefactorError(what)
			result = qtp_path
		else:
			result = prp_path

	else:
		raise NotImplementedError(entity['entity_type'])
	if UPPERCASE:
		return result.upper() # type: Path
	else:
		return result # type: Path

def default_assetfiles(assetdir, step, assetname, assettype, safe=True, default_create=True):
	if PRINT:
		print('pp: default_assetfiles')
	paths = assetpath.ap2_default_files(assetdir, step, assetname, safe, default_create)
	if UPPERCASE:
		paths = [p.upper() for p in paths]
	paths2 = qtpl._get_value('default_assetdirs', asset=assetname, step=step, type=assettype)
	return paths # type: list[Path]

def default_assetfiles2(asset, steps):
	if PRINT:
		print('pp: default_assetfiles2')
	paths = assetpath.ap2_default_files2(asset, steps).upper()
	if UPPERCASE:
		paths = [p.upper() for p in paths]
	return paths # type: dict

def default_assetdirs(assetdir, step, assetname, assettype, default_create=True):
	if PRINT:
		print('pp: default_assetdirs')
	paths = assetpath.ap2_default_folders(assetdir, step, assetname, default_create=True) # type: list[Path]
	if UPPERCASE:
		paths = [p.upper() for p in paths]
	return paths # type: list[Path]