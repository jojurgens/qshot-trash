#!/usr/bin/python
# -*- coding: utf-8-*-

import os, sys, time, socket

# ------------------------------------------------------------------------------
# set sys.path
import imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------


from qshot import Path, __version__, USERNAME
from qshot.api._base import resolve
import qshot.sql.model as m

RESULT_CODES = {
    0: ('No errors occurred, and no copying was done. '
        'The source and destination directory trees are completely synchronized.'),
    1: ('One or more files were copied successfully.'),
    2: ('Some Extra files or directories were detected. No files were copied. '
        'Examine the output log for details.'),
    3: ('Print list only(?)'),
    4: ('Some Mismatched files or directories were detected. '
        'Examine the output log. Some housekeeping may be needed.'),
    8: ('Some files or directories could not be copied '
        '(copy errors occurred and the retry limit was exceeded). '
        'Check these errors further.'),
    16: ('Serious error. Robocopy did not copy any files. '
         'Either a usage error or an error due to insufficient access privileges '
         'on the source or destination directories. ')
}

#    * 0×01   1     One or more files were copied successfully (that is, new files have arrived).
#    * 0×02   2     Some Extra files or directories were detected. No files were copied
#                   Examine the output log for details.
#    * 0×04   4     Some Mismatched files or directories were detected.
#                   Examine the output log. Some housekeeping may be needed.
#    * 0×08   8     Some files or directories could not be copied
#                   (copy errors occurred and the retry limit was exceeded).
#                   Check these errors further.
#    * 0×10  16     Serious error. Robocopy did not copy any files.
#                   Either a usage error or an error due to insufficient access privileges
#                   on the source or destination directories.


def purge_version(action, entity):
	tm = time.time()
	WATER = action=='purge_water'
	actioned = action+'d'
	if WATER:
		actioned = 'purged'

	qshot_version = __version__
	if WATER:
		try:
			entity = shot = resolve('Shot', entity)
		except:
			print 'ERROR: Could not resolve version', entity
			return
		print ['PURGE','MOVE'][action=='move'], shot
	else:
		try:
			entity = version = resolve('Version', entity)
		except:
			print 'ERROR: Could not resolve version', entity
			return
		print ['PURGE','MOVE'][action=='move'], version

	if WATER:
		versions = [v for v in shot.versions if v.step=='water']
		for v in versions:
			purge_version('purge', v)

	if WATER:
		source = r'N:\elias\output\water\%s\shots\%s' % (shot.seqname, shot.code)
	else:
		path_root = version.path_root or version.project.path_root
		source = '%s/%s' % (path_root, version.path_base)
		source = source.replace('/','\\')
		# fucking hack
		if source.startswith(r'N:\elias\N:\elias'):
			source = source.replace(r'N:\elias\N:\elias', r'N:\elias').replace('\\','/')

	if action == 'move':
		# Such shitty code
		dest = source.replace('N:\\', '\\\\qbackup02\\F\\moved\\N\\')\
		             .replace('n:\\', '\\\\qbackup02\\F\\moved\\N\\')\
		             .replace('P:\\', '\\\\qbackup02\\F\\moved\\P\\')\
		             .replace('p:\\', '\\\\qbackup02\\F\\moved\\P\\')\
		             .replace('G:\\', '\\\\qbackup02\\F\\moved\\G\\')\
		             .replace('g:\\', '\\\\qbackup02\\F\\moved\\P\\') # idiot
	else:
		# Such shitty code 2
		dest = source.replace('N:\\', '\\\\qbackup02\\F\\purgatory\\N\\')\
		             .replace('n:\\', '\\\\qbackup02\\F\\purgatory\\N\\')\
		             .replace('P:\\', '\\\\qbackup02\\F\\purgatory\\P\\')\
		             .replace('p:\\', '\\\\qbackup02\\F\\purgatory\\P\\')\
		             .replace('G:\\', '\\\\qbackup02\\F\\purgatory\\G\\')\
		             .replace('g:\\', '\\\\qbackup02\\F\\purgatory\\G\\') # idiot

	if 'R' in source:
		# Guess this has already been purged, unless we're moving OUT of QArchive
		if version.status != 'purged':
			print version
			version

	if WATER:
		sourcedir = Path(source)
		destdir = Path(dest)
	else:
		sourcedir = Path(source).parent
		destdir = Path(dest).parent

	if not WATER and version.status in ('purged','missing') and action != 'move':
		# bug: What if this is set incorrectly and shit has NOT been moved
		print 'IGNORE: %s has status %s' % (version, version.status)
		return

	if not sourcedir.exists():
		if not destdir.exists():
			print 'Source and target dir missing', version
			return
		files = destdir.files()
		if len(files) == 1 and files[0].lower().endswith('.db'):
			print 'Only thumbs.db in target dir', version
			return
		if destdir.exists() and destdir.files() and version.status != 'purged':
			register_already_purged_version(version, qshot_version, dest, sourcedir, destdir)
			return

		return 'Source folder does not exist: '+sourcedir

	files = sourcedir.files()
	if not WATER and not files:
		if destdir.files():
			register_already_purged_version(version, qshot_version, dest, sourcedir, destdir)
			return
		return 'Source folder is empty: '+sourcedir

	# before we start running a purge, set status on version to 'purging'
	# if that hasn't already been set, so that if it should fail midway, we can
	# know that is in the middle of a purge
	if not WATER:
		if action == 'move':
			version.status = 'moving'
			version.commit()
		else:
			version.status = 'purging'
			version.commit()

	# --------------------------------------------------------------------------
	# DO IT!
	command = ('robocopy /MOVE "{sourcedir}" "{destdir}" /E /R:0 /NP'.format(**locals()))
	go = os.system(command)
	go = 1
	#if go==16:
	#	return
	#print 'RESULT: %i - %s' % (go, RESULT_CODES.get(go, '?'))
	# --------------------------------------------------------------------------

