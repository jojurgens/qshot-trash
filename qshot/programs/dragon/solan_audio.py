from qshot.sql.model import Shot, Audiofile
from qshot import Path
import qshot.programs.dragon.paths as drpaths
import qshot.apps.export_movie.export as export


import qconfig.environment as env
ffmpeg = env.getenv('ffmpeg') + '/bin/ffmpeg.exe'
rvio_hv = env.get_rv(rvio_hw=True)
import subprocess
from qshot.lib.edl import f2t


def get_shot_audio(shots, head=10, tail=10, print_=False):
	if print_:
		import qshot.lib.prettytable
		headers = ('shotname,cut_in,cut_out,length,'
			       'start,end,head,tail,full_length').split(',')
		table = qshot.lib.prettytable.PrettyTable(headers)
		for h in headers:
			table.align[h] = 'r'

	cutlist = []
	hhead = head

	for i, shot in enumerate(shots):#[:2]:
		paths = drpaths.get_paths(shotname=shot.code, **shot.__dict__)
		start = shot.cut_in - head
		end   = shot.cut_out + tail
		if i == 0:
			head = 0
			start = shot.cut_in # if edit_in is 0
		else:
			head = hhead

		if i == len(shots)-1:
			tail = 0
			end = shot.cut_out + 0

		full_length = end - start + 1
		real_length = shot.cut_out - shot.cut_in + 1

		#if shot.code=='q002.0_s006.0':
		#	print shot.cut_in, shot.cut_out, shot.cut_duration

		# fmpeg seems to fail on extracting less than one second, or somewhere arond that
		if full_length < 24:
			full_length = 24
			tail = full_length - (head + shot.cut_duration)

		#args['audio_shot'] = Path(args['audio_shot'] % (head, tail))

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
		    #'start_sec': start/24.0,
		    'start_tc':  f2t(start),
		    'end_tc':    f2t(end),
		    #'end_sec':   end/24.0,
		    #'length_sec': full_length/24.0,
		    #'length':     full_length,
		    'full_length':     full_length,
		    'full_length_tc': f2t(full_length),
		    'head':      head,
		    'tail':      tail,
		    'audio_seq': paths['audio_seq'],
		    'audio_shot': Path(paths['audio_shot'] % (head, tail)),
		    'path_root': shot.project.path_root,
		    'path_base': paths['audio_shot'].replace(shot.project.path_root+'/','')
		    #'audio_shot': Path(args['audio_shot'] % (head, tail))
 		}
		#args['movieproc'] = ('solid,red=.5,green=.5,blue=.5,start={start},'
		#                     'end={end},fps=24.movieproc').format(**args)
		#print '{shotname}  cut_in: {cut_in:>4}, cut_out: {cut_out:>4}, cut_duration: {cut_duration:>4} - start: {start:>4}, end: {end:>4}, length: {length:>4}, head/tail: {head:>2}/{tail:>2}'.format(**args)
		#print '{shotname}  {start_tc}   {length_tc}'.format(**args)
		cutlist.append(args)
		if print_:
			row = [args[k] for k in headers]
			table.add_row(row)

	if print_:
		print(table)

	return cutlist


def do_shot(shot,  db=True, commit=True, **args):
	ff_command = '{ffmpeg} -i "{audio_seq}" -ss {start_tc} -t {full_length_tc}  "{audio_shot}"'.format(**args)
	print ff_command

	if args['audio_shot'].exists():
		args['audio_shot'].remove()
	else:
		args['audio_shot'].parent.mkdir()
	pr = subprocess.Popen(ff_command)
	print pr.communicate()
	if not db:
		return ff_command


	audiofile = None
	if shot.audio_file and shot.audio_file.path_base == args['path_base']:
		#shot.audio_file.retired = True
		audiofile = shot.audio_file

	if not audiofile:
		audiofile = Audiofile(code='%s-%s' % (shot.projectname, shot.code),
	                          shot = shot,
	                          sourcefile = args['audio_seq'],
	                          source_in = args['start'],
	                          source_out = args['end'],
	                          length = args['full_length'],
	                          head = args['head'],
	                          tail = args['tail'],
	                          fps = args['fps'],
	                          path_root = shot.project.path_root,
	                          path_base = args['audio_shot'].lower().replace('n:/solan2','')
	                          )
		audiofile.add_to_session()
	shot.audio = args['audio_shot']
	shot.audio_offset = head
	audiofile.file_created = args['audio_shot'].created().datetime

	if commit:
		Shot.comm
	return ff_command, audiofile

