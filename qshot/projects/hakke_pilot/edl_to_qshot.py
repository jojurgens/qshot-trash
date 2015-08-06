##import qshot.sql.model as m
##PROJECT = m.Project.find_one(m.Project.code=='hakkebakke_pilot')
###SEQ = m.Sequence(code='q001.0', project=PROJECT)
###SEQ.add_to_session()
##SEQ = m.Sequence.find_one(m.Sequence.code=='q001.0', m.Sequence.project==PROJECT)
######m.Sequence.add_to_session(SEQ)
##
##from qshot.lib.edl import EDL as edl
##cuts = edl.EditList(r"C:\Users\joju\SkyDrive\pipeline\qscripts\qscripts_jj2\qscripts\packages\qshot\qshot_2_1\qshot\projects\hakke\hakke.edl")
##
##i = 1
##for cut in cuts:
##	if i in (6, 16):
##		i += 1
##	code = 'q001.0_s%03d.0' % i
##	args = {
##		'code': code,
##		'cut_in': 1,
##		'cut_out': cut.duration,
##	    'path_root': 'N:/hakkebakke_pilot/footage/q001.0/' + code,
##	    'audio': 'N:/hakkebakke_pilot/editorial/audio/' + code,
##		'edit_in': cut.source_in.frame,
##	    'edit_out': cut.source_out.frame-1}
##	shot = m.Shot(project=PROJECT, sequence=SEQ, **args)
##	shot.add_to_session()
##	i += 1
##	print args['code'], args['edit_in'], args['edit_out']
##
##m.Shot.commit()


import qshot.sql.model as m
SHOTS = m.Shot.find(m.Shot.projectname=='hakkebakke_pilot')
SHOTS = dict((s.code, s) for s in SHOTS)
from qshot.lib.edl import EDL as edl
cuts = edl.EditList(r"C:\Users\joju\SkyDrive\pipeline\qscripts\qscripts_jj2\qscripts\packages\qshot\qshot_2_1\qshot\projects\hakke\hakke.edl")

i = 1
for cut in cuts:
	print i
	if i in (6, 16):
		i += 1
	code = 'q001.0_s%03d.0' % i
	shot = SHOTS[code]
	assert shot.edit_in == cut.source_in.frame
	args = {
		'code': code,
		'cut_in': None,
		'cut_out': None,
		'cut_duration': cut.source_out.frame - cut.source_in.frame,
	    'path_root': 'N:/hakkebakke_pilot/footage/q001.0/' + code,
	    'audio': None,
		'edit_in': cut.source_in.frame,
	    'edit_out': cut.source_out.frame-1}
	#shot = m.Shot(project=PROJECT, sequence=SEQ, **args)
	#shot.add_to_session()
	i += 1
	print args['code'], args['cut_in'], args['cut_out'], cut.duration
	shot.cut_in = None
	shot.cut_out = None
	shot.cut_duration = cut.source_out.frame - cut.source_in.frame
	shot.audio = None
	args

m.Shot.commit()



"""
SO MUCH TO FIX:
Original cut duration vs footage cut duration (head tail)
Audio offset when playing w or without head/tail
"""