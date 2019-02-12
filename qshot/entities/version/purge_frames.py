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

def purge_version(action, entity):
	tm = time.time()
	if action=='purge_water':
		raise DeprecationWarning('elias water no longer supported')
	ASS = False
	if action=='purge_ass':
		ASS = True
		action='purge'

	actioned = action+'d'

	qshot_version = __version__
	try:
		entity = version = resolve('Version', entity)
	except:
		print 'ERROR: Could not resolve version', version
		return
	print ['PURGE','MOVE'][action=='move'], version

	path_root = (version.path_root or version.project.path_root).replace('\\', '/')
	path_base = version.path_base.replace('\\', '/')
	if path_base.startswith(path_root):
		source = path_base
	else:
		source = '%s/%s' % (path_root, version.path_base)
	source = source.replace('/','\\')

	if 'purgatory' in source:
		dest = source
	else:
		if ASS:
			source = source.replace('N:', r'\\qfile02.qvisten.no\rendertemp')\
				           .replace('P:', r'\\qfile02.qvisten.no\rendertemp')
			dest = source.replace(r'\rendertemp', r'\rendertemp\purgatory')
		elif action == 'move':
			raise NotImplemented('move')
			# Such shitty code
			##dest = source.replace('N:\\', '\\\\qbackup02\\F\\moved\\N\\')\
			##             .replace('n:\\', '\\\\qbackup02\\F\\moved\\N\\')\
			##             .replace('P:\\', '\\\\qbackup02\\F\\moved\\P\\')\
			##             .replace('p:\\', '\\\\qbackup02\\F\\moved\\P\\')\
			##             .replace('G:\\', '\\\\qbackup02\\F\\moved\\G\\')\
			##             .replace('g:\\', '\\\\qbackup02\\F\\moved\\P\\') # idiot
		else:
			# Such shitty code 2
			move_from = ('output', 'asset', 'footage')
			if not any([x in source for x in move_from]):
				raise NotImplementedError('Unsupported folder: %s' % source)
			dest = source
			for f in ('output', 'asset', 'footage'):
				dest = dest.replace(f, 'purgatory/'+f)

		if 'R' in source:
			# Guess this has already been purged, unless we're moving OUT of QArchive
			if version.status != 'purged':
				print version
				version

	sourcedir = Path(source).parent.normpath().bslash
	destdir = Path(dest).parent.normpath().bslash

	if not ASS and version.status in ('purged','missing') and action != 'move':
		# bug: What if this is set incorrectly and shit has NOT been moved
		print 'IGNORE: %s has status %s' % (version, version.status)
		return

	if sourcedir == destdir:
		# Some extra cleaning for cases where stuff has been purged but info
		# wasnt saved to qshot. Remove this soon
		if sourcedir.exists(): # Already purged, damnit
			set_ass_tag('Ass Purged', version)
			##if version.tagstr != u'Ass Purged':
			##	tags = [x for x in version.tagstr.split('#') if x and x not in ('Ass Purged', 'Ass Deleted')]
			##	tags.append('Ass Purged')
			##	version.tagstr = '#'.join(tags)
			##	version.commit()
		else:#if version.tagstr != u'Ass Deleted':
			##tags = [x for x in version.tagstr.split('#') if x and x not in ('Ass Purged', 'Ass Deleted')]
			##tags.append('Ass Deleted')
			##version.tagstr = '#'.join(tags)
			##version.commit()
			set_ass_tag('Ass Deleted', version)
		return

	if not sourcedir.exists():
		if ASS:
			if destdir.exists():
				set_ass_tag('Ass Purged', version)
			else:
				#print 'Source and target dir missing', version
				set_ass_tag('Ass Deleted', version)
				##tags = [x for x in version.tagstr.split('#') if x]
				##if 'Ass Purged' in tags:
				##	tags = [tags.pop(tags.index('Ass Purged'))]
				##if 'Ass Deleted' not in tags:
				##	tags.append('Ass Deleted')
				##version.tagstr = '#'.join(tags)
				##version.commit()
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
	if not ASS and not files:
		if destdir.files():
			register_already_purged_version(version, qshot_version, dest, sourcedir, destdir)
			return
		return 'Source folder is empty: '+sourcedir

	# before we start running a purge, set status on version to 'purging'
	# if that hasn't already been set, so that if it should fail midway, we can
	# know that is in the middle of a purge
	if not ASS:
		if action == 'move':
			version.status = 'moving'
			version.commit()
		else:
			version.status = 'purging'
			version.commit()

	# --------------------------------------------------------------------------
	# DO IT!
	command = ('robocopy /MOVE "{sourcedir}" "{destdir}" /E /R:0 /NP'.format(**locals()))
	print command

	go = os.system(command)
	go = 1
	##if go==16:
	##	return
	##print 'RESULT: %i - %s' % (go, RESULT_CODES.get(go, '?'))
	# --------------------------------------------------------------------------

	username = os.getenv('USERNAME')
	hostname = socket.gethostname()
	tm = round(time.time()-tm, 3)
	result_text = RESULT_CODES.get(go, '?')

	if ASS:
		name = ('%s ass %s (%i files)'
		        % (actioned.capitalize(), version.code, len(files)))
	else:
		name = ('%s version %s (%i files)'
		        % (actioned.capitalize(), version.code, len(files)))

	text = (('Source: {sourcedir}\n'
	         'Time: {tm}\n'
	         'Qshot version: {qshot_version}\n'
	         'Result: {go} ({result_text})')
	        .format(**locals())).replace('\\','/')

	activity_args = dict(code = actioned+'_version_%i' % entity.id,
                         name = name,
                         group = 'version_purge',
                         shotname = version.shotname,
                         shot_code = version.shotname,
                         shot_id = version.shot_id,
                         project_id = entity.project_id,
                         projectname = entity.projectname,
                         entity_code = entity.code,
                         entity_id = entity.id,
                         text = text,
                         data = {'sourcedir': str(sourcedir),
                                 'destdir': str(destdir),
                                 'files': [f.name for f in files],
                                 'version_id': int(entity.id),
                                 'qshot_version': qshot_version,
                                 'result_code': go})
	if ASS:
		activity_args['code'] = actioned+'_ass_%i' % entity.id
		activity_args['group'] = 'ass_purge'

	activity = m.Activity(**activity_args)
	activity.add_to_session()

	if ASS:
		##tags = [x for x in version.tagstr.split('#') if x and x not in ('Ass Purged', 'Ass Deleted')]
		##if 'Ass Purged' not in tags:
		##	tags.append('Ass Purged')
		##	version.tagstr = '#'.join(tags)
		set_ass_tag('Ass Purged', version)
	else:
		if action=='move':
			version.status = 'moved'
			version.path_base = dest
		else:
			version.status = 'purged'
		version.path_base = dest

	version.commit()
	activity.commit()

