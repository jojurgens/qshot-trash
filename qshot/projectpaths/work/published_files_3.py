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


import os
import datetime as dt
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

def _update_filedata(projectfile):
	with Path(projectfile.code) as f:
		if f.exists():
			size = f.size_bytes()
			projectfile.file_exists     = True
			projectfile.file_created    = f.created().datetime
			projectfile.file_modified   = f.modified().datetime
			projectfile.file_last_seen  = dt.datetime.now()
			projectfile.file_size_bytes = size
			projectfile.file_size_mb    = size / 1024
		else:
			projectfile.file_exists = False
		projectfile.file_ext = f.ext[1:]


def register_workfile(entity_type, project, parent_entities, category, step, workfile,
                      parent_file=None, add_to_session=True, commit=True):
	if not add_to_session and commit:
		raise qshot.ArgumentError('`add_to_session` cannot be True when `commit` is False')

	if isinstance(workfile, ProjectFile):
		path = Path(project.scenes, workfile.code)
		base_path = workfile.code
	else:
		path = Path(workfile)
		# Remove drive and project folder from path. This assumes that the path
		# is C:/myProject or similar
		base_path = resolve_path.chop_project(path)

		try:
			version_number = int(path.stem.split('-v')[1].split('-')[0].split('_')[0])
		except:
			version_number = None

		# Search for existing record
		# When using a version-control/snapshot workflow, the workfile is registered
		# more or less immediately after it has been created, and all publishes are
		# done from that one file.
		workfile = ProjectFile.find(ProjectFile.code==path, precommit=False)

		if workfile:
			workfile = workfile[0]
		else:
			# No record exists - create it
			workfile = ProjectFile(code     = base_path,
				                   file_name = path.split('/')[-1],
				                   name     = path.stem.split('-v')[0],
				                   version  = version_number,
			                       step     = step,
				                   category = category,
			                       project  = project,
			                       _thumbnail = THUMBNAIL)
			if add_to_session:
				workfile.add_to_session()

			# Shot>PublishEvent needs to be m2m, since one file may contain
			# multiple shots. It is perhaps overkill for Sequence and Asset,
			# but we use m2m there as well for consistency
			# TODO: Add to existing records
			if entity_type=='Asset':
				workfile.link_type = 'Asset'
				workfile.link_code = parent_entities[0].code
				workfile.assets = parent_entities
			if entity_type == 'Shot':
				work22222file.shots = parent_entities # not implemented

	if parent_file:
		# Should workfiles have parent files? What if it's v002, should b001 be the parent?
		workfile.parents.append(parent_file)

	# Add file creation date, size etc
	_update_filedata(workfile)

	if commit:
		workfile.commit()
	return workfile


def register_publish(workfile, release_files, public_files, name='',
                     use_workfile_date=True, add_to_session=True, commit=True):
	workfile      = api.resolve('ProjectFile', workfile)
	release_files = api.resolve('ProjectFile', release_files)
	public_files  = api.resolve('ProjectFile', public_files)
	path = Path(workfile.code)
	isinstance(workfile, ProjectFile)

	workfile.published = True
##	for f in release_files:
##		f.published = True
##	if public_files:
##		if not isinstance(public_files, (list, api.EntityList)):
##			public_files = [public_files]
##		for f in release_files:
##			f.published = True


	# You'd expect that a file can be published only once (as in Shotgun),
	# but the traditional Qvisten pipe insists on this
	##if workfile.publish_event:
	##    raise qshot.DatabaseError('WorkFile %s has already been published')

	if not add_to_session and commit:
		raise qshot.ArgumentError('`add_to_session` cannot be True when `commit` is False')
	path = Path(workfile.code)

	pub = PublishEvent(path.name,
	                   name       = name or path.stem,
	                   step       = workfile.step,
	                   link_type  = workfile.link_type, # gabba gabba
	                   link_code  = workfile.assets[0].code, # gabba gabba
	                   project    = workfile.project,
	                   assets     = workfile.assets, # gabba gabba,
	                   release    = release_files not in (None, []),
	                   public     = public_files not in (None, []),
	                   _thumbnail = THUMBNAIL
	                   )
	pub.files = [workfile]

	for x in [release_files, public_files]:
		if isinstance(x, list):
			pub.files.extend(x)
		elif x is not None:
			pub.files.append(x)

	if add_to_session:
		pub.add_to_session()
	pub.commit()
	return pub


def test_singleversion():
	# gunn - normal qvisten way
	for step in ('model','look','rig'):
		# The main workfile - eg bobby_model.ma

		# The main workdfile may or may not have been registered previously - so
		# ``register_workfile`` will search for existing database records for the
		# file. If it exists, we just add snapshots, publishes and release/public
		# files (if they're new) to it
		wf_ma  = register_workfile('Asset', project, [assets['gunn']], 'workfile', step,
		                           'N:/odd/asset/char/gunn/%s/dev/gunn_%s.ma' % (step,step))

		# Doing snapshot
		#m.Snapshot('lalalal', source=wf_ma,
		#          publish_event=pub)

		release =  []
		if step in ('model','rig'):
			release.append(register_workfile('Asset', project, [assets['gunn']], 'release', step, 'N:/odd/asset/char/gunn/%s/gunn_%s.mb' % (step,step), wf_ma))
		if step == 'model':
			release.append(register_workfile('Asset', project, [assets['gunn']], 'release', step, 'N:/odd/asset/char/gunn/%s/gunn_%s.abc' % (step,step), wf_ma))
		if step=='look':
			release.extend([register_workfile('Asset', project, [assets['gunn']], 'release', step, 'N:/odd/asset/char/gunn/look/gunn_look_assignment.yaml', wf_ma),
			                register_workfile('Asset', project, [assets['gunn']], 'release', step, 'N:/odd/asset/char/gunn/look/gunn_look.xgen', wf_ma),
			                register_workfile('Asset', project, [assets['gunn']], 'release', step, 'N:/odd/asset/char/gunn/look/gunn_look_materials.mb', wf_ma),
			                register_workfile('Asset', project, [assets['gunn']], 'release', step, 'N:/odd/asset/char/gunn/look/gunn_look_pref.py', wf_ma)])
		if step=='rig':
			pub_mb  = register_workfile('Asset', project, [assets['gunn']], 'public', step, 'N:/odd/asset/char/gunn/gunn.mb', wf_ma)
			[register_publish(wf_ma, release, pub_mb, name='gunn_%s_pub%03d' % (step, i+1)) for i in range(6)]
		else:
			[register_publish(wf_ma, release, None, name='gunn_%s_pub%03d' % (step, i+1)) for i in range(4)]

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
pub3.test()
import qshot.apps.published as pub
gggui = pub.gui()
"""

if __name__=='__main__':
	test_singleversion()
	test_multiversion()
	import qshot.apps.published as pub
	gggui = pub.gui(None, run=True)



##	import qshot.gui.main
##	qshot.gui.main.main()