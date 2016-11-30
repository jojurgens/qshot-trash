from takefolders import MASTERS, EXTRA_TITS
import qshot.entities.version.scan_folders4 as scan
from qshot import Path
import qshot.lib.qpath.imseq_fast as qpath_imseq
import qshot.lib.qpath._scandir.scandir as scandir

def get_takedirs():
	TAKES = {}
	EXTRA_DRIT = {}
	TITS_DIRS = []
	for f in Path(r'N:\knerten4\footage\takes').dirs():
		if f.name[0].isdigit():
			takedirs = Path(f, 'master').dirs()
			for tdir in takedirs:
				seq, take = tdir.up(2).name, tdir.name
				if seq=='2C':
					seq = '02C'
				if seq=='7E':
					seq = '07E'
				name = '%s-%s' % (seq, take)
				scanner = scandir.scandir(tdir)
				files = [x for x in scanner]

				imseqs = qpath_imseq.extract_sequences(files, minimum_length=2)
				if len(imseqs) == 1:
					EXTRA_DRIT[name] = imseqs
				else:
					TAKES[name] = imseqs
					print tdir
					TITS_DIRS.append(tdir)


	for name, imseqs in TAKES.items():
		if len(imseqs) != 2:
			print 'imseq wrong length', name
	for name, imseqs in EXTRA_DRIT.items():
		if len(imseqs) > 1:
			print 'extras wrong length', name
	TAKES
	##takes = Path(__file__).parent / 'takes.pcl'
	##takes.write([TAKES, EXTRA_DRIT], pickle=True)

if __name__=='__main__':
	for i, tit in enumerate(EXTRA_TITS):
		print ' - ' * 50
		print 'SCAN',i
		#s000.0-master_takes
		scan.scan_shot('knerten4', 's000.5-extra_plates', 'shoot',
			                   create_thumbnails = True,
			                   renderdir=tit)