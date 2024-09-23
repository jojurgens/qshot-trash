import sys
##
##if sys.version_info.major== 2:
##	import imp # type: ignore
##else:
##	import importlib.util # type: ignore


from qshot import api
from qshot import Path as QPath
from qshot.lib.qtemplates.pathobject import PathTemplate

def read_qcache_assetlists(project, seq):
	shots = api.find('Shot', projectname=project, seqname=seq)
	ppaths = PathTemplate(shots[0].project.path_root, seq=seq)
	shotdata = {}
	for s in shots: # s=shots[0]
		cachefile = ppaths.cache(step='animcache', shot=s.code, version='latest', ext='qcache')
		if cachefile.exists():
			text = cachefile.read()
			data = eval(text) # jesus
			shotdata[s.code] = {
				#'cachefile': cachefile,
				'exists': True,
				#'shot': s,
				'assets': [],
			}
			for assname, assdata in data['assets'].items():
				if str(assdata['asset_type']).lower()=='char':
					shotdata[s.code]['assets'].append(assname)
			shotdata[s.code]['assets'] = sorted(shotdata[s.code]['assets'])

		else:
			shotdata[s.code] = {
				#'cachefile': cachefile.str,
				'assets': [],
				'exists': False,
				#'shot': s
			}
	return shotdata

if __name__=='__main__':
	shots_assets = read_qcache_assetlists('fullgass', 'q001.3')
	shots_assets


