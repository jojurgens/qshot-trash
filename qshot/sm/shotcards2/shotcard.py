import datetime
from qshot import Path
from qshot.thumbnail import extract_thumbnail

# background-color:#099
PUPPET_SHAPES = True
SHOT_COLORS = {
        'red':  [(1,1,1), (255,57,57)],
        'green': [(1,1,1), (59,167,0)],
        'pink': [(1,1,1), (255,90,241)],
        'orange': [(255,198,0), (255,156,0)],
        'brown': [(190,85,0), (184,108,0)],
        'turquoise': [(0,234,255), (0,176,189)],
        'blue': [(112,159,255),    (0,96,255)],
        'fuchsia': [(201, 137, 255), (172,32,207)]
        }

[5102, 5103, 5104, 5105, 5107, 5108, 5109, 5110, 5111, 5501, 5113, 5114, 5559, 5115, 5502, 5112, 5500]


SET_COLORS = {
    5102: ["Bakery ext"             ,'#B3CFFF'],
    5103: ["BakeryStore int"        ,'#9AFF9A'],
    5104: ["BakeryWorkshop int"     ,'#8FF   '],
    5105: ["BearHouse ext"          ,'#FFE4C4'],
    5107: ["Farm ext"               ,'#FFA4A4'],
    5108: ["FarmStorehouse int"     ,'#FFFACD'],
    5109: ["FarmWall int"           ,'#FFD700'],
    5110: ["ForestBushes"           ,'#ADD8E6'],
    5111: ["ForestTransport"        ,'#40E0D0'],
    5501: ["MarvinLair"             ,'#66CDAA'],
    5113: ["MortenHouse ext"        ,'#F0E68C'],
    5114: ["MortenHouse int"        ,'#FFE1FF'],
    5559: ["oversized corner"       ,'#DEB887'],
    5115: ["SquirrelHouse ext"      ,'#FFC125'],
    5502: ["SqurrelInt"             ,'#FFC1C1'],
    5112: ["Tree"                   ,'#FFFACD'],
    5500: ["TreeStump"              ,'#E0EEEE']
}



def extract_shotdata(shots):
	from qshot.sql.model import Shot, or_
	dbshots = Shot.find(Shot.id.in_([s['id'] for s in shots]),
                        joinedload=['assets','versions'])
	shots = [x.extract() for x in dbshots]
	#shots = Path(Path(__file__).parent, 'shots.pcw').write([x.extract() for x in dbshots], pickle=True)

	shotdata = []
	for s in shots:#[100:300][::2]:
		shot = do_shot(s)
		shotdata.append(shot)

	return shotdata


def do_shot(s):
	has_dialogue = s['has_dialogue'] not in (False,0,None)
	has_vfx = any([s[x] not in (False,None,'') \
	               for x in s.keys() if x.startswith('vfx')])
##	takes = [t['description'].strip() for t in s['takes'] if t['description']]

	if s['cut_duration']:
		length = '%s fr - %s sec' % (s['cut_duration'],
		                             round(s['cut_duration']/24.0, 1))
	else:
		length = '? fr - ? sec'

	if s['projectname'] == 'hakkebakke':
		# Truls fix - always show animatic thumbnail
		animatic_version = [v for v in s['versions'] if v['step']=='animatic']
		if animatic_version:
			thumb = extract_thumbnail(animatic_version[0])
			thumb = 'file:///' + thumb['thumbnail_path'] % 240
		else:
			thumb = ''
	elif s['_thumbnail']=='deferred':
		thumb = ''
	else:
		if s['_thumbnail']:
			thumb = extract_thumbnail(s)
			thumb = 'file:///' + thumb['thumbnail_path']
		else:
			try:
				thumb = 'file:///' + s['versions'][0]['thumbnail']['thumbnail_path']
			except:
				thumb = ''
		if '%' in thumb:
			thumb = thumb % 240

	for k in 'title shortname time_of_day sm_moco sm_rig'.split(' '):
		if not s[k]:
			s[k] = ''
	if not s['code'][-1].isdigit():
		s['code'] = s['code'][0:-3]+s['code'][-1]

	#props = ['<div class=prop>%s</div>' % x['code'] for x in s['assets'] if 'prop' in x['type'].lower()]
	props = ['<div id=prop>%s</div>' % (x['shortname'] or x['code'])
	         for x in s['assets']  if 'prop' in x['type'].lower()]
	sets =  [x for x in s['assets'] if x['type'].lower()=='set']
	extra_layers = s['sm_passes'].strip().split('\n') if s['sm_passes'] else ''
	extra_layers = [x for x in extra_layers if x]


	shot = {
        'code':        s['code'].replace('_',' '),
        'title':       s['title'],
        'printed':     datetime.datetime.now().strftime('%b %d'),
        'length':      length,
        'thumbnail':   thumb,

        'puppets':     _puppets(s['assets']),
        'props':       ' '.join(props),
        'props_fontsize':  [12,10][len(props)>8],
        'set':         sets[0]['code'] if sets else '&nbsp',

	    'set_comments': s['sm_set'] or '&nbsp',
        'extra_layers': extra_layers,
        'rig':         s['sm_rig'].replace('\n','<br>'),
        's':           s['shortname'] or '&nbsp',
        'shortname'    : s['shortname'],
        'tod':         s['time_of_day'] or '&nbsp',
        'moco':        s['sm_moco'] or '&nbsp',
        'dl':          ('','Dlg')[has_dialogue],
        'fx':          ('','Vfx')[has_vfx],
        'group':      '&nbsp',#s['shotgroup_name'],


        #'set_color': SET_COLORS.get(s['location'], ''),
        'shortname_color': '', # solan2 deprecated
        'moco_color': ('white','#CCF')[s['sm_moco'] not in ('',None)]
    }
	if sets and SET_COLORS.get(sets[0]['id']):
		shot['set_color'] = SET_COLORS[sets[0]['id']][1]
	else:
		shot['set_color'] = ''

