from __future__ import print_function
import os

from qshot.lib.edl import EDL as EditList
from qshot.lib.edl.util import *
from qshot.lib.edl.util import _getEdlObject



text_fx = '''
001  A110C060 V     C        16:26:42:22 16:26:46:26 00:00:24:06 00:00:28:10
* FROM CLIP NAME: vfx_001

002  A110C060 V     C        16:26:29:19 16:26:32:03 00:00:42:28 00:00:45:12
* FROM CLIP NAME: vfx_002

003  A016C005 V     C        16:35:41:09 16:35:43:03 00:00:45:12 00:00:47:07
* FROM CLIP NAME: vfx_003
'''.strip()

text_liveaction = '''
001  A110C060 V     C        16:26:31:07 16:26:39:16 00:00:15:00 00:00:24:06
* FROM CLIP NAME: liveaction_001

002  A110C060 V     C        16:26:42:22 16:26:46:26 00:00:24:06 00:00:28:10
* FROM CLIP NAME: liveaction_002

003  BL       V     C        00:00:00:00 00:00:03:06 00:00:28:10 00:00:31:16

004  A110C064 V     C        16:57:57:22 16:58:09:06 00:00:31:16 00:00:42:28
* FROM CLIP NAME: liveaction_004

005  A110C060 V     C        16:26:29:19 16:26:32:03 00:00:42:28 00:00:45:12
* FROM CLIP NAME: liveaction_005

006  A016C005 V     C        16:35:41:09 16:35:43:03 00:00:45:12 00:00:47:07
* FROM CLIP NAME: liveaction_006
'''.strip()

def test_diff():
	first = _getEdlObject(text_fx)
	second = _getEdlObject(text_liveaction)
	for ed in first: # object indexing LIST instance
		ed.name = 'vfx'
	for ed in second:
		ed.name = 'SECOND'
	print('\n'.join([repr(x) for x in second]))

	dff = diff(first, second)
	assert len(dff.diff_first)==0
	assert len(dff.diff_second)==3
	assert len(dff.match)==3
	assert [d.edit_in for d in dff.diff_second] ==\
	       [u'00:00:15:00', u'00:00:28:10', u'00:00:31:16']
	assert [d[0].edit_in for d in dff.match] == \
	       [u'00:00:24:06', u'00:00:45:12', u'00:00:43:04']
	assert [d[1].edit_in for d in dff.match] == \
	       [u'00:00:24:06', u'00:00:45:12', u'00:00:43:04']
	pass

def test_overlap():
	txt = text_liveaction
	# 001.out overlaps 1 frame w 002.in
	txt  = txt.replace('00:00:15:00 00:00:24:06',
	                   '00:00:15:00 00:00:24:07')
##	# 004.in overlaps w 003
##	txt  = txt.replace('00:00:31:16 00:00:42:28',
##	                   '00:00:31:15 00:00:42:28')
	edl = _getEdlObject(txt)
	overlaps = {}
	for ed in edl:
		lap = edl.find_overlap(ed)
		if edl.find_overlap(ed):
			overlaps[ed.number] = lap
	assert len(overlaps)==2
	assert overlaps[1][0]['amount'] == 1
	assert overlaps[1][0]['direction'] == 'next'
	assert overlaps[1][0]['cut'] is edl[0]
	assert overlaps[1][0]['overlaps_with'] is edl[1]
	assert overlaps[2][0]['amount'] == 1
	assert overlaps[2][0]['direction'] == 'previous'
	assert overlaps[2][0]['cut'] is edl[1]
	assert overlaps[2][0]['overlaps_with'] is edl[0]

	#----------------------------------------------------------------

	# revert to original
	txt = text_liveaction
	# 004 overlaps TWO frames with 003 and FIVE frames with 005
	txt = txt.replace('00:00:28:10 00:00:31:16',
	                  '00:00:28:08 00:00:31:21')
	overlaps = {}
	edl = _getEdlObject(txt)
	for ed in edl:
		lap = edl.find_overlap(ed)
		if edl.find_overlap(ed):
			overlaps[ed.number] = lap
	assert len(overlaps)==3
	for ku in [(2, 0, 2, 'next', edl[1], edl[2]),
	           (3, 0, 2, 'previous', edl[2], edl[1]),
	           (3, 1, 5, 'next', edl[2], edl[3]),
	           (4, 0, 5, 'previous', edl[3], edl[2])]:
		shot, idx, amount, direction, edit, overlaps_with = ku
		assert overlaps[shot][idx]['amount'] == amount
		assert overlaps[shot][idx]['direction'] == direction
		assert overlaps[shot][idx]['cut'] is edit
		assert overlaps[shot][idx]['overlaps_with'] is overlaps_with