if __name__=='__main__':
	shots = Shot.find(Shot.projectname=='solan2',
	                  Shot.seqname=='q002.0',
	                  joinedload='audio_file')
	cutlist = get_shot_audio(shots, print_=True)

	for cut in cutlist:
		do_shot(**cut)

#rv_command = '{ffmpeg} -i "{audio_seq}" -ss {start} -to {end}   "{audio_shot}"'.format(**args)
#command = '{RVIO} [ "{audio_seq}" {cut_in}-{cut_out} ] -o "{audio_shot}"'.format(**args)


##	audio_seq = drpaths.get_paths(shotname=shots[0].code, **shots[0].__dict__)['audio_seq']
##	audio_seq_encoded = audio_seq.replace('.wav', '_ffmpeg.wav')
##	if not audio_seq_encoded.exists():
##		ff_command = '{ffmpeg} -i "{audio_seq}" "{audio_seq_encoded}"'.format(**locals())
##		pr = subprocess.Popen(ff_command)
##		print pr.communicate()

"""
ffmpeg -i "N:\solan2\editorial\sequences\q002.0\audio\q002.0_v001.wav" -ss 1 -t 1  "N:\solan2\editorial\sequences\q002.0\audio x.wav"


c:/qvisten_pipeline/programfiles/rv/bin/rvio_hw.exe [ "N:\solan2\editorial\sequences\q002.0\animatic\q002.0_solanAnimatic2_140422.mov" "N:/solan2/editorial/sequences/q002.0/audio/q002.0_v001.wav" -in 078 ] -o "N:/solan2/editorial/sequences/q002.0/audio/q002.0_s001.0_v001.wav"


c:/qvisten_pipeline/programfiles/rv/bin/rvio_hw.exe "N:/solan2/editorial/sequences/q005.0/audio/q005.0/audio/q005.0_v001.wav" -in 0 -out 136  -o "N:/solan2/editorial/sequences/q005.0/audio/q005.0/audio/q005.0_s001.0_v001.wav"

def submit_rvio(jobname,
                source,
                output_dir,
                output_name,
                cut_in,
                cut_out,
                audio='',
                audio_offset='',
                hosts='',
                test=False):
	print (r"submit_rvio('{jobname}', '{source}', '{output_dir}', '{output_name}', "
	       r"{cut_in}, {cut_out}, audio='{audio}, audio_offset='{audio_offset})', "
	       r"hosts='{hosts}', test={test}").format(**locals())

	if 'playblast' not in jobname:
		jobname += ' playblast'

	ARGS = {'OVERLAY': False,
	        'individual_files': True,
	        'rv_max_height': 720,
	        'rv_max_width': 1280,
	        'rv_outfps': 24,
	        'rv_outgamma': 0.8,
	        'rv_quality': 0.9,
	        'rv_rthreads': 8,
	        'shots': [{'audio': audio,
	                   'audio_offset_frames': audio_offset,
	                   'cut_in': cut_in,
	                   'cut_out': cut_out,
	                   'image_sequence': source,
	                   'output_dir': output_dir,
	                   'output_name': output_name}],
	        'submit_qube': True}

	import qshot.apps.export_movie.export as export
	exporter = export.ExportMovies(**ARGS)
	exporter.submit()
"""

##		ARGS = {
##	        'name': 'solan2 %s audio'
##	        'audio':        paths['audio_seq'],
##		    'audio_offset_frames': shot.edit_in - 6,
##		    'edit_in':      shot.edit_in - 6,
##		    'edit_out':     shot.edit_out - 6,
##		    'cut_in':       shot.cut_in - 6,
##		    'cut_out':      shot.cut_out - 6,
##		    'cut_duration': shot.cut_duration + 12,
##		    'thumbnail':    shot.thumbnail,#['thumbnail_path'],
##		    'image_sequence': 'NONE',
##		    #'entity_type':  'Shot',
##		    #'seqname':      shot.seqname,
##		    #'projectname':  'rulletrappen',
##		    'name':         shot.code,
##		    'code':         shot.code
##		})
##
##	ARGS = dict(projectname='rulletrappen',
##	            shots=cutlist,
##	            standalone=False,
##	            output = 'default',
##	            export_audio = True,
##	            dark=True)
##	gui.ExportMovieWindow.launch(**ARGS)