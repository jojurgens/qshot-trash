# -*- coding: utf-8 -*-
from __future__ import print_function
from six import viewkeys, viewvalues, viewitems

import time

if __name__=='__main__':
	import os, sys, imp;
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

from qshot.qsix import *
from qshot import api
import qshot.api.slate as api_slate
from qshot.sql.model import Slate, Shot, Task, Take, Note
import qshot.sql.events
import qshot.sql.helpers as sqh

DRY_RUN = False

def no_events(func):
	def wrap(*args, **kwargs):
		qshot.sql.events.NO_EVENTS2 = True
		return func(*args, **kwargs)
		qshot.sql.events.NO_EVENTS2 = False
	return wrap

@no_events
def cleanup_shots(project_id):
	"""Update Shot.slatenames, Shot.slate_count"""
	# FixMe: Is this redundant?
	slates = Slate.find(Slate.project_id==project_id,
						joined_load=['shots'])
	shots = Shot.find(Shot.project_id==project_id,
	                  joinedload=['slates'], precommit=False)
	for s in shots:
		api_slate._set_shot_slatenames_slatecount(s, dry_run=DRY_RUN, echo=True)
	if not DRY_RUN:
		Shot.commit()


def disconnect_orphan_slates(project_id):
	slates = Slate.find(Slate.project_id==project_id,
						Slate.status.in_(['purg', 'purge']),
						joined_load=['shots', 'assets', 'sequences', 'takes'])
	errors = []
	for sl in slates:
		if sl.takes:
			errors.append(sl)
			continue
		entities = sl.shots + sl.assets + sl.sequences
		if entities:
			print(u'%s - Remove entities: %s'
				  % (sl, ', '.join(['%s/%s(%s)' % (e.entity_type, e.code, e.id)
									for e in entities])))
			if sl.shots:
				api_slate.remove_entities(sl, sl.shots)
			else:
				sl.assets, sl.assetnames = [], ''
			sl.sequences, sl.seqnames, sl.seqcount = [], '', 0
	if errors:
		print(u'Purged slate w takes', errors)


def omit_orphan_slates(project_id):
	slates = Slate.find(Slate.project_id==project_id,
						Slate.status.notin_(['omt', 'purg', 'purge']),
						joined_load=['shots'])
	Shot.find(Shot.project_id==project_id, joinedload=['slates'], precommit=False)

	omit, something_changed = [], False
	for slate in slates:
		if slate.status=='omt':
			continue
		if slate.name.startswith('q666'):
			continue
		if any([s.retired for s in slate.shots]):
			print(u'Remove deleted shots %s from slate %s'
		          % (','.join([s.code for s in slate.shots if s.retired]),
		             slate.code))
			if not DRY_RUN:
				slate._API_UPDATE_SLATE = True
				slate.shots = [s for s in slate.shots if not s.retired]
				del slate._API_UPDATE_SLATE

		if not slate.shots:
			print(u'Slate has no shots: %s' % slate.code)
			omit.append(slate)
		#else:
		#	# Redundant...
		#	for s in slate.shots:
		#		slatenames = ' '.join(sorted([sl.code for sl in s.slates]))
		#		if s.slatenames != slatenames:
		#			if not DRY_RUN:
		#				s.slatenames = slatenames
		#			print(s, slatenames)
		#			something_changed = True

		if slate.shots and all([s.retired for s in slate.shots]):
			print(u'Slate only has deleted shots: %s' % slate.code)
			omit.append(slate)

		if slate.shots and all([s.status=='omt' for s in slate.shots]):
			print(u'Slate only has omitted shots: %s - %s'
				  % (slate.code, ','.join([s.code for s in slate.shots])))
			omit.append(slate)

		# redundant...
		shots = [s for s in slate.shots if not s.retired]
		shotnames = [s.code for s in slate.shots if not s.retired]
		for col, value in [
			['name',        api_slate._get_name(shotnames)],
			['shortname',   api_slate._get_shortname(shotnames)],
			['shotnames',   ','.join(sorted(set(shotnames)))],
			['time_of_day', ','.join(sorted(set([s.time_of_day for s in shots if s.time_of_day])))],
			['shotcount',   len(shots)]]:
			current_value = slate[col]
			if current_value != value:
				print("Update %s on '%s': '%s' > '%s'" % (col, slate.code, current_value, value))
				if not DRY_RUN:
					slate[col] = value
					something_changed = True

	if omit:
		if DRY_RUN:
			print(u'DRY_RUN: Set omit on %s' % ', '.join([sl.code for sl in omit]))
		else:
			for sl in omit:
				sl.status='purge'
			Slate.commit()
			print(u'-'*80)
	else:
		print(u'Found no shots to omit')
		if something_changed:
			Slate.commit()


@no_events
def fix_take_thumbnails(project_id):
	takes = Take.find(Take.project_id==project_id,
					  Take._thumbnail==None,
					  joined_load=['versions'])
	changed = []
	for t in takes:
		if not t.versions:
			pass
		elif len(t.versions)!=1:
			print(u'Not 1 version on %s' % t)
		else:
			if t.versions[0]._thumbnail and not DRY_RUN:
				t._thumbnail = t.versions[0]._thumbnail
				changed.append(t)
	if changed:
		print(u'Updated thumbnail on %i takes' % len(changed))
		Take.commit()


