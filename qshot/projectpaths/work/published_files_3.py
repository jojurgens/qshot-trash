from __future__ import division

import sys
MAYA = 'maya' in sys.executable
# ------------------------------------------------------------------------------
if not MAYA and __name__=='__main__':
	import os,sys,imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------


CHILDREN = ['N:/Odd/asset/char/odd/model/odd_model.abc',
            'N:/Odd/asset/char/odd/model/odd_model.fbx',
            'N:/Odd/asset/char/odd/model/odd_model.mb',
            'N:/Odd/asset/char/odd/model/odd_model.mtl',
            'N:/Odd/asset/char/odd/model/odd_model.obj',
            'N:/Odd/asset/char/odd/model/Odd_newUVs_allsubtools_assembled.ZTL'],

PREVIEWS = ['N:/Odd/asset/char/odd/model/dev/capture/odd_sculpt_002.mpg',
            'N:/Odd/asset/char/odd/model/dev/capture/odd_turntable_001.mpg',
            'N:/Odd/asset/char/odd/model/dev/work_Christer/3dmodel_Odd_wip_006.jpg',
            'N:/Odd/asset/char/odd/model/dev/work_Christer/3dmodel_Odd_wip_007.jpg',
            'N:/Odd/asset/char/odd/model/dev/work_Christer/Odd_3D.JPG',
            'N:/Odd/asset/char/odd/model/dev/work_yaprak/facialANimation_test2.mov']

EXPORT = ['N:/Odd/asset/char/odd/model/dev/work_Christer/odd_allmodels_01.FBX',
          'N:/Odd/asset/char/odd/model/dev/work_Christer/odd_allmodels_01.obj',
          'N:/Odd/asset/char/odd/model/dev/odd_model.mtl',
          'N:/Odd/asset/char/odd/model/dev/odd_model.obj',
          'N:/Odd/asset/char/odd/model/dev/odd_model.fbx',
          'N:/Odd/asset/char/odd/model/dev/work_nicolas/ref.obj']

SNAPSHOT = ['N:/Odd/asset/char/odd/model/dev/odd_model-78.ma',
            'N:/Odd/asset/char/odd/model/dev/odd_model-81.ma',
            'N:/Odd/asset/char/odd/model/dev/odd_model-89.ma',
            'N:/Odd/asset/char/odd/model/dev/odd_model_nicolas.ma',
            'N:/Odd/asset/char/odd/model/dev/odd_sculpt_026_deletingOldHeads.ZTL',
            'N:/Odd/asset/char/odd/model/dev/odd_sculpt_0453.ZTL',
            'N:/Odd/asset/char/odd/model/dev/odd_sculpt_0454.ZTL',
            'N:/Odd/asset/char/odd/model/dev/work_Christer/odd_displacement_maps.rar',
            'N:/Odd/asset/char/odd/model/dev/work_Christer/zsculpt_Odd_16.ZTL',
            'N:/Odd/asset/char/odd/model/dev/work_nicolas/Odd_Facial_Nicolas_V11.ma',
            'N:/Odd/asset/char/odd/model/dev/work_nicolas/Odd_Facial_Nicolas_V12.ma',
            'N:/Odd/asset/char/odd/model/dev/work_yaprak/Odd_Facial_Nicolas_V09_movement_test.ma'
            'N:/Odd/asset/char/odd/model/dev/work_yaprak/Odd_body_test.ma',
            'N:/Odd/asset/char/odd/model/dev/work_yaprak/facialAnimation_test.ma',
            'N:/Odd/asset/char/odd/model/dev/work_yaprak/facialAnimation_test.mb',
            'N:/Odd/asset/char/odd/model/dev/work_yaprak/facialAnimation_test2.ma',]

THUMBNAIL = {'thumbnail_date': '2016-02-01 16:22:11',
             'thumbnail_fit': 'square',
             'thumbnail_origin': 'C:/Users/joju/Desktop/maya.png',
             'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/test_project2/Assetfile/10739/maya_16-9_320.png',
             'thumbnail_sizes': [(320, 180)],
             'thumbnail_source': u'S:/pipeline/qshot_storage2/attachments/test_project2/Assetfile/10739/maya.png',
             'thumbnail_source_date': '2016-02-01 16:21:44',
             'thumbnail_source_dimensions': (1280, 720),
             'thumbnail_source_filesize': 363.69}
