# ------------------------------------------------------------------------------
import os,sys,imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------


from qshot.sql.model import Shot
import qshot.sql.events
qshot.sql.events.NO_EVENTS = True

anm2 = Shot.find(Shot.projectname=='solan2', joinedload=['sequence'])
anm3 = Shot.find(Shot.projectname=='solan2_animatic3')

##anm2_seqs = dict((s.sequence.code, s.sequence) for s in anm2)
##anm3_seqs = dict((s.sequence.code, s.sequence) for s in anm3)
##
##for code,seq in anm2_seqs.items():
##	if code in anm3_seqs:
##		seq.code = code+'*'
##		print seq.code



SHOTS2 = {}
SHOTS3 = {}
for s in anm2:
	SHOTS2[s.code] = s
for s in anm3:
	SHOTS3[s.code] = s
	if s.code in SHOTS2:
##		s.sequence.code = s.sequence.code.replace('*','') + '*'
##		print s.sequence.code
##		continue
		s_anm2 = SHOTS2[s.code]
		match_cuts_length = [0,0]
		if s.edit_in == s_anm2.edit_in\
		   and s.edit_out == s_anm2.edit_out:
			match_cuts_length[0] = 1
		if s.cut_duration == s_anm2.cut_duration:
			match_cuts_length[1] = 1
		s.sm_match      = 'c: %s, f: %s' % (match_cuts_length[0],match_cuts_length[1])
		s_anm2.sm_match = 'c: %s, f: %s' % (match_cuts_length[0],match_cuts_length[1])

		s.sm_anm_cuts      = '%s-%s\n%s-%s' % (s.edit_in, s.edit_out,
		                                       s_anm2.edit_in, s_anm2.edit_out)
		s_anm2.sm_anm_cuts = '%s-%s\n%s-%s' % (s.edit_in, s.edit_out,
		                                       s_anm2.edit_in, s_anm2.edit_out)

	else:
		s.sm_match = 'NEW'

Shot.commit()