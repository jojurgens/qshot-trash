"""
Import a wrongly named take into the Qshot pipeline.

Qshot has fairly strict rules about naming of takes, which do not correspond
with DragonFrame's default naming scheme. Therefore, takes that have been created
manually through DragonFrame are not visible to Qshot by default. This is an
annoying limitation perhaps, but not as annoying as DragonFrame enforcing
their naming conventions on everyone in the first place!
"""
from __future__ import print_function
import time
from datetime import date, datetime
# -----------------------------------------------------------------------------
if __name__=='__main__':
	# set sys.path
	import imp, os, sys
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()
	del(imp, startup)
# ------------------------------------------------------------------------------

import qshot
from qshot.qsix import range2
from qshot import Path, api
import qshot.apps.sm.footage.scan_scene as scan
import qshot.apps.sm.takepaths as take_paths
import qshot.apps.sm.slatepaths as slatepaths

if qshot._FEED:
	from qshot.sql.model import Feed as FEEDTABLE
else:
	from qshot.sql.model import Activity as FEEDTABLE

def _print(x):
	print(x)
	sys.stdout.flush()

def import_take(target_take, sourcedir, dry_run=False):
	"""
	Copies and renames the content of a DragonFrame folder into a corresponding
	Qshot take folder. The take must have been created in Qshot.

	Copies the contents of
	  * feed
	  * feed/hq
	  * X1, X2 etc

	Limitations:
	  * Manually copy backup frames - too much hassle to rename
	  * Don't bother with thumbnails, they're recreated by Dragon
	"""
	sourcedir = Path(sourcedir)
	if sourcedir.ext2=='xml':
		sourcedir = sourcedir.parent
	elif not Path(sourcedir, 'take.xml').exists():
		raise Exception('Not a valid Dragonframe take folder')
	take = api.resolve('Take', target_take)
	slate = take.slate

	_print('Importing to %s on %s' % (take, slate))

	targetpaths = slatepaths.get_paths(slate, layer=take.layer, takenum=take.takenum)

	backup     = sourcedir.dirs('*_backup')
	feed       = sourcedir.dirs('*_feed')
	exposures  = sourcedir.dirs('*X*')

	if sourcedir==targetpaths['take_dir']:
		raise OSError('The source and target folders appear to be the same')

	if not dry_run:
		sourcedir.startfile()
		targetpaths['take_dir'].mkdir()
		targetpaths['take_dir'].startfile()

	MOVE = {}
	if backup:
		MOVE['backup'] = [backup[0], targetpaths['backup_dir']]

	if feed:
		MOVE['feed'] = [feed[0], targetpaths['feed_dir']]

	if exposures:
		MOVE['exposures'] = []

	# make backup of any existing take/.xml file in target dir
	_copy_stuff(targetpaths, sourcedir, dry_run)
	print('-'*120)

	# copy feed and hq
	if feed:
		_copy_feed(feed, targetpaths, dry_run)
		print('-'*120)
		_copy_hq(feed, exposures, targetpaths, dry_run)
		print('-'*120)

	# copy exposure folders
	_copy_exposures(exposures, targetpaths, dry_run)

	if not dry_run:
		description = 'Footage copied from %s' % sourcedir
		if take.description != description:
			if take.description and take.description.strip():
				take.description += '\n'+description
			else:
				take.description = description

		scan.scan_takedir(take, refresh_thumbnail=True, force=True)

		# Read the metadata from the take we imported
		metadata = _update_metadata(slate, take, targetpaths)
		if metadata:
			source_take = api.resolve('Take', metadata['source_take'])
			source_take = _sync_takeinfo(source_take, take)
		else:
			source_take = None

		_create_notes(source_take, take, sourcedir)

		_create_activity(slate, sourcedir, take, dry_run)

def _create_notes(source_take, take, sourcedir):
	notes = []
	if source_take and source_take.slate != take.slate:
		n = api._create_note(
		    subject = 'Exported take %s' % take.code,
		    content = ('Copied footage from %s into take %s on slate %s'
		               % (source_take.code, take.code, take.slate.code)),
		    slates = [source_take.slate],
		    #takes  = [source_take],
		    step = 'shoot',
		    type = 'comment'
		)
		notes.append(n)

	n = api._create_note(
	    subject = 'Imported take into %s' % take.code,
	    content = ('Copied footage into take %s from %s'
	               % (take['code'], sourcedir)),
	    #author = qshot.LoggedInUser.user
	    slates = [take.slate],
	    #takes  = [take],
	    step = 'shoot',
	    type = 'comment'
	)
	notes.append(n)
	return notes