THUMBNAIL = str(THUMBNAIL)
AUTO_COMMIT = True

import os
import datetime as dt
import qshot
from qshot import Path
os.environ['QSHOT_SQLITE'] = 'True'
import qshot.projectpaths.resolve_path as resolve_path

import qshot.api as api
from qshot.sql.model import PublishEvent, ProjectFile, SnapShot, Project, Asset
X = 'N:/odd/asset'

if os.getenv('QSHOT_SQLITE'):
	project = Project('odd', name='FLESKETRYNE')
	assets = {
		'odd': Asset('odd', type='Char', project=project),
		'gunn':Asset('gunn',type='Char', project=project)}
else:
	project = Project.find_one(Project.code=='odd')
	assets = dict((x.code,x) for x in project.assets if not x.retired)

def _update_filedata(dbfile, path):
	if not isinstance(dbfile, ProjectFile):
		raise TypeError('dbfile must be an instance of qshot.sql.model.ProjectFile')
	with Path(path) as f:
		if f.exists():
			size = f.size_bytes()
			dbfile.file_exists     = True
			dbfile.file_created    = f.created().datetime
			dbfile.file_modified   = f.modified().datetime
			dbfile.file_last_seen  = dt.datetime.now()
			dbfile.file_size_bytes = size
			dbfile.file_size_mb    = size / 1024 / 1024
		else:
			dbfile.file_exists = False
		dbfile.file_ext = f.ext[1:]


def register_workfile(entity_type='', project='', entity='', category='', step='', workfile='',
                      data=None,
                      parent_file=None, add_to_session=True, commit=AUTO_COMMIT,
                      **kwargs):
	"""
	Get ProjectFile record for workfile, or create new one. Normally, the
	workfile argument is just the path to file, but it can also be an actual
	WorkFile database record."""
	missing_args = [x for x,y in (('entity_type',entity_type), ('project',project),
	                              ('entity',entity), ('category',category), ('step',step),
	                              ('workfile',workfile)) if y in ('',None)]

	if missing_args:
		# Stupid Python doesn't understand positional args when they're passed through **kwargs
		raise qshot.ArgumentError('Missing required argument: %s' % ', '.join(missing_args))

	if isinstance(workfile, ProjectFile):
		# User passed an existing ProjectFile instance, so just use that
		path = Path(project.scenes, workfile.code)
		base_path = workfile.code
	else:
		# Create new ProjectFile record for given workfile path
		# Remove drive and project folder from path. This assumes that the path
		# is C:/myProject, N:/mahMoovi or similar
		path = Path(workfile)
		base_path = resolve_path.chop_project(path)

		# Search for existing record.
		# When using a version-control/snapshot workflow, the workfile is registered
		# more or less immediately after it has been created, and all publishes are
		# done from that one file.
		workfile = ProjectFile.find(ProjectFile.code==base_path, precommit=True)

		if workfile:
			workfile = workfile[0]
		else:
			# No record exists - create it
			if not add_to_session and commit:
				raise qshot.ArgumentError('`add_to_session` cannot be True when `commit` is False')

			if not isinstance(entity, (list,set,tuple, api.EntityList)):
				entity = [entity]
			project = api.resolve('Project', project)
			entity  = api.resolve(entity_type, entity, project, precommit=False)

			# Try to extract version number from file name
			try:
				version_number = int(path.stem.split('-v')[1].split('_v')[0].split('.v')[0]\
					                 .split('_')[0].split('-')[0])
			except:
				version_number = None

			workfile = ProjectFile(code     = base_path,
						           file_name= path.split('/')[-1],
						           name     = path.stem.split('-v')[0],
						           version  = version_number,
						           step     = step,
						           category = category,
						           project  = project,
						           _thumbnail = THUMBNAIL,
			                       **kwargs)
			if add_to_session:
				workfile.add_to_session()

			# Shot>PublishEvent needs to be m2m, since one file may contain
			# multiple shots. It is perhaps overkill for Sequence and Asset,
			# but we use m2m there as well for consistency
			# TODO: Add to existing records
			if entity_type=='Asset':
				workfile.link_type = 'Asset'
				workfile.link_code = entity[0].code
				workfile.assets = entity
			if entity_type == 'Shot':
				work22222file.shots = entity # not implemented

	if parent_file:
		# Should workfiles have parent files? What if it's v002, should
		# v001 be the parent? Oh, and what if workfile has been define previously?
		# Decisions, decisions...
		if parent_file not in workfile.parents:
			workfile.parents.append(parent_file)

	# Add file creation date, size etc
	_update_filedata(workfile, path)
	if commit:
		workfile.commit()
	return workfile


