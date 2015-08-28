import datetime
from qshot import Path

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

SET_COLORS = {
	'Flaaklypa Tidende int.': '#B3CFFF',
	'Forest modules':         '#9AFF9A',
	'Flaaklypa Town ext.':    '#8FF   ',
	'Cabin_gorge':            '#FFE4C4',
	'Slidre Town':            '#FFA4A4',
	'Frozen Lake':            '#FFFACD',
	'Reodor House int.':      '#FFD700',
	'Reodor Camp1':           '#ADD8E6',
	'Reodor Camp2':           '#40E0D0',
	'Cave':                   '#66CDAA',
	'Reodor House ext.':      '#F0E68C',
	'Forest Kleppvold Camp1': '#FFE1FF',
	'Frozen Riverbed':        '#DEB887',
	'Farm Ruin ext':          '#FFC125',
	'Forest Kleppvold Camp2': '#FFC1C1',
	'Flaaklypa extension':    '#FFFACD',
	'Mountaintop':            '#E0EEEE',
	'Hillside':               '#FFAEB9',
	'Cabin int':              '#7FFFD4',
}

from qshot.lib.dicts import odict
ASS_SHORTNAMES = odict()
ASS_SHORTNAMES[4632] = [0, 'So',  'circle',     '#FFC082']
ASS_SHORTNAMES[4626] = [1, 'Lu',  'circle',     '#D6FF97']
ASS_SHORTNAMES[4629] = [2, 'Re',  'circle',     '#AED7FF']
ASS_SHORTNAMES[4628] = [3, 'Plo', 'halfCircle', '#FF9797']
ASS_SHORTNAMES[4631] = [4, 'Mel', 'halfCircle', '#91ECC0']
ASS_SHORTNAMES[4819] = [5, 'Ro',  'halfCircle', '#DBC08E']
ASS_SHORTNAMES[4625] = [6, 'Kle', 'square',     '#D2BCFC']
ASS_SHORTNAMES[4630] = [7, 'Olr', 'square',     '#FFDD75']
ASS_SHORTNAMES[4624] = [8, 'Em',  'square',     '#FFB3E8']




def write(shots, outpath='', demo=False):
	htmlfile = Path(Path(__file__).parent, 'shotcard.html')
	html = htmlfile.read()

	head, card = html.split('<!-- card start-->')
	card = card.split('<!-- card end-->')[0]
	card = card.split('<!--puppets-->')
	card = card[0] + '{puppets}' + card[1].split('<!--/puppets-->')[1]
	cards = []

	shotdata = extract_shotdata(shots)
	for i, s in enumerate(shotdata):
		takes = [t for t in s['takes'] if t['status'].lower()=='planned']
		if takes:
			for i in range(len(takes)):
				html = card

				if s['shortname'].startswith('w') or s['shortname'].startswith('m'):
					html = html.replace('({shortname_color})">',
					                    '({shortname_color}); font-size:60px">')
				cards.append(html.format(**s))
		else:
			cards.append(card.format(**s))

		# page-break after every 3 cards when printing
		if (i+1) % 3 == 0:
			cards.append('<br><br><hr style="page-break-after:always;">')

	html = head + '<br>'.join(cards) + '	</body>\n</html>'

	if outpath:
		Path(outpath).write(html)
	return html


def extract_shotdata(shots):
	from qshot.sql.model import Shot, or_
	dbshots = Shot.find(Shot.id.in_([s['id'] for s in shots]),
                        joinedload=['assets','takes','versions'])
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
	takes = [t['description'].strip() for t in s['takes'] if t['description']]

	if s['cut_duration']:
		length = '%s fr - %s sec' % (s['cut_duration'],
		                             round(s['cut_duration']/24.0, 1))
	else:
		length = '? fr - ? sec'

	if s['_thumbnail']=='deferred':
		thumb = ''
	else:
		if s['_thumbnail']:
			thumb = eval(s['_thumbnail'])
			thumb = 'file:///' + thumb['thumbnail_path']
		else:
			try:
				thumb = 'file:///' + s['versions'][0]['thumbnail']['thumbnail_path']
			except:
				thumb = ''
		if '%' in thumb:
			thumb = thumb % 240
	shortname_color = SHOT_COLORS.get(s['_color'], '')
	if shortname_color:
		shortname_color = '%i,%i,%i' % shortname_color[1]

	for k in 'title sm_prop_anim location shortname time_of_day sm_moco sm_rig'.split(' '):
		if not s[k]:
			s[k] = ''
	if not s['code'][-1].isdigit():
		s['code'] = s['code'][0:-3]+s['code'][-1]
	
	shot = {
        'code':    s['code'].replace('_',' '),
        'title':   s['title'],
        'length':  length,
        'puppets': _puppets(s['assets']),
        'props':   s['sm_prop_anim'],
        'take_lines':'<br>'.join(takes),
        'takes':   s['takes'],
        'rig':     s['sm_rig'].replace('\n','<br>'),
        'set':     s['location'] or '&nbsp',
        's':       s['shortname'] or '&nbsp',
        'shortname': s['shortname'],
        'tod':     s['time_of_day'] or '&nbsp',
        'moco':    s['sm_moco'] or '&nbsp',
        'dl': ('','Dlg')[has_dialogue],
        'fx': ('','Vfx')[has_vfx],
        'group':   '&nbsp',#s['shotgroup_name'],

        'thumbnail': thumb,
        'printed':  datetime.datetime.now().strftime('%b %d'),

        'set_color': SET_COLORS.get(s['location'], ''),
        'shortname_color': shortname_color,
        'moco_color': ('white','#CCF')[s['sm_moco'] not in ('',None)]
    }

	if s['code'] == 'q666.6_s667.0':
		shot = {
		    'code':    'shot name',
		    'title':   'title',
		    'length':  'length',
		    'puppets': 'puppets',
		    'props':   'props_anim',
		    'take_lines':'extra layers',
		    'takes':   s['takes'],
		    'rig':     'rig',
		    'set':     'set',
		    's':       '',
		    'shortname': '',
		    'tod':     'time_of_day',
		    'moco':    'moco',
		    'dl': 'dialogue',
		    'fx': 'Vfx',
		    'group':   '&nbsp',#s['shotgroup_name'],
	
		    'thumbnail': thumb,
		    'printed':  datetime.datetime.now().strftime('%b %d'),
	
		    'set_color': SET_COLORS.get(s['location'], ''),
		    'shortname_color': shortname_color,
		    'moco_color': ('white','#CCF')[s['sm_moco'] not in ('',None)]
		}

	for k,v in shot.items():
		if v is None:
			shot[k] = '&nbsp'
	return shot

if PUPPET_SHAPES:
	def _puppets(assets):
		if not assets:
			return '&nbsp'
		entries = []
		for ass in assets:
			if ass['id'] in ASS_SHORTNAMES:
				(weight, shortname, shape, color) = ASS_SHORTNAMES[ass['id']]
				entries.append((weight, '<div id=%s style="background-color:%s">%s</div>' \
				                % (shape, color, ass['shortname'])))
			elif 'crowd' in ass['code']:
				entries.append((666, '<div id="others" style="color:rgb(111,111,111); margin-right:5px">%s</div>' \
				                % ass['shortname']))
			else:
				entries.append((555, '<div id="others" style="margin-right:5px">%s</div>' \
				                % ass['shortname']))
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

if __name__=='__main__':
	write(None, Path(Path(__file__).parent, 'shotcard_out.html'), demo=False)