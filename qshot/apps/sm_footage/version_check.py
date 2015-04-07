import imp, os, sys
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)

from qshot.api.find import fancyfind

"""
CHECK
q039.0_s006.0  (old man conform)
q009.0_s013.5 (extra shot)
q124.0_s002.0 wrong take
"""
ERRORS = {
    'denoise': [],
    'denoise_ignore': [],
    'comp_ignore': [],
    'comp': [],
    'dupes': [],
}

def _get_versions_by_step(t):
	shoot    = [v for v in t['versions'] if v['step'] == 'shoot']
	if not shoot:
		if t['status'] not in ('omt','rdy'):
			if t['status'] not in ('planned','Planned'):
				print 'NO SHOOT', t['code'] # breakpoint
			return [],[],[],[],[]
		return [],[],[],[],[]

	anim = None # anim take
	if 'anim' in t.code:
		anim = sorted(shoot, key=lambda x: x['length'])
		if not anim:
			print 'NO ANIM', t.code, [x.code for x in t.versions]

	cleanup =  [v for v in t['versions'] if v['step'].lower() == 'cleanup']
	denoised = [v for v in t['versions'] if v['step'].lower() == 'denoise']
	comped   = [v for v in t['shots'][0].versions if v.step.lower() == 'comp']
	comped = sorted(comped, key=lambda v: v.code)
	return shoot, anim, denoised, cleanup, comped

def do_shotBANG(t):
	if t['code'].startswith('q20'): # need to implement ignore column on shot
		return

	# arrange all versions on given take by step
	shoot, anim, denoised, cleanup, comped = _get_versions_by_step(t)

	if not t['shots']:
		print 'TAKE > SHOT ERROR', t['code']
		return  # breakpoint

	shot_length = t['shots'][0]['cut_duration']

	if len(shoot)>1:
		# each take should have only one shoot version, but sometimes we get two - one for Smunit and one for Qfile
		print 'DUPE SHOOT VERSIONS', t['code'] # breakpoint
		ERRORS['dupes'].append(t['code'])

	if len(denoised)>1:
		# each take should have only one denoise version - dont know if this has ever happened, but we'll see
		print 'DUPE DENOISE VERSIONS', t['code'] # breakpoint
		ERRORS['dupes'].append(t['code'])

	if shoot and denoised:
		shoot, denoised = shoot[0], denoised[0]

		if shoot['length'] != denoised['length']:
			# shoot and denoise should always be the same length
			comment = (' (%s)' % shoot['comment'] if shoot['comment'] else '')
			message = '%s - shoot/denoise: %s/%s%s' \
			      % (t['code'].ljust(17), shoot['length'], denoised['length'], comment)

			if comment == ' (1 frame diff)':
				ERRORS['denoise_ignore'].append(message)
			else:
				ERRORS['denoise_ignore'].append(message)

		elif shoot['source_in'] != denoised['source_in']:

			print 'IN', t['code'], shoot['source_in'] != denoised['source_in']
		elif shoot['source_out'] != denoised['source_out']:

			print 'OUT', t['code'], shoot['source_in'] != denoised['source_in']

	if anim and comped:
		# this is kind'a clunbky, since we may be checking the wrong anima version,
		# but deal with that on hakkebakke
		if t.code in ('q002.0_s018.0_anim2_t1','q009.0_s005.0'):
			return
		anim = anim[0]
		comp = comped[-1]
		if anim['length'] != comp['length']:

			comment = (' (%s)' % comp['comment'] if comp['comment'] else '')
			message = '%s - %s/%s%s' % (t['code'], anim['length'],
			                            comp['length'], comment)
			if 'ignore' in comment:
				# if errors have already been identified as not critical, you can write
				# something nice in the Version comment column that imcludes the word
				# 'ignore'. For example 'ignore length diff'
				ERRORS['comp_ignore'].append(message)
			else:

				ERRORS['comp'].append(message)

		elif anim['source_in'] != comp['source_in']:

			print 'COMP IN   : %s - %s/%s' % (t['code'], anim['source_in'], comp['source_in'])
			t
		elif anim['source_out'] != comp['source_out']:

			print 'COMP OUT  : %s - %s/%s' % (t['code'], anim['source_out'], comp['source_out'])
			t

##			if 'anim' in t['layer']:
##				if shoot['length']-20 < shot_length:
##					print 'TAKE TOO SHORT', t['code'], shot_length, shoot['length']
##				elif shoot['length'] < shot_length:
##					print 'TAKE MUCH TOO SHORT', t['code'], shot_length, shoot['length']

