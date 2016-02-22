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

PRJ = 'S:/pipeline/test_projects/qshot_test_project/'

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
from qshot.sql.model import PublishEvent, ProjectFile, Project, Asset, Task
X = PRJ+'asset'

if os.getenv('QSHOT_SQLITE'):
	project = Project('odd',
	                  name = 'Qshot Test Project',
	                  status = 'Active',
	                  path_root = 'N:/odd',
	                  project_type = 'Feature Film')
	assets = {
		'bob': Asset('bob', type='Char', project=project),
		'billy':Asset('billy',type='Char', project=project)}
	tasks = [Task('bob_model',  status='apr', step='model',  project=project, asset=assets['bob']),
	         Task('bob_look',   status='ip',  step='look',   project=project, asset=assets['bob']),
	         Task('bob_shapes', status='rdy', step='shapes', project=project, asset=assets['bob']),
	         Task('bob_rig',    status='ip',  step='shapes', project=project, asset=assets['bob']),

	         Task('billy_model',  status='rej', step='model',  project=project, asset=assets['billy']),
	         Task('billy_look',   status='hld', step='look',   project=project, asset=assets['billy']),
	         Task('billy_shapes', status='rdy', step='shapes', project=project, asset=assets['billy']),
	         Task('billy_rig',    status='hld', step='shapes', project=project, asset=assets['billy'])]
else:
	project = Project.find_one(Project.code=='bob')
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
		workfile = ProjectFile.find(ProjectFile.code==base_path, precommit=False)

		if workfile:
			workfile = workfile[0]
		else:
			# No record exists - create it
			if not add_to_session and commit:
				raise qshot.ArgumentError('`add_to_session` cannot be True when `commit` is False')

			if not isinstance(entity, (list,set,tuple, api.EntityList)):
				entity = [entity]
			project = api.resolve('Project', project, precommit=False)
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
		print 'COMMIT WORKFILE'

	try:
		_msg = "register_workfile('{entity_type}', {project.code}, {entity[0].code}, '{category}', '{step}, '{workfile.code}')"
		print(_msg.format(**locals()))
	except:
		print("register_workfile(<{workfile}>)".format(**locals()))


	return workfile


def register_publish(workfile, release_files, public_files,
                     name='', message='', data=None, step='',
                     use_workfile_date = True,
                     add_to_session = True,
                     commit = AUTO_COMMIT,
                     **swallow):
	try:
		_msg = "register_publish('{workfile.code}', {release_files}, {public_files}, '{name}', '{message}, '{step}')"
		print(_msg.format(**locals()))
	except:
		print("register_workfile(<{workfile}>)".format(**locals()))

	# expects user to pass base_path; need to handle full paths:
	workfile  = api.resolve('ProjectFile', workfile, precommit=False)

	def check_args(what, data):
		if data:
			if not isinstance(data, (list, set, tuple, api.EntityList)):
				raise TypeError(what+' must be list, set, tuple or api.EntityList')
			return api.resolve('ProjectFile', data, precommit=False)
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
		print 'COMMIT PUBLISH'
	return pub



import _svnlog
def test_singleversion():
	# billy - normal qvisten way
	for code in ('bob','billy'):
		ass = [assets[code]]
		assdir = PRJ+'asset/char/%s/' % code
		for step in ('model','look','rig'):
			# Find or create WorkFile
			# The main workfile may or may not have been registered previously - so
			# ``register_workfile`` will search for existing database records for the
			# file. If it exists already exists in the db, we just add snapshots,
			# publishes and release/public files (whhere applicable) to it
			path = assdir+'{step}/dev/{code}_{step}.ma'.format(code=code,step=step)
			workfile  = register_workfile('Asset', project, ass,
			                              'workfile', step, path, commit=False)

			commits = _svnlog.get_log(code, step)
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
								       message = 'svn %s: %s' % (commit['revision'], commit['message']),
				                       commit = False)
				pub.created_at = commit['date']
				pub.created_by_str = commit['author'] # HACK

				"""
				(entity_type='', project='', entity='', category='', step='', workfile='',
                      data=None,
                      parent_file=None, add_to_session=True, commit=AUTO_COMMIT,
                      **kwargs):
				"""
				def do_register_workfile(path, parent_file=''):
					return register_workfile('Asset', project, ass, 'release', step,
					                         workfile=path, parent_file = parent_file,
					                         commit=False)

				if commit['published']:
					pub.public = commit['published'] == 'public'
					pub.publish = True
					pub.release = True
					release =  []
					if step in ('model','rig'):
						path = assdir+'{step}/{code}_{step}.mb'.format(code=code, step=step)
						pub.release_files = [do_register_workfile(path)]

