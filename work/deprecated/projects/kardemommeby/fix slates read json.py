from __future__ import print_function

import json
from qshot.sm import slatepaths
from qshot.sm.qtake.app import Qtake
from qshot.sql.model import Slate
slates = Slate.find(Slate.id.notin_([5889, 5921, 5922, 5923, 5983, 5989, 6030, 6058, 6076, 6078, 6079, 6081, 6082, 6087, 6088, 6097, 6128, 6129, 6136, 6140, 6144, 6145, 6147, 6148, 6149, 6152, 6153, 6154, 6155, 6165, 6173, 6174, 6175, 6177, 6182, 6183, 6184, 6186, 6192, 6194, 6195, 6204, 6205, 6207, 6208, 6210, 6211, 6213, 6214, 6215, 6224, 6230, 6233, 6235, 6241, 6246, 6252, 6281, 6284, 6286, 6288, 6299, 6309, 6334, 6339, 6348, 6349, 6350, 6362, 6367, 6368, 6369, 6371, 6375, 6376, 6377, 6378, 6380, 6382, 6383, 6384, 6385, 6386, 6391, 6393, 6397, 6398, 6402, 6406, 6403, 6413, 6438, 6440, 6453, 6454, 6458, 6462, 6467, 6476, 6477, 6480, 6547, 6590, 6591, 6601, 6602, 6603, 6604, 6607]),
					joinedload=['takes'])

for sl in slates:
	#app = Qtake(sl)
	#for t in app.slate.takes:
	jsonfiles = {}
	if not sl.takes:
		continue
	for t in sl.takes:
		paths = slatepaths.get_paths('kardemommeby', sl.code,
									 layer=t.layer, takenum=t.takenum)
		if paths.json.exists():
			with open(paths.json, 'r') as f:
				jsonfiles[t.code] = json.load(f)
				json
	lenses = [jf['lens'].replace(' ', '') for jf in jsonfiles.values() if jf['lens']]
	lenses = list(set(lenses))
##	lens_changes = []
##	for takename, takedata in jsonfiles.items():
##		if takedata.get('changes'):
##			for ch in takedata['changes']:
##				if 'lens' in ch and ch['lens'][-1] not in ('', takedata['lens']):
##					print('questionable: %s: %s' % (takename, ch['lens'][-1]))
	if not lenses:
		pass #print('No lens info for %s' % sl.code)
	elif len(lenses)>1:
		print('Too much lens info for %s: %s' % (sl.code, lenses))
	else:
		#print('%s: %s' % (sl.code, lenses))
		if sl.lens.replace(' ', '')!=lenses[0]:
			print('Mismatch %s: %s/%s' % (sl.code, sl.lens, lenses[0]))


# Recent lens fixed mismatches:
"""
Mismatch q009-0_s001-0b: 14 CM/
Mismatch q024-0_s010-0: 24 LT/
questionable: q049-0_s003-0_Beauty-t1: 14 BG
questionable: q049-0_s003-0_DummyRef-t1: 14 BG
Mismatch q049-0_s003-0: 14 BG/
questionable: q054-0_s016-0b_Beauty-t1: 20 TM
questionable: q054-0_s016-0b_DummyRef-t1: 20 TM
Mismatch q054-0_s016-0b: 20 TM/
questionable: q074-0_s020-3_Beauty-t1: 14 BG
questionable: q074-0_s020-3_DummyRef-t1: 14 BG
Mismatch q074-0_s020-3: 14 BG/
questionable: q079-0_s006-7_LightRef-t1: 24 Q
questionable: q079-0_s006-7_DummyRef-t1: 24 Q
questionable: q079-0_s006-7_Beauty-t1: 24 Q
Mismatch q079-0_s006-7: 24 Q/
questionable: q080-0_s008-0_DummyRef-t1: 24 Q
questionable: q080-0_s008-0_Beauty-t1: 24 Q
Mismatch q080-0_s008-0: 24 Q/
questionable: q080-0_s014-0_Beauty-t1: 18 CM
questionable: q080-0_s014-0_DummyRef-t1: 18 CM
questionable: q080-0_s014-0_LightRef-t1: 18 CM
Mismatch q080-0_s014-0: 18 CM/
questionable: q083-0_s008-5_DummyRef-t1: 18 CM
questionable: q083-0_s008-5_Beauty-t1: 18 CM
Mismatch q083-0_s008-5: 18 CM/
"""
"""
Mismatch q024-0_s014-0: 28 CM/24LT
Mismatch q026-0_s014-0: 18 BG/18NG
Mismatch q026-0_s015-0: 14 CM/14mm
Mismatch q026-0_s021-0: 24 CM/WEED
Mismatch q027-0_s022-0: 28 TM/28TM3
Mismatch q042-0_s014-0: 28 TM/35S14
Mismatch q045-0_s001-0: 18 NG/18NG3
Mismatch q045-0_s010-0: 24 TM/24TS
Mismatch q045-0_s012-0: 24 TM/24CM
Mismatch q045-0_s013-0: 20 TM/18NGR
Mismatch q054-0_s011-0: 18 NG/18NGR
Mismatch q061-0_s013-0: 50 TM/35CM
Mismatch q061-5_s001-0: 18 NG/20TM
Mismatch q666-0_s017-0: 18 LT/85JH
Mismatch slate_1404: a/55S27
"""
