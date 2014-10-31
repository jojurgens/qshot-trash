#!/usr/bin/python
# -*- coding: utf-8-*-

"""
ANIM
sequence_seconds / 5


LIGHT genereres fra (antall shots i sekvensen * 1,6)/ 7,5 for å få tallet i dager
 eks: 10 shots * 1,6 gir 16 timer / 7,5 gir BID DAYS: 2,13


COMP genereres fra (antall shots i sekvensen * 1,2)/ 7,5
 eks 10 shots * 1,2 gir 12 timer / 7,5 gir BID DAYS: 1,6

"""
import qshot.sql.events
qshot.sql.events.NO_EVENTS = True
def set_bid_days(shots):
	tasks = {}
	seq_length = shots[0].sequence.cut_duration / 24

	for s in shots:
		if not s.sequence.old_name:
			return
		for t in s.tasks:
			tasks.setdefault(t.step,[])
			tasks[t.step].append(t)

	for t in tasks['anim']:
		sec_per_day = float(s.sequence.old_name)
		if s.sequence.old_name=='4':
			bid_days = round((seq_length / 24.0 / sec_per_day), 1)
			if t.bid_days != bid_days:
				print t, bid_days, t.bid_days
				t.bid_days = bid_days


	for t in tasks['comp']:
		bid_days = round(len(shots) * 1.2 / 7.5, 1)
		if t.bid_days != bid_days:
			print t, bid_days, t.bid_days
			t.bid_days = bid_days

	for t in tasks['light']:
		days = 4.75 + (len(shots) * 0.62) + (seq_length / 10.0)
		bid_days = round(days/7.5, 1)
		if t.bid_days != bid_days:
			print t, bid_days, t.bid_days
			t.bid_days = bid_days

	print s.seqname+': 4.75 + (%s * 0.62) + (%s / 10.0) = %s ' % (len(shots), seq_length, t.bid_days)

	# LIGHT
	"""
	4,75 + ((14*0,62) + (35/10))

	EXPLAINED:
	4,75 + ((a*0,62) + (b/10))
	4,75	=	minimum time 7,5h pr. q, minus gjennomsnittlig shotlengde i hele filmen.

	a	=	sequence.shot.count

	0,62	=	shots pr day multiplier satt ned for å kompensere for de 7,5 timene som er gitt i grunnverdi.

	b	=	sequence lenght
	"""



if __name__=='__main__':
	import qshot.api.find as api
	shots = api.fancyfind('Shot',
		                  projectname='knutsen',
		                  #seqname='q017.0',
		                  joinedload=['tasks','sequence'])
	#shots = [s for s in shots.records if s.seqname not in ('q666.0','q667.0')]
	#average_shot_length = sum([s.cut_duration for s in shots]) / len(shots)

	shots_by_seq = {}
	for s in shots.records:
		shots_by_seq.setdefault(s.seqname, [])
		shots_by_seq[s.seqname].append(s)

	for seq in sorted(shots_by_seq.keys()):
		set_bid_days(shots_by_seq[seq])
	shots.records[0].commit()

##"""
##4,75 + ((14*0,62) + (35/10))
##
##EXPLAINED:
##4,75 + ((a*0,62) + (b/10))
##4,75	=	minimum time 7,5h pr. q, minus gjennomsnittlig shotlengde i hele filmen.
##
##a	=	sequence.shot.count
##
##0,62	=	shots pr day multiplier satt ned for å kompensere for de 7,5 timene som er gitt i grunnverdi.
##
##b	=	sequence lenght
##"""
##def bid_days_light_comp():
##	for s in shots:
##		shots_by_seq.setdefault(s.seqname, [])
##		shots_by_seq[s.seqname].append(s)
##	for seqname, shots in shots_by_seq.items():
##		light_tasks = []
##		comp_tasks = []
##		for s in shots:
##			for t in s.tasks:
##				if t.step == 'light':
##					s._BID_DAYS_LIGHT = (len(shots) * 1.6) / 7
##				elif t.step=='comp':
##					s._BID_DAYS_COMP = (len(shots) * 1.2) / 7