def test_merge():
	first, second = _getEdlObject(text_fx), _getEdlObject(text_liveaction),
	for cut in first:
		cut.NAME = 'FIRST'
	for cut in second:
		cut.NAME = 'SECOND'

	'''
	Edits in ``first`` overrides edits in ``second`` when ``edit_in``/``edit_out``
	match exactly. If there's a mismatch, even by just a single frame, both cuts
	are included in the new EditList.'''

	mrg = merge(first, second)
	live = _getEdlObject(text_liveaction)
	#merged = sdict(mrg).values()
	p_m, p_l = prettykey(mrg),prettykey(live)

	for i, e in enumerate(live):
		for at in ('edit_in', 'edit_out', 'sourceIn', 'sourceOut'):
			assert mrg[i][at]==live[i][at]

	assert (mrg[0].NAME, mrg[0].number) == ('SECOND', 1)
	assert (mrg[1].NAME, mrg[1].number) == ('FIRST', 1)
	assert (mrg[2].NAME, mrg[2].number) == ('SECOND', 3)
	assert (mrg[3].NAME, mrg[3].number) == ('SECOND', 4)
	assert (mrg[4].NAME, mrg[4].number) == ('FIRST', 2)
	assert (mrg[5].NAME, mrg[5].number) == ('FIRST', 3)


def test_minus_one():
	edl = EditList(text='''
    001  A110C060 V     C        00:00:00:01 00:00:00:21 00:00:00:01 00:00:00:21
    * FROM CLIP NAME: minus_1
    ''')
	edit = edl[0]
	assert edit.edit_out == '00:00:00:21'
	assert edit.edit_out.frame == 21
	assert int(edit.edit_out) == 21


	edl = EditList(text='''
    001  A110C060 V C 00:00:00:01 00:00:00:24 00:00:00:01 00:00:00:24\n* FROM CLIP NAME: minus_1\n
    002  A110C060 V C 00:00:00:24 00:00:00:48 00:00:00:24 00:00:00:48\n* FROM CLIP NAME: minus_1
    ''')
	a = edl[1].edit_out - edl[1].edit_in
	b = edl[1].edit_out - edl[1].edit_in

	# i really don't know how to do this yet




def test_singleCuts():
	edl = EditList(text='''
    001  A110C060 V     C        16:26:31:07 16:26:39:16 00:00:15:27 00:00:24:06
    * FROM CLIP NAME: liveaction_001
    ''')
	assert len(edl)==1

	edl = EditList(text='''
    001  A110C060 V     C        16:26:31:07 16:26:39:16 00:00:15:27 00:00:24:06
    * FROM CLIP NAME: liveaction_001'''.replace('\t', ''))
	assert len(edl)==1

	edl = EditList(text='''001  A110C060 V     C        16:26:31:07 16:26:39:16 00:00:15:27 00:00:24:06
    * FROM CLIP NAME: liveaction_001'''.replace('\t', ''))
	assert len(edl)==1

