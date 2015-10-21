import qshot
from qshot import Path
from qshot.programs.dragon.config import HEAD, TAIL, OFFSET, FPS
import qshot.programs.dragon.paths as drpaths

HELP = {
    'shotname': 'Make a wild guess',

    'seq_in':        ('The start of the shot relative to the sequence. This is the '
                      'same as the Premiere/FinalCut frame numbers. '
                      'Each Premiere sequence starts on 0, so this number is offset '
                      'minus 1 from the Dragon numbers'),

    'seq_out':       ('The end of the shot relative to the sequence. This is the '
                      'same as the Premiere/FinalCut frame numbers. '
                      'Each Premiere sequence starts on 0, so this number is offset '
                      'minus 1 from the Dragon numbers'),

    'take_in':       ('The start frame of the take. This is always 1 in DragonFrame.\n\n'
                      '<i>0 + offset</i>'),

    'take_out':      ('The end frame of the take.\n\n'
                      '<i>shot_out + tail + post_silence</i>'),

    'pre_silence':   ('Use <i>pre_silence</i> instead of <i>head</i> on first shot in sequence. '
                      'Offset audio in Dragon the same amount.'),

    'post_silence':  ('Use <i>post_silence</i> instead of <i>tail</i> on last shot in sequence. '
                      'Offset <i>endFrame</i> from the end of audio in Dragon the same amount.'),

    'head':          ('Frames to shoot before shot starts (except on the first shot,'
                      'where we use ``pre_silence``). Default is %i') % HEAD,

    'tail':          ('Frames to shoot after shot ends (except on the last shot,'
                      'where we use ``post_silence``). Default is %i') % TAIL,

    'seq_audio_in':  ('The point to start extracting shot audio from the sequence audio.\n\n'
                      '<i>seq_in - head</i>'),


    'shot_audio_in': ('The frame to start audio on in Dragon.\n\n'
                      '<i>take_in + pre_silence</i>'),
    'shot_audio_out': ('The frame to end audio on in Dragon.\n\n'
                      '<i>take_out - post_silence</i>'),

    'seq_audio_in':  ('The point to start extracting shot audio from the sequence audio.\n\n'
                      '<i>seq_in - head</i>'),

    'seq_audio_out': ('The point to stop extracting shot audio from the sequence audio.\n\n'
                      '<i>seq_out + tail</i>'),

    'shot_in':       ('The point where the real animation starts.\n\n'
                      '<i>pre_silence + head + offset</i>'),

    'shot_out':      ('The point where the real animation ends.\n\n'
                      '<i>shot_in + length_shot</i>'),

    'length_shot':   ('The length of the shot in the edit, excluding handles.\n\n'
                      '<i>seq_out - seq_in + 1</i>'),

    'length_audio':  ('The full length of the audio file, including handles.\n\n'
                      '<i>length_take - pre_silence - post_silence</i>'),

    'length_take':   ('The full length of the take, including handles and silence.\n\n'
                      '<i>take_out - take_in + 1</i>'),

    'offset':        'This is always 1 in DragonFrame',
    'offset_sec':    'How much to offset audio when exporting individual shot audio files with Rv (float)',
    'offset_sec_str':'How much to offset audio when exporting individual shot audio files with Rv (float)',
    'audio_shot':    'Penis i pilsen'
}


