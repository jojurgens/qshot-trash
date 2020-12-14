from __future__ import print_function as _pr
if __name__=='__main__':
	import os, sys, imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

from qshot import api
import qshot.api.slate as api_slate
from qshot.sql.model import Slate, Shot, Task, Take
import qshot.sql.events
import qshot.sql.helpers as sqh

DRY_RUN = 'dev' in __file__.lower()
DRY_RUN = False


def cleanup_shots(projectname):
	"""Update Shot.slatenames, Shot.slate_count"""
	qshot.sql.events.NO_EVENTS2 = True
	slates = Slate.find(Slate.projectname==projectname,
						joined_load=['shots'])
	shots = Shot.find(Shot.projectname==projectname, joinedload=['slates'], precommit=False)
	for s in shots:
		shotslates = sorted([sl for sl in s.slates
							 if sl.status not in ('omt', 'purge')], key=lambda x: x.code)
		slatenames = ' '.join([sl.code for sl in shotslates])

		if s.slatenames != slatenames:
			print("Update slatenames on shot %s: '%s' > '%s'" % (s.code, s.slatenames, slatenames))
			if not DRY_RUN:
				s.slatenames = slatenames
		if s.slate_count != len(shotslates):
			print("Update slate_count on shot %s: %s > %i" % (s.code, s.slate_count, len(shotslates)))
			if not DRY_RUN:
				s.slate_count = len(shotslates)
	if not DRY_RUN:
		Shot.commit()
	qshot.sql.events.NO_EVENTS2 = False

def disconnect_orphan_slates(projectname):
	slates = Slate.find(Slate.projectname==projectname,
						Slate.status.in_(['purge']),
						joined_load=['shots', 'assets', 'sequences'])
	for sl in slates:
		entities = sl.shots + sl.assets + sl.sequences
		if entities:
			print('%s - Remove entities: %s'
				  % (sl, ', '.join(['%s/%s(%s)' % (e.entity_type, e.code, e.id)
									for e in entities])))
			if sl.shots:
				api_slate.remove_entities(sl, sl.shots)
			else:
				sl.assets, sl.assetnames = [], ''
			sl.sequences, sl.seqnames, sl.seqcount = [], '', 0