@no_events
def sync_slate_takes(project_id):
	slates = Slate.find(Slate.project_id==project_id,
						#Slate.code=='slate_0710',
						joined_load=['takes'])
	for sl in slates:
		takes = [t for t in sl.takes if not t.retired]
		if sl.takecount != len(takes):
			print(u'Change takecount on %s from %s to %s' % (sl.code, sl.takecount, len(takes)))
			if not DRY_RUN:
				sl.takecount = len(takes)
				sl.takenames  = ','.join(sorted(set([t.code for t in sl.takes])))

	rotate_thumbs = []
	for sl in slates:
		takes = [t for t in sl.takes if not t.retired]
		if takes:
			for t in takes:
				for k in (
					'animator',
					'lighting_camera',
					'camera_assistant',
					'camera',
					'lens',
					'aperture'):

					#if t[k] != sl[k]:
					# Only magically update the take if no value has been set on it
					if sl[k] and t[k] in ('', None):
						print(u'%s - %s = %s > %s' % (t.code, k, t[k], sl[k]))
						if not DRY_RUN:
							t[k] = sl[k]
			for t in takes:
				if sl.rotate and t.rotate!=180:
					print(u'%s - rotate = %s > %s' % (t.code, t[k], sl[k]))
					if not DRY_RUN:
						t.rotate = 180

			def set_thumbnail(sl, take):
				import qshot
				sl_thumb, tk_thumb = map(qshot.thumbnail.extract_thumbnail,
				                         (sl._thumbnail, take._thumbnail))
				if sl_thumb != tk_thumb:
					#try: # thumb-json-2021
					#	if qshot.thumbnail.extract_thumbnail(sl._thumbnail) \
					#	   == qshot.thumbnail.extract_thumbnail(take._thumbnail):
					#		return
					#except:
					#	pass
					print(u'Set thumbnail on %s' % sl.code)
					if not DRY_RUN:
						sl._thumbnail = take._thumbnail

			dummies = [t for t in takes if 'dummy' in t.code.lower() and t._thumbnail]
			if dummies:
				if sl._thumbnail != dummies[0]._thumbnail:
					set_thumbnail(sl, dummies[0])
			else:
				takes_w_thumb = [t for t in takes if 'black' not in t.code and t._thumbnail]
				if takes_w_thumb:
					set_thumbnail(sl, takes_w_thumb[0])

			for t in takes:
				if t.rotate:
					versions = [v for v in t.versions if v.step=='shoot']
					if versions:
						for v in versions:
							if v.rotate!=t.rotate:
								print(u'Set rotate on version %s' % v.code)
								if not DRY_RUN:
									v.rotate = t.rotate
									rotate_thumbs.append(v)
									break
	if not DRY_RUN:
		Slate.commit()
		if rotate_thumbs:
			import qshot.thumbnail
			qshot.thumbnail.refresh_thumbnails('Version', rotate_thumbs)


@no_events
def set_slate_dates(project_id, in_progress=False, ignore_task_status=True):
	slates = Slate.find(Slate.project_id==project_id,
						Slate.takecount>0,
						joined_load=['takes', 'shots'])

	for sl in slates: # s = shots[0]
		if not sl.takes:
			continue

		start_times, finish_times = {}, {}
		for t in sl.takes:
			start_times[t.started] = t
			finish_times[t.finished] = t
		start_times  = sorted([dt for dt in start_times if dt])
		finish_times = sorted([dt for dt in finish_times if dt])

		if start_times and sl.shoot_start != start_times[0]:
			print(u'    Set start date on %s to %s' % (sl.code, start_times[0]))
			if not DRY_RUN:
				sl.shoot_start = start_times[0]
		if finish_times and sl.shoot_end != finish_times[-1]:
			print(u'    Set finish date on %s to %s' % (sl.code, finish_times[-1]))
			if not DRY_RUN:
				sl.shoot_end = finish_times[-1]

	if not DRY_RUN:
		Slate.commit()


@no_events
def sync_slates_assets(project_id):
	slates = Slate.find(Slate.project_id==project_id,
						joined_load=['shots', 'assets'])
	shots = Shot.find(Shot.project_id==project_id,
					  joined_load=['assets'],
					  precommit=False)
	Slate._API_UPDATE_SLATE = True

	for slate in slates:
		api_slate._sync_shot_assets(slate, commit=False)
	del Slate._API_UPDATE_SLATE
	if not DRY_RUN:
		Slate.commit()

@no_events
def set_name_and_count_columns(project_id):
	tm = time.time()
	for column in ('assets', 'takes', 'sequences', ):
		slates = Slate.find(Slate.project_id==project_id,
							#Slate.status.not.in_('omt', 'purge'),
							joined_load=[column])
		for slate in slates:
			api_slate._set_name_and_count_columns(slate, column, commit=False)
		if not DRY_RUN:
			Slate.commit()
		print(u'    set_name_and_count_columns - {} in {:.2f} seconds'.format(column, time.time()-tm))


@no_events
def sync_shot_tags(project_id):
	slates = Slate.find(Slate.project_id==project_id,
						joined_load=['shots'])
	for sl in slates:
		tags = '#'.join([s.tagstr for s in sl.shots if s.tagstr])
		tagstr = '#'.join(sorted(set(tags.split('#'))))
		if sl.shot_tags != tagstr:
			print("Set shot_tags on %s> '%s' > '%s'" % (sl.code, sl.shot_tags, tagstr))
			if not DRY_RUN:
				sl.shot_tags = tagstr
	if not DRY_RUN:
		Slate.commit()


