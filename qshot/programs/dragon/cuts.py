from qshot import Path
from qshot.programs.dragon import HEAD, TAIL, OFFSET, FPS
import qshot.programs.dragon.paths as drpaths

HELP = {
    'shotname': 'Make a wild guess',

    'seq_in':   ('The start of the shot relative to the sequence. This is the '
                 'same as the Premiere/FinalCut frame numbers. Each sequence starts on 0'),
    'seq_out':   ('The start of the shot relative to the sequence. This is the '
                 'same as the Premiere/FinalCut frame numbers. Each sequence starts on 0'),
    'length_shot':   ('The length of the shot in the edit, excluding handles'),

    'take_in':    'The start frame of the take. This is always 1 in DragonFrame',
    'take_out':   'The end frame of the take.',

    'pre_silence': ('Use <i>pre_silence</i> instead of <i>head</i> on first shot in sequence. '
                    'Offset audio in Dragon the same amount.'),
    'post_silence': ('Use <i>post_silence</i> instead of <i>tail</i> on last shot in sequence. '
                    'Offset <i>endFrame</i> from the end of audio in Dragon the same amount.'),

    'head':     ('Frames to shoot before shot starts (except on the first shot,'
                 'where we use ``pre_silence``'),
    'tail':     ('Frames to shoot after shot ends (except on the last shot,'
                 'where we use ``post_silence``'),

    'seq_audio_in': ('The point to start extracting shot audio from the sequence audio'
                     '(beginning of shot, minus <i>head</i>)'),
    'seq_audio_out': ('The point to stop extracting shot audio from the sequence audio'
                      '(end of shot, plus <i>tail</i>)'),

    'shot_in':  'The point where the real animation starts (preceeded by <i>head</i> frames)',
    'shot_out':  'The point where the real animation ends (followed by <i>tail</i> frames)',
    'length_take':  'The full length of the take, including handles and silence',
    'length_audio':  'The full length of the audio file, including handles',

    'offset':  'This is always 1 in DragonFrame',
    'offset_sec':  'How much to offset audio when exporting with Rv',
    'audio_shot':  'Penis i pilsen'
}


def get_frameshit(projectname, seqname, shotname, seq_in, seq_out,
                  projectdir = '',
                  head=HEAD, tail=TAIL, fps=FPS, offset=OFFSET,
                  is_first=False, is_last=False):
	pre_silence = 0
	post_silence = 0
	if is_first:
		pre_silence = 10
		head = 0
	elif is_last:
		post_silence = 10
		tail = 0

	shot_length = seq_out - seq_in + 1
	take_in = 0 + offset
	take_out = pre_silence + head + shot_length + tail + post_silence + offset

	paths = drpaths.get_paths(projectname, seqname, shotname)


	data = {
	    # Shot instance
	    #'shot':         shot,

	    # shot.code
	    'shotname':     shotname,
	    'seq_in':       seq_in,
	    'seq_out':      seq_out,

	    # Start frame in Dragon is always 1
	    'take_in':        take_in,

	    # Use pre_silence instead of tail on first shot in sequence. Offset audio in Dragon the same amount.
	    'pre_silence':  pre_silence,

	    # Frames to shoot before shot starts
	    'head':         head,

	    # The point to start extracting the seq audio (beginning of shot, minus *head*)
	    'seq_audio_in':     seq_in - head,
	    'shot_audio_in':    take_in + pre_silence,
	    'shot_audio_out':   take_out - post_silence,

	    # The point to stop extracting the seq audio (take_out of shot plus head)
	    'seq_audio_out':   seq_out + tail,

	    # The point where the real animation starts (preceeded by head frames)
	    'shot_in':       pre_silence + head + 0          + offset,

	    # The point where the real animation ends (followed by tail frames)
	    'shot_out':      pre_silence + head + shot_length + offset,

	    'tail':         tail,
	    'post_silence': post_silence,
	    'take_out':     take_out,
	    'offset':       offset,

	    'length_shot':  shot_length,

	    'fps':         fps,
		'offset_sec':  float(seq_in - head) / -fps,
		'offset_sec_str': "%.3f" % (float(seq_in - head) / -fps),

	    'audio_seq':   paths['audio_seq'],#.replace('.wav','-44khz-mono.wav'),
	    'path_root':   projectdir,
	    'path_base':   paths['audio_shot'].replace(projectdir+'/',''),

	    #'projectname': projectname,
	    #'seqname':  seqname
	}

	data['audio_shot'] =  Path(paths['audio_shot'] % (data['seq_audio_in'], data['seq_audio_out'], head, tail))
	data['audio_shot_name'] = data['audio_shot'].name
	data['length_take'] = data['take_out'] - data['take_in'] + 1
	data['length_audio'] = data['length_take'] - pre_silence - post_silence
	return data

def get_cutlist(projectname, seqname, shots=None):
	from qshot.sql.model import Shot
	# use resolve here
	shots = shots or Shot.find(Shot.projectname==projectname,
	                           Shot.seqname==seqname)
	cutlist = []
	for i, s in enumerate(shots):
		cut = get_frameshit(s.projectname,
		                    s.seqname,
		                    s.code,
		                    s.edit_in,
		                    s.edit_out,
		                    s.project.path_root,
		                    is_first = (i==0),
		                    is_last = (i==len(shots)-1))
		# Add the shot instance to each cut entry here. Dont do it in get_frameshit();
		# we wnat that to be completely independent of database
		cut['shot'] = s
		cutlist.append(cut)
	return cutlist

def print_table(cutlist, print_=True):
	import qshot.lib.prettytable
	headers = ('shotname,seq_in,seq_out,'
	           'take_in,pre_silence,head,shot_in,'
	           'shot_out,tail,post_silence,take_out,'
	           'length_shot,length_take,length_audio,'
	           'seq_audio_in,seq_audio_out,offset_sec,'
	           'audio_shot_name').split(',')
	table = qshot.lib.prettytable.PrettyTable(headers)
	for h in headers:
		table.align[h] = 'r'

	for cut in cutlist:
		row = [cut[k] for k in headers]
		table.add_row(row)

	if not print_:
		return table
	print table