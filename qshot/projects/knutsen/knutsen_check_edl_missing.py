from qshot import Path
from qshot.sql.helpers import execute
from qshot.lib.edl.EDL import EditList

if __name__=='__main__':
	edl = Path(r'N:\knutsen\editorial\publish\edl_movie').files('*.edl')[-1]
	edl = r"N:\knutsen\editorial\projects\Knutsen_2015-04-29.edl"
	cuts = EditList(edl)
	cuts = dict((c.clip_name[:13], c) for c in cuts)

	shots = execute('SELECT code, cut_duration from Shot WHERE projectname="knutsen" '
                    'AND code NOT LIKE "q666%" AND code NOT LIKE "q667%" '
                    'AND retired=0 ORDER BY CODE')
	shots = dict((s['code'], s) for s in shots)

	MISSING_IN_EDIT = []
	MISSING_IN_QSHOT = []
	for code in sorted(cuts.keys()):
		if code not in shots:
			MISSING_IN_EDIT.append(code)
	for code in sorted(shots.keys()):
		if code not in cuts:
			MISSING_IN_QSHOT.append(code)

	if MISSING_IN_EDIT:
		print 'Missing in Edit:'
		print '\n'.join(MISSING_IN_EDIT)
	else:
		print 'No shots missing in edit'
	print '-' * 80

	if MISSING_IN_QSHOT:
		print 'Missing in Qshot:'
		print '\n'.join(MISSING_IN_QSHOT)
	else:
		print 'No shots missing in Qshot'

	raw_input('Done. Press Enter to exit')