##	if s['code'] == 'q666.0_s001.0': # stupid twat
##		shot = shot.update({
##		    'code':    'shot name',
##		    'title':   'title',
##		    'length':  'length',
##		    'puppets': 'puppets',
##		    'props':   'props_anim',
##		    'extra_layers':'extra layers',
##		    'takes':   'takes',
##		    'rig':     'rig',
##		    'set':     'set',
##		    'shortname': '',
##		    'tod':     'time_of_day',
##		    'moco':    'moco',
##		    'dl':      'dialogue',
##		    'fx':      'Vfx',
##		    'group':   'same as',#s['shotgroup_name'],
##		    'set_comments': 'set_comments'})

	for k,v in shot.items():
		if v is None:
			shot[k] = '&nbsp'
	return shot

if PUPPET_SHAPES:
	from qshot.lib.dicts import odict
	ASS_SHORTNAMES = odict()
	i = 0
	ASS_SHORTNAMES[5093] = [i, 'Cls',          'circle',     '#FFC082'] ; i += 1
	ASS_SHORTNAMES[5097] = [i, 'Marv',         'circle',     '#D6FF97'] ; i += 1
	ASS_SHORTNAMES[5098] = [i, 'Morten',       'circle',     '#c0c0ee'] ; i += 1
	ASS_SHORTNAMES[5081] = [i, 'Bobo',         'circle', '#FF9797'] ; i += 1
	ASS_SHORTNAMES[5082] = [i, 'MrHare',       'square', '#FF9797'] ; i += 1

	ASS_SHORTNAMES[5083] = [i, 'BearFather',   'square',     '#aec7ff'] ; i += 1
	ASS_SHORTNAMES[5086] = [i, 'Bruin',        'circle',     '#AED7FF'] ; i += 1
	ASS_SHORTNAMES[5085] = [i, 'BearMother',   'square',     '#aee2ff'] ; i += 1

	ASS_SHORTNAMES[5088] = [i, 'SqPa',         'circle',     '#FFCBEE'] ; i += 1
	ASS_SHORTNAMES[5404] = [i, 'SqPet',        'square',     '#ffdbf8'] ; i += 1
	ASS_SHORTNAMES[5403] = [i, 'SqTom',        'circle',     '#FFE5F7'] ; i += 1
	ASS_SHORTNAMES[5402] = [i, 'SqLise',       'square',     '#FFD9F4'] ; i += 1

	ASS_SHORTNAMES[5099] = [i, 'Horace',        'circle',     '#b1e9d2'] ; i += 1
	ASS_SHORTNAMES[5090] = [i, 'Moose',         'square',     '#aacdbe'] ; i += 1
	ASS_SHORTNAMES[5084] = [i, 'Grandma',       'circle',     '#b9ebc5'] ; i += 1
	ASS_SHORTNAMES[5100] = [i, 'StoreMouse',    'square',     '#b7f7bc'] ; i += 1


	ASS_SHORTNAMES[5096] = [i, 'Farmer',        'square',     '#dbb48b'] ; i += 1
	ASS_SHORTNAMES[5094] = [i, 'FarmersWife',   'square',     '#d1c1af'] ; i += 1
	ASS_SHORTNAMES[5092] = [i, 'Hannibal',      'circle',     '#e9d2ba'] ; i += 1

	def _puppets(assets):
		if not assets:
			return '&nbsp'
		assets = [x for x in assets if x['type'].lower()=='char']
		entries = []
		for ass in assets:
			if ass['id'] == 5503:
				entries.append((666, ' <img src="file:///C:/qvisten_pipeline/qshot-dev/qshot/programs/dragon/shotcards2/icons/b-blue.png">'))
			elif ass['id'] == 5504:
				entries.append((666, ' <img src="file:///C:/qvisten_pipeline/qshot-dev/qshot/programs/dragon/shotcards2/icons/b-red.png">'))
			elif ass['id'] == 5505:
				entries.append((666, ' <img src="file:///C:/qvisten_pipeline/qshot-dev/qshot/programs/dragon/shotcards2/icons/b-green.png">'))
			elif ass['id'] == 5095:
				entries.append((665, ' <img src="file:///C:/qvisten_pipeline/qshot-dev/qshot/programs/dragon/shotcards2/icons/crow.png">'))

