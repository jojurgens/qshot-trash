import os, sys, imp
import datetime as dt
import sys
sys.path.insert(1, r'c:\qvisten_pipeline\qshot\qshot-master')

if __name__=='__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()


def update_movies(dry_run=False):
	from qshot.apps.export_shots_to_mov import export_shots_to_mov2 as ex
	ex.main('2020_partnertrailer',
			'anim,layout,render,light,cache_anim,comp,block'.split(','),
			seqs=None,
			shots='q001.0_s001.0,q001.0_s005.0,q001.0_s019.0,q001.0_s010.0,q001.0_s012.0,q001.0_s014.0,q001.0_s004.0,q001.0_s018.0,q001.0_s007.0,q001.0_s009.0,q001.0_s003.0,q001.0_s006.0,q001.0_s011.0,q001.0_s017.0,q001.0_s013.0,q001.0_s002.0,q001.0_s015.0,q001.0_s016.0,q001.0_s008.0,q001.0_s020.0'.split(','),
			create_new = True,
			update_changed = True,
			overwrite_unchanged = True,
			#output_dir = FLAGS['output_dir'],
			#qube = FLAGS['qube'],
			execute_local = False,
			execute_local_main_thread = True,
			dry_run = dry_run
			)

def copy_dailies(dry_run=False):
	from qshot import Path2

	projectdir = Path2('P:\wiseguy/2020_partnertrailer')
	today      = dt.datetime.now().strftime('%Y-%m-%d')
	dailiesdir = Path2(projectdir, 'editorial/dailes_%s' % today)
	moviedir   = projectdir / 'editorial/sequences/q001.0/shots'

	movies = [x for x in moviedir.walk('*.mov', dirs=False) if 'animatic' not in x] #, dir_pattern='*.mov')]
	count = 0
	for mov in movies:
		i = 0
		existing = None
		while i < 30:
			i += 1
			name = '%s_v%03d.mov' % (mov.stem, i)
			target = Path2(dailiesdir, name)
			if target.exists():
				if mov.same(target):
					print('SAME   - %s SOURCE: %s / TARGET: %s'
						  % (target.name,
							 mov.modified().datetime.strftime('%Y-%m-%d %H:%M:%S'),
							 target.modified().datetime))
					i = 100
				else:
					existing = target
				##else:
				##	print('EXISTS %s %s/%s' % (target.name, mov.modified().datetime, target.modified().datetime))
				##	#count += 1
				##	#if not dry_run:
				##	#	mov.copy(target)
				##	#i = 100
			else:
				source_name, source_date = mov.name, mov.modified().datetime.strftime('%Y-%m-%d %H:%M:%S')
				target_name = target.name
				if i==1:
					print('NEW    - SOURCE: {source_name} ({source_date}) / TARGET: {target_name}'
						  .format(**locals()))
				else:
					print('UPDATE - SOURCE: {source_name} ({source_date}) / EXISTING: {ex} ({ex_d}) / TARGET: {target_name}'
						  .format(ex = existing.name,
								  ex_d = mov.modified().datetime.strftime('%Y-%m-%d %H:%M:%S'),
								  **locals()))
				count += 1
				if not dry_run:
					mov.copy(target)
				i = 100
	print('Exported %i movies to %s' % (count, dailiesdir))


if __name__=='__main__':
	import argparse
	parser = argparse.ArgumentParser()
	parser.add_argument('-movies', action='store_true')
	parser.add_argument('-sync', action='store_true')
	parser.add_argument('-dry_run', action='store_true')
	args = parser.parse_args()

	if args.movies:
		update_movies(args.dry_run)
	if args.sync:
		copy_dailies(args.dry_run)
