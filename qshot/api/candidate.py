import qshot.sql.helpers as sqh

class UniqueValues(object):
	"""Stores list of values that are used in filter widgets and forms"""
	_values = None
	_columns = ['job_ad',
	            'category',
	            'nationality',
	            'assign_to',
	            'position',
	            'position_tags',
	            'worked_at_tags',
	            'tagstr',
	            'comment',
	            'how_find']

	@classmethod
	def column_values(klass):
		if not klass._values:
			querystr = ('SELECT %s FROM Candidate WHERE retired=0' % ','.join(klass._columns))
			result = sqh.execute(querystr)
			KUK = klass._values = dict((k, []) for k in klass._columns)
			for entry in result:
				for k in klass._columns:
					v = entry[k]
					if v not in ('',' ','   ',None):
						v = entry[k]
						klass._values[k].append(v)

			for k, entries in klass._values.items():
				klass._values[k] = sorted(set(entries), key=lambda x: x.lower())
				if 'tag' in k:
					tags = []
					for entry in klass._values[k]:
						tags.extend(entry.split('#'))
					klass._values[k] = sorted(set(tags), key=lambda x: x.lower())
		return klass._values

if __name__=='__main__':
	val = UniqueValues.column_values('position')
	val