def make_slates_for_new_shots(project_id): # deprecated
	shotquery = Shot.query().filter(Shot.project_id==project_id,
									Shot.status != 'omt',
									~Shot.slates.any())
	#sqh.print_query(shotquery)
	shots = shotquery.all()

	slates = []
	for s in shots:
		if DRY_RUN:
			print(u'Create slate on %s' % s.code)
			slates.append(None)
		else:
			slate = api_slate.create_slate(s.project, s, status='wtg',
			                               naming=2, commit=False)
			slates.append(slate)
			print(u'Create slate %s on %s' % (slate, s))
	if slates:
		print(u'Created %i new slates\n' % len(slates))
		if not DRY_RUN:
			Slate.commit()
	else:
		print(u'No new shots to make slates for')


def set_take_status(project_id):
	slates = Slate.find(Slate.project_id==project_id,
						Slate.status == 'apr',
						joinedload=['takes'])

	for sl in slates:
		for t in sl.takes:
			if t.status=='ip':
				print(u'%s - %s (%s)' % (sl.code, t.code, t.status))
				if not DRY_RUN:
					t.status = 'apr'
	if not DRY_RUN:
		Take.commit()


def set_task_status(project_id):
	ignore_statuses = ['', 'omt', 'purg', 'purge', 'rej', 'new']
	tm = time.time()
	slates = Slate.find(Slate.project_id==project_id,
						Slate.status.notin_(ignore_statuses),
						joinedload=['shots'])
	print(u'  * set_task_status: Found slates in {:.1f}'.format(time.time()-tm))

	tm = time.time()
	shots = Shot.find(Shot.project_id==project_id,
					  Shot.status!='omt',
					  joinedload=['tasks'], precommit=False)
	print(u'  * set_task_status: Found shots/tasks in {:.1f}'.format(time.time()-tm))

	# FixMe: Optimize by only finding tasks, the have a dict keyed by shot_id
	##tm = time.time()
	##tasks = Task.find(Task.project_id==project_id,
	##                  Task.step=='shoot',
	##                  precommit=False)
	##print(u'  * set_task_status: Found {} tasks only in {:.1f}'
	##      .format(len(tasks), time.time()-tm))

	create = []
	update = []
	for sl in slates:
		if len(sl.shots)>1:
			qshot._BREAKPOINT
		for s in sl.shots:
			tasks = [t for t in s.tasks if t.step=='shoot']
			if not tasks:
				print(u'Create shoot task on shot %s (%s/%s)' % (s.code, sl.status, sl.lighting_camera))
				if not DRY_RUN:
					task = api._create_task(s, 'shoot', sl.status, sl.lighting_camera, commit=False)
					create.append(task)
				else:
					create.append(s)
			else:
				for t in tasks:
					taskchanges = []
					for slatecol, taskcol in [('status', 'status'),
											  ('lighting_camera', 'usernames')]:
						if sl['status'] not in ignore_statuses:
							if sl[slatecol] != t[taskcol]:
								if t not in update:
									print("Change %s on task %s from '%s' to '%s' (slate %s)"
									      % (taskcol, t.code, t[taskcol], sl[slatecol], sl.code))
									taskchanges.append('%s: %s > %s' % (taskcol, t[taskcol],  sl[slatecol]))
									update.append(t)
									if not DRY_RUN:
										t[taskcol] = sl[slatecol]
					if taskchanges:
						print(u'Update %s: Set %s' % (t.code, ', '.join(taskchanges)))

	if create:
		print(u'Created %i tasks' % len(create))
	if update:
		print(u'Updated %i tasks' % len(update))
	if not create and not update:
		print(u'All task statuses in sync')

	if not DRY_RUN:
		Task.commit()


def set_shot_takes(project_id):
	slates = Slate.find(Slate.shotcount>1,
	                    Slate.project_id==project_id,
	                    joined_load=['shots', 'takes'])
	for sl in slates:
		if 'q666' in sl.code:
			continue
		for s in sl.shots:
			if sorted(sl.takes)!=sorted(s.takes):
				print(u'{slate} > {shot}\n\tAssign {takecount} takes:\n\t{takes}'
					  .format(slate=sl.code,
					          shot=s.code,
					          takecount=len(sl.takes),
					          takes = '\n\t'.join([t.code for t in sl.takes])))
				#else:#	print(u'Has takes: %s' % s.code)
				if s.takes:
					print('SHOT ALREADY HAS TAKES: %s' % [t.code for t in s.takes])
				elif not DRY_RUN:
					s.takes = sl.takes
	if not DRY_RUN:
		Slate.commit()

@no_events
def set_take_slatename_and_status(project_id):
	slates = Slate.find(Slate.takecount>0,
	                    Slate.project_id==project_id,
	                    joined_load=['takes'])
	for sl in slates:
		for t in sl.takes:
			for take_key, slate_key in (('slatename', 'code'),
			                            ('slate_status', 'status')):
				if t[take_key] != sl[slate_key]:
					print('%s.%s = %s' % (t, take_key, sl[slate_key]))
					if not DRY_RUN:
						t[take_key] = sl[slate_key]
	if not DRY_RUN:
		Slate.commit()
