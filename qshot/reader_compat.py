import time
import qshot
from qshot import api
from qshot import constants as c

def load_takes(self, projectname, filters, step, load_id):
	if isinstance(filters, dict) and 'fancyfilters' in filters:
		# hmm, ShotDetails fancyfilters are wrongly formatted
		filters['fancyfilters'].append(['status','is_not', 'planned'])

	result_takes = api._fnd('Take', filters, load_id = load_id,
							map_entity=False,
							query_name='q::load_takes')
	if not result_takes:
		self.parent._clearGrid()
		return

	for take in result_takes.data:
		if projectname != 'knerten4': # dbconfig
			take[c.THUMBNAIL] = 'deferred'
		if take.get('shots', None):
			shoot_task = [t for t in take['shots'][0]['tasks'] \
						  if t['step'] == 'shoot']
			if shoot_task:
				take['Shoot Status'] = shoot_task[0]['status']
				for k in ('id seqname title tagstr '
						  'shoot_week location cut_duration '
						  'sm_camera sm_moco sm_mattepaint sm_vfx '
						  'vfx_chromakey vfx_mattepainting vfx_setextension '
						  'vfx_rigremoval vfx_tracking vfx_cg vfx_roto '
						  'vfx_prep vfx_comp').split(' '):
					if k in take['shots'][0]:
						take['Shot>'+k] = take['shots'][0][k]

	__tm_load_shot = time.time()
	self.fillGrid(result_takes,
				  emit_selection_changed=False,
				  caller='TATATATTATATA.load_takes')
	__tm_load_shot = time.time()-tm

	from qshot.sql.model import Version
	columns = ['Version.id', 'Version.code', 'Version.projectname', 'Version.project_id',
		       'Version.step', 'Version.status', 'Version.newest', 'Version.take_id',
		       'Version.oldest', 'Version.path_root', 'Version.path_base', 'Version.'+c.THUMBNAIL,
		       'Version.missing_frameranges', 'Version.size', 'Version.length', 'Version._filetypes']

	if projectname != 'knerten4': # Can't remember why we have this exception 2019-04-25
		# todo 2.4 - fetching both shoot and denoise here
		result_versions = api._fnd('Version',
			                       fancyfilters = [['take_id', 'is',  [x['id'] for x in result_takes]],
			                                       ['step', 'is', ['shoot', 'denoise']]],
			                       columns = columns,
		                           map_entity = False,
		                           query_name = 'q::reader2.load_takes>versions')

		versions = {}
		for v in result_versions.data:
			versions.setdefault(v['take_id'], [])
			versions[v['take_id']].append(v)
		for take_id, take_versions in versions.items():
			take_versions = sorted(take_versions, key=lambda x: x['newest'])
			versions[take_id] = take_versions[-1]

		self.parent.gridUpdater.injectColumn2017('version_latest', versions,
		                                         'reader.load_takes')

		# inject version thumbnails
		__tm_inject = time.time()
		thumbnails = {}
		for take_id, v in versions.items():
			if v and v[c.THUMBNAIL]:
				thumbnails[take_id] = v[c.THUMBNAIL]
		self.parent.gridUpdater.injectColumn2017(c.THUMBNAIL, thumbnails,
		                                         'reader.load_takes')
		__tm_inject = time.time()-__tm_inject