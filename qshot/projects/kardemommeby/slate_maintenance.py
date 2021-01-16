from __future__ import print_function as _print_fucntion
import time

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

def no_events(func):
	def wrap(*args, **kwargs):
		qshot.sql.events.NO_EVENTS2 = True
		return func(*args, **kwargs)
		qshot.sql.events.NO_EVENTS2 = False
	return wrap

@no_events
def cleanup_shots(projectname):
	"""Update Shot.slatenames, Shot.slate_count"""
	# FixMe: Is this redundant?
	slates = Slate.find(Slate.projectname==projectname,
						joined_load=['shots'])
	shots = Shot.find(Shot.projectname==projectname, joinedload=['slates'], precommit=False)
	for s in shots:
		api_slate._set_shot_slatenames_slatecount(s, dry_run=DRY_RUN, echo=True)
	if not DRY_RUN:
		Shot.commit()


def disconnect_orphan_slates(projectname):
	slates = Slate.find(Slate.projectname==projectname,
						Slate.status.in_(['purge']),
						joined_load=['shots', 'assets', 'sequences', 'takes'])
	errors = []
	for sl in slates:
		if sl.takes:
			errors.append(sl)
			continue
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
	if errors:
		print('Purged slate w takes', errors)


def omit_orphan_slates(projectname):
	slates = Slate.find(Slate.projectname==projectname,
						Slate.status.notin_(['omt', 'purg']),
						joined_load=['shots'])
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


@no_events
def fix_take_thumbnails(projectname):
	takes = Take.find(Take.project_id==1008,
					  Take._thumbnail==None,
					  joined_load=['versions'])
	changed = []
	for t in takes:
		if not t.versions:
			pass
		elif len(t.versions)!=1:
			print('NOt 1 version on %s' % t)
		else:
			if t.versions[0]._thumbnail:
				t._thumbnail = t.versions[0]._thumbnail
				changed.append(t)
	if changed:
		print('Updated thumbnail on %i takes' % len(changed))
		Take.commit()


@no_events
def sync_slate_takes(projectname):
	slates = Slate.find(Slate.project_id==1008,
						#Slate.code=='slate_0710',
						joined_load=['takes'])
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


@no_events
def set_slate_dates(projectname, in_progress=False, ignore_task_status=True):
	slates = Slate.find(Slate.projectname==projectname,
						Slate.takecount>0,
						joined_load=['takes', 'shots'])

	for sl in slates: # s = shots[0]
		if not sl.takes:
			continue

		start_times, finish_times = {}, {}
		for t in sl.takes:
			start_times[t.started] = t
			finish_times[t.finished] = t
		start_times  = sorted([dt for dt in start_times.keys() if dt])
		finish_times = sorted([dt for dt in finish_times.keys() if dt])

		if start_times and sl.shoot_start != start_times[0]:
			print('    Set start date on %s to %s' % (sl.code, start_times[0]))
			if not DRY_RUN:
				sl.shoot_start = start_times[0]
		if finish_times and sl.shoot_end != finish_times[-1]:
			print('    Set finish date on %s to %s' % (sl.code, finish_times[-1]))
			if not DRY_RUN:
				sl.shoot_end = finish_times[-1]

	if not DRY_RUN:
		Slate.commit()


@no_events
def sync_slates_assets(projectname):
	slates = Slate.find(Slate.projectname==projectname,
						joined_load=['shots', 'assets'])
	shots = Shot.find(Shot.projectname=='kardemommeby',
					  joined_load=['assets'],
					  precommit=False)
	Slate._API_UPDATE_SLATE = True

	for slate in slates:
		api_slate._sync_shot_assets(slate, commit=False)
	del Slate._API_UPDATE_SLATE
	Slate.commit()


@no_events
def set_name_and_count_columns(projectname):
	tm = time.time()
	for column in ('sequences', 'assets', 'takes'):
		slates = Slate.find(Slate.projectname==projectname,
							#Slate.status.not.in_('omt', 'purge'),
							joined_load=[column])
		for slate in slates:
			api_slate._set_name_and_count_columns(slate, column, commit=False)
		Slate.commit()
		print('    set_name_and_count_columns - {} in {:.2f} seconds'.format(column, time.time()-tm))


