from qshot import api
import qshot.sm.slatepaths as slatepaths
import qshot.programs.dragon.commands as dragon_commands

class QtakeError(Exception):
	pass

class Qtake(object):
	def __init__(self, slate):
		self.slate = slate

	def paths_local(self):
		return slatepaths.get_paths(self.slate, local_shoot=True)

	def paths_server(self):
		return slatepaths.get_paths(self.slate, local_shoot=False)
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
		return take

	def update_slate(self, **values):
		#self._log.debug('')
		slate = api.find_one('Slate', id=self.slate['id'], map_entity=True)

		changes = {}
		for k in sorted(values.keys()):
			if k not in slate:
				print ('No', k)
				continue
			guiValue, dbValue = values[k], slate[k]
			if k=='unit':
				guiValue = int(guiValue) or None

			if (dbValue != guiValue
			    and not (guiValue in ('', None) and dbValue in ('', None))
				and not (guiValue==0 and dbValue is None)):
				print("Change %s from '%s' to '%s'" % (k, dbValue, guiValue))
				changes[k] = guiValue
				slate.setattr(k, guiValue)

		if changes:
			print('Commit changes: %s' % changes)
			changes.update({'entity_type': 'Slate', 'id': slate.id})
			slate.commit()
			return changes
		else:
			return False

	def create_mock_frame(self):
		paths = self.paths_local()

	def fetch_takes(self, map_entity=True):
		takes = api.find('Take', slate_id=self.slate['id'], map_entity=map_entity)
		if not map_entity:
			takes = takes.execute()
			return takes._raw
		else:
			return takes


		if not paths['take_dir'].exists():
			raise QtakeError('Create the take first')
			return

		dragon_commands.create_mock_frame(paths)