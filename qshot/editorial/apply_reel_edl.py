# ------------------------------------------------------------------------------
# set sys.path
import os,sys,imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------

import qshot
from qshot import Path
from qshot.lib.edl.EDL import EditList
from qshot.sql.model import Shot, sqh

def format_cut(cut, format_string=''):
	format_string = format_string \
	    or '{number}: {source_in} - {source_out} / {edit_in} - {edit_out} / {clip_name}'
	return format_string.format(**cut.__dict__)


def _get_shots_cuts(projectname, reels_edls):
	#shots = sqh.execute("SELECT * FROM Shot where projectname='solan2' and retired=0 ORDER BY code")
	shots = Shot.find(Shot.projectname=='solan2', undefer=('cut_data'))
	shots = dict((x['code'],x) for x in shots)
	CUTS = {}
	orphans = []
	for reelnum, edlpath in reels_edls:
		cutlist = EditList(edlpath)
		for cut in cutlist:
			code = cut.CODE = cut.clip_name[:13]
			if code in shots:
				CUTS.setdefault(code, [])
				CUTS[code].append({'reel': reelnum,
			                       'cut': cut,
			                       'sort': (reelnum, cut.edit_in),
			                       'shot': shots[code]})
			else:
				orphans.append(cut)
	return shots, CUTS, orphans


def _merge_duplicate_cuts(CUTS):
	for shotname in sorted(CUTS.keys()):
		if len(CUTS[shotname])>1:
			shot_cuts = CUTS[shotname]
			merged_cuts = [shot_cuts[0]]
			for entry in shot_cuts[1:]:
				cut = entry['cut']
				if entry['reel']==merged_cuts[-1]['reel'] \
			       and cut.edit_in == merged_cuts[-1]['cut'].edit_out:
					merged_cuts[-1]['cut'].edit_out = cut.edit_out
					merged_cuts[-1]['cut'].source_out = cut.source_out
				else:
					merged_cuts.append(entry)
			CUTS[shotname] = merged_cuts
			if 1:#if len(merged_cuts)>1:
				print merged_cuts[0]['shot']['code']
				for x in merged_cuts:
					#print '    reel %s: %s' % (x['reel'], x['cut'])
					print '    reel %s: %s' % (x['reel'], format_cut(x['cut']))
	return CUTS


def apply_reel_edl(projectname, reels_edls):
	shots, CUTS, orphans = _get_shots_cuts(projectname, reels_edls)
	CUTS = _merge_duplicate_cuts(CUTS)

	data = []
	for shotname in sorted(CUTS.keys()):
		entry = CUTS[shotname]
		shot_cut_data = []
		for x in entry:
			cut = x['cut']
			keys = ['reel', 'number', 'edit_in', 'edit_out', 'source_in', 'source_out', 'clip_name']
			data = [x['reel'], cut.number, int(cut.edit_in), int(cut.edit_out),
			        int(cut.source_in), int(cut.source_out), cut.clip_name]
			shot_cut_data.append(data)
		if shot_cut_data:
			entry[0]['shot'].cut_data = shot_cut_data
		else:
			entry[0]['shot'].cut_data = None

##			data.append({'reel': x['reel'],
##			             'number': cut.number,
##			             'edit_in': int(cut.edit_in),
##			             'edit_out': int(cut.edit_out),
##			             'source_in': int(cut.source_in),
##			             'source_out': int(cut.source_out),
##			             'clip_name': cut.clip_name})
	Shot.commit()


if __name__=='__main__':
	EDLS = [(1, r"G:\solan2\editorial\publish\edl_movie\2015-08-11_Solan2_del1_trk1.edl"),
	        (2, r"G:\solan2\editorial\publish\edl_movie\2015_08_11_Solan2_del2_trk1.edl")]
	apply_reel_edl('solan2', EDLS)

"""
reel: 1
edit_in: 12343933
edit_out: 12343988
edit_in: 2
edit_out: 17
----------------
reel: 1
edit_in: 1781933
edit_out: 1781988
edit_in: 12
edit_out: 45
"""