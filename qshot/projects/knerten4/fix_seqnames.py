from qshot.sql.model import Shot
import qshot.sql.events
qshot.sql.events.NO_EVENTS2 = True

SHOTS = Shot.find(Shot.projectname=='knerten4')
for s in SHOTS:
	if '_s' not in s.code and s.code.startswith('q0'):
		shotname = s.code[:7] + 's' + s.code[7:]
		print s.code, shotname
		s.code = shotname
s.commit()