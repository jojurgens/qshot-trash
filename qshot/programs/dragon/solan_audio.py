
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
import qshot.programs.dragon.paths as drpaths
import qshot.apps.export_movie.export as export

import qconfig.environment as env
ffmpeg = env.getenv('ffmpeg') + '/bin/ffmpeg.exe'
rvio   = env.get_rv(rvio=True)
import subprocess
from qshot.lib.edl import f2t


def get_shot_audio(shots, head=6, tail=10, print_=False):
	if print_:
		import qshot.lib.prettytable
		headers = ('shotname,cut_in,cut_out,length,start,'
			       'end,head,tail,full_length,offset_sec').split(',')
		table = qshot.lib.prettytable.PrettyTable(headers)
		for h in headers:
			table.align[h] = 'r'

	cutlist = []
	hhead = head

	for i, shot in enumerate(shots):#[:2]:
		paths = drpaths.get_paths(shotname=shot.code, **shot.__dict__)
		if i == 0:
			head = 0
		else:
			head = hhead
		start = shot.cut_in - head
		end   = shot.cut_out + tail

		if i == len(shots)-1:
			tail = 0
			end = shot.cut_out + 0

		full_length = end - start + 1
		real_length = shot.cut_out - shot.cut_in + 1

##		# fmpeg seems to fail on extracting less than one second, or somewhere arond that
##		if full_length < 24:
##			full_length = 24
##			tail = full_length - (head + shot.cut_duration)

		args = {
		    'shot': shot,
		    'shotname': paths['shotname'],
		    'cut_in':    shot.cut_in,
		    'cut_out':   shot.cut_out,
		    'start':    start,
		    'end':      end,
		    'offset_sec': float(start)/-24.0,
		    'fps':      shot.project.fps,
		    'length':   shot.cut_duration,
		    'full_length': full_length,
		    'head':      head,
		    'tail':      tail,
		    'audio_seq': paths['audio_seq'].replace('.wav','-44khz-mono.wav'),
		    'audio_shot': Path(paths['audio_shot'] % (start,end, head, tail)),
		    'path_root': shot.project.path_root,
		    'path_base': paths['audio_shot'].replace(shot.project.path_root+'/',''),
			'rvio':      rvio
 		}
		args['movieproc'] = 'solid,red=.5,green=.5,blue=.5,start={start},end={end},fps=24.movieproc'.format(**args)
		cutlist.append(args)
		if print_:
			row = [args[k] for k in headers]
			table.add_row(row)

	if print_:
		print(table)

	return cutlist


def do_shot(shot,  db=True, commit=True, **args):
	#ff_command = '{ffmpeg} -i "{audio_seq}" -r 24 -ss {start_sec} -t {full_length_sec}  "{audio_shot}"'.format(**args)
	rv_command = '{rvio} [ {movieproc} {start}-{end} "{audio_seq}" -ao {offset_sec} ]  -fps 24 -o "{audio_shot}"'.format(**args)
	print rv_command

	if args['audio_shot'].exists():
		args['audio_shot'].remove()
	else:
		args['audio_shot'].parent.mkdir()
	pr = subprocess.Popen(rv_command)
	print pr.communicate()
	if not db:
		return ff_command


##	audiofile = None
##	if shot.audio_file and shot.audio_file.path_base == args['path_base']:
##		#shot.audio_file.retired = True
##		audiofile = shot.audio_file
##
##	if not audiofile:
##		audiofile = Audiofile(code='%s-%s' % (shot.projectname, shot.code),
##	                          shot = shot,
##	                          sourcefile = args['audio_seq'],
##	                          source_in = args['start'],
##	                          source_out = args['end'],
##	                          length = args['full_length'],
##	                          head = args['head'],
##	                          tail = args['tail'],
##	                          fps = args['fps'],
##	                          path_root = shot.project.path_root,
##	                          path_base = args['audio_shot'].lower().replace('n:/solan2','')
##	                          )
##		audiofile.add_to_session()
##	shot.audio = args['audio_shot']
##	shot.audio_offset = args['head']
##	audiofile.file_created = args['audio_shot'].created().datetime

##	if commit:
##		Shot.commit()
##	return ff_command, audiofile

if __name__=='__main__':
	shots = Shot.find(Shot.projectname=='solan2',
	                  Shot.seqname=='q002.0',
	                  joinedload='audio_file')
	cutlist = get_shot_audio(shots, print_=True)

	for cut in cutlist:
		do_shot(**cut)

"""

				args = {
					'ffmpeg':   ffmpeg,
					'rvio_hv':  ffmpeg,
					'shot': shot,
					'shotname': paths['shotname'],
					#'audio_seq_encoded': audio_seq_encoded,
					'cut_in':    shot.cut_in,
					'cut_out':   shot.cut_out,
					'length':   shot.cut_duration,
					'start':    start,
					'end':      end,
					'fps':      shot.project.fps,
					'start_sec': float(start)/24.0,
					'offset_sec': float(start)/-24.0,
					'start_tc':  f2t(start),
					'end_tc':    f2t(end),
					'end_sec':   float(end+1)/24.0,
					#'length_sec': full_length/24.0,
					#'length':     full_length,
					'full_length':     full_length,
					'full_length_tc': f2t(full_length),
					'full_length_sec': (float(full_length)/24.0),
					'head':      head,
					'tail':      tail,
					'audio_seq': paths['audio_seq'],
					'audio_shot': Path(paths['audio_shot'] % (head, tail)),
					'mov': Path((paths['audio_shot'] % (head, tail)).replace('wav','mov')),
					'path_root': shot.project.path_root,
					'path_base': paths['audio_shot'].replace(shot.project.path_root+'/','')
					#'audio_shot': Path(args['audio_shot'] % (head, tail))
				}
"""

##	audio_seq = drpaths.get_paths(shotname=shots[0].code, **shots[0].__dict__)['audio_seq']
##	audio_seq_encoded = audio_seq.replace('.wav', '_ffmpeg.wav')
##	if not audio_seq_encoded.exists():
##		ff_command = '{ffmpeg} -i "{audio_seq}" "{audio_seq_encoded}"'.format(**locals())
##		pr = subprocess.Popen(ff_command)
##		print pr.communicate()