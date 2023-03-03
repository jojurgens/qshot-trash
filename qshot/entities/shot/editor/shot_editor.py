from UserList import UserList
from qshot import api
from qshot import constants as c
from qshot.qsix import map2, range2, UserList
EDITABLE_COLUMNS = ('code', 'cut_in', 'cut_out', 'cut_duration')

class ShotList(UserList):
	def __init__(self, initlist, project, sequence):
		initlist = map2(ShotRow, initlist)
		super(ShotList, self).__init__(initlist)
		self._project = project
		self._sequence = sequence

	def update(self, change_shots, column, value):
		shots_by_id = {s['id']: s for s in self}
		for change in change_shots:
			shot = shots_by_id[change['id']]
			shot[column] = value

	def add_shots(self, count=1):
		for i in range2(count):
			# find currently highest shot number
			names = [s['code'] for s in self]
			if names:
				highest = sorted(names)[-1]
				next_num = int(highest[8:11]) + 1
				seq = self[0]['code'].split('_')[0]
			else:
				next_num = 1
			##from qshot.config import naming
			##from qshot.api.shot import get_next_shotnumber
			##naming.shotnum(next_num)
			new = '%s_s%03d.0' % (self._sequence['code'], next_num)

			id = min([x['id'] for x in self]) if len(self) else 0
			if id > 0:
				id = -1
			else:
				id -= 1
			row = ShotRow({'id': id, 'code': new, 'status': 'New', 'created': False,
						   'cut_in': 0, 'cut_out': 0, 'cut_duration': 0, c.THUMBNAIL: ''})
			self.append(row)

	def remove_shots(self, shots):
		ids = [s['id'] for s in shots]
		new_list = []
		remove = []
		for s in self:
			if s['id'] in ids:
				remove.append(s)
			else:
				new_list.append(s)
		if remove:
			self.data = new_list
		return remove

	def set_status(self, shots, value):
		shots_by_id = {s['id']: s for s in self}
		for s in shots:
			shots_by_id[s['id']]['status'] = value

	def apply_shot_lengths(self, startframe, entries, preview=False):
		shots_by_id = {s['id']: s for s in self}
		for e in entries:
			shot = shots_by_id.get(e['id'])
			endframe = startframe + shot.cut_duration - 1
			if shot.cut_in != startframe or shot.cut_out != endframe:
				shot.cut_in = startframe
				shot.cut_out =  endframe
				if e['created']:
					e['status'] = 'Changed'
			startframe += shot.cut_duration

	def submit(self, success_callback=None, error_callback=None):
		# Organize shots into a dict for those that exist in database,
		# and a list of new ones that need to be created
		existing_shots = {}
		new_shots = []
		for s in self:
			# Any shot that exists in db will have an actual id, while those
			# created in gui all have -1.
			#ToDo: How are we actually gonna do this when using without gui
			if s['id'] > 0:
				existing_shots[s['id']] = s
			else:
				new_shots.append(s)

		# Validate that cut_duration matches in/out values
		mismatch_length = []
		for s in existing_shots.values():
			if (s['cut_out'] - s['cut_in'] + 1) != s['cut_duration']:
				mismatch_length.append(s['code'])

		if mismatch_length:
			# If shot length validation failed, reurn error message through
			# callback or raise exception
			msg = ('Length of {shots} do{es} not match length of cut in/out'
				   .format(shots = ', '.join(sorted(mismatch_length)),
						   es = 'es' if len(mismatch_length)==1 else ''))
			if error_callback:
				error_callback(msg)
				return
			else:
				raise Exception(msg)

		if existing_shots:
			qs_shots = {s['id']: s for s in api.find('Shot',
													 id = sorted(existing_shots.keys()),
													 map_entity = True)}
		else:
			qs_shots = {}

		changes = {}
		for shot_id, shot_data in existing_shots.items():
			for k in ('code', 'cut_in', 'cut_out'):
				old_value = qs_shots[shot_id][k]
				new_value = shot_data[k]
				if old_value != new_value:
					changes.setdefault(shot_id, {})
					changes[shot_id][k] = new_value

		# No we have a list of changes to make on already existing shots.
		# FixMe: Maybe display message in gui at this point
		if changes:
			for shot_id, change_entries in changes.items():
				qs_shot = qs_shots[shot_id]
				for k, v in change_entries.items():
					qs_shot.setattr(k, v)
			# Commit to database
			qs_shot.commit()

		# Finally, create any new shots
		# ...
		for i, s in enumerate(new_shots):
			new_shots[i] = api.create_shot(s['code'], self._project, self._sequence,
										   cut_in = s['cut_in'], cut_out=s['cut_out'])
		if success_callback:
			success_callback(changes, new_shots)





class ShotRow(object):
	def __init__(self, data):
		self.__dict__ = data
		self._changes = {}
		#self._original_values = {k: data.get(k) for k in ('code', 'cut_in', 'cut_out')}

		if self.id > 0:
			self.created = True
			self.status = 'No change'
		for k in EDITABLE_COLUMNS:
			self.__dict__['orig_'+k] = self[k]

	def __getitem__(self, key):
		return self.__dict__[key]

	def __setitem__(self, key, value):
		self.__dict__[key] = value
		if key in ('status', 'created', '__dict__'):
			self.__dict__[key] = value
		self._changes[key] = value

		if key in ('cut_in', 'cut_out'):
			# Also update cut_duration when changing in/out frame numbers
			# Editing in/out isn't enabled i gui, so deal with this more later
			self.cut_duration = self.cut_out - self.cut_in + 1

		#if value != self._original_values[key]:
		#	self._changes[key] = value
		#else:
		#	self._changes.pop(key, None)

		if key not in ('status', 'created'):
			if self.created:
				if any([self[k] != self['orig_'+k]
						for k in EDITABLE_COLUMNS]):
					self.status = 'Changed'
				else:
					self.status = 'No Change'
			else:
				self.status = 'New'
	#__setattr__ = __setitem__