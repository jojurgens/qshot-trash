from __future__ import print_function as _print_function

import datetime as dt
import qshot
from qshot import api, Path
import qshot.sm.slatepaths as slatepaths
import qshot.programs.dragon.commands as dragon_commands
import qshot.sm.dragonframe.xml_write as xml_write
from qshot import loggers2

class QtakeError(Exception):
	pass

class Qtake(object):
	_log = loggers2.getLogger(__name__+'.Qtake')
	def __init__(self, slate):
		self.slate = slate

	def paths_local(self, layer='', takenum=1):
		return slatepaths.get_paths(self.slate, layer=layer,
									takenum=takenum, local_shoot=True)

	def paths_server(self, layer='', takenum=1):
		return slatepaths.get_paths(self.slate, layer=layer,
									takenum=takenum, local_shoot=False)

	def paths_table(self, local=False):
		paths = self.paths_local() if local else self.paths_server()
		return slatepaths.paths_table(paths)

	def create_take(self, layer, takenum, create_db=True, create_files=True):
		self._log.info('Create take %s %i' % (layer, takenum))
		#if sorted(self.slate.keys()) ==  ['_sa_instance_state', 'DATA', 'ID']

		slate = api.resolve('Slate', self.slate)
		# TODO: Extract this to a separate script/method

		paths = self.paths_local(layer, takenum)

		# test database connection here, BUT MAKE IT WORK ANYWAY!!!
		if paths['xml'].exists():
			raise QtakeError('Take already exists')

		# Create a scene folder (xxx.dgn), with the default DragonFrame folder structure.
		#create_take_folder(paths=paths)
		paths['exposure_dir'].mkdir()

		# Write take.xml
		xml_write.create_xsheet(slate.projectname, paths['xml'])
		#if isinstance(result, Exception):
		#	return # huh?

		take_code = '%s_%s-t%s' % (slate.code, layer, takenum)#api.take.get_code(shot.code, layer, takenum)
		take = api.create_take(project = slate.project,
							   code = take_code,
							   slate = slate,
							   shots = slate.shots,
							   layer = layer,
							   takenum = takenum,
							   status = 'rdy',
							   #sequence = shot.sequence,
							   #add_to_session = add_to_session,
							   #commit = commit,
							   #return_entity = False,
							   #**data)
							   )
		self._write_take_jsonfile(slate, take, paths)
		return take

	def _write_take_jsonfile(self, slate, take, paths):
		# json data. will clean this up
		jsondata = {
			'layer':     take['layer'],
			'takenum':   take['takenum'],
			'animator':  take['animator'],
			'lens':      take['lens'],
			'aperture':  take['aperture'],
			'camera':    take['camera'],
			'comment':   take['comment'],
			'project':   qshot._entity_hash(slate.project),
			'slate':     qshot._entity_hash(slate),
			'shots':     qshot._entity_hash(slate.shots),
			'take':      qshot._entity_hash(take),
			'created':   dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
			'lighting_camera':  take['lighting_camera'],
			'camera_assistant': take['camera_assistant'],
			'qshot_version':    qshot.__version__,
			}

		# Write the qshot.json metadata file
		import json
		metafile = Path(paths['xml']).parent / 'qshot.json'
		with open(metafile, 'w') as f:
			json.dump(jsondata, f, indent=4)

	def update_slate(self, **values):
		#self._log.debug('')
		slate = api.find_one('Slate', id=self.slate['id'], map_entity=True)

		changes = {}
		for k in sorted(values.keys()):
			if k not in slate:
				print ('No', k)
				continue
			guiValue, dbValue = values[k], slate[k]
			#if k=='unit':
			#	guiValue = int(guiValue) or None

			if (dbValue != guiValue
			    and not (guiValue in ('', None) and dbValue in ('', None))
				and not (guiValue==0 and dbValue is None)):
				print("Change %s from '%s' to '%s'" % (k, dbValue, guiValue))
				changes[k] = guiValue
				slate.setattr(k, guiValue)

		if changes:
			print('Commit changes: %s' % changes)
			changes.update({'entity_type': 'Slate', 'id': slate.id})
			self.slate.update(changes)
			slate.commit()
			return changes
		else:
			return False

	def set_take_status(self, status, takes):
		ids = [t['id'] for t in takes if t['id']]
		takes = api.find('Take', id=ids, map_entity=True)
		for t in takes:
			t.setattr('status', status)
		changes = t._UPDATES.values()
		t.commit()
		return changes

	def fetch_takes(self, map_entity=True):
		takes = api.find('Take', slate_id=self.slate['id'], map_entity=map_entity)
		if not map_entity:
			takes = takes.execute()
			return takes._raw
		else:
			return takes

	def open_takedir(self, take):
		paths = self.paths_local(take['layer'], take['takenum'])
		paths['take_dir'].startfile

	def open_setupdir(self, what):
		setupdir = r'N:/kardemommeby/feature/element'
		if what=='light':
			setupdir += r'/hdri/%s' % self.slate['hdri']
		else:
			setupdir += r'/unit_setups/%s' % self.slate['setup']
		if Path(setupdir).exists():
			Path(setupdir).startfile()
		else:
			raise OSError('Could not find %s' % setupdir)

	def create_mock_frame(self, layer, takenum):
		paths = self.paths_local(layer, takenum)

		if not paths['take_dir'].exists():
			raise QtakeError('Create the take first')
			return

		img = dragon_commands.create_mock_frame(paths)
		print(img)