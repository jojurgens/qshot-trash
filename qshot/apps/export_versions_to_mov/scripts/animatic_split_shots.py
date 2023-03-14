from __future__ import division, print_function

import sys
from qshot import api, Path
import qshot.projectpaths.fix_paths as fp
import qshot.projectpaths.version_path as vp
import deadline_jobtypes as jobtypes
from qshot.qsix import range2

if __name__=='__main__':
	PROJECTNAME = sys.argv[1]
	STEP = sys.argv[2]

	shots = api.find('Shot',
					 #seqname = 'q018.0',
		             projectname=PROJECTNAME,
		             map_entity=True)
	shots.fetch_master_versions(step=STEP,
		                        columns='this_is_so_lame_but_need_it_for_backwards_compatibility')

	SUBMIT = {}
	for s in shots:
		v = s.version_latest
		if not v:
			continue
		if v.step != STEP:
			continue

		source_filepath = vp._ugly_animatic_hack__output_path(s, v)
		dest_filepath   = vp._ugly_animatic_hack__output_shot_path(s, v)
		sourcedir = source_filepath.parent
		source_filename = source_filepath.name
		dest_filename = source_filepath.name

		for i in range2(v['source_in'], v['source_out']+1):
			sourcefile = Path(source_filepath % i)
			if not sourcefile.exists():
				print('Missing: ' + sourcefile)
				continue
			dest = Path(dest_filepath % i)
			if not dest.exists():
				sourcefile.copy(dest)