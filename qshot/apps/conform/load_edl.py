import time
import qshot
import qshot.lib.edl.EDL as edl
import qconfig.naming as naming
from qshot.sql.helpers import execute

_DEFAULT_PROJECTS = {
    'knutsen': {
        'code': 'knutsen',
        'id': 408,
        'name': 'Knutsen & Ludvigsen',
        'project_type': 'Feature Film',
        'technique': '3d',
        'hello238': '*^&^%(&%(&%*^%',
        'status': 'Active'},
    'solan2': {
        'code': 'solan2',
        'id': 409,
        'name': 'Solan og Ludvig 2',
        'technique': 'Stop Motion',
        'project_type': 'Feature Film',
        'hello238': '*^&^%(&%(&%*^%',
        'status': 'Active'},
    'big_buck_bunny': {
        'code': 'big_buck_bunny',
        'id': 98,
        'name': 'Big Buck Bunny',
        'technique': '3d',
        'project_type': 'Commercial',
        'hello238': '*^&^%(&%(&%*^%',
        'status': 'Test'}
}

def load(projectname, edlpath,
         filters=None,
         load_versions=True,
         load_tasks=False,
         fallback=None,
         step=None,
         use_proxy=True):
	tm = time.time()
	cutlist = edl.EditList(edlpath)
	#cutlist = cutlist[:20]
	data = []
	if qshot.EXECUTABLE=='hiero':
		step = 'comp'

	shotnames = []
	for cut in cutlist: # cut = cutlist[0]
		if naming.is_shotname(cut.clip_name[:13]):
			cut.SHOTNAME = cut.clip_name[:13]
			cut.SEQNAME = cut.clip_name[:6]
			shotnames.append(cut.SHOTNAME)
		else:
			cut.SHOTNAME = 'None'
			cut.SEQNAME = 'None'

	shotnames_str = "'" + "', '".join(shotnames) + "'"
	tm = time.time()
	shots = execute(("SELECT id,code,title,cut_in,cut_out,cut_duration,sched_date,shoot_week "
	                 "FROM Shot WHERE code in (%s) and projectname='%s'") % (shotnames_str,projectname))
	print 'Shot query:',round(time.time()-tm, 3)

	#shot_ids = [x['id'] for x in shot_ids]
	for s in shots:
		s['projectname'] = projectname
		s['project_id'] = _DEFAULT_PROJECTS[projectname]['id']
		s['project'] = _DEFAULT_PROJECTS[projectname]

	import qshot.reader2 as read2
	import qshot.reader_new as read3

	tm = time.time()
	versions = read3.add_master_version_to_shot(shots, step, inject=True,
	                                            inject_thumbnail=False)
	print 'Version query: %s sec, %i versions' % (round(time.time()-tm, 3),len(versions))

	if step == 'date':
		# improve this after knutsen trailer
		# add earlier step versions to shots with no version
		no_comp = [s for s in shots if not s['version_latest']]
		render_versions = read3.add_master_version_to_shot(no_comp, 'render', inject=True,
			                                               inject_thumbnail=False)
		no_render = [s for s in shots if not s['version_latest']]
		anim_versions = read3.add_master_version_to_shot(no_comp, 'anim', inject=True,
			                                               inject_thumbnail=False)

	if load_tasks:
		tm = time.time()
		tasks = read2._fetch_linked_tasks('Shot', shots, inject=True,
			                              steps = ['shoot','anim','light','render','comp', 'offline'],
			                              columns = ('id, code, projectname, step, status, '
			                                         'usernames, shot_id'),
		                                  caller='load_edl')
		print 'Task query:',round(time.time()-tm, 3)

		for x, tasks in tasks.items():
			for t in tasks:
				for k in ('_metadata start_date due_date duration_str duration '
					      'bid_days _note_count worked remaining').split(' '):
					t[k] = None
	else:
		for s in shots:
			s['tasks'] = None

	shots = dict((x['code'], x) for x in shots)
	conformLength = 0
	ONE = 0

	for cut in cutlist: # cut = cutlist[0]
		clipname = cut.clip_name
		shot = shots.get(cut.SHOTNAME, {})
		version = shot.get('version_latest')
		entry = {
			'id': cut.number,
			'thumbnail': shot.get('thumbnail'),
			'_thumbnail': shot.get('version_latest',{}).get('_thumbnail'),
			#'clip_name': '%04d - %s' % (cut.number, cut.clip_name),
			'code': '%04d - %s' % (cut.number, clipname),
			'entity_type': 'Cut',
			'sched_date': shot.get('sched_date'),
			'shoot_week': shot.get('shoot_week'),

			'seqname': cut.SEQNAME,
			'shotname': cut.SHOTNAME,
		    'project': _DEFAULT_PROJECTS[projectname],
		    'projectname': projectname,
			'layer': 'None',
		    'tasks': [],
		    'shot': shot,
			#'step': 'None',
			#'version': 'None',
		    'snip_head': '',
		    'snip_tail': '',

			'edit_in':            int(cut.edit_in),
			'edit_out':           int(cut.edit_out)-ONE,
			'edit_in_tc':         str(cut.edit_in),
			'edit_out_tc':        str(cut.edit_out-ONE),
			'edit_source_in':     int(cut.source_in),
			'edit_source_out':    int(cut.source_out)-ONE,
			'edit_source_in_tc':  str(cut.source_in),
			'edit_source_out_tc': str(cut.source_out-ONE),
			'length_edit':        cut.edit_length,

		    'version_latest': {},
		    'step': 'none'
		}

		if clipname.startswith('q'):
			entry.update({
				'step': clipname.split('_')[2],
				'version': clipname.split('_')[-1].split('.')[0]})

		if shot:
			entry.update({
			    'shot': shot,
			    'tasks': shot['tasks'],
			    'qshot_in': shot['cut_in'],
			    'qshot_out': shot['cut_out'],
			    'qshot_length': shot['cut_duration'],
			    'shot_title': shot['title']})

		if version:
			# HAKKEBAKKE: Consolidate filetypes, padding, head tail and just redo all of this
			filetype = None
			for typ in ('jpg','jpeg','png','dpx','exr'):
				if not filetype and typ in version['_filetypes']:
					filetype = typ
			if not filetype:
				filetype
			if version['step'] == 'animatic':
				#if 'jpeg' in version['_filetypes']:
				#	filetype = 'jpg'
