import datetime
from qshot import Path

def write(shots):
	htmlfile = Path(Path(__file__).parent, 'shotcard.html')
	html = htmlfile.read()

	head, card = html.split('<!-- card start-->')
	card = card.split('<!-- card end-->')[0]
	card = card.split('<!--puppets-->')
	card = card[0] + '{puppets}' + card[1].split('<!--/puppets-->')[1]
	cards = []

	for s in shots:
		cards.append(card.format(**s))

	html = head + '<br>'.join(cards) + '	</body>\n</html>'

	htmlfile2 = htmlfile.replace('shotcard.html', 'shotcard_out.html')
	htmlfile2.write(html)
	print htmlfile2


COLORS = {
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

PUPPET_SHAPES = True

if __name__=='__main__':
	if 0:
		from qshot.sql.model import Shot, or_
		dbshots = Shot.find(Shot.projectname=='solan2')
		shots = Path(Path(__file__).parent, 'shots.pcw').write([x.extract() for x in dbshots], pickle=True)
	shotdata = Path(Path(__file__).parent, 'shots.pcw').read(pickle=True)
	from qshot.lib.dicts import odict
	ass_shortnames = odict()
	ass_shortnames['solan']   = ['So',  'circle',     'orange']
	ass_shortnames['ludvig']  = ['Lu',  'circle',     '#0F3']
	ass_shortnames['reodor']  = ['Re',  'circle',     '#3CF']
	ass_shortnames['frimand'] = ['Plo', 'halfCircle', '#B0BEF7']
	ass_shortnames['melvind'] = ['Mel', 'halfCircle', '#9FC']
	ass_shortnames['robot']   = ['Ro',  'halfCircle', '#F99']
	ass_shortnames['olvar']   = ['Kle', 'square',     '#D2BCFC']
	ass_shortnames['olram']   = ['Olr', 'square',     'pink']
	ass_shortnames['emanuel'] = ['Em',  'square',     '#F9F']

	if PUPPET_SHAPES:
		def puppets(text):
			if not text:
				return '&nbsp'
			text = text.lower()
			entries = []
			for k, (sn,css,color) in ass_shortnames.items():
				if k in text:
					entries.append('<div id=%s style="background-color:%s">%s</div>' % (css, color, sn))
			if not entries:
				return '&nbsp'
			space = '\n                        	'
			return space + space.join(entries)
	else:
		def puppets(text):
			if not text:
				return '&nbsp'
			text = text.lower()
			entries = []
			for k, v in ass_shortnames.items():
				if k in text:
					entries.append('<span class=%s>%s</span>' % (v,v))
			if not entries:
				return '&nbsp'
			space = '\n                        	'
			return space + space.join(entries)

	shots = []
	for s in shotdata:#[100:300][::2]:
		has_dialogue = s['has_dialogue'] not in (False,0,None)
##		has_vfx = ([s[x] not in (False,None,'') \
##		               for x in s.keys() if x.startswith('vfx')])
##		has_vfxx = ','.join(map(str, has_vfx))
##		has_vfxx = has_vfxx.replace('False','f')
		has_vfx = any([s[x] not in (False,None,'') \
		               for x in s.keys() if x.startswith('vfx')])

		length = '%s fr - %s sec' % (s['cut_duration'],
		                             round(s['cut_duration']/24.0, 1))
		thumb = eval(s['_thumbnail'])
		thumb = 'file:///' + thumb['thumbnail_path']
		if '%' in thumb:
			thumb = thumb % 240
		shot = {
		    'code':    s['code'].replace('_',' '),
		    'title':   s['title'],
		    'length':  length,
		    'puppets': puppets(s['sm_puppet']),
		    'props':   s['sm_prop_anim'],
		    'rig':     s['sm_rig'],
		    'set':     s['location'],
		    's':       s['shortname'],
		    'tod':     s['time_of_day'],
		    'moco':    s['sm_moco'],
		    'dl': ('','dlg')[has_dialogue],
		    'fx': ('','FITTE')[has_vfx],
		    'group':   s['shotgroup_name'],

		    'thumbnail': thumb,
		    'printed':  datetime.datetime.now().strftime('%b %d'),

		    'set_color': SET_COLORS.get(s['location'], ''),
		    'shortname_color': '%i,%i,%i' % COLORS[s['_color']][1],
		    'moco_color': ('white','#CCF')[s['sm_moco'] not in ('',None)]
		}
		for k,v in shot.items():
			if v is None:
				shot[k] = '&nbsp'
		shots.append(shot)

	write(shots)