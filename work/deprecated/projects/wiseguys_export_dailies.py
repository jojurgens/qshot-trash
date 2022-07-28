from __future__ import print_function
from __future__ import division
import os, sys, imp
import datetime as dt
import sys
from qshot.qsix import basestring
from qshot.qsix import map2
sys.path.insert(1, r'c:\qvisten_pipeline\qshot\qshot-master')

if __name__=='__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()

_TEST = False
def update_movies(dry_run=False, shots=None):#, steps=None):
	from qshot.api import execute_query
	if not shots:
		if _TEST:
			shots = ['q001.0_s003.0', 'q001.0_s004.0']
		else:
			shots = execute_query('SELECT code from Shot'
								  ' WHERE project_id=1362 AND retired=0 GROUP BY code ORDER BY code')
			shots = [s['code'] for s in shots]

	from qshot.apps.export_shots_to_mov import export_shots_to_mov2 as ex
	args = dict(project='2020_partnertrailer',
				steps='anim,layout,render,light,cache_anim,comp,block'.split(','),
				seqs=None,
				#shots='q001.0_s001.0,q001.0_s005.0,q001.0_s019.0,q001.0_s010.0,q001.0_s012.0,q001.0_s014.0,q001.0_s004.0,q001.0_s018.0,q001.0_s007.0,q001.0_s009.0,q001.0_s003.0,q001.0_s006.0,q001.0_s011.0,q001.0_s017.0,q001.0_s013.0,q001.0_s002.0,q001.0_s015.0,q001.0_s016.0,q001.0_s008.0,q001.0_s020.0'.split(','),
				shots = shots,
				create_new = True,
				update_changed = True,
				overwrite_unchanged = _TEST,
				#output_dir = FLAGS['output_dir'],
				#qube = FLAGS['qube'],
				execute_local = True,
				execute_local_main_thread = True,
				dry_run = dry_run
				)
	hooba = ex.main(**args)
	return hooba