def test_multiCuts():
	text ='''\
    001  A110C060 V     C        16:26:31:07 16:26:39:16 00:00:15:27 00:00:24:06
    * FROM CLIP NAME: liveaction_001

    002  A110C060 V     C        16:26:42:22 16:26:46:26 00:00:24:06 00:00:28:10
    * FROM CLIP NAME: liveaction_00

    003  BL       V     C        00:00:00:00 00:00:03:06 00:00:28:10 00:00:31:16

    004  A110C064 V     C        16:57:57:22 16:58:09:06 00:00:31:16 00:00:42:28
    * FROM CLIP NAME: liveaction_04'''.replace('\t', '')
	assert len(EditList(text=text))==4
	assert len(EditList(text='\n'+text))==4
	assert len(EditList(text=text+'\n'))==4

def test_test():
	edl = EditList(text=text_liveaction)
	assert [(e.edit_in, e.edit_out) for e in edl] ==  [(u'00:00:15:00', u'00:00:24:06'),
                    (u'00:00:24:06', u'00:00:28:10'), (u'00:00:28:10', u'00:00:31:16'),
                    (u'00:00:31:16', u'00:00:43:04'), (u'00:00:43:04', u'00:00:45:12'),
                    (u'00:00:45:12', u'00:00:47:07')]
	edl = EditList(text=text_fx)
	assert [(e.edit_in, e.edit_out) for e in edl] ==  [(u'00:00:24:06', u'00:00:28:10'),
                    (u'00:00:43:04', u'00:00:45:12'), (u'00:00:45:12', u'00:00:47:07')]



def test_doubles():
	# TODO: test BL with FinalCut
	'''
	BL indicates a gap in the timeline. Premiere writes these as separate clips, ie...::

  	  002  A110C060 V     C        16:26:42:22 16:26:46:26 00:00:24:06 00:00:28:10
	  * FROM CLIP NAME: liveaction_002

	  003  BL       V     C        00:00:00:00 00:00:03:06 00:00:28:10 00:00:31:16

	  004  A110C064 V     C        16:57:57:22 16:58:09:06 00:00:31:16 00:00:42:28
	  * FROM CLIP NAME: liveaction_004

	Whereas FinalCut writes them to the same clip... ::

	  049        BL V     K B      00:00:00:00 00:00:02:20 01:03:16:05 01:03:19:01
	  049  A109C005 V     K    000 14:44:55:13 14:44:55:13 01:03:16:05 01:03:16:05
	  * KEY CLIP NAME:  A109_C005_1007T8.MOV

	We just skip all BL clips for now.
	TODO: Find gaps
	'''
	#----------------------------------------------------------------------------
	text = '''\
001        AX V     C        00:00:10:19 00:00:17:13 01:00:00:00 01:00:06:18
001        BL V     D    024 00:00:00:00 00:00:01:00 01:00:06:18 01:00:07:18
* FROM CLIP NAME:  PARADOX.MOV

002        BL V     C        00:00:00:00 00:00:00:00 01:00:07:21 01:00:07:21
002  A033C002 V     D    036 15:53:17:05 15:53:30:01 01:00:07:21 01:00:20:17
* EFFECT NAME: CROSS DISSOLVE
* TO CLIP NAME:  A033_C002_0915L0.MOV

003  A035C001 V     C        17:35:29:10 17:35:37:17 01:00:20:17 01:00:29:00
* FROM CLIP NAME:  A035_C001_0915C2.MOV
'''
	edl = EditList(text=text)
	assert len(edl)==4
	assert edl[0].source_in == '00:00:10:19'
	#assert edl[1].source_in == '15:53:17:05'
	assert edl[3].source_in == '17:35:29:10'

	# TROUBLE
	"""
	001        AX V     C        00:00:10:19 00:00:17:13 01:00:00:00 01:00:06:18
	001        BL V     D    024 00:00:00:00 00:00:01:00 01:00:06:18 01:00:07:18
	002  A033C002 V     D    036 15:53:17:05 15:53:30:01 01:00:07:21 01:00:20:17
	003  A035C001 V     C        17:35:29:10 17:35:37:17 01:00:20:17 01:00:29:00
	"""

	pass


