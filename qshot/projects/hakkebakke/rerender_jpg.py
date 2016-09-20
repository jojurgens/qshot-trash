# -*- coding: utf-8-*-
import os, time
import qshot
from qshot import Path
import qshot.api as api
import qshot.programs.dragon.paths as take_paths
import qshot.apps.export_shots_to_mov.submit as submit
RVIO = 'S:/pipeline/programfiles/rv/rv-win32-x86-3.12.20/bin/rvio.exe'

"""
BATCH_COMMANDS = [
    {'command': '"S:/pipeline/programfiles/rv/rv-win32-x86-3.12.20/bin/rvio.exe" S:\\pipeline\\qube\\temp\\rv_Carl\\2016-09-20\\14\\39b66751-7f2d-11e6-9dae-a0d3c121fdc2.rv  -outfps 24  -codec "avc1"  -quality 0.9  -outgamma 0.8  -rthreads 6  -resize 1280 0   -v  -o "\\\\smfile01\\feature\\hakkebakke\\editorial\\sequences\\q011.7\\shots\\comp\\q011.7_s036.0_comp.mov"',
     'movie': 'G:/hakkebakke/editorial/sequences/q011.7/shots/comp/q011.7_s036.0_comp.mov',
     'movie_date': datetime.datetime(2016, 9, 20, 11, 18, 43, 1),
     'shot_code': u'q011.7_s036.0',
     'shot_id': 25084L,
     'version_code': u'q011.7_s036.0_comp_v001',
     'version_id': 52322L}]
"""

if __name__=='__main__':
	VERSIONS = api.find('Version', id=[45176, 45985, 44355, 46329, 45986, 45874, 45003, 44437, 44409, 44560, 44874, 46837, 46330, 45987, 45707, 44947, 46754, 45584, 44413, 44044, 44889, 43908, 43732, 45009, 45988, 44944, 44179, 45177, 44928, 45178, 45103, 47051, 44687, 44337, 45104, 44237, 44043, 44631, 44632, 44633, 44040, 44688, 44722, 44600, 47052, 45585, 44248, 45105, 46593, 45875, 46051, 46164, 45618, 44875, 44859, 45106, 45107, 45108, 45109, 44880, 45110, 44881, 46431, 46560, 46554, 46555, 46556, 46557, 46640, 46666, 46558, 46533, 44903, 44892, 46642, 44893, 46559, 45111, 46315, 46322, 46368, 45993, 46432, 46332, 40298, 45112, 45588, 43733, 45113, 45114, 45589, 45115, 45116, 44860, 45096, 44245, 45748, 44689, 44401, 45591, 44402, 45094, 44403, 45703, 44404, 45188, 43734, 45704, 44405, 45095, 44861, 45179, 44406, 46119, 46120, 45117, 44794, 44461, 44777, 44634, 44419, 45118, 44424, 44425, 45119, 44423, 44420, 44421, 44422, 45994, 46131, 45705, 45777, 45706, 45010, 45523, 44158, 43961, 45283, 45271, 45286, 46843, 45950, 46095, 46333, 45272, 44990, 46334, 46335, 45827, 45180, 44863, 44864, 44207, 45120, 44192, 40262, 44204, 45121, 44193, 45122, 44170, 45123, 44180, 45124, 43736, 43737, 44470, 43702, 44515, 44601, 44115, 44602, 45125, 44171, 43703, 44603, 44721, 46336, 45474, 44159, 44302, 44183, 43698, 43824, 43696, 43825, 43688, 46597, 46598, 43892, 43738, 43739, 43740, 46599, 43741, 46600, 43742, 43627, 40411, 44319, 44950, 46601, 40299, 44160, 45996, 40782, 40519, 40872, 44865, 44614, 44725, 44738, 44459, 44920, 45496, 44168, 45126, 45498, 40301, 45127, 45128, 45129, 45130, 45131, 45132, 40263, 45133, 45134, 40264, 45135, 40265, 40520, 45136, 40339, 44866, 44628, 44867, 43889, 43962, 46725, 44684, 44973, 45592, 45997, 46467, 45973, 46010, 44276, 45152, 44685, 44513, 45999, 44114, 44739, 44868, 44615, 44740, 44054, 44030, 44869, 45749, 44282, 44116, 43911])
	#VERSIONS = api.find('Version', id=[44600, 45950])

	entries = []
	for v in VERSIONS:
		path = v.path_fullres
		if 'dpx' in v._filetypes and 'exr' in v._filetypes:
			path = path.replace('.dpx', '.exr')
		target = path.replace('.exr', '.JPEG')

		entries.append({
			'command': ('"{rvio}" "{path}" -v -outsrgb -o {target}'\
			            .format(rvio=RVIO, path=path, target=path.replace('.exr', '.JPEG'))),
			'output': target,
			'delete_existing': {'parent_dir': Path(path).parent,
			                    'match': '*.jpeg'}
		})
	entries, batchfile, job = submit.submit_batch_command(projectname='hakkebakke',
		                                                  entries=entries,
		                                                  qube=True)
	##time.sleep(1)
	##entries2, batchfile2, job2 = submit.submit_batch_command(projectname='hakkebakke',
	##                                                         entries=entries,
	##                                                         qube=True)
	print batchfile
	print 'qube:', job
	##print basestring


