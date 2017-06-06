from takefolders import MASTERS, EXTRA_TITS
import qshot.entities.version.scan_folders4 as scan
from qshot import Path
import qshot.lib.qpath.imseq_fast as qpath_imseq
import qshot.lib.qpath._scandir.scandir as scandir

if __name__=='__main__':
	for i, tit in enumerate(EXTRA_TITS):
		if '/13' in tit:
			print ' - ' * 50
			print 'SCAN',i
			#s000.0-master_takes
			scan.scan_shot('knerten4', 's013.1 vfx', 'shoot', create_thumbnails = True, renderdir=tit)