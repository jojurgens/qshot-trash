from __future__ import print_function as _pr
if __name__=='__main__':
	import os, sys, imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

from qshot import api
import qshot.api.slate as api_slate
from qshot.sql.model import Slate, Shot, Task
import qshot.sql.helpers as sqh

DRY_RUN = 'dev' in __file__.lower()
DRY_RUN = False

def cleanup_shots(projectname):
	slates = Slate.find(Slate.projectname==projectname, joined_load=['shots'])
	shots = Shot.find(Shot.projectname==projectname, joinedload=['slates'], precommit=False)
	for s in shots:
		shotslates = sorted([sl for sl in s.slates if sl.status!='omt'], key=lambda x: x.code)
		#if len(shotslates) != s.slate:
		#	print('Set slatecount on shot %s: %s > %i' % (s.code, s.slatecount, len(shotslates)))
		#	if not DRY_RUN:
		#		s.slatecount = len(shotslates)
		slatenames = ' '.join([sl.code for sl in shotslates])
		if s.slatenames != s.slatenames:
			print("Update slatenames on shot %s: '%s' > '%i'" % (s.code, s.slatenames, slatenames))
			if not DRY_RUN:
				s.slatenames = slatenames
	if not DRY_RUN:
		Shot.commit()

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
			for s in slate.shots:
				slatenames = ' '.join([sl.code for sl in s.slates])
				if s.slatenames != slatenames:
					if not DRY_RUN:
						s.slatenames = slatenames
					print(s, slatenames)
					something_changed = True

		if all([s.retired for s in slate.shots]):
			print('Slate only has deleted shots: %s' % slate.code)
			omit.append(slate)

		if all([s.status=='omt' for s in slate.shots]):
			print('Slate only has omitted shots: %s - %s'
				  % (slate.code, ','.join([s.code for s in slate.shots])))
			omit.append(slate)

		for col, value in [
			['name',        api_slate.get_name([s.code for s in slate.shots])],
			['shortname',   api_slate.get_shortname([s.code for s in slate.shots])],
			['shotnames',   ','.join(sorted(set([s.code for s in slate.shots])))],
			['time_of_day', ','.join(sorted(set([s.time_of_day for s in slate.shots if s.time_of_day])))],
			['shotcount',   len(slate.shots)]]:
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
				sl.status='omt'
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
		print('')
		Slate.commit()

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
			print("Set shot_tags on %s to '%s'" % (sl.code, tagstr))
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
			print('Create slate %s' % slate)
	if slates:
		print('Created %i new slates\n' % len(slates))
		if not DRY_RUN:
			Slate.commit()
	else:
		print('No new shots to make slates for')

def set_task_status(projectname):
	slates = Slate.find(Slate.projectname==projectname,
						Slate.status.notin_(['', 'new']),
						joinedload=['shots'])
	shots = Shot.find(Shot.projectname==projectname, joinedload=['tasks'], precommit=False)
	create = []
	update = []
	for sl in slates:
		for s in sl.shots:
			#if s.status=='omt':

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
						if sl[slatecol] != t[taskcol]:
							if t not in update:
								#print('Set %s on task %s to %s' % (taskcol, t.code, sl[slatecol]))
								taskchanges.append('%s to %s' % (taskcol, sl[slatecol]))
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



if __name__=='__main__':
	if len(sys.argv)==1:
		sqh.replace_sessions(caller=__name__)
		if DRY_RUN:
			print('DRY_RUN - no changes will be saved')
		set_task_status('kardemommeby')
		make_slates_for_new_shots('kardemommeby')
		sync_slate_takes('kardemommeby')
		omit_orphan_slates('kardemommeby')
		sync_slates_assets('kardemommeby')
		set_name_and_count_columns('kardemommeby')
		print('Done')
		import time
		time.sleep(5)
	elif sys.argv[1] == 'set_task_status':
		set_task_status('kardemommeby')
	elif sys.argv[1] == 'make_slates_for_new_shots':
		make_slates_for_new_shots('kardemommeby')
	elif sys.argv[1] == 'sync_slate_takes':
		sync_slate_takes('kardemommeby')
	elif sys.argv[1] == 'omit_orphan_slates':
		omit_orphan_slates('kardemommeby')
	elif sys.argv[1] == 'sync_slates_assets':
		sync_slates_assets('kardemommeby')
	elif sys.argv[1] == 'set_name_and_count_columns':
		set_name_and_count_columns('kardemommeby')
	elif sys.argv[1] == 'cleanup_shots':
		cleanup_shots('kardemommeby')
	elif sys.argv[1]=='sync_shot_tags':
		sync_shot_tags('kardemommeby')
	else:
		raise Exception(sys.argv[1])

