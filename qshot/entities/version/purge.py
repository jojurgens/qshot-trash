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
	version = resolve('Version', version)

	source = '%s/%s' % (version.path_root, version.path_base)
	source = source.replace('\\','/')
	dest = source.replace('N:/', 'R:/purgatory/N/').replace('n:/', 'R:/purgatory/N/')

	sourcedir = Path(source).parent
	destdir = Path(dest).parent

	if not sourcedir.exists():
		return 'Source folder does not exist: '+sourcedir
	files = sourcedir.files()
	if not files:
		return 'Source folder is empty: '+sourcedir

	command = ('robocopy /MOVE "{sourcedir}" "{destdir}" /E /R:0 /NP'.format(**locals()))

	go = os.system(command)
	if go==16:
		return
	print 'RESULT: %i - %s' % (go, RESULT_CODES.get(go, '?'))

	username = os.getenv('USERNAME')
	hostname = socket.gethostname()
	tm = round(time.time()-tm, 3)
	qshot_version = __version__
	result_text = RESULT_CODES.get(go, '?')

	name = 'Purged version %s/%s (%i files) - result: %i'\
	    % (version.projectname, version.code, len(files), go)

	text = ('Source: {sourcedir}\n'
	        'Target: {destdir}\n'
	        'Time: {tm}\n'
	        'Qshot version: {qshot_version}\n'
	        'Result: {go} ({result_text})').format(**locals())

	print '='*80
	print name
	print text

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
	for id in [12578, 12643, 12837, 12998, 13000, 13001, 13044, 13045, 13910, 13942, 13944, 17669, 17670, 17671, 17672, 17673, 17674, 17675, 18052, 18053, 18054, 18055, 18056, 18057, 18758, 18759, 18760, 18761, 18763, 18764, 18765, 18766, 18767, 18768, 18769, 18770, 18771, 18774, 18775, 18776, 18904, 18905, 18906, 18907, 18908, 18910, 18911, 18913, 18915, 18916, 18917, 18918, 18919, 18920, 18942, 19026, 19098, 19100, 19105, 19109, 19144, 19290, 19329, 19332, 19356, 19380, 19381, 19385, 19386, 19387, 19400, 19402, 19403, 19404, 19405, 19406, 19407, 19408, 19409, 19410, 19411, 19413, 19414, 19415, 19416, 19417, 19418, 19419, 19420, 19421, 19442, 19470, 19688, 19690, 19691, 19694, 19700, 19951, 20453, 20494, 20495, 21197, 21198, 21254, 21255, 21256, 21257, 21334, 21596, 21603, 21604, 21605, 21606, 21671, 21672, 21673, 21674, 21675, 21677, 21678, 21679, 21680, 21681, 21700, 21701, 21704, 21705, 21706, 22045, 22046, 22051, 22052, 22053, 22054, 22055, 22056, 22416, 22428, 22435, 22446, 22468, 22469, 22470, 22472, 22506, 22507, 22588, 22589, 22682, 22734, 22799, 22800, 22801, 22802, 22803, 22804, 22805, 22806, 22807, 22808, 22809, 22810, 22813, 22814, 22815, 22816, 22817, 22818, 22819, 22877, 22878, 22880, 22881, 22882, 22883, 22884, 22885, 22886, 22887, 22888, 22889, 22957, 22958, 22959, 22960, 22961, 22962, 22963, 23185, 23186, 23187, 23192, 23200, 23201, 23202, 23204, 23205, 23254,
	           23308, 23309, 23412, 23438, 23471, 23485, 23489, 23490, 23494, 23522, 23525, 23532, 23533, 23550, 23554, 23559, 23572, 23582, 23583, 23584, 23590, 23591, 23592, 23593, 23599, 23600, 23606, 23610, 23614, 23615, 23616, 23617, 23623, 23877, 23878, 23881, 23882, 23883, 23884, 23885, 23886, 24007, 24008, 24019, 24021, 24027, 24028, 24037, 24051, 24052, 24053, 24300, 24347, 24348, 24349, 24520, 24531, 24538, 24539, 24554, 24558,
	           24559, 24560, 24561, 24564, 24565, 24566, 24567, 24581, 24589, 24590, 24591, 24593, 24596, 24656, 24657, 24658, 24661, 24662, 24663, 24664, 24669, 24670, 24684, 24687, 24688,
	           24689, 24699, 24700, 24702, 24731, 24732, 24739, 24740, 24742, 24743, 24744, 24747, 24749, 24751, 24754, 24757, 24760, 24761, 24762, 24763, 24766, 24768, 24769, 24770, 24772, 24773, 24774, 24776, 24777, 24778, 24780, 24781, 24782, 24783, 24784, 24785, 24786, 24787, 24788, 24789, 24790, 24791, 24793, 24795, 24796, 24797, 24798, 24799, 24800, 24802, 24805, 24808, 24811, 24813, 24814, 24815, 24817, 24819, 24820, 24822, 24823, 24824, 24826, 24828, 24829, 24830, 24831, 24832, 24833, 24834, 24835, 24836, 24837, 24838, 24839, 24840, 24841, 24847, 25097, 25098, 25103, 25131, 25133, 25134, 25136, 25137, 25138, 25139, 25140, 25141, 25142, 25143, 25170, 25172, 25259, 25269, 25430, 25501, 25541, 25550, 25565, 25568, 25573, 25578, 25656, 25658, 25659, 25661, 25662, 25663, 25664, 25665, 25666, 25667, 25668, 25669, 25670, 25671, 25682, 25686, 25688, 25699, 25709, 25711, 25740, 25741, 25742, 25747, 25748, 25749, 25750, 25751, 25753, 25754, 25755, 25756, 25757, 25758, 25760, 25773, 25859, 25860, 25861, 25888, 25893, 25894, 25900, 25966, 25973, 25974, 25975, 25976, 25977, 25978, 25980, 25981, 25982, 25984, 25985, 25996, 25997, 26236, 26250, 26251, 26252, 26254, 26255, 26256, 26257, 26258, 26259, 26260, 26262, 26263, 26268, 26271, 26273, 26274, 26285, 26290, 26291, 26426, 26477, 26531, 26539, 26540, 26541, 26542, 26543, 26544, 26557, 26561, 26573, 26575, 26576, 26577, 26578, 26579, 26581, 26582, 26583, 26590, 26598, 26599, 26603, 26623, 26625, 26638, 26668, 26670, 26671, 26672, 26673, 26677, 26678, 26679, 26723, 26724, 26725, 26726, 26730, 26732, 26738, 26739, 26743, 26749, 26752, 26780, 26783, 26784, 26786, 26787, 26788, 26789, 26792, 26797, 26807, 26816, 26839, 27247]:
		purge_version(id)