def shotgun_csv():
	#live = EditList(text=text_liveaction)
	#vfx  = EditList(text=text_fx)
	text = '''
018  A014C025 V     C        13:33:18:16 13:33:19:19 10:02:51:09 10:02:52:12
* FROM CLIP NAME:  A014_C025_09108K.MOV
* COMMENT: 00800070
FINAL CUT PRO REEL: A014_C025_09108K REPLACED BY: A014C025

019  BL       V     C        00:00:00:00 00:00:03:06 00:00:28:10 00:00:31:16

020  A014C016 V     C        12:55:34:09 12:55:39:13 10:03:07:08 10:03:12:12
* FROM CLIP NAME:  A014_C016_09103H.MOV
* COMMENT: 00800080
FINAL CUT PRO REEL: A014_C016_09103H REPLACED BY: A014C016
M2   A014C016       019.2                12:55:34:09
	'''
	edl = EditList(text=text)

	mrg = merge((text_fx,'vfx'), (text_liveaction, 'SECOND'))
	print(mrg.csv(shotgun=True))
	pass


def m2():
	#live = EditList(text=text_liveaction)
	#vfx  = EditList(text=text_fx)
	text = '''
	018  A014C025 V     C        13:33:18:16 13:33:19:19 10:02:51:09 10:02:52:12
	* FROM CLIP NAME:  A014_C025_09108K.MOV
	* COMMENT: 00800070
	FINAL CUT PRO REEL: A014_C025_09108K REPLACED BY: A014C025

	019  BL       V     C        00:00:00:00 00:00:03:06 00:00:28:10 00:00:31:16

	020  A014C016 V     C        12:55:34:09 12:55:39:13 10:03:07:08 10:03:12:12
	* FROM CLIP NAME:  A014_C016_09103H.MOV
	* COMMENT: 00800080
	FINAL CUT PRO REEL: A014_C016_09103H REPLACED BY: A014C016
	M2   A014C016       019.2                12:55:34:09
	'''
	edl = EditList(text=text)

	assert 'm2_obj' in edl[2]


def __shotgun():
	mrg = merge((text_fx,'vfx'),(text_liveaction, 'SECOND'))
	#for ed in mrg:
	#	prinxt ed.csv
	csv = mrg.pretty.csv(shotgun=True)
##	assert csv == '''\
##Shot Code	Type	Cut Order	EDL ClipName	Edit In timecode	Edit In framenum	Edit Out timecode	Edit Out framenum	Edit Length	Source In timecode	Source In framenum	Source Out timecode	Source Out framenum	Source Length
##liveaction		1	liveaction_001	00:00:15:00	360	00:00:24:06	582	223	16:26:31:07	1420591	16:26:39:16	1420792	202
##vfx		2	vfx_001	00:00:24:06	582	00:00:28:10	682	101	16:26:42:22	1420870	16:26:47:02	1420970	101
##liveaction		3		00:00:28:10	682	00:00:31:16	760	79	00:00:00:00	0	00:00:03:06	78	79
##liveaction		4	liveaction_004	00:00:31:16	760	00:00:43:04	1036	277	16:57:57:22	1465870	16:58:09:06	1466142	273
##vfx		5	vfx_002	00:00:43:04	1036	00:00:45:12	1092	57	16:26:29:19	1420555	16:26:32:03	1420611	57
##vfx		6	vfx_003	00:00:45:12	1092	00:00:47:07	1135	44	16:35:41:09	1433793	16:35:43:03	1433835	43'''

