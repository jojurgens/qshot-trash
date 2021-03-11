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
from datetime import datetime
# ------------------------------------------------------------------------------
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
from qshot import Path, api
import qshot.sm.footage.scan_scene as scan
import qshot.sm.takepaths as take_paths
import qshot.sm.slatepaths as slatepaths
from qshot.sql.model import Activity

def _print(x):
	print( x)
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
	isinstance(take, Take)
	slate = take.slate

	_print( 'Importing to %s on %s' % (take, slate))
	#def get_paths(arg = '',
	#		  slatecode = '',
    #          seqname = '',
    #          shotname = '',
    #          layer = '',
    #          takenum = 1,
    #          exposure_num = 1,
    #          #dragon_only = False,
    #          local_shoot = True,
    #          hostname = False,
    #          moved = False):
	#
	targetpaths = slatepaths.get_paths(slate, layer=take.layer, takenum=take.takenum)
	exposures = len(Path(sourcedir).dirs('*X*'))

	backup     = sourcedir.dirs('*_backup')
	feed       = sourcedir.dirs('*_feed')
	exposures  = sourcedir.dirs('*X*')

	if not dry_run:
		sourcedir.startfile()
		targetpaths['take_dir'].mkdir()
		targetpaths['take_dir'].startfile()

	MOVE = {}
	if backup:
##		print 'Move backup:%s\n%s\n' % (backup[0].fslash, targetpaths['backup_dir'])
		MOVE['backup'] = [backup[0], targetpaths['backup_dir']]

	if feed:
##		print( 'Move feed:%s\n%s\n' % (backup[0], targetpaths['feed_dir']))
		MOVE['feed'] = [feed[0], targetpaths['feed_dir']]

	if exposures:
		MOVE['exposures'] = []

	# make backup of any existing take/.xml file in target dir
	_copy_stuff(targetpaths, sourcedir, dry_run)
	print( '-'*120)

	# copy feed and hq
	if feed:
		_copy_feed(feed, targetpaths, dry_run)
		print( '-'*120)
		_copy_hq(feed, exposures, targetpaths, dry_run)
		print( '-'*120)

	# copy exposure folders
	_copy_exposures(exposures, targetpaths, dry_run)

	# Update Take database record
	#from qshot.sql.model import Take
	#take = Take.find_by(**target_take)
	#if take:
	#	print 'Using take %s' % take
	#else:
	#	print 'Could not find matching take in database: %s' % target_take

	if not dry_run:
		#take = take[0]; isinstance(take, Take)
		#comment = 'Footage copied from %s' % sourcedir
		#if take.comment and take.comment.strip():
		#	take.comment += '\n'+comment
		#else:
		#	take.comment = comment
		scan.scan_takedir(take, refresh_thumbnail=True)

		# Read the metadata from the take we imported
		metadata = _update_metadata(slate, take, targetpaths)
		if metadata:
			source_take = _sync_takeinfo(take)
		else:
			source_take = None

		_create_notes(source_take, take, sourcedir)

		_create_activity(slate, sourcedir, take, dry_run)

def _create_notes(take, slate, sourcedir):
	api.create_note(
	        subject = 'Exported take %s' % take.code,
	        content = ('Copied footage from %s into take %s on slate %s'
	                   % (source_take.code, take.code, take.slate.code)),
	        slates = [source_take.slate],
	        takes  = [source_take],
	        step = 'shoot',
	        type = 'comment'
	    )

	api.create_note(
	    subject = 'Imported take %s' % take.code,
	    content = ('Copied footage into take %s from %s'
	               % (take['code'], sourcedir)),
	    #author = qshot.LoggedInUser.user
	    slates = [take.slate],
	    takes  = [take],
	    step = 'shoot',
	    type = 'comment'
	)

def _copy_stuff(targetpaths, sourcedir, dry_run):
	#if Path(sourcedir, 'take.xml') == targetpaths['xml']:
	#	raise OSError('The source and target takes appear to be the same')
	#_print('Copy take.xml:\n    %s/take.xml\n    %s' % (sourcedir, targetpaths['xml']))
	#if not dry_run:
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
			for i in range(2,100):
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
##				pairs.append((f, target))
##
##			for i, (source, dest) in enumerate(pairs):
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
		sourcefiles = exposure.files(['*.cr2','*.jpg','*.nef'])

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
def _sync_takeinfo(take):
	source_take = api.resolve('Take', metadata['source_take'])

	for k in ['animator', 'aperture', 'camera', 'camera_assistant',
		      'camera_motion', 'code', 'comment', 'exposures',
		      'finished', 'layer', 'lighting_camera', 'machine',
		      'rotate', 'shutter', 'started', 'takenum'):
		take[k] = source_take[k]
	take.commit()
	return source_take


@qshot.catch_errors
def _update_metadata(slate, take, targetpaths):
	import json

	with open(targetpaths.json, 'r') as f:
		metadata = json.load(f)
	metadata.update({
	    'source_slate':  metadata['slate'],
	    'source_take': metadata['take'],
	    'slate': qshot._entity_hash(slate),
	    'take': qshot._entity_hash(take),
	    'qshot_version': qshot.__version__,
	    'imported_take': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
	    })
	with open(targetpaths.json, 'w') as f:
		json.dump(metadata, f)
	return metadata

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
		ac = Activity(**activity_data)
		ac.add_to_session()
		ac.commit()

##def move_takes_action(parent):
##	from qshot.qt import QtCore, QtGui, Qt
##	class ImportTakeDialog(QtGui.QDialog):
##		def __init__(self, parent)

##if __name__=='__main__':
##	target_take = {'projectname': 'hakkebakke',
##	               'seqname':  'q013.0',
##	               'shotname': 'q013.0_s003.0',
##	               'layer':    'anim1',
##	               'takenum': 1}
##	import_take(target_take,
##	            sourcedir = r'\\Smunit06\qvisten\hakkebakke\shooting\q013-0_s003-0.dgn\q013-0_s003-0_Take_Test-t1',
##	            dry_run = True)

if __name__=='__main__':
	# -take_id 11255   -sourcedir N:\kardemommeby\feature\output\shoot\slate_1404.dgn\slate_1404_Take_Beauty-t1   -dry_run
	# -take_id 11317 -sourcedir N:/kardemommeby/feature/output/shoot/slate_1404.dgn/slate_1404_Take_Beauty-t1/take.xml   -dry_run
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
		print('Please run Refresh Take in Qshot and check the footage in Rv')
		print('Also note that the source footage has been copied, not moved, ')
		print('so you should delete it if you\'re absolutely sure it\'s safe.')
		print('-' * 80)