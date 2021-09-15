from __future__ import print_function
import qshot
from qshot import Path
import qshot.api as api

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

def check_cut_duration(projectname):
	"""Print shots where (cut_out - cut_in + 1) doesn't match cut_duration"""
	shots = api._fnd('Shot',
	                 [['seqname','is_not', ['q100.0','q200.0','q300.0']]],
	                  project=projectname,
	                  query_name='q::check_cut_duration')
	for s in shots:
		isinstance(s, api.ShotEntity)
		if s.cut_duration != (s.cut_out - s.cut_in + 1):
			print('%s %s %s' % (s, s.cut_duration, (s.cut_out - s.cut_in + 1)))

##def check_shot_version_difference(projectname):
##	"""Print shots where shot and version length don't match"""
##	shots = api._fnd('Shot',
##	                 [['seqname','is_not', ['q100.0','q200.0','q300.0']]],
##	                  project=projectname,
##	                  query_name='q::check_shot_version_difference')
##	shots.fetch_master_versions()
##
##	for s in shots: # s=shots[0]; v=s.version_latest
##		v = s.version_latest
##		if v.step != 'animatic':
##			diff = v.length - s.cut_duration
##			if diff > 30:
##				print s.code, 'shot/take: %s/%s - diff: %s' % (s.cut_duration, v.length, diff)



def apply_shot_lengths(startframe, shots, preview = False):
    changes = []
    for s in shots:
        frames = s['cut_duration']
        changes.append({'code': s['code'],
         'cut_duration': s['cut_duration'],
         'id': s['id'],
         'cut_in': startframe,
         'cut_out': startframe + s['cut_duration'] - 1})
        startframe += s['cut_duration']

    if preview:
        text = []
        for ch in changes:
            text.append('{code}: {cut_in}-{cut_out}  ({cut_duration})'.format(**ch))

        return '\n'.join(text)
    else:
        from qshot.api import find
        shots = find('Shot', id=[ x['id'] for x in changes ], map_entity=True)
        changedict = {c['id']:c for c in changes}
        for s in shots:
            entry = changedict[s['id']]
            s.setattr('cut_in', entry['cut_in'])
            s.setattr('cut_out', entry['cut_out'])

        s.commit()
        return changes