@no_events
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
			slate = api_slate.create_slate2(s.project, s, status='new', commit=False)
			slates.append(slate)
			print('Create slate %s on %s' % (slate, s))
	if slates:
		print('Created %i new slates\n' % len(slates))
		if not DRY_RUN:
			Slate.commit()
	else:
		print('No new shots to make slates for')


def set_take_status(projectname):
	slates = Slate.find(Slate.projectname==projectname,
						Slate.status == 'apr',
						joinedload=['takes'])

	for sl in slates:
		for t in sl.takes:
			if t.status=='ip':
				print('%s - %s (%s)' % (sl.code, t.code, t.status))
				if not DRY_RUN:
					t.status = 'apr'
	if not DRY_RUN:
		Take.commit()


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

def __shotgroups_to_slates(projectname):
	shotgroups = m.Shotgroup.find(m.Shotgroup.projectname==projectname,
								  joinedload=['shots'])
	slates = []
	for i, gr in enumerate(shotgroups):
		shots = [s for s in gr.shots if not s.retired]
		if shots:
			print('%s (%i shots)' % (gr, len(shots)))
			slate = sl.create_slate(project=gr.project,
									shots=shots,
									shotgroup=gr,
									commit=False)
			slates.append(slate)
	slates[0].commit()

def __shots_to_slates(projectname):
	shots = m.Shot.find(m.Shot.projectname==projectname,
						joinedload=['sequence', 'takes', 'assets'])
	slates = []
	for i, s in enumerate(shots):
		if not s.shotgroup_id:
			if i % 100 == 0:
				print(s)
			slate = sl.create_slate(project=s.project,
									shots=[s],
									commit=False)
			slates.append(slate)
	slates[0].commit()




def run(operation, projectname='kardemommeby'):
	def _run_command(name):
		func = globals()[name]
		print('\nRun %s' % name)
		tm = time.time()
 		func(projectname)
		print('Ran {} in {:.2f} seconds'.format(name, time.time()-tm))

	if operation not in (
		'all', 'make_slates_for_new_shots', 'omit_orphan_slates',
		'sync_slate_takes', 'sync_slates_assets', 'set_task_status', 'rename_slates',
		'set_name_and_count_columns', 'disconnect_orphan_slates', 'fix_take_thumbnails',
		'sync_shot_tags', 'cleanup_shots', 'set_take_status', 'set_slate_dates'):
		raise qshot.ArgumentError('Unknown operation: '+operation)

	if operation=='rename_slates':
		_run_command('rename_slates', rename_slates)
		return

	if operation=='disconnect_orphan_slates':
		_run_command('disconnect_orphan_slates')
		return

	if operation in ('all', 'make_slates_for_new_shots'):
		_run_command('make_slates_for_new_shots')

	if operation in ('all', 'omit_orphan_slates'):
		_run_command('omit_orphan_slates')

	if operation in ('all', 'fix_take_thumbnails'):
		_run_command('fix_take_thumbnails')

	if operation in ('all', 'sync_slate_takes'):
		_run_command('sync_slate_takes')

	if operation in ('all', 'sync_slates_assets'):
		_run_command('sync_slates_assets')

	if operation in ('all', 'set_task_status'):
		_run_command('set_task_status')

	if operation in ('all', 'set_take_status'):
		_run_command('set_take_status')

	if operation in ('all', 'set_name_and_count_columns'):
		_run_command('set_name_and_count_columns')

	if operation in ('all', 'sync_shot_tags'):
		_run_command('sync_shot_tags')

	if operation in ('all', 'set_slate_dates'):
		_run_command('set_slate_dates')

	if operation in ('all', 'cleanup_shots'):
		_run_command('cleanup_shots')


