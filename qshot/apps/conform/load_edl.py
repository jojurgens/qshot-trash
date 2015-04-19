import time
import qshot
import qshot.lib.edl.EDL as edl
import qconfig.naming as naming
from qshot.sql.helpers import execute

BETA = '2.4' in qshot.__version__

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

def load(projectname, filters=None, load_versions=True, load_tasks=False, fallback=None):
	tm = time.time()
	fallback = fallback or ['render','anim','block','layout']
	cutlist = edl.EditList(r"N:\knutsen\promotion_presentation\trailer\editorial\publish\KL_Trailer_NORGE_footage_v01.edl")
	#cutlist = cutlist[:20]
	data = []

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
	shots = execute("SELECT id,code,title,cut_in,cut_out,cut_duration FROM Shot WHERE code in (%s) and projectname='knutsen'" % shotnames_str)
	print 'Shot query:',round(time.time()-tm, 3)

	#shot_ids = [x['id'] for x in shot_ids]
	for s in shots:
		s['projectname'] = 'knutsen2'
		s['project_id'] = _DEFAULT_PROJECTS['knutsen']['id']
		s['project'] = _DEFAULT_PROJECTS['knutsen']

	import qshot.reader2 as read2

	tm = time.time()
	version = []
	if BETA:
		import qshot.reader_new as read3
		versions = read3.add_master_version_to_shot(shots, 'comp', inject=True,
		                                            inject_thumbnail=False)
		print 'Version query: %s sec, %i versions' % (round(time.time()-tm, 3),len(versions))

		# add earlier step versions to shots with no version
		no_comp = [s for s in shots if not s['version_latest']]
		render_versions = read3.add_master_version_to_shot(no_comp, 'render', inject=True,
	                                                       inject_thumbnail=False)
		no_render = [s for s in shots if not s['version_latest']]
		anim_versions = read3.add_master_version_to_shot(no_comp, 'anim', inject=True,
	                                                       inject_thumbnail=False)
	else:
		import qshot.reader_new as read3
		versions = read2.add_master_version_to_shot(shots, 'comp', inject=True,
		                                            inject_thumbnail=False)
		print 'Version query: %s sec, %i versions' % (round(time.time()-tm, 3),len(versions))


	if load_tasks:
		tm = time.time()
		tasks = read2._fetch_linked_tasks('Shot', shots, inject=True,
			                              steps = ['light','render','comp', 'offline'],
			                              columns = ('id, code, projectname, step, status, '
			                                         'usernames, shot_id'))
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

	for cut in cutlist: # cut = cutlist[0]
		clipname = cut.clip_name
		shot = shots.get(cut.SHOTNAME, {})
		version = shot.get('version_latest') or {}
		entry = {
			'id': cut.number,
			'thumbnail': shot.get('thumbnail'),
			'_thumbnail': version.get('_thumbnail'),
			#'clip_name': '%04d - %s' % (cut.number, cut.clip_name),
			'code': '%04d - %s' % (cut.number, clipname),
			'entity_type': 'Cut',

			'seqname': cut.SEQNAME,
			'shotname': cut.SHOTNAME,
		    'project': _DEFAULT_PROJECTS['knutsen'],
		    'projectname': 'knutsen',
			'layer': 'None',
		    'tasks': [],
		    'shot': shot,
			#'step': 'None',
			#'version': 'None',
		    'snip_head': '',
		    'snip_tail': '',

			'edit_in':  int(cut.edit_in),
			'edit_out': int(cut.edit_out),
			'edit_in_tc':  str(cut.edit_in),
			'edit_out_tc': str(cut.edit_out),
			'edit_source_in':  int(cut.source_in),
			'edit_source_out': int(cut.source_out),
			'edit_source_in_tc':  str(cut.source_in),
			'edit_source_out_tc': str(cut.source_out),
			'length_edit': cut.edit_length,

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
			version['path_proxy'] = version['path_root'] + '/' + version['path_base'].replace('.%s','.jpeg') # rv expects this
			entry.update({
			    'footage': version['path_proxy'],
			    'movie': version['movie_path'],
			    'version_in': version['source_in'],
			    'version_out': version['source_out'],
			    'length_version': version['length'],
			    'errors': version['_errors'],
			    'rendered': version['newest'],
			    #'version_age': version['age'],
			    'version_latest': version,
			    'step': version['step'],
			})

		for k in ('step version '
		          'qshot_in qshot_out qshot_out qshot_length shot_title'
		          'version_in version_out length_version errors rendered').split(' '):
			if k not in entry:
				entry[k] = None

		doShitAndShat(entry)
		data.append(entry)

	print 'FINISHED READ EDL IN %s sec' % round(time.time()-tm, 3)
	return data

def doShitAndShat(cut):
	if cut['edit_source_in'] != 0:
		cut['snip_head'] = cut['edit_source_in']
	if cut['version_latest']:
		if cut['version_latest']['length'] != cut['edit_source_out']:
			cut['snip_tail'] = cut['version_latest']['length'] - cut['edit_source_out']

if __name__=='__main__':
	tm = time.time()
	print 'start'
	cuts = load('x')
	print round(time.time()-tm, 3)
	cuts
