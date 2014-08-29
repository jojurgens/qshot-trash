
# ------------------------------------------------------------------------------
# set sys.path
import os,sys,imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------


from qshot.sql.model import Shot, Audiofile
from qshot import Path
from qshot.programs.dragon.config import HEAD, TAIL, OFFSET
import qshot.programs.dragon.paths as drpaths
import qshot.apps.export_movie.export as export

import qconfig.environment as env
ffmpeg = env.getenv('ffmpeg') + '/bin/ffmpeg.exe'
RVIO   = env.get_rv(rvio_hw=True)
import subprocess
from qshot.lib.edl import f2t


def export_shot_audio(audio_seq='', audio_shot='',
                      start=0, length_audio=-1, offset_sec=-1, fps=-1,
                      skip_existing=True, overwrite=False, callback=None,
                      **swallow):
	rvio = RVIO
	movieproc = 'solid,red=1,green=1,blue=1,start={start},end={length_audio},fps={fps}.movieproc'.format(**locals())
	rv_command = ('{rvio} [ {movieproc} {start}-{length_audio} "{audio_seq}" -ao {offset_sec} ]'
	              ' -fps {fps} -o "{audio_shot}"').format(**locals())

	audio_shot.parent.mkdir()

	if audio_shot.exists():
		if skip_existing:
			return False
		elif not overwrite:
			if callback:
				return callback('Warning', 'Shot audio already exists: ' + Path(audio_shot).name)
			raise OSError('Shot audio already exists: ' + audio_shot)

	if not audio_seq.exists():
		#if error_callback:
		#	return error_callback('Sequence audio missing: ' + audio_seq)
		raise OSError('Sequence audio missing: ' + audio_seq)


	print rv_command
	pr = subprocess.Popen(rv_command)
	print pr.communicate()
	if callback:
		callback('Info', 'Exported ' + Path(audio_shot).name)

	return True

def create_audiofile_db(args, commit=True):
	shot = args.pop('shot')
	audiofile = None
	path_root = shot.project.path_root,
	path_base = args['audio_shot'].lower().replace('n:/solan2','')
	if shot.audio_file \
	   and path_base == args['path_base'] and path_root == args['path_root']:
		#shot.audio_file.retired = True
		audiofile = shot.audio_file

	#if not audiofile:
	audiofile = Audiofile(code='%s-%s' % (shot.projectname, shot.code),
                          shot       = shot,
	                      data       = args,
                          sourcefile = args['audio_seq'],
                          #source_in  = args['take_in'],
                          #source_out = args['take_out'],
                          #shot_in    = args['shot_in'],
                          #shot_out   = args['shot_out'],
                          length     = args['length_audio'],
	                      head       = args['head'],
	                      tail       = args['tail'],
	                      offset_seconds = args['offset_sec'],
	                      offset_microseconds = int((args['offset_sec'] / args['fps']) * 1000000),
                          fps        = args['fps'],
                          path_root  = shot.project.path_root,
                          path_base  = path_base)
	audiofile.add_to_session()

	shot.audio = args['audio_shot']
	shot.audio_offset = args['head']
	audiofile.file_created = args['audio_shot'].created().datetime

	if commit:
		Shot.commit()
	return audiofile



def print_table(cutlist):
	import qshot.lib.prettytable
	headers = ('code,take_in,take_out,length_audio,head,tail,offset_seconds,offset_microseconds,'
	           'shot_id,path_base').split(',')
	table = qshot.lib.prettytable.PrettyTable(headers)
	for h in headers:
		table.align[h] = 'r'

	for cut in cutlist:
		cut = cut.copy()
		for k, v in cut['db'].DATA.items():
			cut[k] = v
		cut['code'] = cut['db'].code # wtf
		cut['offset_seconds'] = cut['db'].offset_seconds # wtf
		cut['offset_microseconds'] = cut['db'].offset_microseconds # wtf
		cut['shot_id'] = cut['db'].shot_id # wtf

		#line = cut['db'].DATA.copy()
		#line['audio_name'] = cut['audio_shot'].name
		#line.update(cut['db'].DATA)
		row = [cut[k] for k in headers]
		table.add_row(row)
	print table


def main(projectname, seqname, shots=None, skip_existing=True,
         overwrite=False, callback=None):
	shots = shots or Shot.find(Shot.projectname==projectname,
	                           Shot.seqname==seqname,
	                           joinedload='audio_file')

	import qshot.programs.dragon.cuts as cuts
	cutlist = cuts.get_cutlist(projectname, seqname)

	for cut in cutlist:
		shot = cut['shot']
		cut['written'] = export_shot_audio(overwrite=overwrite,
		                                   skip_existing=skip_existing,
		                                   callback=callback,
		                                   **cut)
		create_audiofile_db(cut, commit=False)
		shot.audio = '%s/%s' % (cut['path_root'], cut['path_base'])
		shot.audio_offset = 0
	Shot.commit()

	try:
		print_table(cutlist)
	except Exception as err:
		print 'print_table failed (none-critical):', err

	return cutlist



if __name__=='__main__':
	main('solan2', 'q349.8', skip_existing=False, overwrite=True)