def register_publish(workfile, release_files, public_files,
                     name='', message='', data=None, step='',
                     use_workfile_date = True,
                     add_to_session = True,
                     commit = AUTO_COMMIT,
                     **swallow):
	workfile      = api.resolve('ProjectFile', workfile) # expects user to pass vase_path; need to handle full paths

	def check_args(what, data):
		if data:
			if not isinstance(data, (list, set, tuple, api.EntityList)):
				raise TypeError(what+' must be list, set, tuple or api.EntityList')
			return api.resolve('ProjectFile', data)
		else:
			return []
	release_files = check_args('release_files', release_files)
	public_files   = check_args('public_files', public_files)

	path = Path(workfile.code)
	isinstance(workfile, ProjectFile) # WingIDE

	workfile.published = True
##	for f in release_files:
##		f.published = True
##	if public_files:
##		if not isinstance(public_files, (list, api.EntityList)):
##			public_files = [public_files]
##		for f in release_files:
##			f.published = True


	# TODO: Single/multi version workflow - raise if re-publishing with multi workflow
	##if workfile.publish_event:
	##    raise qshot.DatabaseError('WorkFile %s has already been published')

	if not add_to_session and commit:
		raise qshot.ArgumentError('`add_to_session` cannot be True when `commit` is False')
	path = Path(workfile.code)

	pub = PublishEvent(path.name,
		               name       = name,
		               step       = step or workfile.step,
		               link_type  = workfile.link_type, # gabba gabba
		               link_code  = workfile.assets[0].code, # gabba gabba
		               project    = workfile.project,
		               assets     = workfile.assets, # gabba gabba,
		               release    = release_files not in (None, []),
		               public     = public_files not in (None, []),
		               message    = message,
	                   data       = data,
		               _thumbnail = THUMBNAIL)
	pub.files = [workfile]

	for x in [release_files, public_files]:
		pub.files.extend(x)

	if add_to_session:
		pub.add_to_session()
	if commit:
		pub.commit()
	return pub



import svnlog_extract as svn
def test_singleversion():
	# gunn - normal qvisten way
	for code in ('odd','gunn'):
		ass = [assets[code]]
		assdir = 'N:/odd/asset/char/%s/' % code
		for step in ('model','look','rig'):
			# Find or create WorkFile
			# The main workfile may or may not have been registered previously - so
			# ``register_workfile`` will search for existing database records for the
			# file. If it exists already exists in the db, we just add snapshots,
			# publishes and release/public files (whhere applicable) to it
			workfile  = register_workfile('Asset', project, ass,
			                              'workfile', step,
			                              assdir+'{step}/dev/{code}_{step}.ma'.format(code=code,step=step))


			commits = svn.get_log(code, step)
			for i, commit in enumerate(commits):
				# By default, a publish is just equivalent to svn commit/snapshot/whatev
				# But it can ALSO be a publish
				#    So we should name it something else, i guess?
				#    Or should snapshot be separate from publish?
				#	 Whatabout loading data for both in gui?
				# We're going to save a snapshot at this point, implement soon
				pub = register_publish(workfile,
								       release_files = None,
								       public_files = None,
								       name = '{i:>03d}'.format(code=code,step=step,i=i+1),
								       message = 'svn %s: %s' % (commit['revision'], commit['message']))
				pub.created_at = commit['date']
				pub.created_by_str = commit['author'] # HACK

				if commit['published']:
					pub.publish = True
					pub.release = True
					release =  []
					if step in ('model','rig'):
						pub.release_files = [register_workfile('Asset', project, ass, 'release', step,
						                                       assdir+'{step}/{code}_{step}.mb'.format(code=code,step=step), workfile)]
					if step == 'model':
						pub.release_files.append(register_workfile('Asset', project, ass, 'release', step,
						                                           assdir+'{step}/{code}_{step}.abc'.format(code=code,step=step), workfile))
					if step=='look':
						pub.release_files = [register_workfile('Asset', project, ass, 'release', step, assdir+'look/{code}_look_assignment.yaml'.format(code=code), workfile),
						                     register_workfile('Asset', project, ass, 'release', step, assdir+'look/{code}_look.xgen'.format(code=code), workfile),
						                     register_workfile('Asset', project, ass, 'release', step, assdir+'look/{code}_look_materials.mb'.format(code=code), workfile),
						                     register_workfile('Asset', project, ass, 'release', step, assdir+'look/{code}_look_pref.py'.format(code=code), workfile)]
					if AUTO_COMMIT:
						pub.commit()

	PublishEvent.commit()


