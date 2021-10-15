from UserList import UserList

EDITABLE_COLUMNS = ('code', 'cut_in', 'cut_out', 'cut_duration')

class ShotList(UserList):
	def __init__(self, initlist, project, sequence):
		initlist = map(ShotRow, initlist)
		super(ShotList, self).__init__(initlist)
		self._project = project
		self._sequence = sequence

	def update(self, change_shots, column, value):
		shots_by_id = {s['id']: s for s in self}
		#data_by_id  = {s['id']: s for s in self.shots}
		#for db_id, entry in data_by_id.items():
		#	#assert shots_by_id[db_id] is entry
		for change in change_shots:
			shot = shots_by_id[change['id']]
			shot[column] = value

	def add_shots(self, count=1):
		for i in range(count):
			# find currently highest shot number
			names = [s['code'] for s in self]
			if names:
				highest = sorted(names)[-1]
				next_num = int(highest[8:11]) + 1
				seq = self[0]['code'].split('_')[0]
			else:
				next_num = 1
			#from qshot.config import naming
			#from qshot.api.shot import get_next_shotnumber
			#naming.shotnum(next_num)
			new = '%s_s%03d.0' % (self._sequence['code'], next_num)

			id = min([x['id'] for x in self]) if len(self) else 0
			if id > 0:
				id = -1
			else:
				id -= 1
			#global COUNT
			row = ShotRow({'id': id, 'code': new, 'status': 'New', 'created': False,
						   'cut_in': 0, 'cut_out': 0, 'cut_duration': 0, '_thumbnail': ''})
			self.append(row)
		##self._callback('add_shot', row)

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

##		if preview:
##			text = []
##			for ch in changes:
##				text.append('{code}: {cut_in}-{cut_out}  ({cut_duration})'.format(**ch))
##
##			return '\n'.join(text)
##		else:
##			return
##			from qshot.api import find
##			shots = find('Shot', id=[ x['id'] for x in changes ], map_entity=True)
##			changedict = {c['id']:c for c in changes}
##			for s in shots:
##				entry = changedict[s['id']]
##				s.setattr('cut_in', entry['cut_in'])
##				s.setattr('cut_out', entry['cut_out'])
##
##			s.commit()
##			return changes


class ShotRow(object):
	def __init__(self, data):
		self.__dict__ = data
		self._changes = {}

		if self.id > 0:
			self.created = True
			self.status = 'No change'
		for k in EDITABLE_COLUMNS:
			self.__dict__['orig_'+k] = self[k]


	def __getitem__(self, key):
		return self.__dict__[key]

	def __setitem__(self, key, value):
		if key in ('status', 'created', '__dict__'):
			super
		self.__dict__[key] = value
		self._changes[key] = value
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