'status!=planned,project_id=409'
def check_version_length():
	# Fetch shots and versions, then run do_shotBANG() on each one
	import qshot.sql.model as m
##	takes = fancyfind('Take',
##	                  [['status','is_not','planned'],
##	                   ['project_id', 'is', 409]],
##	                  joinedload=['versions','shots'])
	takes = m.Take.find(m.Take.project_id==409,
	                    m.Take.status.notin_(['omt','rej']),
	                    joinedload=['versions','shots'])
	shots = m.Shot.find(m.Shot.project_id==409,
	                    joinedload=['versions'],
	                    precommit=False)
	for t in takes:
		do_shotBANG(t)

	for k in ('dupes', 'denoise', 'comp', 'denoise_ignore', 'comp_ignore'):
		print '-'*80
		print k+':'
		if ERRORS[k]:
			print '\t'+'\n\t'.join(ERRORS[k])
		else:
			print 'None'

if __name__=='__main__':
	check_version_length()
	1
"""
q002.0_s007.0 (even, apr)
anim1_t1: 209 (omitted)
anim1_t2: 213
comp: 209
Comp render is missing last part of tail



q045.0_s016.0 (Marius, Ready)
shoot: 143
comp: 137
This is set to Ready, so maybe the existing comp should just be deleted?





q042.0_s013.0
q055.5_s004.0
q092.0_s025.0
q071.0_s014.0 no cklean render
Clenup render is named wrong, so Qshot cant find it
"""

