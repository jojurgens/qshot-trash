from qshot.api.find import find
import qshot

shots = find('Shot',
             projectname = 'knutsen',
             seqname = ('q025.0', 'q026.0', 'q027.0', 'q035.0', 'q036.0', 'q037.0', 'q038'),
             joinedload = ['tasks'],
             return2 = True)

"""
ANIM bid days genereres fra sekvensens lengde og en output på 4 sekunder pr. dag. Oppgi verdien i dager. (Siden vi ikke tracker BLOCK som et eget steg i Tripletex, hopper vi over den i første omgang her.) All tiden legges inn i ANIM, og det er ANIM som definerer sluttdato.

LIGHT genereres fra (antall shots i sekvensen * 1,6)/ 7,5 for å få tallet i dager
 eks: 10 shots * 1,6 gir 16 timer / 7,5 gir BID DAYS: 2,13

COMP genereres fra (antall shots i sekvensen * 1,2)/ 7,5
 eks 10 shots * 1,2 gir 12 timer / 7,5 gir BID DAYS: 1,6
"""
fps = 24
for shot in shots.records:
	frames = shot.cut_duration
	for task in shot.tasks:
		if task.step == 'anim':
			frames_per_day = float(4 * 24) # seconds * frames
			bid_days = shot.cut_duration / frames_per_day # framecount / frames per day
			print shot.code, 'anim: %i frames, %s days' % (frames, round(bid_days, 2))

		if task.step == 'anim':
			frames_per_day = float(4 * 24) # seconds * frames
			bid_days = shot.cut_duration / frames_per_day # framecount / frames per day
			print shot.code, 'anim: %i frames, %s days' % (frames, round(bid_days, 2))

shots_by_seq = {}
for s in shots.records:
	shots_by_seq.setdefault(s.seqname, [])
	shots_by_seq[s.seqname].append(s)

for seq, shotss in shots_by_seq.items():
	for t
s