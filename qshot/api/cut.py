import qshot
from qshot import Path

def _get_edls():
	edls = []
	locations = qshot.projectconfig().get_all('edl_locations', True)
	for loclist in locations:
		for loc in loclist:
			for f in Path(loc).files('*.edl'):
				edls.append(f)
	return sorted(set(edls))