def test_multiversion():
	for i, publish in enumerate([0, 2, 1, 0, 0, 1]):
		wf = register_workfile('Asset', project, [assets['odd']], 'workfile', 'model', 'N:/odd/asset/char/odd/model/dev/odd_model_01-v%03d.ma' % (i+1))
		if publish:
			wf_rel_mb = register_workfile('Asset', project, [assets['odd']], 'release',  'rig', 'N:/odd/asset/char/odd/model/odd_model_01-v%03d.mb' % (i+1),  wf)
			wf_rel_ab = register_workfile('Asset', project, [assets['odd']], 'release',  'rig', 'N:/odd/asset/char/odd/model/odd_model_01-v%03d.abc' % (i+1), wf)
			if publish==2:
				wf_pub_mb = register_workfile('Asset', project, [assets['odd']], 'public',   'rig', 'N:/odd/asset/char/odd/odd_block_01.mb', wf)
				register_publish(wf, [wf_rel_mb, wf_rel_ab], wf_pub_mb)
			else:
				register_publish(wf, [wf_rel_mb, wf_rel_ab], None)

	for i, publish in enumerate([0, 0, 1, 0, 0, 0, 1]):
		wf      = register_workfile('Asset', project, [assets['odd']], 'workfile', 'look', 'N:/odd/asset/char/odd/look/dev/odd_look_01-v%03d.ma' % (i+1))
		wf_xgen = register_workfile('Asset', project, [assets['odd']], 'child',    'look', 'N:/odd/asset/char/odd/look/dev/odd_look_01-v%03d.xgen' % (i+1), wf)
		if publish:
			public = [
				register_workfile('Asset', project, [assets['odd']], 'release',  'look', 'N:/odd/asset/char/odd/look/odd_look_01-assignment-v%03d.yaml' % (i+1),  wf),
				register_workfile('Asset', project, [assets['odd']], 'release',  'look', 'N:/odd/asset/char/odd/look/odd_look_01-v%03d.xgen' % (i+1),  wf_xgen),
				register_workfile('Asset', project, [assets['odd']], 'release',  'look', 'N:/odd/asset/char/odd/look/odd_look_01-materials-v%03d.mb' % (i+1),  wf),
				register_workfile('Asset', project, [assets['odd']], 'release',  'look', 'N:/odd/asset/char/odd/look/odd_look_01-pref-v%03d.py' % (i+1),  wf)]
			register_publish(wf, public, None)


	w1        = register_workfile('Asset', project, [assets['odd']], 'workfile', 'rig', 'N:/odd/asset/char/odd/model/dev/odd_rig_01-v001.ma')
	w2        = register_workfile('Asset', project, [assets['odd']], 'workfile', 'rig', 'N:/odd/asset/char/odd/model/dev/odd_rig_01-v002.ma')
	w3        = register_workfile('Asset', project, [assets['odd']], 'workfile', 'rig', 'N:/odd/asset/char/odd/model/dev/odd_rig_01-v003.ma')
	w3_rel_mb = register_workfile('Asset', project, [assets['odd']], 'release',  'rig', 'N:/odd/asset/char/odd/model/odd_rig_01-v003.mb',  w3)
	w3_rel_ab = register_workfile('Asset', project, [assets['odd']], 'release',  'rig', 'N:/odd/asset/char/odd/model/odd_rig_01-v003.abc', w3)
	w3_pub_mb = register_workfile('Asset', project, [assets['odd']], 'public',   'rig', 'N:/odd/asset/char/odd/odd_01.mb',                 w3)
	w4        = register_workfile('Asset', project, [assets['odd']], 'workfile', 'rig', 'N:/odd/asset/char/odd/model/dev/odd_rig_01-v004.ma')
	w4_rel_mb = register_workfile('Asset', project, [assets['odd']], 'release',  'rig', 'N:/odd/asset/char/odd/model/odd_rig_01-v004.mb',  w4)
	w4_rel_ab = register_workfile('Asset', project, [assets['odd']], 'release',  'rig', 'N:/odd/asset/char/odd/model/odd_rig_01-v004.abc', w4)
	w5        = register_workfile('Asset', project, [assets['odd']], 'workfile', 'rig', 'N:/odd/asset/char/odd/model/dev/odd_rig_01-v005.ma')
	w6        = register_workfile('Asset', project, [assets['odd']], 'workfile', 'rig', 'N:/odd/asset/char/odd/model/dev/odd_rig_01-v006.ma')
	w7        = register_workfile('Asset', project, [assets['odd']], 'workfile', 'rig', 'N:/odd/asset/char/odd/model/dev/odd_rig_01-v007.ma')
	w7_rel_mb = register_workfile('Asset', project, [assets['odd']], 'release',  'rig', 'N:/odd/asset/char/odd/model/odd_rig_01-v007.mb',  w7)
	w7_rel_ab = register_workfile('Asset', project, [assets['odd']], 'release',  'rig', 'N:/odd/asset/char/odd/model/odd_rig_01-v007.abc', w7)
	w7_pub_mb = register_workfile('Asset', project, [assets['odd']], 'public',   'rig', 'N:/odd/asset/char/odd/odd_02.mb',                 w7)

	pub1 = register_publish(w3, [w3_rel_mb, w3_rel_ab], w3_pub_mb)
	pub2 = register_publish(w4, [w4_rel_mb, w4_rel_ab], None)
	pub3 = register_publish(w7, [w7_rel_mb, w7_rel_ab], w7_pub_mb)

	wb1        = register_workfile('Asset', project, [assets['odd']], 'workfile', 'rig', 'N:/odd/asset/char/odd/model/dev/odd_rig_02-v001.ma')
	wb2        = register_workfile('Asset', project, [assets['odd']], 'workfile', 'rig', 'N:/odd/asset/char/odd/model/dev/odd_rig_02-v002.ma')
	wb3        = register_workfile('Asset', project, [assets['odd']], 'workfile', 'rig', 'N:/odd/asset/char/odd/model/dev/odd_rig_02-v003.ma')
	wb3_rel_mb = register_workfile('Asset', project, [assets['odd']], 'release',  'rig', 'N:/odd/asset/char/odd/model/odd_rig_02-v003.mb',  wb3)
	wb3_rel_ab = register_workfile('Asset', project, [assets['odd']], 'release',  'rig', 'N:/odd/asset/char/odd/model/odd_rig_02-v003.abc', wb3)
	wb3_pub_mb = register_workfile('Asset', project, [assets['odd']], 'public',   'rig', 'N:/odd/asset/char/odd/odd_02.mb',           wb3)
	pub_b3 = register_publish(wb3, [wb3_rel_mb, wb3_rel_ab], wb3_pub_mb)

"""
MAYA:
import qshot.projectpaths.work.published_files_3 as pub3
pub3.test_singleversion()
import qshot.apps.published as pub
gggui = pub.gui()
"""

if __name__=='__main__':
	test_singleversion()
	#test_multiversion()
	import qshot.apps.published as pub
	pub.gui(None, run=True)



##	import qshot.gui.main
##	qshot.gui.main.main()