def _copy_stuff(targetpaths, sourcedir, dry_run):
	targetdir = targetpaths.take_dir
	for sourcefile, targetfile in (
	    (Path(sourcedir, 'take.xml'),    Path(targetdir, 'take.xml')),
	    (Path(sourcedir, 'qshot.json'),  Path(targetdir, 'qshot.json')),
	    (Path(sourcedir, 'rtshoot/camera.usda'), Path(targetdir, 'rtshoot/camera.usda'))):
		if sourcefile.exists():
			_print('%s:' % sourcefile.name)
		else:
			continue

		if targetfile.exists():
			backup = Path(targetfile + '.backup%i' % 1)
			i = 1
			for i in range2(2,100):
				if not backup.exists():
					break
				backup = Path(targetfile + '.backup%i' % i)
			_print('Backup existing %s to %s'
			       % (targetfile.name, backup.name))
			if not dry_run:
				targetfile.rename(backup)
		_print('Copy %s\n  to %s\n' % (sourcefile, targetfile))
		if not dry_run:
			sourcefile.copy(targetfile)

def _copy_feed(feed, targetpaths, dry_run):
	sourcefiles = feed[0].files(['*.jpg'])
	for i, f in enumerate(sourcefiles):
		base, num, ext = f.splitnum()
		target = Path(targetpaths['frame_feed'] % (int(num), ext[1:]))

		_print('Copy feed (%i of %i)\n'
		       '    from:  %s\n'
		       '    to:    %s' \
		       % (i+1, len(sourcefiles),f.bslash,target.bslash))
		if not dry_run:
			f.copy(target) ##a print f.bslash,'\n',target.bslash

def _copy_hq(feed, exposures, targetpaths, dry_run):
	hq = feed[0] / 'hq'
	if hq.exists():
		for ex, exposure in enumerate(exposures):
			pairs = []
			x_num = int(exposure[-1])
			sourcefiles = hq.files(['*X%i*.jpg' % x_num])

			for i, f in enumerate(sourcefiles):
				base, num, ext = f.splitnum()
				target = Path(targetpaths['frame_hq_x'] % (x_num, int(num), ext[1:]))

				_print(('Copy hq X{x_num} (exposure {ex} of {len_exposures} - '
				       'file {i} of {len_files})\n'
				       '    from:  {source}\n'
				       '    to:    {dest}') \
				      .format(x_num=x_num, ex=ex+1, len_exposures=len(exposures),
				              i=i+1, len_files=len(sourcefiles),
				              source=f.bslash, dest=target.bslash))
				if not dry_run:
					f.copy(target)

def _copy_exposures(exposures, targetpaths, dry_run):
	for ex, exposure in enumerate(exposures):
		x_num = int(exposure[-1])

		targetdir = targetpaths['exposure_dir'][-2] + str(x_num)
		sourcefiles = exposure.files(['*.cr2','*.cr3','*.jpg','*.nef'])

		for i, f in enumerate(sourcefiles):
			base, frame_num, ext = f.splitnum()
			target = Path(targetpaths['frame_x'] % (x_num, x_num, int(frame_num), ext[1:]))

			_print(('Copy X{x_num} (exposure {ex} of {len_exposures} - '
		           'file {i} of {len_files})\n'
			       '    from:  {source}\n'
			       '    to:    {dest}') \
			       .format(x_num=x_num, ex=ex+1, len_exposures=len(exposures),
			               i=i+1, len_files=len(sourcefiles),
			               source=f.bslash, dest=target.bslash))
			if not dry_run:
				f.copy(target)