def copy_dailies(source_movies='', dry_run=False, verbosity=1):
	print("""
.-._.-._.-._.-._.-._.-._.-._.-._.-._.-._.-._.-._.-._.-.-._.-._.-._.-._.-._.-._.-._.-._.-._.-._.-._.-._.-._.-.
Running ArntzenSync (tm)
._.-._.-._.-._.-._.-._.-._.-._.-._.-._.-._.-._.-._.-._.-._._.-._.-._.-._.-._.-._.-._.-._.-._.-._.-._.-._.-._.
""")
	from qshot import Path
	import qshot.sql.model as m

	projectdir = Path('P:/wiseguy/2020_partnertrailer')
	#today      = dt.datetime.now() + dt.timedelta(days=1)).strftime('%Y-%m-%d')
	today      = dt.datetime.now().strftime('%Y-%m-%d')
	dailiesdir = Path(projectdir, 'editorial/dailies', today)

	# Figure out net version number, and date of highest existing version
	version_numbers = {}
	dailies_newest = {}

	existing_movies = [x for x in Path(projectdir, 'editorial/dailies').walk('*.mov', dirs=False)]
	for mov in existing_movies:
		movname = '_'.join(mov.name.split('_')[:3])
		mov_date = mov.modified().datetime
		version_number = int(mov.splitnum()[1])

		version_numbers.setdefault(movname, version_number)# mov.modified().datetime))
		dailies_newest.setdefault(movname, (mov_date, mov))# mov.modified().datetime))

		if version_number > version_numbers[movname]:
			version_numbers[movname] = version_number
		if mov_date > dailies_newest[movname][0]:
			dailies_newest[movname] = (mov_date, mov)

	if verbosity>1:
		for s in sorted(dailies_newest.keys()):
			print('%s: %s - %s - %s' % (s, version_numbers[s], dailies_newest[s][0], dailies_newest[s][1]))


	# Source movies - the Qshot editorial movies we want to publish to dailies
	if source_movies:
		if isinstance(source_movies, basestring):
			source_movies = source_movies.split(',')
		source_movies = map2(Path, source_movies)
	else:
		moviedir   = projectdir / 'editorial/sequences/q001.0/shots'
		source_movies = [x for x in moviedir.walk('*.mov', dirs=False)
						 if 'animatic' not in x] #, dir_pattern='*.mov')]


	last_operation = ''
	activities = []
	count = {'same': 0, 'update': 0, 'skip': 0, 'create': 0}
	for mov in source_movies:
		#target = Path(projectdir, 'editorial/dailies-test', mov.name)
		#mov.copy(target)
		#continue
		# Check if newest dailies version matches source
		shotname = '_'.join(mov.stem.split('_')[:2])
		step = mov.stem.split('_')[2]
		name = '_'.join(mov.stem.split('_')[:3])
		source_date = mov.modified().datetime

		if name in dailies_newest:
			if 'q001.0_s003.0' in name or 'q001.0_s004.0' in name:
				name # breakpoint
			dailies_date, dailies_mov = dailies_newest[name]

			activity_entry = {'source': mov,
							  'source_date': source_date,
							  'operation': 'updated',
							  'shotname': shotname,
							  'step': step}

			if dailies_date > source_date:
				diff = (dailies_date - source_date).seconds
				if diff < 300:
					diff = '%i seconds' % diff
				else:
					diff = '%i minutes' % (diff//60)
				if verbosity:
					print('\nSKIP %s:\n\tTarget is newer than source, for some reason'
						  '\n\tSOURCE: %s\n\tTARGET: %s (%s)'
						  '\n\tDIFFERENCE: %s'
						  % (name,
							 source_date.strftime('%Y-%m-%d %H:%M:%S'),
							 dailies_date.strftime('%Y-%m-%d %H:%M:%S'),
							 Path(dailies_mov).name, diff))
				last_operation = 'skip'

			elif dailies_date == source_date:
				if verbosity>1:
					print('%sSAME   - %s SOURCE: %s / TARGET: %s (%s)'
						  % ('\n' if last_operation not in ('', 'same') else '',
							 name,
							 source_date.strftime('%Y-%m-%d %H:%M:%S'),
							 dailies_date.strftime('%Y-%m-%d %H:%M:%S'),
							 Path(dailies_mov).name))
				last_operation = 'same'

			else:
				target = Path(dailiesdir, '%s_v%03d.mov' % (name, version_numbers[name] + 1))
				activity_entry.update({
					'operation': 'update',
					'target': str(target)})
				activities.append(activity_entry)

				if verbosity:
					print('\nUPDATE - {name}\n\tSOURCE:   {sourcedate}\n\tPREVIOUS: {dailies_date} ({prev_mov})\n\tTARGET:   {target}'
						  .format(name = name,
								  sourcedate = source_date.strftime('%Y-%m-%d %H:%M:%S'),
								  dailies_date = dailies_date.strftime('%Y-%m-%d %H:%M:%S'),
								  prev_mov = dailies_mov.stem,
								  target = target.name,
								  ))
				if not dry_run:
					mov.copy(target)
				last_operation = 'update'
		else:
			target = Path(dailiesdir, '%s_v%03d.mov' % (name, 1))
			activity_entry.update({
				'operation': 'update',
				'target': str(target)})
			activities.append(activity_entry)
			if verbosity:
				print('\nNEW - {name}\n\tSOURCE:   {sourcedate}\n\tTARGET:   {target}'
					  .format(name = name,
							  sourcedate = source_date.strftime('%Y-%m-%d %H:%M:%S'),
							  target = target.name))
			if not dry_run:
				mov.copy(target)
			last_operation = 'create'
		count[last_operation] += 1

	for ac in activities:
		shot = m.Shot.find(m.Shot.code==ac.pop('shotname'), m.Shot.project_id==1362)
		if shot:
			activity = m.Activity(code = 'export_dailies-wiseguys',
								  group = 'export_dailies',
								  data = ac,
								  project_id  = 1362,
								  entity_type = 'Shot',
								  shot_id   = shot[0].id)
			if not dry_run:
				activity.add_to_session(True)

	if count['same']:
		print(('\nSkipped {same} identical movies'
			   '\nSkipped {skip} movies with date mismatch (version in dailes is newer)'
			   '\nUpdated {update} movies'
			   '\nAdded {create} new movies').format(**count))


if __name__=='__main__':
	import argparse
	parser = argparse.ArgumentParser()
	parser.add_argument('-movies', action='store_true')
	parser.add_argument('-update', action='store_true')
	parser.add_argument('-sync', action='store_true')
	parser.add_argument('-dry_run', action='store_true')
	args = parser.parse_args()

	if args.update:
		update_movies(args.dry_run)
	if args.sync:
		copy_dailies(args.movies, args.dry_run)
