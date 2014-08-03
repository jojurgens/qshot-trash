import time
import qshot.sql.helpers as sqh

CONFIG = {
    'shot_group': {
        'hotkey': 'Alt+G',
        'name': 'Layers to shoot',
        'help': u'Collection of shots with the same setup.',
    },
    'tagstr': {
        'hotkey': 'Alt+T',
        'name': 'Tags',
        'help': u'Use tags to identify and search for shots more easily. Separate each tag with a comma.',
    },
    'f_sm_passes':{
        'hotkey': 'Alt+S',
        'name': 'Layers to shoot',
        'help': u'Required layers - Anim and Cleanup are default on <i>all</i> shots<br>so adding them here isn\'t necessary.',
    },
    'f_sm_anim':{
        'hotkey': 'Alt+A',
        'name': 'Animation comments',
        'help': u'Comments for the animator',
    },
    'f_sm_camera':{
        'hotkey': 'Alt+C',
        'name': 'Camera/Light comments',
        'help': 'General photography<br>and lighting comments',
    },
    'f_sm_moco':{
        'hotkey': 'Alt+M',
        'name': 'Camera Move Comments',
        'help': u'Camera moves',
    },
    'f_sm_notes':{
        'hotkey': 'Alt+N',
        'name': 'Notes',
        'help': ('Jobs that need to be done before this shot can be shot.<br>'
                 'This will be converted into Notes <br>'
                 '(equivalent to ActionPoints in FilmTracker)'),
    },
    'f_sm_prop_anim':{
        'hotkey': 'Alt+O',
        'name': 'Animated Prop list',
        'help': u'General props',
    },
    'f_sm_prop_special':{
        'hotkey': 'Alt+L',
        'name': 'Special Prop list',
        'help': 'Expensive props',
    },
    'f_sm_puppet':{
        'hotkey': 'Alt+P',
        'name': 'Puppet list',
        'help': 'List of puppets and puppet properties. - This will be converted into a proper list of Assets.',
    },
    'f_sm_cheese':{
        'hotkey': 'Alt+H',
        'name': 'Cheese Carrier',
        'help': 'The most important thing of all:<br>WHO\'S CARRYING THE CHEESE?',
    },
    'f_sm_rig':{
        'hotkey': 'Alt+R',
        'name': 'Rig comments',
        'help': '',
    },
    'f_sm_set':{
        'hotkey': 'Alt+E',
        'name': 'Set Comments',
        'help': 'Set comments',
    },
    'f_location':{
        'name': 'Location',
        'help': 'What set to use',
    },
    'f_sm_vfx':{
        'hotkey': 'Alt+V',
        'name': 'Vfx Comments',
        'help': '',
    },
    'f_time_of_day':{
        'hotkey': 'Alt+D',
        'help': 'Time of day',
    },
    'f_title':{
        'hotkey': 'Alt+I',
        'help': '',
    },
    'gridCombo':{
        'help': ('Select shot to display, out of the list of<br>'
                 'shots that match the current filters'),
        'offset_y': 20
    },
    'pushButton':{
        'help': ('Duplicate the current<br>'
                 'shot, including all data<br>'
                 '(except notes)'),
        'offset_x': -80,
        'offset_y': 15
    },
    'pushButton_5':{
        'help': 'Copy/Paste all data (except notes)<br>from one shot to another',
        'offset_x': -20,
        'offset_y': 20
    },
    'tearOff_2':{
        'help': 'Show <br>movie in<br>separate<br>window',
        'offset_x': -40,
        'offset_y': 20
    },
    'thumbnailContainer':{
        'help': ('Filmstrip thumbnail. Drag mouse horizontally to<br>'
                 '"scrub" the shot. Click to see the Quicktime'),
        'offset_x': 20,
        'offset_y': 30
    },

    'comboBox_4': {
        'help': u'Rv and Quicktime<br>playback settings',
        'offset_x': -33,
        'offset_y': 15
    },
##    'cut_in': ('The in/out point of the shot. On Solan, each shot has 6 frames '
##               'handles, so the real starting frame is always 7.'),
##    'cut_out': ('The in/out point of the shot. On Solan, each shot has 6 frames '
##               'handles, so the real starting frame is always 7.'),
}


TIME_OF_DAY = ['Dawn',
               'Soft Sunrise',
               'Sunrise',
               'Morning',
               'Noon',
               'Day',
               'Day, sunshine',
               'Day, cloudy',
               'Day, dark',
               'Low Sun',
               'Afternoon',
               'Sunset',
               'Evening',
               'Night']
tits_of_day = sqh.execute("SELECT time_of_day FROM shot WHERE projectname='solan2'"
                          "AND time_of_day NOT IN %s GROUP BY time_of_day" % str(tuple(TIME_OF_DAY)))
TIME_OF_DAY.extend([x['time_of_day'] for x in tits_of_day])

TAGS = []
def refresh_tags():
	global TAGS
	TAGS = TAGS[:]
	tm = time.time()
	_tags_query = sqh.execute(("SELECT tagstr FROM Shot "
	                           "WHERE projectname='solan2' AND retired!=1 GROUP BY tagstr"))
	tags = []
	for t in _tags_query:
		if t['tagstr']:
			tags.extend(t['tagstr'].split(' '))
	TAGS = sorted(set(tags))
	print 'tag query', round(time.time()-tm, 3)