"""
def __shotgroups_to_slates(project_id):
	shotgroups = m.Shotgroup.find(m.Shotgroup.project_id==project_id,
								  joinedload=['shots'])
	slates = []
	for i, gr in enumerate(shotgroups):
		shots = [s for s in gr.shots if not s.retired]
		if shots:
			print(u'%s (%i shots)' % (gr, len(shots)))
			slate = sl.create_slate(project=gr.project,
									shots=shots,
									shotgroup=gr,
									commit=False)
			slates.append(slate)
	slates[0].commit()

def __shots_to_slates(project_id):
	shots = m.Shot.find(m.Shot.project_id==project_id,
						joinedload=['sequence', 'takes', 'assets'])
	slates = []
	for i, s in enumerate(shots)e:
		if not s.shotgroup_id:
			if i % 100 == 0:
				print(s)
			slate = sl.create_slate(project=s.project,
									shots=[s],
									commit=False)
			slates.append(slate)
	slates[0].commit()
"""

def sync_slate_shot_notes(project_id):
	notes = Note.find(Note.project_id==project_id,
	                  Note.slates.any(),
	                  joined_load='shots')
	print('Found %i notes')
	notes = sorted(notes, key=lambda n: n.slates[0].code)
	for n in notes:
		if not n.subject.startswith('Imported take into') or n.subject=='Rejected: Missing Lens Data':
			if not n.shots:
				print(n.slates[0].code, [s.code for s in n.slates[0].shots], n.subject, '----', n.content)
				#print('No shots: %s' % n)
				#if n.subject in ('test', 'zxdvas'):
				#	n
				if not DRY_RUN:
					n.step = 'shoot'
					n.shots = n.slates[0].shots
	if not DRY_RUN:
		n.commit()

def run(operation, project_id=1008):
	timing = []
	total_time = time.time()
	def _run_command(name):
		func = globals()[name]
		print(u'\nRun %s' % name)
		tm = time.time()
 		func(project_id)
		timing.append((time.time()-tm, name))
		print(u'Ran {} in {:.2f} seconds'.format(name, timing[-1][0], name))

	if operation not in (
		'all', 'omit_orphan_slates', 'set_shot_takes', 'make_slates_for_new_shots',
		'sync_slate_takes', 'sync_slates_assets', 'set_task_status', 'rename_slates',
		'set_name_and_count_columns', 'disconnect_orphan_slates', 'fix_take_thumbnails',
		'sync_shot_tags', 'cleanup_shots', 'set_take_status', 'set_slate_dates',
	    'sync_slate_shot_notes'):
			raise qshot.ArgumentError('Unknown operation: '+operation)

	if operation=='rename_slates':
		_run_command('rename_slates', rename_slates)
		return

	if operation=='disconnect_orphan_slates':
		_run_command('disconnect_orphan_slates')
		return

	if operation in ('make_slates_for_new_shots'):
		_run_command('make_slates_for_new_shots')

	if operation in ('all', 'omit_orphan_slates'):
		_run_command('omit_orphan_slates')

	if operation in ('all', 'fix_take_thumbnails'):
		_run_command('fix_take_thumbnails')

	if operation in ('all', 'sync_slate_takes'):
		_run_command('sync_slate_takes')

	if operation in ('all', 'sync_slates_assets'):
		_run_command('sync_slates_assets')
	# disabled after shoot done
	##if operation in ('all', 'set_task_status'):
	##	_run_command('set_task_status')

	if operation in ('all', 'set_take_status'):
		_run_command('set_take_status')

	if operation in ('all', 'set_name_and_count_columns'):
		_run_command('set_name_and_count_columns')

	if operation in ('all', 'set_shot_takes'):
		_run_command('set_shot_takes')

	if operation in ('all', 'sync_shot_tags'):
		_run_command('sync_shot_tags')

	if operation in ('all', 'set_slate_dates'):
		_run_command('set_slate_dates')

	if operation in ('all', 'cleanup_shots'):
		_run_command('cleanup_shots')

	if operation in ('all', 'set_take_slatename_and_status'):
		_run_command('set_take_slatename_and_status')

	if operation in ('all', 'sync_slate_shot_notes'):
		_run_command('sync_slate_shot_notes')

	if operation in ('all', ''):
		timing.sort()
		timing.reverse()
		for tm, name in timing:
			print(u'{:.1f}: {}'.format(tm, name))
		print(u'Ran all in %i seconds' % (time.time()-total_time))


if __name__=='__main__':
	from qshot import LoggedInUser
	LoggedInUser.set_user('qshot')

	if DRY_RUN:
		print(u'DRY_RUN - no changes will be saved')

	if len(sys.argv)==1:
		while 1:
			run('all')
			print(u'Sleep 10 minutes')
			time.sleep(600)
	else:
		operation = sys.argv[1] if len(sys.argv)>1 else 'all'
		run(operation)
		#Set thumbnail on teste37363s

"""
Run set_shot_takes
q666-0_s003-0 > q666.0_s003.0
	Assign 4 takes:
	q666-0_s003-0_Beauty-t1
	q666-0_s003-0_Black-t1
	q666-0_s003-0_BlueScreen-t1
	q666-0_s003-0_DummyRef-t1
slate_1404 > q666.0_s003.0
	Assign 11 takes:
	angeltestslate_Beauty-t1
	slate_1404_Beauty-t1
	slate_1404_sm03test-t1
	slate_1404_Shadow-t1
	slate_1404_sm03test-t2
	slate_1404_import_take_test-t1
	slate_1404_Ugly-t1
	slate_1404_import_take_test-t3
	slate_1404_import_take_test-t4
	slate_1404_import_take_test_b-t1
	slate_1404_importTest-t1
"""

