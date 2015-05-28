# ------------------------------------------------------------------------------
# set sys.path
import time
import os,sys,imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
### ------------------------------------------------------------------------------
from qshot.sql.model import Project, Shot, Take, Version
from qshot._config import FEATURE, COMMERCIAL
import qshot.sql.events
qshot.sql.events.NO_EVENTS2 = True
from qshot import Path

'''
"""
SELECT `Shot`.id, `Shot`.code, `Shot`.created_by_str, `Shot`.updated_by_str, `Shot`.created_at, `Shot`.updated_at, `Shot`.retired, `Shot`.sg, `Shot`.projectname, `Shot`.seqname, `Shot`.scenename, `Shot`.title, `Shot`.description, `Shot`.status, `Shot`.priority, `Shot`.time_of_day, `Shot`.location, `Shot`.int_ext, `Shot`.has_dialogue, `Shot`.cut_duration, `Shot`.cut_in, `Shot`.cut_order, `Shot`.cut_out, `Shot`.edit_in, `Shot`.edit_out, `Shot`.fps, `Shot`.audio, `Shot`.audio_offset, `Shot`.path_root, `Shot`._thumbnail, `Shot`.sm_passes, `Shot`.sm_notes, `Shot`.sm_anim, `Shot`.sm_set, `Shot`.sm_prop_anim, `Shot`.sm_prop_special, `Shot`.sm_puppet, `Shot`.sm_rig, `Shot`.sm_camera, `Shot`.sm_moco, `Shot`.sm_vfx, `Shot`.sm_cheese, `Shot`.sm_mattepaint, `Shot`.vfx_chromakey, `Shot`.vfx_mattepainting, `Shot`.vfx_setextension, `Shot`.vfx_rigremoval, `Shot`.vfx_cg, `Shot`.vfx_tracking, `Shot`.vfx_roto, `Shot`.vfx_prep, `Shot`.vfx_comp, `Shot`.sm_match, `Shot`.sm_anm_cuts, `Shot`.sm_anm_source, `Shot`.sm_breakdown_status, `Shot`.updated_by_id, `Shot`.created_by_id, `Shot`.project_id, `Shot`.sequence_id, `Shot`.scene_id,
`Version_1`.id, `Version_1`.code, `Version_1`.created_by_str, `Version_1`.updated_by_str, `Version_1`.created_at, `Version_1`.updated_at, `Version_1`.retired, `Version_1`.sg, `Version_1`.projectname, `Version_1`.name, `Version_1`.step, `Version_1`.master, `Version_1`.layer, `Version_1`.status, `Version_1`.current, `Version_1`.source_in, `Version_1`.source_out, `Version_1`.length, `Version_1`.path_root, `Version_1`.path_base, `Version_1`._thumbnail, `Version_1`.path_thumbnail, `Version_1`.path_thumbnail_source, `Version_1`.audio, `Version_1`.audio_offset, `Version_1`.oldest, `Version_1`.newest, `Version_1`.days, `Version_1`.age_difference, `Version_1`.size, `Version_1`.equal_length, `Version_1`.overshoot, `Version_1`.comment, `Version_1`._filetypes, `Version_1`._id_passes, `Version_1`._render_passes, `Version_1`._errors, `Version_1`.missing_frameranges, `Version_1`.updated_by_id, `Version_1`.created_by_id, `Version_1`.project_id, `Version_1`.shot_id, `Version_1`.sequence_id, `Version_1`.take_id
FROM `Shot` LEFT OUTER JOIN `Version` AS `Version_1` ON `Shot`.id = `Version_1`.shot_id
WHERE (`Shot`.retired != 1 OR `Shot`.retired IS NULL)
	AND `Shot`.projectname = 'solan'

SELECT `Shot`.id, `Shot`.code, `Shot`.created_by_str, `Shot`.updated_by_str, `Shot`.created_at, `Shot`.updated_at, `Shot`.retired, `Shot`.sg, `Shot`.projectname, `Shot`.seqname, `Shot`.scenename, `Shot`.title, `Shot`.description, `Shot`.status, `Shot`.priority, `Shot`.time_of_day, `Shot`.location, `Shot`.int_ext, `Shot`.has_dialogue, `Shot`.cut_duration, `Shot`.cut_in, `Shot`.cut_order, `Shot`.cut_out, `Shot`.edit_in, `Shot`.edit_out, `Shot`.fps, `Shot`.audio, `Shot`.audio_offset, `Shot`.path_root, `Shot`._thumbnail, `Shot`.sm_passes, `Shot`.sm_notes, `Shot`.sm_anim, `Shot`.sm_set, `Shot`.sm_prop_anim, `Shot`.sm_prop_special, `Shot`.sm_puppet, `Shot`.sm_rig, `Shot`.sm_camera, `Shot`.sm_moco, `Shot`.sm_vfx, `Shot`.sm_cheese, `Shot`.sm_mattepaint, `Shot`.vfx_chromakey, `Shot`.vfx_mattepainting, `Shot`.vfx_setextension, `Shot`.vfx_rigremoval, `Shot`.vfx_cg, `Shot`.vfx_tracking, `Shot`.vfx_roto, `Shot`.vfx_prep, `Shot`.vfx_comp, `Shot`.sm_match, `Shot`.sm_anm_cuts, `Shot`.sm_anm_source, `Shot`.sm_breakdown_status, `Shot`.updated_by_id, `Shot`.created_by_id, `Shot`.project_id, `Shot`.sequence_id, `Shot`.scene_id,
`Version_1`.id, `Version_1`.code, `Version_1`.created_by_str, `Version_1`.updated_by_str, `Version_1`.created_at, `Version_1`.updated_at, `Version_1`.retired, `Version_1`.sg, `Version_1`.projectname, `Version_1`.name, `Version_1`.step, `Version_1`.master, `Version_1`.layer, `Version_1`.status, `Version_1`.current, `Version_1`.source_in, `Version_1`.source_out, `Version_1`.length, `Version_1`.path_root, `Version_1`.path_base, `Version_1`._thumbnail, `Version_1`.path_thumbnail, `Version_1`.path_thumbnail_source, `Version_1`.audio, `Version_1`.audio_offset, `Version_1`.oldest, `Version_1`.newest, `Version_1`.days, `Version_1`.age_difference, `Version_1`.size, `Version_1`.equal_length, `Version_1`.overshoot, `Version_1`.comment, `Version_1`._filetypes, `Version_1`._id_passes, `Version_1`._render_passes, `Version_1`._errors, `Version_1`.missing_frameranges, `Version_1`.updated_by_id, `Version_1`.created_by_id, `Version_1`.project_id, `Version_1`.shot_id, `Version_1`.sequence_id, `Version_1`.take_id,
`Take_1`.id, `Take_1`.created_by_str, `Take_1`.updated_by_str, `Take_1`.created_at, `Take_1`.updated_at, `Take_1`.retired, `Take_1`.sg, `Take_1`.projectname, `Take_1`.code, `Take_1`.name, `Take_1`.finished, `Take_1`.seqname, `Take_1`.shotname, `Take_1`.layer, `Take_1`.takenum, `Take_1`.exposure_num, `Take_1`.image_quality, `Take_1`.status, `Take_1`.length_full, `Take_1`.length_real, `Take_1`.head, `Take_1`.tail, `Take_1`.animator, `Take_1`.lighting_camera, `Take_1`.camera_assistant, `Take_1`.camera, `Take_1`.lens, `Take_1`.iso, `Take_1`.aperture, `Take_1`.shutter, `Take_1`.camera_motion, `Take_1`.aspect, `Take_1`.comment, `Take_1`.path_root, `Take_1`.audio, `Take_1`.audio_offset, `Take_1`._thumbnail, `Take_1`.xml, `Take_1`.updated_by_id, `Take_1`.created_by_id, `Take_1`.project_id, `Take_1`.sequence_id
FROM `Shot`
LEFT OUTER JOIN `Version` AS `Version_1` ON `Shot`.id = `Version_1`.shot_id
LEFT OUTER JOIN `x_Shot_Take` AS `x_Shot_Take_1` ON `Shot`.id = `x_Shot_Take_1`.`Shot_id`
LEFT OUTER JOIN `Take` AS `Take_1` ON `Take_1`.id = `x_Shot_Take_1`.`Take_id`
WHERE (`Shot`.retired != 1 OR `Shot`.retired IS NULL)
	AND `Shot`.projectname = 'solan'
"""
tm = time.time()
shots      = Shot.query(joinedload=['versions']).filter(Shot.projectname=='solan')
print 'Shots', round(time.time()-tm, 3)
#takes_no_v = Take.find(Take.projectname=='solan', precommit=False)


"""
SELECT `Version`.id, `Version`.code, `Version`.created_by_str, `Version`.updated_by_str, `Version`.created_at, `Version`.updated_at, `Version`.retired, `Version`.sg, `Version`.projectname, `Version`.name, `Version`.step, `Version`.master, `Version`.layer, `Version`.status, `Version`.current, `Version`.source_in, `Version`.source_out, `Version`.length, `Version`.path_root, `Version`.path_base, `Version`._thumbnail, `Version`.path_thumbnail, `Version`.path_thumbnail_source, `Version`.audio, `Version`.audio_offset, `Version`.oldest, `Version`.newest, `Version`.days, `Version`.age_difference, `Version`.size, `Version`.equal_length, `Version`.overshoot, `Version`.comment, `Version`._filetypes, `Version`._id_passes, `Version`._render_passes, `Version`._errors, `Version`.missing_frameranges, `Version`.updated_by_id, `Version`.created_by_id, `Version`.project_id, `Version`.shot_id, `Version`.sequence_id, `Version`.take_id, `Take_1`.id, `Take_1`.created_by_str, `Take_1`.updated_by_str, `Take_1`.created_at, `Take_1`.updated_at, `Take_1`.retired, `Take_1`.sg, `Take_1`.projectname, `Take_1`.code, `Take_1`.name, `Take_1`.finished, `Take_1`.seqname, `Take_1`.shotname, `Take_1`.layer, `Take_1`.takenum, `Take_1`.exposure_num, `Take_1`.image_quality, `Take_1`.status, `Take_1`.length_full, `Take_1`.length_real, `Take_1`.head, `Take_1`.tail, `Take_1`.animator, `Take_1`.lighting_camera, `Take_1`.camera_assistant, `Take_1`.camera, `Take_1`.lens, `Take_1`.iso, `Take_1`.aperture, `Take_1`.shutter, `Take_1`.camera_motion, `Take_1`.aspect, `Take_1`.comment, `Take_1`.path_root, `Take_1`.audio, `Take_1`.audio_offset, `Take_1`._thumbnail, `Take_1`.xml, `Take_1`.updated_by_id, `Take_1`.created_by_id, `Take_1`.project_id, `Take_1`.sequence_id
FROM `Version` LEFT OUTER JOIN `Take` AS `Take_1` ON `Take_1`.id = `Version`.take_id
WHERE (`Version`.retired != 1 OR `Version`.retired IS NULL)
	AND `Version`.projectname = 'solan'
	AND `Version`.take_id IS NOT NULL
"""
tm = time.time()
versions   = Version.query(joinedload=['take'], precommit=False)\
                    .filter(Version.projectname=='solan',
                            Version.take_id != None)
versions = versions.all()

"""
SELECT `Take`.id, `Take`.created_by_str, `Take`.updated_by_str, `Take`.created_at, `Take`.updated_at, `Take`.retired, `Take`.sg, `Take`.projectname, `Take`.code, `Take`.name, `Take`.finished, `Take`.seqname, `Take`.shotname, `Take`.layer, `Take`.takenum, `Take`.exposure_num, `Take`.image_quality, `Take`.status, `Take`.length_full, `Take`.length_real, `Take`.head, `Take`.tail, `Take`.animator, `Take`.lighting_camera, `Take`.camera_assistant, `Take`.camera, `Take`.lens, `Take`.iso, `Take`.aperture, `Take`.shutter, `Take`.camera_motion, `Take`.aspect, `Take`.comment, `Take`.path_root, `Take`.audio, `Take`.audio_offset, `Take`._thumbnail, `Take`.xml, `Take`.updated_by_id, `Take`.created_by_id, `Take`.project_id, `Take`.sequence_id,
`Version_1`.id, `Version_1`.code, `Version_1`.created_by_str, `Version_1`.updated_by_str, `Version_1`.created_at, `Version_1`.updated_at, `Version_1`.retired, `Version_1`.sg, `Version_1`.projectname, `Version_1`.name, `Version_1`.step, `Version_1`.master, `Version_1`.layer, `Version_1`.status, `Version_1`.current, `Version_1`.source_in, `Version_1`.source_out, `Version_1`.length, `Version_1`.path_root, `Version_1`.path_base, `Version_1`._thumbnail, `Version_1`.path_thumbnail, `Version_1`.path_thumbnail_source, `Version_1`.audio, `Version_1`.audio_offset, `Version_1`.oldest, `Version_1`.newest, `Version_1`.days, `Version_1`.age_difference, `Version_1`.size, `Version_1`.equal_length, `Version_1`.overshoot, `Version_1`.comment, `Version_1`._filetypes, `Version_1`._id_passes, `Version_1`._render_passes, `Version_1`._errors, `Version_1`.missing_frameranges, `Version_1`.updated_by_id, `Version_1`.created_by_id, `Version_1`.project_id, `Version_1`.shot_id, `Version_1`.sequence_id, `Version_1`.take_id
FROM `Take`
LEFT OUTER JOIN `Version` AS `Version_1` ON `Take`.id = `Version_1`.take_id
WHERE (`Take`.retired != 1 OR `Take`.retired IS NULL)
	AND `Take`.projectname = 'solan'

SELECT `Take`.id, `Take`.created_by_str, `Take`.updated_by_str, `Take`.created_at, `Take`.updated_at, `Take`.retired, `Take`.sg, `Take`.projectname, `Take`.code, `Take`.name, `Take`.finished, `Take`.seqname, `Take`.shotname, `Take`.layer, `Take`.takenum, `Take`.exposure_num, `Take`.image_quality, `Take`.status, `Take`.length_full, `Take`.length_real, `Take`.head, `Take`.tail, `Take`.animator, `Take`.lighting_camera, `Take`.camera_assistant, `Take`.camera, `Take`.lens, `Take`.iso, `Take`.aperture, `Take`.shutter, `Take`.camera_motion, `Take`.aspect, `Take`.comment, `Take`.path_root, `Take`.audio, `Take`.audio_offset, `Take`._thumbnail, `Take`.xml, `Take`.updated_by_id, `Take`.created_by_id, `Take`.project_id, `Take`.sequence_id, `Version_1`.id, `Version_1`.code, `Version_1`.created_by_str, `Version_1`.updated_by_str, `Version_1`.created_at, `Version_1`.updated_at, `Version_1`.retired, `Version_1`.sg, `Version_1`.projectname, `Version_1`.name, `Version_1`.step, `Version_1`.master, `Version_1`.layer, `Version_1`.status, `Version_1`.current, `Version_1`.source_in, `Version_1`.source_out, `Version_1`.length, `Version_1`.path_root, `Version_1`.path_base, `Version_1`._thumbnail, `Version_1`.path_thumbnail, `Version_1`.path_thumbnail_source, `Version_1`.audio, `Version_1`.audio_offset, `Version_1`.oldest, `Version_1`.newest, `Version_1`.days, `Version_1`.age_difference, `Version_1`.size, `Version_1`.equal_length, `Version_1`.overshoot, `Version_1`.comment, `Version_1`._filetypes, `Version_1`._id_passes, `Version_1`._render_passes, `Version_1`._errors, `Version_1`.missing_frameranges, `Version_1`.updated_by_id, `Version_1`.created_by_id, `Version_1`.project_id, `Version_1`.shot_id, `Version_1`.sequence_id, `Version_1`.take_id
FROM `Take`
LEFT OUTER JOIN `Version` AS `Version_1` ON `Version_1`.take_id = `Take`.id
WHERE (`Take`.retired != 1 OR `Take`.retired IS NULL)
	AND `Take`.projectname = 'solan'
"""
tm = time.time()
print 'Takes', round(time.time()-tm, 3)
takes      = Take.query(joinedload=['versions'], precommit=False)\
                    .filter(Take.projectname=='solan')

tm = time.time()
takes = takes.all()
print 'Takes', round(time.time()-tm, 3)
Shot
##takes_no_v
##takes = Take.find(Take.projectname=='solan', joinedload=['versions'])
for s in takes:
	versions = [v for v in s.versions if v._thumbnail]
	if versions:
		#print [t.code for t in animtakes]
		s._thumbnail = versions[0]._thumbnail
##
Take.commit()

'''