if __name__=='__main__':
	from qshot import LoggedInUser
	LoggedInUser.set_user('qshot')

	if DRY_RUN:
		print('DRY_RUN - no changes will be saved')

	if len(sys.argv)==1:
		while 1:
			run('all')
			time.sleep(600)
	else:
		operation = sys.argv[1] if len(sys.argv)>1 else 'all'
		run(operation)


"""
mysql://Qshot_root:<password>qman.qvisten.no:3306/qshot4
SQA: Connect in 0.02 seconds 0
SQA: Connect in 0.01 seconds 1

Run disconnect_orphan_slates
Slate(code='slate_0129', id=1322) - Remove entities: Shot/q007.7_s023.0(44998), Asset/marketplaceExt(10052), Asset/sofiesHouseExt(10152), Asset/sofiesHouseInt(10060), Sequence/q007.7(3636)
Remove 1 of 0 entities
Slate(code='slate_0654', id=1847) - Remove entities: Shot/q050.0_s008.0(45478), Asset/mainStreetExt(10053), Asset/policeStationExt(10153), Asset/policeStationInt(10057), Sequence/q050.0(3657)
Remove 1 of 0 entities
Slate(code='slate_0657', id=1850) - Remove entities: Shot/q050.0_s016.0(45486), Asset/mainStreetExt(10053), Asset/policeStationExt(10153), Asset/policeStationInt(10057), Sequence/q050.0(3657)
Remove 1 of 0 entities
Slate(code='slate_0659', id=1852) - Remove entities: Shot/q050.0_s018.0(45488), Asset/policeStationExt(10153), Asset/policeStationInt(10057), Sequence/q050.0(3657)
Remove 1 of 0 entities
Slate(code='slate_0661', id=1854) - Remove entities: Shot/q050.0_s022.5(47277), Asset/policeStationExt(10153), Asset/policeStationInt(10057), Sequence/q050.0(3657)
Remove 1 of 0 entities
Slate(code='slate_0662', id=1855) - Remove entities: Shot/q050.0_s024.0(45494), Asset/mainStreetExt(10053), Asset/policeStationExt(10153), Asset/policeStationInt(10057), Sequence/q050.0(3657)
Remove 1 of 0 entities
Slate(code='slate_0663', id=1856) - Remove entities: Shot/q050.0_s025.0(45495), Asset/policeStationExt(10153), Asset/policeStationInt(10057), Sequence/q050.0(3657)
Remove 1 of 0 entities
Slate(code='slate_0665', id=1858) - Remove entities: Shot/q050.0_s028.0(45498), Asset/mainStreetExt(10053), Asset/policeStationExt(10153), Asset/policeStationInt(10057), Sequence/q050.0(3657)
Remove 1 of 0 entities
Slate(code='slate_0667', id=1860) - Remove entities: Shot/q050.0_s030.0(45500), Asset/policeStationExt(10153), Sequence/q050.0(3657)
Remove 1 of 0 entities
Slate(code='slate_0671', id=1864) - Remove entities: Shot/q050.0_s034.0(45504), Asset/mainStreetExt(10053), Asset/policeStationExt(10153), Asset/policeStationInt(10057), Sequence/q050.0(3657)
Remove 1 of 0 entities
Slate(code='slate_0784.5', id=1177) - Remove entities: Shot/q065.7_s061.0(49459), Sequence/q065.7(3672)
Remove 1 of 0 entities
Slate(code='slate_0818', id=1901) - Remove entities: Shot/q056.0_s013.0(45551), Asset/marketplaceExt(10052), Asset/townWallExt(10150), Sequence/q056.0(3662)
Remove 1 of 0 entities
Slate(code='slate_0827', id=1910) - Remove entities: Shot/q056.0_s019.5(47280), Asset/marketplaceExt(10052), Asset/townWallExt(10150), Sequence/q056.0(3662)
Remove 1 of 0 entities
Slate(code='slate_0834', id=1917) - Remove entities: Shot/q056.0_s025.5(47282), Asset/marketplaceExt(10052), Asset/townWallExt(10150), Sequence/q056.0(3662)
Remove 1 of 0 entities
Slate(code='slate_0836', id=1919) - Remove entities: Shot/q056.0_s026.5(47283), Asset/marketplaceExt(10052), Asset/townWallExt(10150), Sequence/q056.0(3662)
Remove 1 of 0 entities
Slate(code='slate_0840', id=1923) - Remove entities: Shot/q056.0_s029.5(47285), Sequence/q056.0(3662)
Remove 1 of 0 entities
Slate(code='slate_0842', id=1925) - Remove entities: Shot/q056.0_s030.0(45568), Asset/marketplaceExt(10052), Asset/townWallExt(10150), Sequence/q056.0(3662)
Remove 1 of 0 entities
Slate(code='slate_0860', id=1943) - Remove entities: Shot/q058.0_s016.0(45591), Asset/marketplaceExt(10052), Asset/townWallExt(10150), Sequence/q058.0(3663)
Remove 1 of 0 entities
Slate(code='slate_1409', id=2501) - Remove entities: Shot/q016.0_s001.5(49471), Asset/marketplaceExt(10052), Asset/townWallExt(10150), Sequence/q016.0(3640)
Remove 1 of 0 entities
Slate(code='slate_1410', id=2502) - Remove entities: Shot/q016.0_s008.5(49472), Asset/marketplaceExt(10052), Sequence/q016.0(3640)
Remove 1 of 0 entities
Slate(code='slate_1450', id=2542) - Remove entities: Shot/q056.0_s018.5(49545), Sequence/q056.0(3662)
Remove 1 of 0 entities
Slate(code='slate_1458', id=2550) - Remove entities: Shot/q058.0_s017.2(49554), Sequence/q058.0(3663)
Remove 1 of 0 entities
Slate(code='slate_1460', id=2552) - Remove entities: Shot/q058.0_s019.5(49556), Sequence/q058.0(3663)
Remove 1 of 0 entities
Slate(code='slate_1461', id=2553) - Remove entities: Shot/q058.0_s020.5(49557), Sequence/q058.0(3663)
Remove 1 of 0 entities
Slate(code='slate_1472', id=2570) - Remove entities: Shot/q056.0_s029.5(47285), Shot/q056.0_s019.7(47281), Asset/marketplaceExt(10052), Sequence/q056.0(3662)
Remove 2 of 0 entities
Slate(code='slate_1788', id=2889) - Remove entities: Shot/q062.5_s012.0(45661), Asset/policeStationInt(10057), Sequence/q062.5(3773)
Remove 1 of 0 entities
Slate(code='slate_1798', id=2899) - Remove entities: Shot/q062.5_s035.0(45684), Asset/policeStationInt(10057), Sequence/q062.5(3773)
Remove 1 of 0 entities
Slate(code='slate_1800', id=2901) - Remove entities: Shot/q062.5_s038.0(45687), Asset/policeStationInt(10057), Sequence/q062.5(3773)
Remove 1 of 0 entities
Slate(code='slate_1804', id=2905) - Remove entities: Shot/q062.5_s042.0(45691), Asset/policeStationInt(10057), Sequence/q062.5(3773)
Remove 1 of 0 entities
Slate(code='slate_1810', id=2911) - Remove entities: Shot/q062.5_s050.0(45699), Asset/policeStationInt(10057), Sequence/q062.5(3773)
Remove 1 of 0 entities
Slate(code='slate_1813', id=2914) - Remove entities: Shot/q062.5_s055.0(45704), Asset/policeStationInt(10057), Sequence/q062.5(3773)
Remove 1 of 0 entities
Slate(code='slate_1815', id=2916) - Remove entities: Shot/q062.5_s057.0(45706), Asset/policeStationInt(10057), Sequence/q062.5(3773)
Remove 1 of 0 entities
Slate(code='slate_q004.0_s000.5', id=2495) - Remove entities: Shot/q004.0_s000.5(49531), Sequence/q004.0(3632)
Remove 1 of 0 entities
Ran disconnect_orphan_slates in 63.30 seconds

"""