##			elif ass['id'] == 5083:
##				(weight, shortname, shape, color) = ASS_SHORTNAMES[5083]
##				entries.append((weight, ' <img src="file:///C:/qvisten_pipeline/qshot-dev/qshot/programs/dragon/shotcards2/icons/bearf.png">'))
##
##			elif ass['id'] == 5086:
##				(weight, shortname, shape, color) = ASS_SHORTNAMES[5083]
##				entries.append((weight, ' <img src="file:///C:/qvisten_pipeline/qshot-dev/qshot/programs/dragon/shotcards2/icons/bruin.png">'))

			elif ass['id'] in ASS_SHORTNAMES:
				(weight, shortname, shape, color) = ASS_SHORTNAMES[ass['id']]
				if shape == 'text':
					entries.append((weight, '<div id=shitbang style="color:%s">%s</div>' \
				                % (color, ass['shortname'])))
				else:
					entries.append((weight, '<div id=%s style="background-color:%s">%s</div>' \
						            % (shape, color, ass['shortname'])))
			else:
				#entries.append((555, '<div id="others">%s</div>' % ass['shortname']))
				entries.append((555, ass['shortname'] or ass['code']))
		entries = [e[1] for e in sorted(entries)]
		return ' '.join(entries)
else:
	def _puppets(text):
		if not text:
			return '&nbsp'
		text = text.lower()
		entries = []
		for k, v in ASS_SHORTNAMES.items():
			if k in text:
				entries.append('<span class=%s>%s</span>' % (v,v))
		if not entries:
			return '&nbsp'
		space = '\n                        	'
		return space + space.join(entries)




def write(shots, outpath='', demo=False):
	htmlfile = Path(Path(__file__).parent, 'shotcard.html')
	html = htmlfile.read()

	head, card = html.split('<!-- card start-->')
	card = card.split('<!-- card end-->')[0]
	#card = card.split('{puppets}')
	#card = card[0] + '{puppets}' + card[1].split('<!--/puppets-->')[1]
	cards = []

	shotdata = extract_shotdata(shots)

	for i, s in enumerate(shotdata):
		# For shots that have layers, add one duplicate per layer for each shot,
		# so that we can print separate cards for every layer
		if s['extra_layers'] and isinstance(s['extra_layers'], list):
			s = s.copy()
			s['extra_layers'].insert(0, 'anim')
			extra_layers = s['extra_layers'][:]
			for y, layername in enumerate(extra_layers):
				if layername.startswith('- '):
					extra_layers[y] = layername[2:].strip()
			#print "s['extra_layers']",s['extra_layers']
			#s['extra_layers'] = ' * '.join(s['extra_layers'])
			for y in range(len(s['extra_layers'])):
				extra_layers2 = extra_layers[:]
				#print "extra_layers2][%s]=" % y, extra_layers2[y]
				layername = extra_layers2[y]
				extra_layers2[y] = '<font color=blue><b>%s</b></font>' % extra_layers2[y]
				s['extra_layers'] = ' * '.join(extra_layers2)
				cards.append(card.format(**s))
		else:
			s['extra_layers'] = ''
			cards.append(card.format(**s))

		# page-break after every 3 cards when printing
		if (i+1) % 3 == 0:
			cards.append('<br><br><hr style="page-break-after:always;">')

	html = head + '<br>'.join(cards) + '	</body>\n</html>'

	if outpath:
		Path(outpath).write(html)
	return html


if __name__=='__main__':
	write(None, Path(Path(__file__).parent, 'shotcard_out.html'), demo=False)