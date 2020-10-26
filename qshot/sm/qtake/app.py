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

		if not paths['take_dir'].exists():
			raise QtakeError('Create the take first')
			return

		dragon_commands.create_mock_frame(paths)