def get_frameshit(projectname, seqname, shotname, seq_in, seq_out,
                  projectdir = '',
                  head=HEAD, tail=TAIL, fps=FPS, offset=OFFSET,
                  is_first=False, is_last=False,
                  shot = None, get_audio=False):
	# todo: seq_in, seq_out are same as edit_in, edit_out
	pre_silence = 0
	post_silence = 0
	if is_first:
		pre_silence = 10
		head = 0
	elif is_last:
		post_silence = 10
		tail = 0

	length_shot = seq_out - seq_in + 1
	shot_in = pre_silence + head + offset

	shot_out = shot_in + length_shot - 1
	assert shot_out == (pre_silence + head + length_shot - 1 + offset)
	assert shot_out == (pre_silence + head + (seq_out - seq_in) + offset)

	take_in = 0 + offset

	take_out   = shot_out + tail + post_silence

	paths = drpaths.get_paths(projectname, seqname, shotname, 
	                          get_audio=get_audio, shot=shot)


	data = {
	    'fps':            fps,
	    'head':           head,
	    'is_first':       is_first,
	    'is_last':        is_last,
	    'length_shot':    length_shot,
	    'offset':         offset,
	    'offset_sec':     float(seq_in - head) / -fps,
	    'offset_sec_str': "%.3f" % (float(seq_in - head) / -fps),
	    #'path_root':      projectdir,
	    'post_silence':   post_silence,
	    'pre_silence':    pre_silence,
	    'seq_audio_in':   seq_in - head,
	    'seq_audio_out':  seq_out + tail,
	    'seq_in':         seq_in,
	    'seq_out':        seq_out,
	    'shot':          shot, # hngggghhh - export_audio needs this
	    'shot_audio_in':  take_in + pre_silence,
	    'shot_audio_out': take_out - post_silence,
	    'shot_in':        pre_silence + head + offset,
	    'shot_out':       shot_out,
	    'shotname':       shotname,
	    'tail':           tail,
	    'take_in':        take_in,
	    'take_out':       take_out,
	}
	if 'audio_seq' in paths:
		#data['audio_shot']      = Path(paths['audio_shot'] % (data['seq_audio_in'], data['seq_audio_out'], head, tail))
		data['audio_seq']      = Path(paths['audio_seq'])
		data['audio_shot']      = Path(paths['audio_shot'])
		data['audio_shot_name'] = data['audio_shot'].name
	data['length_take']     = data['take_out'] - data['take_in'] + 1
	data['length_audio']    = data['length_take'] - pre_silence - post_silence


##	assert take_out == pre_silence + head + length_shot + tail + post_silence + offset
##	assert data['length_take'] == length_shot + HEAD + TAIL
##	assert data['length_audio'] == data['length_shot'] + HEAD + TAIL - pre_silence - post_silence


	calculations = {
	    #'take_out':       ('%i + %i + %i + %i + %i + %i = %i' % (pre_silence, head, length_shot, tail, post_silence, offset, data['take_out'])),
	    'take_out':       ('%i + %i + %i = %i'      % (shot_out,    tail,          post_silence, data['take_out'])),
	    'seq_audio_in':   ('%i - %i = %i'           % (seq_in,      head,                        data['seq_audio_in'])),
	    'shot_audio_in':  ('%i + %i = %i'           % (take_in,     pre_silence,                 data['shot_audio_in'])),
	    'shot_audio_out': ('%i - %i = %i'           % (take_out,    post_silence,                data['shot_audio_out'])),
	    'seq_audio_out':  ('%i + %i = %i'           % (seq_out,     tail,                        data['seq_audio_out'])),
	    'shot_in':        ('%i + %i + %i = %i'      % (pre_silence, head,          offset,       data['shot_in'])),
	    'shot_out':       ('%i + %i = %i'           % (shot_in,     length_shot,                 data['shot_out'])),
	    'length_shot':    ('%i + %i = %i'           % (shot_in,     length_shot,                 data['length_shot'])),
	    'length_take':    ('%i - %i + 1 = %i'       % (take_out,    take_in,                     data['length_take'])),
	    'offset_sec':     ('(%i - %i) / -%i = %s'   % (seq_in,      head,         fps,           data['offset_sec_str']))
	}
	data['calculations'] = calculations

	return data