# shot thumbnail
##shots = Shot.find(Shot.projectname=='solan', Shot.seqname=='q001.0', joinedload=['versions'])
##for s in shots:
##	animtakes = [v for v in s.versions if 'anim' in v.code and v._thumbnail]
##	if animtakes:
##		#print [t.code for t in animtakes]
##		s._thumbnail = animtakes[0]._thumbnail
##	elif s.versions:
##		other_takes = [v for v in s.versions if v._thumbnail]
##		s._thumbnail = other_takes[0]._thumbnail
##
##Shot.commit()



##if __name__=='__main__':
##
##	TAKES = Take.find()#Take.code.like('q006.0_s002.0%'))
##
##	##for t in TAKES:
##	##	t.seqname = t.shotname.split('_')[0]
##
##	for t in TAKES:
##		pth = (r'N:\solan\solan_askim\grExports\vfx\solan\{seqname}'
##			   r'\shots\{shotname}\plate\{takename_short}\.thumbs'
##			   '\{takename}%i.jpg').format(seqname = t.shotname.split('_')[0],
##			                                shotname = t.shotname,
##			                                takename_short = t.code[14:],
##			                                takename = t.code)
##		if Path(pth % 128).exists():
##			t._thumbnail = str({
##				'thumbnail_path': pth,
##				'thumbnail_sizes': '64,128,240,320,512,720'})
##		else:
##			print 'MISSING', pth
##
##	Take.commit()
##
##	TAKES

