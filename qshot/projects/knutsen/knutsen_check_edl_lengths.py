from qshot import Path
from qshot.sql.helpers import execute
from qshot.lib.edl.EDL import EditList

if __name__=='__main__':
	edl = Path(r'N:\knutsen\editorial\publish\edl_movie').files('*.edl')[-1]
	cuts = EditList(edl)
	cuts = dict((c.clip_name[:13], c) for c in cuts)
	shots = execute('SELECT code, cut_duration from Shot WHERE projectname="knutsen" '
                    'AND code NOT LIKE "q666%" AND code NOT LIKE "q667%" '
                    'AND retired=0 ORDER BY CODE')
	shots = dict((s['code'], s) for s in shots)

	MISSING_IN_QSHOT = []
	for code in sorted(cuts.keys()):
		cut = cuts[code]
		shot = shots.get(code)
		if not shot:
			MISSING_IN_QSHOT.append('Shot missing in Qshot: '+code)
			continue

		if cut.duration > shot['cut_duration']:
			print '%s: %s frames LONGER  - edit: %s, qshot: %s **' \
			      % (code,
			         str((shot['cut_duration']-cut.duration)*-1).rjust(3),
			         str(cut.duration).rjust(3),
			         str(shot['cut_duration']).rjust(3))

		elif cut.duration < shot['cut_duration']:
			print '%s: %s frames SHORTER - edit: %s, qshot: %s' \
			      % (code,
			         str((cut.duration-shot['cut_duration'])*-1).rjust(3),
			         str(cut.duration).rjust(3),
			         str(shot['cut_duration']).rjust(3))

	if MISSING_IN_QSHOT:
		print '\n'.join(MISSING_IN_QSHOT)

	raw_input('Done. Press Enter to exit')