def set_ass_tag(what, version):
	tags = [x for x in version.tagstr.split('#') if x and x not in ('Ass Purged', 'Ass Deleted')]
	tags.append(what)
	tagstr = '#'.join(tags)
	if version.tagstr != tagstr:
		version.tagstr = tagstr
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
		version.path_root = 'R:/moved/N/kutoppen'
	else:
		version.status = 'purged'
		version.path_root = '\\\\qbackup02\\purgatory\\N/kutoppen'

	version.path_root = '\\\\qbackup02\\purgatory\\N/kutoppen'
	version.path_base = dest
	version.status = 'purged'
	version.commit()

##from qshot.sql.model import Version
##versions = Version.find(Version.id.in_([103591, 107253, 103589, 107251, 105926, 107252, 103549, 107250, 102193, 107249, 102182, 107248, 102078, 107247, 106782, 101582, 100641, 108147, 108019, 108029, 108058, 108146, 108919]))
##for v in versions:
##	fuck = v.path_base.replace(r'\\qbackup02\F\purgatory\qtemp\rendertemp\sabeltann\output', 'output')
##	fuck = fuck.replace(r'\\qfile02.qvisten.no\rendertemp\purgatory\sabeltann\output', 'output')
##	fitte = Path(v.path_root, fuck)
##	#print fitte.parent.exists(), fitte.parent

if __name__=='__main__':
	action = sys.argv[1]
	ids = map(int, sys.argv[2:])
	print __file__, ids
	for id in ids:
		purge_version(action, id)