def omit_orphan_slates(projectname):
	slates = Slate.find(Slate.projectname==projectname, joined_load=['shots'])
	Shot.find(Shot.projectname==projectname, joinedload=['slates'], precommit=False)

	omit, something_changed = [], False
	for slate in slates:
		if slate.status=='omt':
			continue
		if slate.name.startswith('q666'):
			continue
		if any([s.retired for s in slate.shots]):
			if not DRY_RUN:
				slate._API_UPDATE_SLATE = True
				print('Remove deleted shots %s from slate %s'
					  % (','.join([s.code for s in slate.shots if s.retired]),
						 slate.code))
				slate.shots = [s for s in slate.shots if not s.retired]
				del slate._API_UPDATE_SLATE

		if not slate.shots:
			print('Slate has no shots: %s' % slate.code)
			omit.append(slate)
		else:
			# Redundant...
			for s in slate.shots:
				slatenames = ' '.join([sl.code for sl in s.slates])
				if s.slatenames != slatenames:
					if not DRY_RUN:
						s.slatenames = slatenames
					print(s, slatenames)
					something_changed = True

		if slate.shots and all([s.retired for s in slate.shots]):
			print('Slate only has deleted shots: %s' % slate.code)
			omit.append(slate)

		if slate.shots and all([s.status=='omt' for s in slate.shots]):
			print('Slate only has omitted shots: %s - %s'
				  % (slate.code, ','.join([s.code for s in slate.shots])))
			omit.append(slate)

		# redundant...
		shots = [s for s in slate.shots if not s.retired]
		shotnames = [s.code for s in slate.shots if not s.retired]
		for col, value in [
			['name',        api_slate.get_name(shotnames)],
			['shortname',   api_slate.get_shortname(shotnames)],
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
		##if not DRY_RUN:
		##	print('-'*80)
		##	print('Press Enter to omit %i slate%s: %s'
		##		  % (len(omit), '' if len(omit)==1 else 's',
		##			 ', '.join([slate.code for slate in omit])))
		##	raw_input

		if DRY_RUN:
			print('DRY_RUN: Set omit on %s' % ', '.join([sl.code for sl in omit]))
		else:
			for sl in omit:
				sl.status='purg'
			Slate.commit()
			print('-'*80)
	else:
		print('Found no shots to omit')
		if something_changed:
			Slate.commit()

def sync_slate_takes(projectname):
	slates = Slate.find(Slate.projectname==projectname, joined_load=['takes'])
	for sl in slates:
		takes = [t for t in sl.takes if not t.retired]
		if sl.takecount != len(takes):
			print('Change takecount on %s from %s to %s' % (sl.code, sl.takecount, len(takes)))
			if not DRY_RUN:
				sl.takecount = len(takes)
				sl.takenames  = ','.join(sorted(set([t.code for t in sl.takes])))

	for sl in slates:
		takes = [t for t in sl.takes if not t.retired]
		if takes:
			for t in takes:
				for k in (
					'animator',
					'lighting_camera',
					'camera_assistant',
					'rotate',
					'camera',
					'lens',
					'aperture',
					'rotate'):
					if t[k] != sl[k]:
						if t[k]:
							print('%s - %s = %s > %s' % (t.code, k, t[k], sl[k]))
						t[k] = sl[k]

			def set_thumbnail(sl, take):
				if sl._thumbnail != take._thumbnail:
					try:
						if eval(sl._thumbnail) == eval(take._thumbnail):
							return
					except:
						pass
					print('Set thumbnail on %s' % sl.code)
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
								print('Set rotate on version %s' % v.code)
								if not DRY_RUN:
									v.rotate = t.rotate
	if not DRY_RUN:
		Slate.commit()
##
##def set_take_status(projectname):
##	slates = Slate.find(Slate.projectname==projectname,
##						Slate.take_count>0,
##						joined_load=['takes', 'shots'])
##

##def set_slate_dates(projectname, in_progress=False, ignore_task_status=True, **kwargs):
##	slates = Slate.find(Slate.projectname==projectname,
##						Slate.take_count>0,
##						joined_load=['takes', 'shots'])
##	#shots = get_shots(projectname, in_progress, ignore_task_status, **kwargs)
##	#shots.takes
##	#shots.fetch_tasks(step='shoot')
##	for slate in slates: # s = shots[0]
##		if not sl.takes:
##			continue
####		if s.tasks:
####			assert len(s.tasks)<2
##		start_times, finish_times = {}, {}
##		for t in sl.takes:
##			start_times[t.started] = t
##			finish_times[t.finished] = t
##		start_times  = sorted([dt for dt in start_times.keys() if dt])
##		finish_times = sorted([dt for dt in finish_times.keys() if dt])
##
##		if start_times:
##			s.setattr('shoot_started', start_times[0])
##			if s.shoot_week is None and any([t.status in ('Shoot Done','Denoised','ip') for t in s.takes]):
##				s.setattr('shoot_week', start_times[0].isocalendar()[1])
##		else:
##			s.setattr('shoot_started', None)
##			s.setattr('shoot_week', None)
##		if s.tasks:
##			if s.tasks[0].status in ('fin','apr') and finish_times:
##				s.setattr('shoot_finished', finish_times[-1])
##			else:
##				s.setattr('shoot_finished', None)
##
##	shots[0].commit()



def sync_slates_assets(projectname):
	slates = Slate.find(Slate.projectname==projectname,
						joined_load=['shots', 'assets'])
	shots = Shot.find(Shot.projectname=='kardemommeby',
					  joined_load=['assets'],
					  precommit=False)
	Slate._API_UPDATE_SLATE = True

	for slate in slates:
		api_slate.sync_shot_assets(slate, commit=False)
	del Slate._API_UPDATE_SLATE
	Slate.commit()

def set_name_and_count_columns(projectname):
	slates = Slate.find(Slate.projectname==projectname,
						joined_load=['sequences', 'shots', 'takes'])
	for slate in slates:
		api_slate._set_name_and_count_columns(slate, 'sequences', commit=False)
		api_slate._set_name_and_count_columns(slate, 'shots', commit=False)
		api_slate._set_name_and_count_columns(slate, 'takes', commit=False)
	Slate.commit()

def sync_shot_tags(projectname):
	slates = Slate.find(Slate.projectname==projectname,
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


def make_slates_for_new_shots(projectname):
	shotquery = Shot.query().filter(Shot.projectname==projectname,
									Shot.status != 'omt',
									~Shot.slates.any())
	#sqh.print_query(shotquery)
	shots = shotquery.all()

	slates = []
	for s in shots:
		if DRY_RUN:
			print('Create slate on %s' % s.code)
			slates.append(None)
		else:
			slate = api_slate.create_slate(s.project, s, status='new', commit=False)
			slates.append(slate)
			print('Create slate %s on %s' % (slate, s))
	if slates:
		print('Created %i new slates\n' % len(slates))
		if not DRY_RUN:
			Slate.commit()
	else:
		print('No new shots to make slates for')

def set_task_status(projectname):
	ignore_statuses = ['', 'omt', 'purge', 'rej', 'new']
	slates = Slate.find(Slate.projectname==projectname,
						Slate.status.notin_(ignore_statuses),
						joinedload=['shots'])
	shots = Shot.find(Shot.projectname==projectname,
					  Shot.status!='omt',
					  joinedload=['tasks'], precommit=False)
	create = []
	update = []
	for sl in slates:
		for s in sl.shots:
			tasks = [t for t in s.tasks if t.step=='shoot']
			if not tasks:
				print('Create shoot task on shot %s (%s/%s)' % (s.code, sl.status, sl.lighting_camera))
				if not DRY_RUN:
					task = api.create_task(s, 'shoot', sl.status, sl.lighting_camera, commit=False)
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
									# print("Change %s on task %s from '%s' to '%s'" % (taskcol, t.code, t[taskcol], sl[slatecol]))
									taskchanges.append('%s: %s > %s' % (taskcol, t[taskcol],  sl[slatecol]))
									update.append(t)
									if not DRY_RUN:
										t[taskcol] = sl[slatecol]
					if taskchanges:
						print('Update %s: Set %s' % (t.code, ', '.join(taskchanges)))

	if create:
		print('Created %i tasks' % len(create))
	if update:
		print('Updated %i tasks' % len(update))
	if not create and not update:
		print('All task statuses in sync')

	if not DRY_RUN:
		Task.commit()

def run(operation, projectname='kardemommeby'):
	if operation not in (
		'all', 'make_slates_for_new_shots', 'omit_orphan_slates',
		'sync_slate_takes', 'sync_slates_assets', 'set_task_status',
		'set_name_and_count_columns', 'disconnect_orphan_slates',
		'sync_shot_tags', 'cleanup_shots'):
		raise qshot.ArgumentError(operation)

	if operation=='disconnect_orphan_slates':
		disconnect_orphan_slates(projectname)
		return

	if operation in ('all', 'make_slates_for_new_shots'):
		make_slates_for_new_shots(projectname)

	if operation in ('all', 'omit_orphan_slates'):
		omit_orphan_slates(projectname)

	if operation in ('all', 'sync_slate_takes'):
		sync_slate_takes(projectname)

	if operation in ('all', 'sync_slates_assets'):
		sync_slates_assets(projectname)

	if operation in ('all', 'set_task_status'):
		set_task_status(projectname)

	if operation in ('all', 'set_name_and_count_columns'):
		set_name_and_count_columns(projectname)

	if operation in ('all', 'sync_shot_tags'):
		sync_shot_tags(projectname)

	if operation in ('all', 'cleanup_shots'):
		cleanup_shots(projectname)


if __name__=='__main__':
	from qshot import LoggedInUser
	LoggedInUser.set_user('qshot')

	if DRY_RUN:
		print('DRY_RUN - no changes will be saved')

	operation = sys.argv[1] if len(sys.argv)>1 else 'all'
	run(operation)