if __name__=='__main__':
	import os, sys, imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)


import qshot.api.slate as api_slate
from qshot.sql.model import Slate, Shot
import qshot.sql.helpers as sqh

def slate_maintenance(projectname):

	slates = Slate.find(Slate.projectname==projectname, joined_load=['shots'])

	omit = []
	for slate in slates:
		if slate.status=='omt':
			continue
		if slate.name.startswith('q666'):
			continue
		if not slate.shots:
			print('Slate has no shots: %s' % slate.code)
			omit.append(slate)
		else:
			for s in slate.shots:
				slatenames = ' '.join([sl.code for sl in s.slates])
				if s.slatenames != slatenames:
					s.slatenames = slatenames
					print(s, slatenames)
					set_slatenames = True

		if all([s.retired for s in slate.shots]):
			print('Slate only has deleted shots: %s' % slate.code)
			omit.append(slate)

		if all([s.status=='omt' for s in slate.shots]):
			print('Slate only has omitted shots: %s - %s'
				  % (slate.code, ','.join([s.code for s in slate.shots])))
			omit.append(slate)

	if omit:
		print('-'*80)
		print('Press Enter to omit %i slate%s: %s'
			  % (len(omit), '' if len(omit)==1 else 's',
				 ', '.join([slate.code for slate in omit])))
		raw_input('')

		for sl in omit:
			sl.status='omt'
		Slate.commit()
		print('-'*80)
	else:
		print('Found no shots to omit')

def sync_slate_takes(projectname):
	slates = Slate.find(Slate.projectname==projectname, joined_load=['takes'])
	for sl in slates:
		takes = [t for t in sl.takes if not t.retired]
		if sl.takecount != len(takes):
			print('Change takecount on %s from %s to %s' % (sl.code, sl.takecount, len(takes)))
			sl.takecount = len(takes)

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

			dummies = [t for t in takes if 'dummy' in t.code.lower() and t._thumbnail]
			if dummies:
				if sl._thumbnail != dummies[0]._thumbnail:
					print('Set thumbnail on %s' % sl.code)
					sl._thumbnail = dummies[0]._thumbnail
			else:
				takes_w_thumb = [t for t in takes if 'black' not in t.code and t._thumbnail]
				if takes_w_thumb:
					if sl._thumbnail != takes_w_thumb[0]._thumbnail:
						print('Set thumbnail on %s' % sl.code)
						sl._thumbnail = takes_w_thumb[0]._thumbnail

			for t in takes:
				if t.rotate:
					versions = [v for v in t.versions if v.step=='shoot']
					if versions:
						for v in versions:
							if v.rotate!=t.rotate:
								print('Set rotate on version %s' % v.code)
								v.rotate = t.rotate
	Slate.commit()


def make_slates_for_new_shots(projectname):
	shotquery = Shot.query().filter(Shot.projectname==projectname,
									Shot.status != 'omt',
									~Shot.slates.any())
	sqh.print_query(shotquery)
	shots = shotquery.all()

	slates = []
	for s in shots:
		slate = api_slate.create_slate(s.project, s, status='new', commit=False)
		slates.append(slate)
		print('Create slate %s' % slate)
	if slates:
		print('Created %i new slates' % len(slates))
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
	make_slates_for_new_shots('kardemommeby')
	sync_slate_takes('kardemommeby')
	slate_maintenance('kardemommeby')