"""
Run set_shot_takes
q018-0_s015-0 > q018.0_s011.0
	Assign 3 takes:
	q018-0_s015-0_DummyRef-t1
	q018-0_s015-0_Beauty-t1
	q018-0_s015-0_Track-t1
SHOT ALREADY HAS TAKES: [u'q018-0_s010-5_DummyRef-t1', u'q018-0_s010-5_Beauty-t1']
q024-0_s015-0 > q040.0_s001.0
	Assign 5 takes:
	q024-0_s015-0_Beauty-t1
	q024-0_s015-0_DummyRef-t1
	q024-0_s015-0_Shadow-t1
	q024-0_s015-0_Soltest-t1
	q024-0_s015-0_Beauty-t2
q027-0_s010-5 > q027.0_s006.0
	Assign 3 takes:
	q027-0_s010-5_Beauty-t1
	q027-0_s010-5_DummyRef-t1
	q027-0_s010-5_Track-t1
q031-0_s005-0 > q046.0_s003.0
	Assign 6 takes:
	q031-0_s005-0_Beauty-t1
	q031-0_s005-0_DummyRef-t1
	q031-0_s005-0_VFXLight-t1
	q031-0_s005-0_Beauty-t2
	q031-0_s005-0_LightRef-t1
	q031-0_s005-0_track-t1
q037-0_s001-0 > q047.0_s009.0
	Assign 4 takes:
	q037-0_s001-0_Beauty-t1
	q037-0_s001-0_DummyRef-t1
	q037-0_s001-0_Track-t1
	q037-0_s001-0_LightRef-t1
SHOT ALREADY HAS TAKES: [u'q037-0_s001-0_LightRef-t1']
q042-0_s006-0 > q042.0_s010.0
	Assign 2 takes:
	q042-0_s006-0_Beauty-t1
	q042-0_s006-0_DummyRef-t1
q042-0_s006-0 > q042.0_s008.0
	Assign 2 takes:
	q042-0_s006-0_Beauty-t1
	q042-0_s006-0_DummyRef-t1
q042-0_s013-0 > q042.0_s022.0
	Assign 2 takes:
	q042-0_s013-0_Beauty-t1
	q042-0_s013-0_DummyRef-t1
q042-0_s013-0 > q042.0_s017.0
	Assign 2 takes:
	q042-0_s013-0_Beauty-t1
	q042-0_s013-0_DummyRef-t1
q042-0_s013-0 > q042.0_s015.0
	Assign 2 takes:
	q042-0_s013-0_Beauty-t1
	q042-0_s013-0_DummyRef-t1
q042-0_s013-0 > q042.0_s024.0
	Assign 2 takes:
	q042-0_s013-0_Beauty-t1
	q042-0_s013-0_DummyRef-t1
q042-0_s026-0 > q042.0_s030.0
	Assign 2 takes:
	q042-0_s026-0_Beauty-t1
	q042-0_s026-0_DummyRef-t1
q042-0_s026-0 > q042.0_s028.0
	Assign 2 takes:
	q042-0_s026-0_Beauty-t1
	q042-0_s026-0_DummyRef-t1
q042-0_s026-0 > q042.0_s032.0
	Assign 2 takes:
	q042-0_s026-0_Beauty-t1
	q042-0_s026-0_DummyRef-t1
q042-0_s036-0 > q042.0_s038.0
	Assign 2 takes:
	q042-0_s036-0_Beauty-t1
	q042-0_s036-0_DummyRef-t1
q042-0_s048-5 > q042.0_s050.0
	Assign 3 takes:
	q042-0_s048-5_Beauty-t1
	q042-0_s048-5_DummyRef-t1
	q042-0_s048-5_Track-t1
q042-0_s051-0 > q042.0_s049.0
	Assign 2 takes:
	q042-0_s051-0_Beauty-t1
	q042-0_s051-0_DummyRef-t1
q044-0_s001-0 > q044.0_s003.0
	Assign 3 takes:
	q044-0_s001-0_Beauty-t1
	q044-0_s001-0_DummyRef-t1
	q044-0_s001-0_LightRef-t1
q044-0_s004-0 > q044.0_s022.0
	Assign 4 takes:
	q044-0_s004-0_Beauty-t1
	q044-0_s004-0_DummyRef-t1
	q044-0_s004-0_Track-t1
	q044-0_s004-0_LightRef-t1
q044-0_s006-0 > q044.0_s008.0
	Assign 2 takes:
	q044-0_s006-0_Beauty-t1
	q044-0_s006-0_DummyRef-t1
q044-0_s006-0 > q044.0_s010.0
	Assign 2 takes:
	q044-0_s006-0_Beauty-t1
	q044-0_s006-0_DummyRef-t1
q044-0_s006-0 > q044.0_s012.0
	Assign 2 takes:
	q044-0_s006-0_Beauty-t1
	q044-0_s006-0_DummyRef-t1
q044-0_s006-0 > q044.0_s018.0
	Assign 2 takes:
	q044-0_s006-0_Beauty-t1
	q044-0_s006-0_DummyRef-t1
q044-0_s006-0 > q044.0_s019.5
	Assign 2 takes:
	q044-0_s006-0_Beauty-t1
	q044-0_s006-0_DummyRef-t1
q046-0_s001-5 > q031.0_s002.0
	Assign 4 takes:
	q046-0_s001-5_Beauty-t1
	q046-0_s001-5_DummyRef-t1
	q046-0_s001-5_Beauty-t2
	q046-0_s001-5_LightRef-t1
q053-0_s002-0 > q053.0_s002.7
	Assign 2 takes:
	q053-0_s002-0_Beauty-t1
	q053-0_s002-0_DummyRef-t1
q053-0_s002-3 > q053.0_s003.0
	Assign 3 takes:
	q053-0_s002-3_Beauty-t1
	q053-0_s002-3_DummyRef-t1
	q053-0_s002-3_track-t1
q054-0_s001-0 > q054.0_s009.0
	Assign 2 takes:
	q054-0_s001-0_Beauty-t1
	q054-0_s001-0_DummyRef-t1
q054-0_s016-0b > q054.0_s016.0
	Assign 2 takes:
	q054-0_s016-0b_Beauty-t1
	q054-0_s016-0b_DummyRef-t1
SHOT ALREADY HAS TAKES: [u'q054-0_s016-0_Beauty-t1', u'q054-0_s016-0_DummyRef-t1', u'q054-0_s016-0_LightRef-t1', u'q054-0_s016-0b_Beauty-t1', u'q054-0_s016-0b_DummyRef-t1']
q054-0_s016-0b > q054.0_s002.0
	Assign 2 takes:
	q054-0_s016-0b_Beauty-t1
	q054-0_s016-0b_DummyRef-t1
SHOT ALREADY HAS TAKES: [u'q054-0_s002-0_Beauty-t1', u'q054-0_s002-0_DummyRef-t1']
q055-0_s002-0 > q070.0_s002.0
	Assign 2 takes:
	q055-0_s002-0_Beauty-t1
	q055-0_s002-0_DummyRef-t1
q055-0_s002-0 > q069.0_s001.0
	Assign 2 takes:
	q055-0_s002-0_Beauty-t1
	q055-0_s002-0_DummyRef-t1
q068-0_s003-3 > q068.0_s002.7
	Assign 3 takes:
	q068-0_s003-3_Beauty-t1
	q068-0_s003-3_DummyRef-t1
	q068-0_s003-3_LightRef-t1
q069-0_s004-0 > q069.0_s003.3
	Assign 3 takes:
	q069-0_s004-0_Beauty-t1
	q069-0_s004-0_DummyRef-t1
	q069-0_s004-0_LightRef-t1
q069-0_s004-0 > q069.0_s001.8
	Assign 3 takes:
	q069-0_s004-0_Beauty-t1
	q069-0_s004-0_DummyRef-t1
	q069-0_s004-0_LightRef-t1
q069-0_s005-0 > q069.0_s002.0
	Assign 4 takes:
	q069-0_s005-0_Beauty-t1
	q069-0_s005-0_DummyRef-t1
	q069-0_s005-0_Track-t1
	q069-0_s005-0_LightRef-t1
SHOT ALREADY HAS TAKES: [u'q069-0_s005-0_Track-t1', u'q069-0_s005-0_LightRef-t1']
q071-0_s002-0 > q071.0_s004.0
	Assign 2 takes:
	q071-0_s002-0_Beauty-t1
	q071-0_s002-0_DummyRef-t1
q071-0_s002-0 > q071.0_s006.0
	Assign 2 takes:
	q071-0_s002-0_Beauty-t1
	q071-0_s002-0_DummyRef-t1
q071-0_s010-0 > q071.0_s012.0
	Assign 2 takes:
	q071-0_s010-0_Beauty-t1
	q071-0_s010-0_DummyRef-t1
q072-0_s008-0 > q072.0_s014.0
	Assign 3 takes:
	q072-0_s008-0_DummyRef-t1
	q072-0_s008-0_Beauty-t1
	q072-0_s008-0_Track-t1
q072-0_s008-0 > q072.0_s010.0
	Assign 3 takes:
	q072-0_s008-0_DummyRef-t1
	q072-0_s008-0_Beauty-t1
	q072-0_s008-0_Track-t1
q072-0_s018-0 > q072.0_s020.0
	Assign 2 takes:
	q072-0_s018-0_DummyRef-t1
	q072-0_s018-0_Beauty-t1
q072-0_s018-0 > q072.0_s020.5
	Assign 2 takes:
	q072-0_s018-0_DummyRef-t1
	q072-0_s018-0_Beauty-t1
q072-0_s019-0 > q072.0_s020.3
	Assign 3 takes:
	q072-0_s019-0_DummyRef-t1
	q072-0_s019-0_Beauty-t1
	q072-0_s019-0_Track-t1
q073-0_s006-0 > q073.0_s012.0
	Assign 4 takes:
	q073-0_s006-0_Track-t1
	q073-0_s006-0_LightRef-t1
	q073-0_s006-0_DummyRef-t1
	q073-0_s006-0_Beauty-t1
SHOT ALREADY HAS TAKES: [u'q073-0_s012-0_Beauty-t1', u'q073-0_s012-0_DummyRef-t1']
q074-0_s020-7 > q074.0_s025.0
	Assign 4 takes:
	q074-0_s020-7_Beauty-t1
	q074-0_s020-7_DummyRef-t1
	q074-0_s020-7_LightRef-t1
	q074-0_s020-7_Track-t1
q076-0_s005-3 > q076.0_s005.6
	Assign 2 takes:
	q076-0_s005-3_DummyRef-t1
	q076-0_s005-3_Beauty-t1
q076-0_s005-4 > q076.0_s005.7
	Assign 2 takes:
	q076-0_s005-4_DummyRef-t1
	q076-0_s005-4_Beauty-t1
q076-0_s008-0 > q076.0_s008.5
	Assign 4 takes:
	q076-0_s008-0_Beauty-t1
	q076-0_s008-0_DummyRef-t1
	q076-0_s008-0_LightRef-t1
	q076-0_s008-0_Track-t1
q077-0_s000-6 > q077.0_s003.0
	Assign 2 takes:
	q077-0_s000-6_Beauty-t1
	q077-0_s000-6_DummyRef-t1
q077-0_s000-8 > q077.0_s001.6
	Assign 3 takes:
	q077-0_s000-8_Beauty-t1
	q077-0_s000-8_DummyRef-t1
	q077-0_s000-8_Track-t1
q077-0_s000-8 > q077.0_s001.3
	Assign 3 takes:
	q077-0_s000-8_Beauty-t1
	q077-0_s000-8_DummyRef-t1
	q077-0_s000-8_Track-t1
q077-0_s001-0 > q077.0_s001.4
	Assign 4 takes:
	q077-0_s001-0_Beauty-t1
	q077-0_s001-0_DummyRef-t1
	q077-0_s001-0_LightRef-t1
	q077-0_s001-0_Track-t1
q077-0_s004-0 > q075.0_s002.0
	Assign 4 takes:
	q077-0_s004-0_Beauty-t1
	q077-0_s004-0_DummyRef-t1
	q077-0_s004-0_FXLight-t1
	q077-0_s004-0_VFXFireLight-t1
q078-0_s005-0 > q079.0_s002.0
	Assign 2 takes:
	q078-0_s005-0_DummyRef-t1
	q078-0_s005-0_Beauty-t1
q078-0_s005-3 > q074.0_s014.7
	Assign 2 takes:
	q078-0_s005-3_Beauty-t1
	q078-0_s005-3_DummyRef-t1
q078-0_s006-0 > q078.0_s009.0
	Assign 2 takes:
	q078-0_s006-0_DummyRef-t1
	q078-0_s006-0_Beauty-t1
q079-0_s001-0 > q078.0_s008.8
	Assign 2 takes:
	q079-0_s001-0_DummyRef-t1
	q079-0_s001-0_Beauty-t1
q079-0_s008-2 > q079.0_s014.5
	Assign 3 takes:
	q079-0_s008-2_Beauty-t1
	q079-0_s008-2_DummyRef-t1
	q079-0_s008-2_LightRef-t1
q079-0_s009-2 > q079.0_s012.0
	Assign 2 takes:
	q079-0_s009-2_DummyRef-t1
	q079-0_s009-2_Beauty-t1
SHOT ALREADY HAS TAKES: [u'q079-0_s012-0_Beauty-t1', u'q079-0_s012-0_DummyRef-t1']
q079-0_s009-3 > q079.0_s013.9
	Assign 2 takes:
	q079-0_s009-3_DummyRef-t1
	q079-0_s009-3_Beauty-t1
SHOT ALREADY HAS TAKES: [u'q079-0_s013-9_Beauty-t1', u'q079-0_s013-9_DummyRef-t1']
q079-0_s009-4 > q079.0_s014.0
	Assign 2 takes:
	q079-0_s009-4_DummyRef-t1
	q079-0_s009-4_Beauty-t1
q079-0_s009-8 > q079.0_s012.7
	Assign 2 takes:
	q079-0_s009-8_DummyRef-t1
	q079-0_s009-8_Beauty-t1
q079-0_s009-8 > q079.0_s014.7
	Assign 2 takes:
	q079-0_s009-8_DummyRef-t1
	q079-0_s009-8_Beauty-t1
q079-0_s011-0 > q079.0_s007.0
	Assign 2 takes:
	q079-0_s011-0_Beauty-t1
	q079-0_s011-0_DummyRef-t1
q079-0_s011-0 > q079.0_s013.5
	Assign 2 takes:
	q079-0_s011-0_Beauty-t1
	q079-0_s011-0_DummyRef-t1
q079-0_s012-0 > q079.0_s009.2
	Assign 2 takes:
	q079-0_s012-0_Beauty-t1
	q079-0_s012-0_DummyRef-t1
SHOT ALREADY HAS TAKES: [u'q079-0_s009-2_DummyRef-t1', u'q079-0_s009-2_Beauty-t1']
q080-0_s002-3 > q080.0_s004.0
	Assign 3 takes:
	q080-0_s002-3_Beauty-t1
	q080-0_s002-3_DummyRef-t1
	q080-0_s002-3_LightRef-t1
q080-0_s006-0 > q079.0_s008.3
	Assign 5 takes:
	q080-0_s006-0_DummyRef-t1
	q080-0_s006-0_Beauty-t1
	q080-0_s006-0_Shadow-t1
	q080-0_s006-0_LightRef-t1
	q080-0_s006-0_BlueScreen-t1
SHOT ALREADY HAS TAKES: [u'q079-0_s008-3_DummyRef-t1', u'q079-0_s008-3_Beauty-t1', u'q079-0_s008-3_Beauty-t2', u'q079-0_s008-3_DummyRef-t2']
q080-0_s006-0 > q079.0_s009.7
	Assign 5 takes:
	q080-0_s006-0_DummyRef-t1
	q080-0_s006-0_Beauty-t1
	q080-0_s006-0_Shadow-t1
	q080-0_s006-0_LightRef-t1
	q080-0_s006-0_BlueScreen-t1
q080-0_s006-0 > q079.0_s013.7
	Assign 5 takes:
	q080-0_s006-0_DummyRef-t1
	q080-0_s006-0_Beauty-t1
	q080-0_s006-0_Shadow-t1
	q080-0_s006-0_LightRef-t1
	q080-0_s006-0_BlueScreen-t1
q080-0_s011-0 > q080.0_s011.7
	Assign 2 takes:
	q080-0_s011-0_DummyRef-t1
	q080-0_s011-0_Beauty-t1
q080-0_s011-0 > q080.0_s013.0
	Assign 2 takes:
	q080-0_s011-0_DummyRef-t1
	q080-0_s011-0_Beauty-t1
q080-0_s017-0b > q080.0_s020.0
	Assign 3 takes:
	q080-0_s017-0b_DummyRef-t1
	q080-0_s017-0b_Beauty-t1
	q080-0_s017-0b_Track-t1
q080-0_s017-0b > q080.0_s018.0
	Assign 3 takes:
	q080-0_s017-0b_DummyRef-t1
	q080-0_s017-0b_Beauty-t1
	q080-0_s017-0b_Track-t1
q080-0_s017-0b > q080.0_s022.0
	Assign 3 takes:
	q080-0_s017-0b_DummyRef-t1
	q080-0_s017-0b_Beauty-t1
	q080-0_s017-0b_Track-t1
q080-0_s017-5 > q080.0_s019.0
	Assign 2 takes:
	q080-0_s017-5_Beauty-t1
	q080-0_s017-5_DummyRef-t1
SHOT ALREADY HAS TAKES: [u'q080-0_s019-0_DummyRef-t1', u'q080-0_s019-0_Beauty-t1']
q083-0_s001-5 > q083.0_s004.0
	Assign 5 takes:
	q083-0_s001-5_Shadow-t1
	q083-0_s001-5_DummyRef-t1
	q083-0_s001-5_Beauty-t1
	q083-0_s001-5_BlueScreen-t1
	q083-0_s001-5_LightRef-t1
q083-0_s008-0 > q083.0_s012.0
	Assign 3 takes:
	q083-0_s008-0_Beauty-t1
	q083-0_s008-0_DummyRef-t1
	q083-0_s008-0_Shadow-t1
q083-0_s010-0 > q083.0_s013.5
	Assign 3 takes:
	q083-0_s010-0_DummyRef-t1
	q083-0_s010-0_Beauty-t1
	q083-0_s010-0_LightRef-t1
q083-0_s014-0 > q083.0_s016.0
	Assign 3 takes:
	q083-0_s014-0_DummyRef-t1
	q083-0_s014-0_Beauty-t1
	q083-0_s014-0_LightRef-t1
q086-0_s003-5 > q086.0_s004.0
	Assign 2 takes:
	q086-0_s003-5_DummyRef-t1
	q086-0_s003-5_Beauty-t1
q089-0_s005-0 > q089.0_s007.0
	Assign 2 takes:
	q089-0_s005-0_DummyRef-t1
	q089-0_s005-0_Beauty-t1
q089-0_s010-0 > q089.0_s001.5
	Assign 7 takes:
	q089-0_s010-0_Track-t1
	q089-0_s010-0_LightRef-t1
	q089-0_s010-0_DummyRef-t1
	q089-0_s010-0_Beauty-t1
	q089-0_s010-0_Shadow-t1
	q089-0_s010-0_Beauty-t2
	q089-0_s010-0_BlueScreen-t1
q089-0_s010-0 > q089.0_s010.0
	Assign 7 takes:
	q089-0_s010-0_Track-t1
	q089-0_s010-0_LightRef-t1
	q089-0_s010-0_DummyRef-t1
	q089-0_s010-0_Beauty-t1
	q089-0_s010-0_Shadow-t1
	q089-0_s010-0_Beauty-t2
	q089-0_s010-0_BlueScreen-t1
SHOT ALREADY HAS TAKES: [u'q089-0_s010-0_Track-t1', u'q089-0_s010-0_LightRef-t1', u'q089-0_s010-0_DummyRef-t1', u'q089-0_s010-0_Beauty-t1', u'q089-0_s010-0_Shadow-t1', u'q089-0_s010-0_Beauty-t2', u'q089-0_s010-0_BlueScreen-t1', u'q089-0_s010-0-daylight_LightRef-t1', u'q089-0_s010-0-daylight_DummyRef-t1', u'q089-0_s010-0-daylight_Beauty-t1', u'q089-0_s010-0-daylight_Track-t1']
q092-0_s003-0 > q092.0_s037.0
	Assign 2 takes:
	q092-0_s003-0_DummyRef-t1
	q092-0_s003-0_Beauty-t1
slate_0190 > q016.0_s002.0
	Assign 2 takes:
	slate_0190_DummyRef-t1
	slate_0190_Beauty-t1
SHOT ALREADY HAS TAKES: [u'slate_0187_DummyRef-t1', u'slate_0187_Beauty-t1', u'slate_0187_Track-t1']
Ran set_shot_takes in 6.73 seconds

"""