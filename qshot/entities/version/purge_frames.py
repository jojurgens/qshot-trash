#!/usr/bin/python
# -*- coding: utf-8-*-

import os, sys, time, socket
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
"""

    * 0×01   1     One or more files were copied successfully (that is, new files have arrived).
    * 0×02   2     Some Extra files or directories were detected. No files were copied
                   Examine the output log for details.
    * 0×04   4     Some Mismatched files or directories were detected.
                   Examine the output log. Some housekeeping may be needed.
    * 0×08   8     Some files or directories could not be copied
                   (copy errors occurred and the retry limit was exceeded).
                   Check these errors further.
    * 0×10  16     Serious error. Robocopy did not copy any files.
                   Either a usage error or an error due to insufficient access privileges
                   on the source or destination directories.
"""

def purge_version(action, version):
	tm = time.time()
	actioned = action+'d'
	qshot_version = __version__
	try:
		version = resolve('Version', version)
	except:
		print 'ERROR: Could not resolve version', version
		return

	print ['PURGE','MOVE'][action=='move'], version

	source = '%s/%s' % (version.path_root, version.path_base)
	source = source.replace('\\','/')
	if action == 'move':
		dest = source.replace('N:/', 'R:/moved/N/').replace('n:/', 'R:/moved/N/')
	else:
		dest = source.replace('N:/', 'R:/purgatory/N/')\
		             .replace('n:/', 'R:/purgatory/N/')\
		             .replace('P:/', 'R:/purgatory/P/')\
		             .replace('p:/', 'R:/purgatory/P/')\
		             .replace('G:/', 'R:/purgatory/G/')\
		             .replace('g:/', 'R:/purgatory/G/') # idiot
		#dest = source.replace('N:/', 'N:/.purgatory/').replace('n:/', 'R:/purgatory/')

##	# hahaha, such a joke
	if 'R:/purgatory/N/knutsen/R:/' in dest:
		dest = dest.replace('N:/purgatory/N/knutsen/R:/','R:/')
	if 'R' in source:
		if version.status != 'purged':
			print version
			version

	sourcedir = Path(source).parent
	destdir = Path(dest).parent

	if version.status in ('purged','missing') and action != 'move':
		# bug: What if this is set incoorectly and shit has NOT been moved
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
	if not files:
		if destdir.files():
			register_already_purged_version(version, qshot_version, dest, sourcedir, destdir)
			return
		return 'Source folder is empty: '+sourcedir

	command = ('robocopy /MOVE "{sourcedir}" "{destdir}" /E /R:0 /NP'.format(**locals()))

	go = os.system(command)
	go = 1
	if go==16:
		return
	#print 'RESULT: %i - %s' % (go, RESULT_CODES.get(go, '?'))

##	username = USERNAME
##	hostname = socket.gethostname()
	tm = round(time.time()-tm, 3)
	result_text = RESULT_CODES.get(go, '?')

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

	activity = m.Activity(code = actioned+'_version_%i' % version.id,
		                  name = name,
	                      group = 'version_purge',
		                  project_id = version.project_id,
		                  projectname = version.projectname,
	                      entity_code = version.code,
	                      entity_id = version.id,
	                      shotname = version.shotname,
	                      shot_code = version.shotname,
	                      shot_id = version.shot_id,
		                  text = text,
		                  data = {'sourcedir': str(sourcedir),
		                          'destdir': str(destdir),
		                          'files': map(str,files),
		                          'version_id': int(version.id),
		                          'qshot_version': qshot_version,
		                          'result_code': go})
	activity.add_to_session()
	if action=='move':
		version.status = 'moved'
		#version.path_root = 'R:/moved/N/knutsen'
		version.path_base = dest
	else:
		version.status = 'purged'
		#version.path_root = 'R:/purgatory/N/knutsen'

	version.path_base = dest#.replace(version.path_root,'')
	version.commit()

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
		version.path_root = 'R:/purgatory/N/knutsen'

	version.path_root = 'R:/purgatory/N/knutsen'
	version.path_base = dest
	version.status = 'purged'
	version.commit()


if __name__=='__main__':
	action = sys.argv[1]
	ids = map(int, sys.argv[2:])
	print __file__, ids
	for id in ids:
		purge_version(action, id)
