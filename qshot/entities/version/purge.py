#!/usr/bin/python
# -*- coding: utf-8-*-

import os, sys, time, socket
from qshot import Path, __version__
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

    0×01   1       One or more files were copied successfully (that is, new files have arrived).

    0×02   2       Some Extra files or directories were detected. No files were copied
                   Examine the output log for details.

    0×04   4       Some Mismatched files or directories were detected.
                   Examine the output log. Some housekeeping may be needed.

    0×08   8       Some files or directories could not be copied
                   (copy errors occurred and the retry limit was exceeded).
                   Check these errors further.

    0×10  16       Serious error. Robocopy did not copy any files.
                   Either a usage error or an error due to insufficient access privileges
                   on the source or destination directories.
"""

def purge_version(version):
	tm = time.time()
	qshot_version = __version__
	try:
		version = resolve('Version', version)
	except:
		print 'ERROR: Could not resolve version', version
		return
	if version.status in ('purged','missing'):
		print 'IGNORE: %s has status %s' % (version, version.status)
		return

	print 'PURGE', version

	source = '%s/%s' % (version.path_root, version.path_base)
	source = source.replace('\\','/')
	dest = source.replace('N:/', 'R:/purgatory/N/').replace('n:/', 'R:/purgatory/N/')

##	# hahaha, such a joke
	if 'R:/purgatory/N/knutsen/R:/' in dest:
		dest = dest.replace('R:/purgatory/N/knutsen/R:/','R:/')
	if 'R' in source:
		if version.status != 'purged':
			print version
			version

	sourcedir = Path(source).parent
	destdir = Path(dest).parent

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
	if go==16:
		return
	#print 'RESULT: %i - %s' % (go, RESULT_CODES.get(go, '?'))

	username = os.getenv('USERNAME')
	hostname = socket.gethostname()
	tm = round(time.time()-tm, 3)
	result_text = RESULT_CODES.get(go, '?')

	name = 'Purged version %s/%s (%i files) - result: %i'\
		% (version.projectname, version.code, len(files), go)

	text = ('Source: {sourcedir}\n'
		    'Target: {destdir}\n'
		    'Time: {tm}\n'
		    'Qshot version: {qshot_version}\n'
		    'Result: {go} ({result_text})').format(**locals())

##	print '='*80
##	print name
##	print text

	if go==16:
		return False

	activity = m.Activity(code = 'purged_version_%i' % version.id,
		                  name = name,
		                  project_id = version.project_id,
		                  projectname = version.projectname,
		                  text = text,
		                  data = {'sourcedir': str(sourcedir),
		                          'destdir': str(destdir),
		                          'files': map(str,files),
		                          'version_id': int(version.id),
		                          'qshot_version': qshot_version,
		                          'result_code': go})
	activity.add_to_session()
	version.path_root = 'R:/purgatory/N/knutsen'
	version.path_base = dest
	version.status = 'purged'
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
	version.path_root = 'R:/purgatory/N/knutsen'
	version.path_base = dest
	version.status = 'purged'
	version.commit()


if __name__=='__main__':
	ids = map(int, sys.argv[1:])
	print __file__, ids
	for id in ids:
		purge_version(id)