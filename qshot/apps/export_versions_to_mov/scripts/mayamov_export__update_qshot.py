import sys
from qshot import api, Path
import qshot.projectpaths.fix_paths as fp
import qshot.projectpaths.version_path as vp
import qshot.apps.export_versions_to_mov.deadline_jobtypes as jobtypes
import mayamov_export as fuckthis
HAPPY_FUCKMONKEY = []
def renumber_frames(v, outpath):
	files = outpath.parent.listdir('*.jpg')
	if not files:
		print(v.code + ': NO FUCKING FILES')
		return
	if not len(files)==v.length:
		print(v.code + ': WRONG FUCKING LENGTH: qshot: %i, on disk %i - %s' % (v.length, len(files), outpath))
		return

	imseq_start = int(files[0].stem.split('.')[-1])
	imseq_end = int(files[-1].stem.split('.')[-1])
	new_range = range(v.source_in, v.source_out+1)
	if imseq_start==v.source_in and imseq_end==v.source_out:
		return True
	if imseq_start in new_range or imseq_end in new_range:
		print(v.code + ': OVERLAPPING FUCKING LENGTH')
		return

	for i, f in enumerate(files): # i,f = 0, files[0]
		#isinstance(f, Path)
		new_filename = '.'.join(f.stem.split('.')[:-1])
		new_filename += '.%05d.jpg' % new_range[i]
		f.renamefile(new_filename)
	HAPPY_FUCKMONKEY.append((v, outpath))
	return True


if __name__=='__main__':
	version_id = sys.argv[1]
	version = api.find_one('Version', id=version_id)
	outpath = Path(os.getenv('VERSION_PATH'))
	audiopath = Path(os.getenv('AUDIO_PATH'))
	if not outpath.exists():
		raise OSError('Missing %s' % outpath)
	if not audiopath.exists():
		raise OSError('Missing %s' % audiopath)

	if fuckthis.renumber_frames(v, outpath):
		print('happy cock')
		#v.setattr('blast_version', -666)
	else:
		raise RuntimeError('Sad fucker')