import qshot.programs.dragon.scan_scene as scan

def _create_version(project, shot, TAKE, takedata,step,
                   verbosity=3, start_time=0):
	import qshot.entities.version.scan_folders4 as scan
	args = dict(step = step,
	            render_subdirs = takedata['takedir'],
	            metadata       = None,
	            cut_in         = None,
	            cut_out        = None,
	            minimum_length = 1,
	            get_dates      = True,
	            get_size       = True,
	            prnt           = True)

	# IMPORTANT: This gives us the *real* frames on disk, not the frames
	# inside Dragon with virtual, held and hidden frames
	#_log1(1, 'Look for versions in %s'%takedata['takedir'], verbosity, start_time)
	versions_on_disk = scan.find_versions_on_disk(**args)
	#_log1(1, 'Found version (%i files)' % len(file_versions[0].files), verbosity, start_time)
	if not versions_on_disk:
		return

	# save versions on current shot
	args = dict(projectdir = FEATURE+'solan',
	            versions_on_disk = versions_on_disk,
	            name    = TAKE.name+'_'+step+'_'+takedata['takedir'].name,
	            code    = TAKE.code+'_'+step+'_'+takedata['takedir'].name,
	            layer   = TAKE.layer,
	            step    = step,
	            project = project,
	            shot    = shot,
	            take    = TAKE,
	            commit  = False,
	            db_versions = TAKE.versions,)
	#_log_dict(2, args, verbosity)

	db_versions_new, db_versions_updated = scan.save_versions(**args)

	db_versions = db_versions_new + db_versions_updated
	if db_versions_new:
		for v in db_versions_new:
			v.add_to_session()

	return db_versions


