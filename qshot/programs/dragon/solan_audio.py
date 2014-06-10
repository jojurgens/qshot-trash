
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
from qshot.programs.dragon import HEAD, TAIL, OFFSET
import qshot.programs.dragon.paths as drpaths
import qshot.apps.export_movie.export as export

import qconfig.environment as env
ffmpeg = env.getenv('ffmpeg') + '/bin/ffmpeg.exe'
RVIO   = env.get_rv(rvio_hw=True)
import subprocess
from qshot.lib.edl import f2t



def get_shot_audio(shots, head=HEAD, tail=TAIL, print_=False):
	cutlist = []
	hhead = head

	for i, shot in enumerate(shots):#[:2]:
		paths = drpaths.get_paths(shotname=shot.code, **shot.__dict__)
		if i == 0:
			pre_silence = head # + OFFSET
			head = 0
		else:
			head = hhead
			pre_silence = 0
		start = shot.cut_in - head
		end   = shot.cut_out + tail# + pre_silence

		if i == len(shots)-1:
			tail = 0
			end = shot.cut_out + 0

		length_full = end - start + 1
		length_real = shot.cut_out - shot.cut_in + 1

		start += OFFSET
		end += OFFSET
		args = {
		    'shot':        shot,
		    'shotname':    shot.code,
		    'start':       start,
		    'end':         end,
		    'cut_in':      shot.cut_in + OFFSET,
		    'cut_out':     shot.cut_out + OFFSET,
		    'offset_sec':  float(start)/-24.0,
		    'fps':         shot.project.fps,
		    'length_full': length_full,
		    'length_real': length_real,
		    'dur':         shot.cut_duration,
		    'pre_silence': pre_silence,
		    'head':        head,
		    'tail':        tail,
		    'audio_seq':   paths['audio_seq'],#.replace('.wav','-44khz-mono.wav'),
		    'audio_shot':  Path(paths['audio_shot'] % (start+pre_silence,end+pre_silence,
		                                               head, tail)),
		    'path_root':   shot.project.path_root,
		    'path_base':   paths['audio_shot'].replace(shot.project.path_root+'/',''),
			'rvio':        rvio
 		}
		args['movieproc'] = 'solid,red=1,green=1,blue=1,start={start},end={end},fps={fps}.movieproc'.format(**args)
		args['rv_command'] = ('{rvio} [ {movieproc} {start}-{end} "{audio_seq}"'
				              ' -ao {offset_sec} ]'
		                      ' -fps {fps} -o "{audio_shot}"').format(**args)
		cutlist.append(args)

	return cutlist


def export_shot_audio(audio_seq, audio_shot, start, end, offset_sec, fps,
                      skip_existing=True, overwrite=False, **swallow):
##	if args['pre_silence']:
##		# if this is the first shot and we're using handles, add the pre_silence
##		# for the corresponding number of frames before the shot's audio
##		rv_command = ('{rvio} '
##		              '[ solid,red=1,green=1,blue=1,start=0,end={pre_silence},fps={fps}.movieproc ] '
##		              '[ {movieproc} {cut_in}-{end} "{audio_seq}" -ao {offset_sec} ] '
##		              '-fps {fps} -o "{audio_shot}"').format(**args)
##	else:
##	rv_command = ('{rvio} [ {movieproc} {start}-{end} "{audio_seq}" -ao {offset_sec} ] '
##                  '-fps {fps} -o "{audio_shot}"').format(**args)
	rvio = RVIO
	movieproc = 'solid,red=1,green=1,blue=1,start={start},end={end},fps={fps}.movieproc'.format(**locals())
	rv_command = ('{rvio} [ {movieproc} {start}-{end} "{audio_seq}"'
				              ' -ao {offset_sec} ]'
		                      ' -fps {fps} -o "{audio_shot}"').format(**locals())

	audio_shot.parent.mkdir()

	if audio_shot.exists():
		if skip_existing:
			return False
		elif not overwrite:
			raise OSError(audio_shot+' exists')

	print rv_command
	pr = subprocess.Popen(rv_command)
	print pr.communicate()

	return True

def create_audiofile_db(args, commit=True):
	shot = args['shot']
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
                          sourcefile = args['audio_seq'],
                          source_in  = args['start'],
                          source_out = args['end'],
                          cut_in     = args['cut_in'],
                          cut_out    = args['cut_out'],
                          length     = args['length_full'],
                          head       = args['head'],
                          tail       = args['tail'],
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
	headers = ('shotname,cut_in,cut_out,length_real,length_full,'
	           'start,end,head,tail,audio_name').split(',')
	table = qshot.lib.prettytable.PrettyTable(headers)
	for h in headers:
		table.align[h] = 'r'

	for cut in cutlist:
		cut = cut.copy()
		cut['audio_name'] = cut['audio_shot'].name
		row = [cut[k] for k in headers]
		table.add_row(row)
	print table

def main(projectname, seqname, shots=None):
	shots = shots or Shot.find(Shot.projectname==projectname,
	                           Shot.seqname==seqname,
	                           joinedload='audio_file')

	import qshot.programs.dragon.cuts as cuts
	cutlist = cuts.get_cutlist(projectname, seqname)

	for cut in cutlist:
		cut['written'] = export_shot_audio(skip_existing=True, **cut)
		cut['db'] = create_audiofile_db(cut, False)
	Shot.commit()

	print_table(cutlist)
	return cutlist

if __name__=='__main__':
	main('solan2', 'q349.8')