import os, time, socket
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
		return
	if version.status in ('purged','missing'):
		return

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
			return

		return 'Source folder does not exist: '+sourcedir
	files = sourcedir.files()
	if not files:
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


if __name__=='__main__':
	for id in [26939, 26941, 27029, 27030, 27031, 27032, 26907, 27044, 27039, 27111, 27082, 27153, 27172, 27163, 27166, 27168, 27169, 27167, 27180, 27181, 27201, 27243, 27244, 27209, 27202, 27203, 27207, 27212, 27211, 27214, 27220, 27215, 27217, 27216, 27218, 27221, 27219, 27222, 27228, 27225, 27233, 27742, 27274, 27347, 27348, 27349, 27343, 27342, 27350, 27362, 27366, 27400, 27381, 27378, 27377, 27384, 27401, 27419, 27421, 27490, 27447, 27485, 27488, 27486, 27489, 27741, 27554, 27562, 27561, 27553, 27551, 27552, 27555, 27556, 27558, 27557, 27559, 27560, 27563, 27570, 27564, 27565, 27566, 27866, 27794, 27773, 27775, 27771, 27777, 27779, 27781, 27784, 27819, 27831, 27832, 27841, 27845, 27820, 27823, 27772, 27774, 27778, 27780, 27782, 27785, 27787, 27788, 27789, 27790, 27827, 27791, 27821, 27822, 27826, 27824, 27825, 27828, 27833, 27792, 27829, 27793, 27830, 27834, 27838, 27835, 27836, 27837, 27839, 27840, 27843, 27842, 27844, 27925, 27927, 27926, 27928, 27929, 28065, 29008, 28047, 28059, 28088, 28061, 28064, 28066, 28109, 28067, 28070, 28069, 28071, 28072, 28077, 28076, 28079, 28083, 28082, 28084, 28085, 28087, 28092, 28089, 28093, 28094, 28104, 28107, 28115, 28143, 28154, 28152, 28147, 28145, 28144, 28156, 28162, 28161, 28182, 28190, 28213, 28638, 28319, 28321, 28324, 28325, 28326, 28327, 28329, 28341, 28356, 28334, 28349, 28351, 28361, 28449, 28510, 28464, 28471, 28546, 28505, 28501, 28537, 28547, 28545, 28538, 28541, 28567, 28573, 28665, 28666, 28667, 28704, 28729, 28708, 28706, 28707, 28777, 28911, 29066, 28941, 28918, 28929, 28934, 28937, 28944, 29287, 29624, 29813]:
		purge_version(id)