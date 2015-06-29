import time
import qshot.sql.helpers as sqh
from qshot.gui.pages.details_config import CONFIG


_tits_of_day = sqh.execute("SELECT time_of_day FROM shot "
                           "WHERE projectname='solan2' "
                           "GROUP BY time_of_day")
TIME_OF_DAY = [x['time_of_day'] for x in _tits_of_day if x['time_of_day']]


def get_animators():
	ANIMATORS = sqh.execute(
	    "SELECT animator FROM Take "
	    "WHERE projectname='hakkebakke' AND retired=0 AND animator IS NOT NULL "
	    "GROUP BY animator ORDER BY animator")
	ANIMATORS = [x['animator'] for x in ANIMATORS]
	return ANIMATORS
ANIMATORS = get_animators()

# ------------------------------------------------------------------------------


_assets = sqh.execute(("SELECT code, type FROM Asset "
                       "WHERE projectname='hakkebakke' AND retired!=1 ORDER BY code"))
_assets = [x for x in _assets if x['type']]

SETS = [x['code'] for x in _assets if x and x['type'] and x['type'].lower()=='set']




_PUPPETS_ONLY = '''
Solan
Ludvig
Reodor Felgen
Frimand Plosen
Melvind Snerken
Emanuel Desperados
Olram Slaapen
Olvar Kleppvold
Robot

Boy
Builder
coffeseller/shop lady
Extra woman
Felleskjop mann
Goat
Junkie
Lumberjack
Old Man
Postmann
Vusvol

crowd3 Olve
crowd4 Hugo
crowd5 Petter
crowd6 Synnove
crowd7 Cornelia
crowd8 Blom
crowd9 Liliana
'''
PUPPETS_ONLY = _PUPPETS_ONLY.strip().split('\n')

#PUPPETS_ONLY = [w for w in PUPPET if w]
assnames = [a['code'] for a in _assets]
##for p in PUPPETS_ONLY:
##	if p not in assnames:
##		print 'NO', p

for a in _assets:
	if a['code'] not in PUPPETS_ONLY and a['type'].lower()=='char':
		try:
			print 'MISSING', a['code']
		except:
			print 'UNICODE'
		PUPPETS_ONLY.append(a['code'])


PROP = '''
thing
dingdoing
'''.split('\n')
PROP = [w for w in PROP if w]

for a in _assets:
	if a['code'] not in PROP and a['type'].lower()=='prop':
		PROP.append(a['code'])

NOTE = '''Dept: Anim
Dept: Art
Dept: Cam
Dept: Director
Dept: Editorial
Dept: Puppet
Type: Anim test
Type: Other test
Type: Build
Type: Redesign
Type: Redraw
Type: Edit
Type: Meeting
Type: Question
'''.split('\n')


LUT = ['Interior', 'Exterior', 'Storm', 'Night']

MATTEPAINT = ['Flaaklypa_Tidene_1', 'Whatever']
_matttepaint = sqh.execute("SELECT sm_mattepaint FROM shot WHERE projectname LIKE 'hakkebakke%%'"
                          "AND sm_mattepaint NOT IN %s GROUP BY sm_mattepaint" \
                          % str(tuple(MATTEPAINT)))
MATTEPAINT.extend([x['sm_mattepaint'] for x in _matttepaint])
MATTEPAINT.pop(0)
MATTEPAINT.pop(0)