"""

	datXa = {
	    # Shot instance
	    '_shot':         str(shot),
	    '_get_audio':    str(get_audio),
	    'is_first':      is_first,
	    'is_last':       is_last,

	    'shot':          shot, # hngggghhh - export_audio needs this

	    # shot.code
	    'shotname':       shotname,
	    'seq_in':         seq_in,
	    'seq_out':        seq_out,

	    # Start frame in Dragon is always 1
	    'take_in':        take_in,

	    # Use pre_silence instead of tail on first shot in sequence. Offset audio in Dragon the same amount.
	    'pre_silence':    pre_silence,
	    'post_silence':   post_silence,

	    # Frames to shoot before shot starts
	    'head':           head,

	    # The point to start extracting the seq audio (beginning of shot, minus *head*)
	    'seq_audio_in':   seq_in - head,

	    'shot_audio_in':  take_in + pre_silence,
	    'shot_audio_out': take_out - post_silence,

	    # The point to stop extracting the seq audio (take_out of shot plus head)
	    'seq_audio_out':  seq_out + tail,

	    # The point where the real animation starts (preceeded by head frames)
	    'shot_in':        pre_silence + head + offset,

	    # The point where the real animation ends (followed by tail frames)
	    'shot_out':       shot_out,
	    'shot_out_X':      shot_out_X,

	    'tail':           tail,
	    'post_silence':   post_silence,
	    'take_out':       take_out,
	    'take_out_2':      take_out_2,
	    'offset':         offset,

	    'length_shot':    length_shot,

	    'fps':            fps,
		'offset_sec':     float(seq_in - head) / -fps,
		'offset_sec_str': "%.3f" % (float(seq_in - head) / -fps),

	    #'audio_seq':      paths['audio_seq'],#.replace('.wav','-44khz-mono.wav'),
	    'path_root':      projectdir,
	    #'path_base':      paths['audio_shot'].replace(projectdir+'/',''),

	    #'projectname': projectname,
	    #'seqname':  seqname
	}
"""

def get_cutlist(projectname='', seqname='', shots=None):#, creating_xsheet_anm6_HACK=False):
	# todo 2015-03-06: All kinds of overrides - audio, for example
	from qshot.sql.model import Shot
	# use resolve here
	shots = shots or Shot.find(Shot.projectname==projectname,
	                           Shot.seqname==seqname,
	                           joinedload=['sequence'])
	#&*(^^&^)@&(
	shots = sorted(shots, key=lambda x: x.code)
	cutlist = []

	no_framenums = []
	for s in shots:
		if s.edit_in is None or s.edit_out is None:
			no_framenums.append(s.code)
	if no_framenums:
		err = Exception('edit_in and/or edit_out not set on %s' % ', '.join(no_framenums))
		err.SEQNAME = s.seqname
		raise(err)

	for i, s in enumerate(shots):
		project_root = s.project.path_root
		if not project_root:
			# what the fuckbang. investigate later
			project_root = s.project.rootdir

		# If this is the FIRST shot in a sequence, you won't get any head, 
		# UNLESS the fucker is a split seq. This is so hacky it hurts
		is_first = i == 0 and s.sequence.seq_grouping not in ('middle','last')
		is_last = (i==len(shots)-1) and s.sequence.seq_grouping not in ('first', 'middle')
		cut = get_frameshit(s.projectname,
		                    s.seqname,
		                    s.code,
		                    s.edit_in,
		                    s.edit_out,
		                    project_root,
		                    is_first = is_first,
		                    is_last = is_last,
		                    shot = s,
		                    get_audio = True)
		cutlist.append(cut)
	return cutlist

@qshot.catch_errors
def print_table(cutlist, print_=True):
	import qshot.lib.prettytable
	headers = ('shotname,seq_in,seq_out,'
	           'take_in,pre_silence,head,shot_in,'
	           'shot_out,tail,post_silence,take_out,'
	           'length_shot,length_take,length_audio,'
	           'seq_audio_in,seq_audio_out,offset_sec').split(',')
	table = qshot.lib.prettytable.PrettyTable(headers)
	for h in headers:
		table.align[h] = 'r'

	for cut in cutlist:
		row = [cut[k] for k in headers]
		table.add_row(row)

	if not print_:
		return table
	print table