refresh_tags()
##TAGS = '''aardvark alligator anteater antelope ape armadillo ass
##badger bat bear bear beaver bighorn bison boar buffalo bull bunny burro camel
##canary cat chameleon chamois cheetah chimpanzee chinchilla chipmunk cow
##coyote crocodile crow deer dingo doe dog donkey dromedary duckbill
##elephant elk fawn ferret finch fish fox frog gazelle giraffe gnu goat
##gopher gorilla grizzly@bear ground@hog guanaco guinea@pig hamster hare
##hedgehog hippopotamus hog horse hyena ibex iguana impala jackal jaguar
##jerboa kangaroo kid kitten koala koodoo lamb lemur leopard lion lizard
##llama lovebird lynx mandrill mare mink mole mongoose monkey moose
##mountain@goat mouse mule musk@deer musk@ox muskrat mustang mynah@bird
##newt ocelot opossum orangutan otter ox panda panther parakeet parrot
##peccary pig platypus polar pony porcupine porpoise prairie@dog puma
##puppy rabbit raccoon ram rat reindeer reptile rhinoceros salamander seal
##sheep silver@fox skunk sloth snake springbok squirrel stallion steer
##tapir tiger toad turtle walrus warthog waterbuck weasel whale wildcat
##wolf wolverine wombat woodchuck'''
##TAGS = TAGS.replace('\n', ' ').split(' ')
##TAGS = sorted([w.strip().replace('@',' ') for w in TAGS if w], key=str.lower)


# ------------------------------------------------------------------------------


assets = sqh.execute(("SELECT code, type FROM Asset "
                     "WHERE projectname='solan2' AND retired!=1 ORDER BY code"))
assets = [a for a in assets if a['type']]


SETS = [a['code'] for a in assets if a and a['type'] and a['type'].lower()=='set']

PUPPET = '''
Solan
Ludvig
Reodor Felgen
Frimand Plosen
Melvind Snerken
Emanuel Desperados
Olram Slaapen
Olvar Kleppvold

Builder
coffeseller/shop lady
cow

Goat
Lumberjack
Old Man
Oliana
Postmann
Vusvol


no backpack
no hat
backpack on
backpack off
hat on
hat off
jacket on
jacket off
bouncingboots
skates
cheeseharness
neutral head
smiling head
BouncingBoots'''.split('\n')
PUPPET = [w for w in PUPPET if w]

for a in assets:
	if a['code'] not in PUPPET and a['type'].lower()=='char':
		PUPPET.append(a['code'])


PUPPETS_ONLY = '''
Solan
Ludvig
Reodor Felgen
Frimand Plosen
Melvind Snerken
Emanuel Desperados
Olram Slaapen
Olvar Kleppvold

Builder
coffeseller/shop lady
cow

Goat
Lumberjack
Old Man
Oliana
Postmann
Vusvol'''.strip().split('\n')
PUPPET = [w for w in PUPPET if w]

for a in assets:
	if a['code'] not in PUPPET and a['type'].lower()=='char':
		PUPPET.append(a['code'])


CHEESE = '''
None
Solan
Ludvig
Reodor
Frimand Plosen
Melvind Snerken
Emanuel Desperados
Olram Slaapen
Olvar Kleppvold

Builder
coffeseller/shop lady
cow

Goat
Lumberjack
Old Man
Oliana
Postmann
Vusvol'''.split('\n')
CHEESE = [w for w in CHEESE if w]

PROP = '''
code
backpack_reodor
Camera
campUtilities_reodor
Cheese wheel
cheeseHarness_solan
coffe_wagon
inv BouncingBoots
Inv Bridge
Inv Cheesegrater
inv CheeseMaker
Inv Hanglider
Inv PlatformLift
Inv Racewagon
Inv Radio Transmitters
Inv sailSledge
Inv Television
Inv Toolbox

BouncingBoots
Bridge
Cheesegrater
CheeseMaker
Hanglider
PlatformLift
Racewagon
Radio Transmitters
sailSledge
Television
Toolbox

knife skates
Motocycle Bob
Press Robot_new
Relsafus
Sculpture Kleppvold
Sonar
The Map
Tractor
Wheelbarrow
wine opener
'''.split('\n')
PROP = [w for w in PROP if w]

for a in assets:
	if a['code'] not in PROP and a['type'].lower()=='prop':
		PUPPET.append(a['code'])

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



MATTEPAINT = ['Flaaklypa_Tidene_1', 'Whatever']
_matttepaint = sqh.execute("SELECT sm_mattepaint FROM shot WHERE projectname LIKE 'solan2%%'"
                          "AND sm_mattepaint NOT IN %s GROUP BY sm_mattepaint" \
                          % str(tuple(MATTEPAINT)))
MATTEPAINT.extend([x['sm_mattepaint'] for x in _matttepaint])
MATTEPAINT.pop(0)
MATTEPAINT.pop(0)

MOCO = '''
crane
dolly
forward
backwards
back
up
down
left
right
focus
follow
jib
pan
parallel
POV
pull
shift
slide
slow
switch
tilt
tilt-pan
pan-tilt
track
zoom'''.split('\n')
MOCO = [w for w in MOCO if w]

PASSES = ['foreground', 'background', 'checkerboard']

TEXTSEARCH_COLUMNS = [
    ['Title',     'title'],
    ['Notes',     'sm_notes'],
    ['Animation', 'sm_anim'],
    ['Passes',    'sm_anim'],
    ['Set Notes', 'sm_anim'],
    ['Puppets',   'sm_puppet'],
    ['Rig',       'sm_rig'],
    ['Props',     'sm_prop_anim'],
    ['Camera',    'sm_camera'],
    ['Camera Move','sm_moco']
]