'''
EDIT 1
unmerged overlaps (hand edited)

------------------------------------------------------------------------------------------
Shot 01:10:19:05 (liveaction 147)
4 frames overlap (out point)
edit:          liveaction147  - 01:10:19:05 01:10:21:08 A055_C002_09211D.MOV
overlaps with: vfx_41         - 01:10:21:04 01:10:24:23 A055_C003_0921LR.MOV
------------------------------------------------------------------------------------------
Shot 01:10:21:04 (vfx 41)
11 frames overlap(out point)
edit:          vfx_41         - 01:10:21:04 01:10:24:23 A055_C003_0921LR.MOV
overlaps with: liveaction148  - 01:10:24:12 01:10:30:17 A055_C001_0921P8.MOV
------------------------------------------------------------------------------------------
Shot 01:10:30:17 (vfx 42)
15 frames overlap(out point)
edit:          vfx_42         - 01:10:30:17 01:10:33:19 A055_C003_0921LR.MOV
overlaps with: liveaction149  - 01:10:33:04 01:10:35:07 A055_C001_0921P8.MOV
------------------------------------------------------------------------------------------
Shot 01:12:20:13 (vfx 53)
7 frames overlap (in point)
edit:          vfx_53         - 01:12:20:13 01:12:22:18 A099_C001_1004WJ.MOV
overlaps with: liveaction179  - 01:12:16:20 01:12:20:20 A029_C014_0914WH.MOV
------------------------------------------------------------------------------------------
Shot 01:12:31:03 (vfx 57)
1 frames overlap(out point)
edit:          vfx_57         - 01:12:31:03 01:12:33:12 A092_C002_0930HQ.MOV
overlaps with: liveaction181  - 01:12:33:11 01:12:36:16 A021_C018_09137Q.MOV
------------------------------------------------------------------------------------------
Shot 01:14:03:00 (vfx 61)
3 frames overlap(out point)
edit:          vfx_61         - 01:14:03:00 01:14:07:09 A009_C018_0908HK.MOV
overlaps with: liveaction197  - 01:14:07:06 01:14:08:14 A009_C015_09085R.MOV
------------------------------------------------------------------------------------------
Shot 01:14:08:14 (vfx 62)
5 frames overlap(out point)
edit:          vfx_62         - 01:14:08:14 01:14:20:16 A009_C016_090892.MOV
overlaps with: liveaction198  - 01:14:20:11 01:14:26:14 A009_C007_09082G.MOV
------------------------------------------------------------------------------------------
Shot 01:38:50:12 (vfx 91)
6 frames overlap(out point)
edit:          vfx_91         - 01:38:50:12 01:38:56:21 A114_C002_1008VL.MOV
overlaps with: liveaction531  - 01:38:56:15 01:39:00:06 A112_C008_1008JX.MOV


MERGED:
print '\n'.join(sorted(mergeOverlaps.keys()))


01:10:19:05 01:10:21:04 01:10:21:08 01:10:24:23
01:10:21:04 01:10:24:12 01:10:24:23 01:10:30:17
01:10:30:17 01:10:33:04 01:10:33:19 01:10:35:07
01:12:16:20 01:12:20:13 01:12:20:20 01:12:22:18
01:12:31:03 01:12:33:11 01:12:33:12 01:12:36:16
01:14:03:00 01:14:07:06 01:14:07:09 01:14:08:14
01:14:08:14 01:14:20:11 01:14:20:16 01:14:26:14
01:38:50:12 01:38:56:15 01:38:56:21 01:39:00:06
'''
if __name__=='__main__':
	test_diff()
	test_overlap()
	test_merge()
	test_minus_one()
	test_singleCuts()
	test_multiCuts()
	test_test()
	#shotgun()
	test_doubles()
	print('All tests passed')





### copy
##newEdl = edl.extract([0,1,2])
##assert edl.edits[0] is newEdl.edits[0]
##assert len(edl.edits)==6
##assert len(newEdl.edits)==3
##
### deep copy
##newEdl2 = edl.extract([0,1,2], deepcopy=True)
##assert edl.edits[0] is newEdl.edits[0]
##assert edl.edits[0] is not newEdl2.edits[0]
##
##prinxt edl.csv(False)
##
##pass