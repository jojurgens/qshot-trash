# s:\pipeline\qscripts\qshot\qshot-3.7.0\qshot\apps\export_versions_to_mov\scripts\mayamov_export__update_qshot.py
from __future__ import print_function

import os, sys, imp
from qshot.qsix import unicode
from qshot.qsix import range2
# -----------------------------------------------------------------------------
if __name__=='__main__':
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()
	del imp, startup
# -----------------------------------------------------------------------------

from qshot import api, Path
import qshot.projectpaths.fix_paths as fp
import qshot.projectpaths.version_path as vp

def renumber_frames(v, files, target_date):
	#if not len(files)==v.length:
	#	raise Exception(v.code + ': WRONG LENGTH: qshot: %i, on disk %i - %s' % (v.length, len(files), files[0].parent))

	imseq_start = int(files[0].stem.split('.')[-1])
	imseq_end = int(files[-1].stem.split('.')[-1])
	new_range = range2(v.source_in, v.source_out+1)
	if imseq_start==v.source_in and imseq_end==v.source_out:
		#raise Exception(files[-1] + ': Same framerange')
		return True
	if imseq_start in new_range or imseq_end in new_range:
		if imseq_end >= new_range[0]:
			return renumber_frames2(v, files, target_date, new_range)
		else:
			raise Exception(files[-1] + ': Overlapping framerange')

	for i, f in enumerate(files): # i,f = 0, files[0]
		#isinstance(f, Path)
		new_filename = '.'.join(f.stem.split('.')[:-1])
		new_filename += '.%05d.jpg' % new_range[i]
		f = f.renamefile(new_filename)
		if target_date:
			f.set_time(target_date)
	return True

def renumber_frames2(v, files, target_date, new_range):
	for i, f in enumerate(files): # i,f = 0, files[0]
		files[i] = f.renamefile(f.name+'-temp')

	for i, f in enumerate(files): # i,f = 0, files[0]
		new_filename = '.'.join(f.stem.split('.')[:-1])
		new_filename += '.%05d.jpg' % new_range[i]
		f = f.renamefile(new_filename)
		if target_date:
			f.set_time(target_date)
	return True

if __name__=='__main__':
	import argparse
	parser = argparse.ArgumentParser()
	parser.add_argument('-version', type=int)
	parser.add_argument('-source', type=str)
	parser.add_argument('-dest', type=str)
	parser.add_argument('-audio', type=str)
	args = parser.parse_args()

	version = api.find_one('Version', id=args.version)
	if version.blast_version==66:
		sys.exit(0)
	dest = Path(args.dest)
	audio = Path(args.audio)
	if not dest.parent.exists():
		raise OSError('Missing %s' % dest.parent)
	pattern = dest.name.replace('%05d', '*')
	files = dest.parent.files(pattern)
	if not files:
		raise OSError('Missing files')
	if not audio.exists():
		raise OSError('Missing %s' % audio)

	target_date = Path(args.source).modified().datetime

	if renumber_frames(version, files, target_date):
		print('happy cock')
		try:
			metadata = eval(version._metadata)
		except:
			metadata = {}
		metadata2 = metadata.copy()
		metadata2['original_mov_data'] = {
			'blast': metadata2.pop('blast', {}),
			'media': metadata2.pop('media', {}),
			'audio_attrs': metadata2.pop('audio_attrs', {})
		}
		metadata2.update({
			'converted_mov': True,
			'new_path': dest.str,
			'new_audio': audio.str,
			'original_audio': version.audio,
			'original_audio_offset': version.audio_offset,
		})
		version.setattr('_metadata', unicode(metadata2))
		version.setattr('blast_version', 66)
		version.commit()
	else:
		raise RuntimeError('Sad fucker')