##	username = USERNAME
##	hostname = socket.gethostname()
	tm = round(time.time()-tm, 3)
	result_text = RESULT_CODES.get(go, '?')

	if WATER:
		name = '%s water on %s/%s'\
		    % (actioned.capitalize(), shot.projectname, shot.code)
	else:
		name = '%s version %s/%s (%i files) - result: %i'\
		% (actioned.capitalize(), version.projectname, version.code, len(files), go)

	text = ('Source: {sourcedir}\n'
		    'Target: {destdir}\n'
		    'Time: {tm}\n'
		    'Qshot version: {qshot_version}\n'
		    'Result: {go} ({result_text})').format(**locals())

##	print '='*80
##	print name
##	print text
	if WATER or 'output\\water' not in source:
		activity_args = dict(code = actioned+'_version_%i' % entity.id,
		                     name = name,
		                     group = 'version_purge',
		                     project_id = entity.project_id,
		                     projectname = entity.projectname,
		                     entity_code = entity.code,
		                     entity_id = entity.id,
		                     text = text,
		                     data = {'sourcedir': str(sourcedir),
		                             'destdir': str(destdir),
		                             'files': map(str,files),
		                             'version_id': int(entity.id),
		                             'qshot_version': qshot_version,
		                             'result_code': go})
		if not WATER:
			activity_args.update({'shotname': version.shotname,
			                      'shot_code': version.shotname,
			                      'shot_id': version.shot_id})
		else:
			activity_args.update({'code': 'purge_water_%i' % shot.id,
			                      'group': 'water_purge',
			                      'shotname': shot.code,
			                      'shot_code': shot.code,
			                      'shot_id': shot.id})

		activity = m.Activity(**activity_args)
		activity.add_to_session()

	if not WATER:
		if action=='move':
			version.status = 'moved'
			#version.path_root = 'R:/moved/N/knutsen'
			version.path_base = dest
		else:
			version.status = 'purged'
			#version.path_root = '\\\\qbackup02\\purgatory\\N/knutsen'

		version.path_base = dest#.replace(version.path_root,'')
		version.commit()
	else:
		activity.commit()

def register_already_purged_version(version, qshot_version, dest, sourcedir, destdir):
	activity = m.Activity(code = 'version_already_purged_%i' % version.id,
				          name = 'Version already purged, but Qshot not updated',
				          project_id = version.project_id,
				          projectname = version.projectname,
				          data = {'sourcedir': str(sourcedir),
				                  'destdir': str(destdir),
				                  'files': map(str, destdir.files()),
				                  'version_id': int(version.id),
				                  'qshot_version': qshot_version,
				                  'result_code': None})
	activity.add_to_session()

	if action=='move':
		version.status = 'moved'
		version.path_root = 'R:/moved/N/knutsen'
	else:
		version.status = 'purged'
		version.path_root = '\\\\qbackup02\\purgatory\\N/knutsen'

	version.path_root = '\\\\qbackup02\\purgatory\\N/knutsen'
	version.path_base = dest
	version.status = 'purged'
	version.commit()


if __name__=='__main__':
	action = sys.argv[1]
	ids = map(int, sys.argv[2:])
	print __file__, ids
	for id in ids:
		purge_version(action, id)