@qshot.catch_errors
def _update_metadata(slate, take, targetpaths):
	import json
	with open(targetpaths.json, 'r') as f:
		metadata = json.load(f)

	columns = ('animator', 'lighting_camera', 'camera_assistant', 'aperture',
			   'camera', 'lens', 'comment', 'exposures', 'started', 'rotate',
			   'finished', 'machine', 'status')
	metadata.update({
	    'source_slate':  metadata['slate'],
	    'source_take': metadata['take'],
		'source_take_values': {k: metadata['take'].get(k) for k in columns},
		'target_take_values': {k: take.get(k) for k in columns},
		'target_slate_values': {k: take.slate.get(k) for k in columns},
	    'slate': qshot._entity_hash(slate),
	    'take': qshot._entity_hash(take),
	    'qshot_version': qshot.__version__,
	    'imported_take': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
	    })

	def json_serial(obj):
		if isinstance(obj, (datetime, date)):
			return obj.strftime('%Y-%m-%d %H:%M:%S')

	with open(targetpaths.json, 'w') as f:
		json.dump(metadata, f, indent=4, sort_keys=True, default=json_serial)
	return metadata

@qshot.catch_errors
def _sync_takeinfo(source_take, target_take):
	target_slate = target_take.slate

	_sync_slate_columns = ('animator',
						   'lighting_camera',
						   'camera_assistant',
						   'aperture',
						   'camera',
						   'lens')
	for k in _sync_slate_columns:
		if not hasattr(target_slate, k):
			print('slate has not attr '+k)
		elif hasattr(target_slate, k) and k not in ('description', 'status'):
			source_value, target_value = source_take[k], target_slate[k]
			if source_value != target_value:
				if source_value not in (None, '', '', '0'):
					if target_value not in (None, '', '0'):
						print("slate.%s already set to '%s'. Not updating slate with"
							  " value from imported take ('%s')" % (k, target_value, source_take[k]))
					else:
						target_slate[k] = source_take[k]
						print("Set slate.%s = '%s'" % (k, source_value))

	if source_take.rotate==180 and target_slate.rotate!=180:
		print("Set slate.rotate = 180")
		target_slate.rotate = 180

	_sync_take_columns = _sync_slate_columns + ('comment',
												'exposures',
												'started',
												'rotate',
												'finished',
												'machine',
												'status')
	for k in _sync_take_columns:
		target_take[k] = source_take[k]
	target_slate.commit()


@qshot.catch_errors
def _create_activity(slate, sourcedir, take, dry_run):
	activity_data = {
		'name': 'Import take',
		'code': 'import_take %s' % take.code,
		'group': 'import_take',
		'project_id': slate['project_id'],
		'projectname': 'kardemommeby',
		'entity_type': 'Slate',
		'entity_code': take.slate.code,
		'entity_id': take.slate.id,
		'text': ('Copied footage into take %s from %s'
				 % (take['code'], sourcedir)),
		'data': {
	        'sourcedir': sourcedir,
	    }
	}
	if not dry_run:
		ac = FEEDTABLE(**activity_data)
		ac.add_to_session()
		ac.commit()

if __name__=='__main__':
	# -take_id 11255   -sourcedir N:\kardemommeby\FeaTurE\OutPuT\shoot\slate_1404.dgn\slate_1404_Take_Beauty-t1   -dry_run
	# -take_id 11317 -sourcedir N:/kardemommeby/FeaTurE/OutPuT/shoot/slate_1404.dgn/slate_1404_Take_Beauty-t1/take.xml   -dry_run
	print('python %s\n' % ' '.join(sys.argv))
	import argparse
	parser = argparse.ArgumentParser()
	parser.add_argument('-take_id', type=int, help='The take that we want to import footage into')
	parser.add_argument('-sourcedir', help='The source take folder (not the dgn folder!)')
	parser.add_argument('-dry_run', action='store_true')
	args = parser.parse_args()

	import_take(args.take_id, args.sourcedir, args.dry_run)

	if args.dry_run:
		print('\n', '-' * 80)
		print('The above is just a preview of what files will be imported.')
		print('If all looks good, go ahead and do it for real\n')
		print('-' * 80)
	else:
		print('\n', '-' * 80)
		print('DONE!')
		print('Please reload slates/takes in Qshot. Do ot open QTake before you have reloaded.')
		print('Check the footage in Rv, and set correct status on the new take.')
		print('-' * 80)