
def find_duplicates(shotlist):
	"""
	Find shots (or ``EditList.cuts`` with the same edit_in. This should be
	updated to check all frame number fields"""
	by_startframe = {}
	duplicates = {}
	for x in shotlist:
		edit_in = int(x['edit_in'])
		if getattr(x, 'id', None) in (31477,31478,30610L):
			# ignore knerten shots
			continue
		if edit_in in by_startframe:
			duplicates.setdefault(edit_in, [])
			duplicates[edit_in].append(by_startframe[edit_in])
			del(by_startframe[edit_in])
		else:
			by_startframe[edit_in] = x
	if duplicates:
		raise Exception('duplicate shots')
	return by_startframe