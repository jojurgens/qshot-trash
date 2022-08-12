from __future__ import print_function

import os, sys, imp
import datetime as dt

if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

from qshot import api, icons2
from qshot.config.tasks import STATUSES
from qshot.thumbnail import get_entity_thumbnail_path
#sys.path.append(os.path.dirname(__file__)) # fuck py3 imports
import fred_template as tpl

OUTPUT_DIR = r'C:\qvisten_pipeline\qshot_dump'

#shots = seqs.fetch_shots()
#tasks = shots.fetch_tasks(step=['anim'])

def get_seqdata(shot_step, seq):
	shots = seq.shots
	tasks = shots.fetch_tasks(step=shot_step)
	animators = sorted(set([t.usernames for t in tasks]))

	assetlist = get_assets(shot_step, shots)

	return {
        'SEQUENCE': seq.code,
        'ASSETS': '<br>'.join(assetlist),
	    'THUMBNAIL': 'file:///' + get_entity_thumbnail_path(seq),
        'ANIMATOR': ', '.join(animators),
	    'SHOTCOUNT': seq.shot_count,
	    'FRAMES': seq.cut_duration,
	    'SECONDS': seq.seconds
    }

def get_assets(shot_step, shots):
	asset_step = 'rig' if shot_step=='anim' else 'look'

	assets = shots._fetch_many_to_many('Asset')
	assets.fetch_tasks(step=asset_step)

	assetdict = dict((x.type, []) for x in assets)
	for ass in assets:
		assetdict[ass.type].append(ass)

	assetlist = []
	for typ in sorted(assetdict.keys()):
		asset_typ_entries = []
		for ass in sorted(assetdict[typ], key=lambda x: x.code):
			#task = [t for t in ass.tasks if t.step==asset_step]
			if ass.tasks:
				status = STATUSES.get(ass.tasks[0].status)
				status_icon = status.icon.url
			else:
				status_icon = icons2.gui.transparent.url
			asset_typ_entries.append('<img src="%s" height:12px>%s' % (status_icon, ass.code))

		assetlist.append('<b>%s</b><br><div style="margin-left:8px; font-size:13px">%s</div>'
	                     % (typ.capitalize(), '<br>'.join(asset_typ_entries)))
	return assetlist


def funky_fred(operation, projectname, shot_step, seqnames):
	HTML = [tpl.HEAD]
	if seqnames in ('all', ['all']):
		seqs = api._fnd('Sequence', [['status','is_not', 'omt']],
		                             ['projectname', 'is', projectname],
						map_entity=True)
	else:
		seqs = api._fnd('Sequence', projectname=projectname,
						code=seqnames, map_entity=True)

	num = 0
	for seq in seqs:
		if num==0:
			title = {
			    'start': 'Starting',
			    'end': 'Ending',
			    'anim': 'Animation',
			    'light': 'Lighting'
			}
			title = ('{operation} {step}'
			         .format(operation = 'Starting' if operation=='start' else 'Ending',
			                 step = 'Animation' if shot_step=='anim' else 'Lighting'))
			page = (tpl.MAIN
			        .format(PRINTED = dt.datetime.now().strftime('%a, %B %d - %H:%M'),
			                TITLE = title))
			HTML.append(page)
		data = get_seqdata(shot_step, seq)

		data['ASSETS'] = assetsbox = tpl.ASSET_COLUMN.format(**data)

		HTML.append(tpl.SEQ_BOX.format(**data))
		num +=1
		if num==4:
			HTML.append(tpl.FOOTER)
			HTML.append('<hr style="page-break-after:always; visibility: hidden;">')
			num = 0

	outdir = OUTPUT_DIR + '/freds_funky_flyer_%s' % dt.datetime.now().strftime('%Y-%m-%d_%H.%M')
	filepath = '%s/%s_%s.html' % (outdir, shot_step, operation)
	if not os.path.exists(outdir):
		os.mkdir(outdir)

	with open(filepath, 'w') as f:
		f.write('\n'.join(HTML))
		print('Saved %s' % filepath)
	os.startfile(filepath)

if __name__=='__main__':
	#SEQNAMES = ['q064.0', 'q065.0', 'q071.0', 'q075.0', 'q076.0', 'q078.0', 'q079.0']
	#funky_fred('start', 'anim', SEQNAMES)
	#funky_fred('end', 'anim', SEQNAMES)
	#funky_fred('start', 'light', SEQNAMES)
	#funky_fred('end', 'light', SEQNAMES)
	try:
		import sys
		projectname = sys.argv[1]
		seqnames = sys.argv[2].split(',')
		operation, shot_step = sys.argv[3:]
		funky_fred(operation, projectname, shot_step, seqnames)
	except:
		funky_fred('start', 'kutoppen3', 'anim', ['q064.0', 'q065.0', 'q071.0', 'q075.0', 'q076.0', 'q078.0', 'q079.0'])