##				if 'q097.7_s001.0' in version['path_base']\
##			       or 'q097.7_s002.0' in version['path_base']:
##					filetype = 'jpg'
				if ':' not in version['path_base']:
					version['path_proxy'] = version['path_root'] + '/' + version['path_base'].replace('.%s','.'+filetype)
				else:
					version['path_proxy'] = version['path_base'].replace('.%s','.'+filetype)
			else:
				if version['step'] in ('cleanup','denoise'):
					version['path_proxy'] = version['path_base'].replace('.%s','.jpeg')
				else:
					if version['path_root'] and version['path_base']:
						version['path_proxy'] = version['path_root'] + '/' + version['path_base'].replace('.%s','.'+filetype) # rv expects this
					else:
						version['path_proxy'] = ''
			version['path_proxy'] = version['path_proxy'].replace('//','/')
			entry.update({
			    'footage':     version['path_proxy'],
			    'movie':       version['movie_path'],
			    'version_in':  version['source_in'],
			    'version_out': version['source_out'],
			    'length_version': version['length'],
			    'errors':      version['_errors'],
			    'rendered':    version['newest'],
			    'version_age': version['age'],
			    'version_latest': version,
			    'step':        version['step'],
			})


		for k in ('step version '
		          'qshot_in qshot_out qshot_out qshot_length shot_title'
		          'version_in version_out length_version errors rendered').split(' '):
			if k not in entry:
				entry[k] = None

		doShitAndShat(entry)

		if not version:
			data.append(entry)
			continue
		if shot['projectname'] != 'solan2':
			entry['conform_source_in']  = shot['cut_in'] # q002!
			entry['conform_source_out'] = shot['cut_out'] # q002!
		else:
			if entry['step'] == 'animatic':
				head  = int(entry['snip_head']) if entry['snip_head'] else 0
				entry['conform_source_in']  = version['source_in'] + head
				entry['conform_source_out'] = entry['conform_source_in']  + entry['length_edit'] - 1
			else:
				# dont forget to add 1 - dragon takes start on 1
				DRAGON_ONE = 1
				entry['conform_source_in']  = DRAGON_ONE + int(cut.source_in) # edit_source_in
				entry['conform_source_out'] = DRAGON_ONE + int(cut.source_out) - 1    # edit_source_out  MINUS ONE

		entry['conform_in'] = conformLength + 1 if conformLength else 0
		conformLength += (entry['conform_source_out'] - entry['conform_source_in'] )
		entry['conform_out'] = conformLength
		data.append(entry)

	print 'FINISHED READ EDL IN %s sec' % round(time.time()-tm, 3)
	return data

"""
94 - 4 6
"""


##				head  = int(entry['snip_head']) if entry['snip_head'] else 0
##				tail  = int(entry['snip_tail']) if entry['snip_tail'] else 0
##				entry['conform_source_in']  = entry['qshot_in']  + head
##				if tail != 0:
##					if tail > 0:
##						entry['conform_source_out'] = entry['qshot_out'] - tail
##					else:
##						entry['conform_source_out'] = entry['qshot_out'] - tail
##				else:
##						entry['conform_source_out'] = entry['qshot_out']


def doShitAndShat(cut):
	if cut['edit_source_in'] != 0:
		cut['snip_head'] = cut['edit_source_in']
	if cut['version_latest']:
		if cut['version_latest']['length'] != cut['edit_source_out']:
			#if cut['version_latest']['length'] < (cut['edit_source_out'] - 1):
			cut['snip_tail'] = cut['version_latest']['length'] - cut['edit_source_out'] - 1
if __name__=='__main__':
	tm = time.time()
	print 'start'
	cuts = load('x')
	print round(time.time()-tm, 3)
	cuts


"""
ERROR: media not loaded: N:/solan2_animatic4/editorial/animatic/q097.7/q097.7_s001.0/q097.7_s001.0.%05d.jpeg (No files matched N:/solan2_animatic4/editorial/animatic/q097.7/q097.7_s001.0/q097.7_s001.0.%05d.jpeg)
INFO: loading N:/solan2_animatic4/editorial/animatic/q097.7/q097.7_s002.0/q097.7_s002.0.%05d.jpeg
ERROR: media not loaded: N:/solan2_animatic4/editorial/animatic/q097.7/q097.7_s002.0/q097.7_s002.0.%05d.jpeg (No files matched N:/solan2_animatic4/editorial/animatic/q097.7/q097.7_s002.0/q097.7_s002.0.%05d.jpeg)
"""