##import time
##
##import imp, os, sys
##x = os.path.dirname(__file__)
##while os.path.basename(x) != 'qshot':
##	x = os.path.dirname(x)
##startup = imp.load_module('startup', *imp.find_module('startup', [x]))
##startup.startup()
##del(imp, startup)
##
##from qshot.api.find import fancyfind
##import sqlalchemy.orm as orm
##def shot_shots():
##	LINKED_ARGS = {'Task': {'conditions': [{'conditions': [['step', 'is', 'shoot'],
##		                                                   ['status', 'is',  ['apr', 'hld', 'fin']],
##		                                                   ['projectname', 'is', u'solan2'],
##		                                                   ['link_type', 'is', 'Shot']],
##		                                     'operator': 'and'}],
##		                        'operator': 'all'}}
##
####	shots = fancyfind('Shot', linked=LINKED_ARGS)
####	q = shots._queryset.query
####	q = q.options(orm.subqueryload('takes').subqueryload('versions'))
####	shots._queryset.query = q
####	result = []
####	tm = time.time()
####	records = shots.records
####	result.append('subquery>subquery: %s' % round(time.time()-tm, 3))
####
####	print '-'*80
####
##	shots = fancyfind('Shot', linked=LINKED_ARGS)
##	q = shots._queryset.query
##	q = q.options(orm.joinedload('takes').joinedload('versions'))
##	shots._queryset.query = q
##
##	#tm = time.time()
##	#records = shots.records
##	#result.append('joinedload>joinedload: %s' % round(time.time()-tm, 3))
##	# fetch takes again, in order
##	#print '\n'.join(result)
##	return shots
##
##shots = shot_shots()
##
##for shot in shots.records:
##	print 'TAKE'
##	takes = shot.takes
##	for take in takes:
##		print 'VERSIONS'
##		versions = take.versions
##		print
##		print '.'*80
##		#break
##shot
##
####shots
####
####takes, versions = {},{}
####for s in shots.records:
####	for v in s.versions:
####		#if v.step=='animatic':
####		versions.setdefault(s.code, {})
####		versions[s.code]
####	for t in s.takes:
####		takes[(s.code, t.layer, t.takenum)] = t
##
##
##"""
##SELECT Shot.id AS Shot_id, Shot.code AS Shot_code, Shot.created_by_str AS Shot_created_by_str, Shot.updated_by_str AS Shot_updated_by_str, Shot.created_at AS Shot_created_at, Shot.updated_at AS Shot_updated_at, Shot.retired AS Shot_retired, Shot.sg AS Shot_sg, Shot.projectname AS Shot_projectname, Shot.seqname AS Shot_seqname, Shot.scenename AS Shot_scenename, Shot.shortname AS Shot_shortname, Shot.old_name AS Shot_old_name, Shot._color AS Shot__color, Shot.title AS Shot_title, Shot.description AS Shot_description, Shot.tagstr AS Shot_tagstr, Shot.status AS Shot_status, Shot.priority AS Shot_priority, Shot.time_of_day AS Shot_time_of_day, Shot.location AS Shot_location, Shot.int_ext AS Shot_int_ext, Shot.has_dialogue AS Shot_has_dialogue, Shot.cut_duration AS Shot_cut_duration, Shot.cut_in AS Shot_cut_in, Shot.cut_order AS Shot_cut_order, Shot.cut_out AS Shot_cut_out, Shot.edit_in AS Shot_edit_in, Shot.edit_out AS Shot_edit_out, Shot.fps AS Shot_fps, Shot.rotate AS Shot_rotate, Shot.audio AS Shot_audio,
##Shot.audio_offset AS Shot_audio_offset, Shot.path_root AS Shot_path_root, Shot._thumbnail AS Shot__thumbnail, Shot.sm_passes AS Shot_sm_passes, Shot.sm_notes AS Shot_sm_notes, Shot.sm_anim AS Shot_sm_anim, Shot.sm_set AS Shot_sm_set, Shot.sm_prop_anim AS Shot_sm_prop_anim, Shot.sm_prop_special AS Shot_sm_prop_special, Shot.sm_puppet AS Shot_sm_puppet, Shot.sm_puppet_count AS Shot_sm_puppet_count, Shot.sm_rig AS Shot_sm_rig, Shot.sm_camera AS Shot_sm_camera, Shot.sm_moco AS Shot_sm_moco, Shot.sm_vfx AS Shot_sm_vfx, Shot.sm_cheese AS Shot_sm_cheese, Shot.sm_mattepaint AS Shot_sm_mattepaint, Shot.vfx_chromakey AS Shot_vfx_chromakey, Shot.vfx_mattepainting AS Shot_vfx_mattepainting, Shot.vfx_setextension AS Shot_vfx_setextension, Shot.vfx_rigremoval AS Shot_vfx_rigremoval, Shot.vfx_cg AS Shot_vfx_cg, Shot.vfx_tracking AS Shot_vfx_tracking, Shot.vfx_roto AS Shot_vfx_roto, Shot.vfx_prep AS Shot_vfx_prep, Shot.vfx_comp AS Shot_vfx_comp, Shot.sm_match AS Shot_sm_match, Shot.sm_anm_cuts AS Shot_sm_anm_cuts,
##Shot.sm_anm_source AS Shot_sm_anm_source, Shot.sm_breakdown_status AS Shot_sm_breakdown_status, Shot.sched_unit AS Shot_sched_unit, Shot.sched_date AS Shot_sched_date, Shot.sched_anim AS Shot_sched_anim, Shot.sched_dop AS Shot_sched_dop, Shot.shoot_started AS Shot_shoot_started, Shot.shoot_finished AS Shot_shoot_finished, Shot.shoot_week AS Shot_shoot_week, Shot.comp_week AS Shot_comp_week, Shot.dialogue AS Shot_dialogue, Shot.dialogue_english AS Shot_dialogue_english, Shot.updated_by_id AS Shot_updated_by_id, Shot.created_by_id AS Shot_created_by_id, Shot.project_id AS Shot_project_id, Shot.shotgroup_id AS Shot_shotgroup_id, Shot.sequence_id AS Shot_sequence_id, Shot.scene_id AS Shot_scene_id, Take_1.id AS Take_1_id, Take_1.created_by_str AS Take_1_created_by_str, Take_1.updated_by_str AS Take_1_updated_by_str, Take_1.created_at AS Take_1_created_at, Take_1.updated_at AS Take_1_updated_at, Take_1.retired AS Take_1_retired, Take_1.sg AS Take_1_sg, Take_1.projectname AS Take_1_projectname,
##Take_1.code AS Take_1_code, Take_1.name AS Take_1_name, Take_1.description AS Take_1_description, Take_1.started AS Take_1_started, Take_1.finished AS Take_1_finished, Take_1.seqname AS Take_1_seqname, Take_1.shotname AS Take_1_shotname, Take_1.layer AS Take_1_layer, Take_1.takenum AS Take_1_takenum, Take_1.exposures AS Take_1_exposures, Take_1.image_quality AS Take_1_image_quality, Take_1.status AS Take_1_status, Take_1.length_full AS Take_1_length_full, Take_1.length_real AS Take_1_length_real, Take_1.length_xsheet AS Take_1_length_xsheet, Take_1.head AS Take_1_head, Take_1.tail AS Take_1_tail, Take_1.cut_in AS Take_1_cut_in, Take_1.cut_out AS Take_1_cut_out, Take_1.audio AS Take_1_audio, Take_1.audio_offset AS Take_1_audio_offset, Take_1.animator AS Take_1_animator, Take_1.lighting_camera AS Take_1_lighting_camera, Take_1.camera_assistant AS Take_1_camera_assistant, Take_1.camera AS Take_1_camera, Take_1.lens AS Take_1_lens, Take_1.iso AS Take_1_iso,
##Take_1.aperture AS Take_1_aperture, Take_1.shutter AS Take_1_shutter, Take_1.camera_motion AS Take_1_camera_motion, Take_1.aspect AS Take_1_aspect, Take_1.rotate AS Take_1_rotate, Take_1.comment AS Take_1_comment, Take_1.path_base AS Take_1_path_base, Take_1._thumbnail AS Take_1__thumbnail, Take_1.created AS Take_1_created, Take_1.local_shoot AS Take_1_local_shoot, Take_1.local_purged AS Take_1_local_purged, Take_1.moved AS Take_1_moved, Take_1.machine AS Take_1_machine, Take_1.updated_by_id AS Take_1_updated_by_id, Take_1.created_by_id AS Take_1_created_by_id, Take_1.project_id AS Take_1_project_id, Take_1.sequence_id AS Take_1_sequence_id, Version_1.id AS Version_1_id, Version_1.code AS Version_1_code, Version_1.created_by_str AS Version_1_created_by_str, Version_1.updated_by_str AS Version_1_updated_by_str, Version_1.created_at AS Version_1_created_at, Version_1.updated_at AS Version_1_updated_at, Version_1.retired AS Version_1_retired, Version_1.sg AS Version_1_sg, Version_1.projectname AS Version_1_projectname,
##Version_1.name AS Version_1_name, Version_1.step AS Version_1_step, Version_1.master AS Version_1_master, Version_1.layer AS Version_1_layer, Version_1.status AS Version_1_status, Version_1.current AS Version_1_current, Version_1.source_in AS Version_1_source_in, Version_1.source_out AS Version_1_source_out, Version_1.length AS Version_1_length, Version_1.rotate AS Version_1_rotate, Version_1.path_root AS Version_1_path_root, Version_1.path_base AS Version_1_path_base, Version_1._thumbnail AS Version_1__thumbnail, Version_1.path_thumbnail AS Version_1_path_thumbnail, Version_1.path_thumbnail_source AS Version_1_path_thumbnail_source, Version_1.audio AS Version_1_audio, Version_1.audio_offset AS Version_1_audio_offset, Version_1.oldest AS Version_1_oldest, Version_1.newest AS Version_1_newest, Version_1.days AS Version_1_days, Version_1.age_difference AS Version_1_age_difference, Version_1.size AS Version_1_size, Version_1.equal_length AS Version_1_equal_length,
##Version_1.overshoot AS Version_1_overshoot, Version_1.comment AS Version_1_comment, Version_1._filetypes AS Version_1__filetypes, Version_1._id_passes AS Version_1__id_passes, Version_1._render_passes AS Version_1__render_passes, Version_1._errors AS Version_1__errors, Version_1.missing_frameranges AS Version_1_missing_frameranges, Version_1.updated_by_id AS Version_1_updated_by_id, Version_1.created_by_id AS Version_1_created_by_id, Version_1.project_id AS Version_1_project_id, Version_1.shot_id AS Version_1_shot_id, Version_1.sequence_id AS Version_1_sequence_id, Version_1.take_id AS Version_1_take_id
##FROM Shot
##INNER JOIN Task ON Shot.id = Task.shot_id
##LEFT OUTER JOIN (x_Shot_Take AS x_Shot_Take_1
##INNER JOIN Take AS Take_1 ON Take_1.id = x_Shot_Take_1.Take_id) ON Shot.id = x_Shot_Take_1.Shot_id
##LEFT OUTER JOIN VERSION AS Version_1 ON Take_1.id = Version_1.take_id
##WHERE (Shot.retired != 1 OR Shot.retired IS NULL) AND Task.step = 'shoot' AND Task.status IN ('apr', 'hld', 'fin') AND Task.projectname = 'solan2' AND Task.link_type = 'Shot' GROUP BY Shot.id ORDER BY Shot.code
##"""