##						pub.release_files = [register_workfile('Asset', project, ass,
##						                                       'release', step,
##						                                       path, commit=False)]

					if step == 'model':
						path = assdir+'{step}/{code}_{step}.mb'.format(code=code, step=step)
						pub.release_files.append(register_workfile('Asset', project, ass,
						                                           'release', step,
						                                           path, workfile, commit=False))
					if step=='look':
						pub.release_files = [register_workfile('Asset', project, ass, 'release', step, assdir+'look/{code}_look_assignment.yaml'.format(code=code), workfile, commit=False),
						                     register_workfile('Asset', project, ass, 'release', step, assdir+'look/{code}_look.xgen'.format(code=code),            workfile, commit=False),
						                     register_workfile('Asset', project, ass, 'release', step, assdir+'look/{code}_look_materials.mb'.format(code=code),    workfile, commit=False),
						                     register_workfile('Asset', project, ass, 'release', step, assdir+'look/{code}_look_pref.py'.format(code=code),         workfile, commit=False)]
##					if AUTO_COMMIT:
##						pub.commit()

	PublishEvent.commit()


def test_multiversion():
	for i, publish in enumerate([0, 2, 1, 0, 0, 1]):
		wf = register_workfile('Asset', project, [assets['bob']], 'workfile', 'model', PRJ+'asset/char/bob/model/dev/bob_model_01-v%03d.ma' % (i+1))
		if publish:
			wf_rel_mb = register_workfile('Asset', project, [assets['bob']], 'release',  'rig', PRJ+'asset/char/bob/model/bob_model_01-v%03d.mb' % (i+1),  wf)
			wf_rel_ab = register_workfile('Asset', project, [assets['bob']], 'release',  'rig', PRJ+'asset/char/bob/model/bob_model_01-v%03d.abc' % (i+1), wf)
			if publish==2:
				wf_pub_mb = register_workfile('Asset', project, [assets['bob']], 'public',   'rig', PRJ+'asset/char/bob/bob_block_01.mb', wf)
				register_publish(wf, [wf_rel_mb, wf_rel_ab], wf_pub_mb)
			else:
				register_publish(wf, [wf_rel_mb, wf_rel_ab], None)

	for i, publish in enumerate([0, 0, 1, 0, 0, 0, 1]):
		wf      = register_workfile('Asset', project, [assets['bob']], 'workfile', 'look', PRJ+'asset/char/bob/look/dev/bob_look_01-v%03d.ma' % (i+1))
		wf_xgen = register_workfile('Asset', project, [assets['bob']], 'child',    'look', PRJ+'asset/char/bob/look/dev/bob_look_01-v%03d.xgen' % (i+1), wf)
		if publish:
			public = [
				register_workfile('Asset', project, [assets['bob']], 'release',  'look', PRJ+'asset/char/bob/look/bob_look_01-assignment-v%03d.yaml' % (i+1),  wf),
				register_workfile('Asset', project, [assets['bob']], 'release',  'look', PRJ+'asset/char/bob/look/bob_look_01-v%03d.xgen' % (i+1),  wf_xgen),
				register_workfile('Asset', project, [assets['bob']], 'release',  'look', PRJ+'asset/char/bob/look/bob_look_01-materials-v%03d.mb' % (i+1),  wf),
				register_workfile('Asset', project, [assets['bob']], 'release',  'look', PRJ+'asset/char/bob/look/bob_look_01-pref-v%03d.py' % (i+1),  wf)]
			register_publish(wf, public, None)


	w1        = register_workfile('Asset', project, [assets['bob']], 'workfile', 'rig', PRJ+'asset/char/bob/model/dev/bob_rig_01-v001.ma')
	w2        = register_workfile('Asset', project, [assets['bob']], 'workfile', 'rig', PRJ+'asset/char/bob/model/dev/bob_rig_01-v002.ma')
	w3        = register_workfile('Asset', project, [assets['bob']], 'workfile', 'rig', PRJ+'asset/char/bob/model/dev/bob_rig_01-v003.ma')
	w3_rel_mb = register_workfile('Asset', project, [assets['bob']], 'release',  'rig', PRJ+'asset/char/bob/model/bob_rig_01-v003.mb',  w3)
	w3_rel_ab = register_workfile('Asset', project, [assets['bob']], 'release',  'rig', PRJ+'asset/char/bob/model/bob_rig_01-v003.abc', w3)
	w3_pub_mb = register_workfile('Asset', project, [assets['bob']], 'public',   'rig', PRJ+'asset/char/bob/bob_01.mb',                 w3)
	w4        = register_workfile('Asset', project, [assets['bob']], 'workfile', 'rig', PRJ+'asset/char/bob/model/dev/bob_rig_01-v004.ma')
	w4_rel_mb = register_workfile('Asset', project, [assets['bob']], 'release',  'rig', PRJ+'asset/char/bob/model/bob_rig_01-v004.mb',  w4)
	w4_rel_ab = register_workfile('Asset', project, [assets['bob']], 'release',  'rig', PRJ+'asset/char/bob/model/bob_rig_01-v004.abc', w4)
	w5        = register_workfile('Asset', project, [assets['bob']], 'workfile', 'rig', PRJ+'asset/char/bob/model/dev/bob_rig_01-v005.ma')
	w6        = register_workfile('Asset', project, [assets['bob']], 'workfile', 'rig', PRJ+'asset/char/bob/model/dev/bob_rig_01-v006.ma')
	w7        = register_workfile('Asset', project, [assets['bob']], 'workfile', 'rig', PRJ+'asset/char/bob/model/dev/bob_rig_01-v007.ma')
	w7_rel_mb = register_workfile('Asset', project, [assets['bob']], 'release',  'rig', PRJ+'asset/char/bob/model/bob_rig_01-v007.mb',  w7)
	w7_rel_ab = register_workfile('Asset', project, [assets['bob']], 'release',  'rig', PRJ+'asset/char/bob/model/bob_rig_01-v007.abc', w7)
	w7_pub_mb = register_workfile('Asset', project, [assets['bob']], 'public',   'rig', PRJ+'asset/char/bob/bob_02.mb',                 w7)

	pub1 = register_publish(w3, [w3_rel_mb, w3_rel_ab], w3_pub_mb)
	pub2 = register_publish(w4, [w4_rel_mb, w4_rel_ab], None)
	pub3 = register_publish(w7, [w7_rel_mb, w7_rel_ab], w7_pub_mb)

	wb1        = register_workfile('Asset', project, [assets['bob']], 'workfile', 'rig', PRJ+'asset/char/bob/model/dev/bob_rig_02-v001.ma')
	wb2        = register_workfile('Asset', project, [assets['bob']], 'workfile', 'rig', PRJ+'asset/char/bob/model/dev/bob_rig_02-v002.ma')
	wb3        = register_workfile('Asset', project, [assets['bob']], 'workfile', 'rig', PRJ+'asset/char/bob/model/dev/bob_rig_02-v003.ma')
	wb3_rel_mb = register_workfile('Asset', project, [assets['bob']], 'release',  'rig', PRJ+'asset/char/bob/model/bob_rig_02-v003.mb',  wb3)
	wb3_rel_ab = register_workfile('Asset', project, [assets['bob']], 'release',  'rig', PRJ+'asset/char/bob/model/bob_rig_02-v003.abc', wb3)
	wb3_pub_mb = register_workfile('Asset', project, [assets['bob']], 'public',   'rig', PRJ+'asset/char/bob/bob_02.mb',           wb3)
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