def _create_thumbnail(project, TAKE, db_versions, refresh_thumbnail,
                      start_time=0, verbosity=3):
	_log1(1, 'Thumbnail start', verbosity, start_time)

	#thumbnail = db_versions[0].thumbnail
	# hacky: create thumbnails for each second shot

	#log('%s - %s' % (TAKE.length_real, TAKE.length_real % 24))
	"""Only create thumbnail on first frame shot, and NOT filmstrip
	Dragon hangs while this is done, so better to let the animator decide
	when to do it inside qShot."""
	if not db_versions[0]._thumbnail or refresh_thumbnail:# or TAKE.length_real > 1:
		tm = time.time()
		log('Create thumbnail')
		filmstrip.do_filmstrip_lalala(project,
			                          print_= False,
			                          refresh = True,
			                          versions = db_versions)
		log('Created thumbnails in %s seconds' % round(time.time()-tm, 3))

	TAKE._thumbnail = db_versions[0]._thumbnail
	log('commit TAKE: %s' % (TAKE))
	TAKE.commit()
	_log1(1, 'Thumbnail done', verbosity, start_time)

if __name__=='__main__':
	takes = Take.find(Take.projectname=='solan',
	                  Take.code.like('q001.0_s001.0_%'),
	                  joinedload=['shots'])

	for t in takes:
		#t.code = t.code.replace('t00','t0')
		t.name = t.code[14:]
		shot     = t.shots[0]
		shotname = shot.code
		seqname  = shot.seqname
		takename = t.code[14:]
		takepath = 'N:/solan/footage/{seqname}/shots/{shotname}/plate/{takename}'.format(**locals())
		for k1,k2 in [('anim_','animation_'),
		              ('anim2_','animation2_'),
		              ('clean','cleanplate'),
		              ('fg_','fgplate_'),
		              ('fg2_','fgplate2_'),
		              ('bg_','bgplate_'),
		              ('bg2_','bgplate2_')]:
			takepath = takepath.replace(k1, k2)

		if not Path(takepath).exists():
			t.status = 'missing'
			continue

		for v in Path(takepath).dirs('v0*'):
			step = ['cleanup', 'denoise'][v.name=='v001']
			_create_version(t.project,
				            shot,
				            t,
				            {'takedir': v},
			                step)

		import qshot.gui.thumbnail.filmstrip as filmstrip
		#for v in t.versions:
		arrsrsr = dict(projectname='solan', versions=t.versions)
		filmstrip.do_filmstrip_lalala(**arrsrsr)
##	import subprocess
##	command_args = dict(projectname='solan',
##                        refresh=False,
##                        versions=[v.id for v in t.versions],
##                        print_=True)
##	command = '%s "%s"' % (filmstrip.__file__, str(command_args))
##	#yield db_versions_new + db_versions_updated
##	process = subprocess.Popen(command, shell=True,
##                               stdin=subprocess.PIPE,
##                               stdout=subprocess.PIPE,
##                               stderr=subprocess.STDOUT,
##                               creationflags=0x08000000)
	Take.commit()
	takedata
