import qshot
from qshot import Path
from qshot.programs.dragon.config import HEAD, TAIL, OFFSET, FPS
import qshot.programs.dragon.paths as drpaths

HELP = {
    'shotname': 'Make a wild guess',

   'seq_in':        ('The start of the shot relative to the sequence. This is the'
                     ' same as the Premiere/FinalCut frame numbers.'
                     ' Each Premiere sequence starts on 0, so for stopo motion,'
                     ' this number is shot_offset minus 1 from the Dragon numbers'),

    'seq_out':       ('The end of the shot relative to the sequence. This is the '
                      'same as the Premiere/FinalCut frame numbers. '
                      'Each Premiere sequence starts on 0, so this number is shot_offset '
                      'minus 1 from the Dragon numbers'),

    'take_in':       ('The start frame of the take. This is always 1 in DragonFrame,'
                     ' and 0 in Maya.\n\n'
                      '<i>0 + shot_offset</i>'),

    'take_out':      ('The end frame of the take.\n\n'
                      '<i>shot_out + tail + post_silence</i>'),

    'pre_silence':   ('Use <i>pre_silence</i> instead of <i>head</i> on first shot in sequence. '
                      'Offset audio in Dragonframe or Maya the same amount.'),

    'post_silence':  ('Use <i>post_silence</i> instead of <i>tail</i> on last shot '
                     'in sequence. Offset <i>endFrame</i> from the end of audio in '
                     'Dragonframe or Maya the same amount.'),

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
                      '<i>pre_silence + head + shot_offset</i>'),

    'shot_out':      ('The point where the real animation ends.\n\n'
                      '<i>shot_in + length_shot</i>'),

    'length_shot':   ('The length of the shot in the edit, excluding handles.\n\n'
                      '<i>seq_out - seq_in + 1</i>'),

    'length_audio':  ('The full length of the audio file, including handles.\n\n'
                      '<i>length_take - pre_silence - post_silence</i>'),

    'length_take':   ('The full length of the take, including handles and silence.\n\n'
                      '<i>take_out - take_in + 1</i>'),

    'shot_offset':        'This is always 1 in DragonFrame',
    'offset_sec':    'How much to shot_offset audio when exporting individual shot audio files with Rv (float)',
    'offset_sec_str':'How much to shot_offset audio when exporting individual shot audio files with Rv (float)',
    'audio_shot':    'Penis i pilsen'
}

def _get_lotsa_data(projectname, seqname, shotname, seq_in, seq_out,
                  projectdir = '',
                  head=HEAD, tail=TAIL, fps=FPS,
                  seq_offset=0, shot_offset=OFFSET,
                  is_first=False, is_last=False,
                  shot = None, get_audio=False,
                  use_path_cache = True):
	# todo: seq_in, seq_out are same as edit_in, edit_out
	# 2016-01-07 VERY hacky fixes to make this work with odd. Needs proper refactor
	pre_silence = 0
	post_silence = 0
	if projectname in ('hakkebakke','solan3'): # dbconfig
		if is_first:
			pre_silence = 10
			head = 0
		elif is_last:
			post_silence = 10
			tail = 0
	else:
		head = 0
		tail = 0
		shot_offset = 0

##	# hack to deal with odd sequences that start on lots of different frames
##	if projectname == 'hakkebakke':
##		seq_offset = 0
##	else:
##		seq_offset = seq_in

	length_shot = seq_out - seq_in + 1
	shot_in     = pre_silence + head + shot_offset
	shot_out = shot_in + length_shot - 1
	assert shot_out == (pre_silence + head + length_shot - 1 + shot_offset)
	assert shot_out == (pre_silence + head + (seq_out - seq_in) + shot_offset)

	take_in = 0 + shot_offset

	take_out   = shot_out + tail + post_silence

	paths = drpaths.get_paths(projectname, seqname, shotname,
		                      get_audio=get_audio, shot=shot,
	                          use_path_cache=use_path_cache)

	data = {
		'fps':            fps,
	    'offset_sec':     float(seq_in - head - seq_offset) / -fps,
	    'shot':           shot, # hngggghhh - export_audio needs this
		'head':           head,
		'tail':           tail,
	    'is_first':       is_first,
	    'shotname':       shotname,
	    'pre_silence':    pre_silence,
	    'shot_in':        pre_silence + head + shot_offset,
	    'shot_out':       shot_out,
	    'take_out':       take_out,

	    # more data that aren't needed by the Xsheet/Audio scripts, but that are
	    # displayed in Qshot gui
	    'all_data': {
	        'is_last':        is_last,
	        'length_shot':    length_shot,
	        'shot_offset':    shot_offset,
	        'length_take':    take_out - take_in + 1,
	        'offset_sec_str': "%.3f" % (float(seq_in - head) / -fps),
	        #'path_root':      projectdir,
	        'post_silence':   post_silence,
	        'seq_audio_in':   seq_in  - head - seq_offset,
	        'seq_audio_out':  seq_out + tail - seq_offset,
	        'seq_in':         seq_in         - seq_offset,
	        'seq_out':        seq_out        - seq_offset,
	        'shot_audio_in':  take_in + pre_silence,
	        'shot_audio_out': take_out - post_silence,
	        'take_in':        take_in},
	}
	if 'audio_seq' in paths:
		#data['audio_shot']      = Path(paths['audio_shot'] % (data['seq_audio_in'], data['seq_audio_out'], head, tail))
		data['audio_seq']      = Path(paths['audio_seq'])
		data['audio_shot']      = Path(paths['audio_shot'])
		data['audio_shot_name'] = data['audio_shot'].name
	data['length_audio']    = data['all_data']['length_take'] - pre_silence - post_silence


##	assert take_out == pre_silence + head + length_shot + tail + post_silence + shot_offset
##	assert data['length_take'] == length_shot + HEAD + TAIL
##	assert data['length_audio'] == data['length_shot'] + HEAD + TAIL - pre_silence - post_silence


	calculations = {
	    #'take_out':       ('%i + %i + %i + %i + %i + %i = %i' % (pre_silence, head, length_shot, tail, post_silence, shot_offset, data['take_out'])),
	    'take_out':       ('shot_out + tail + post_silence:  %i + %i + %i = %i'   % (shot_out,    tail,          post_silence, data['take_out'])),
	    'seq_audio_in':   (('seq_in - head - seq_offset: '+  '%i - %i - %i = %i') % (seq_in,      head,          seq_offset,   data['all_data']['seq_audio_in'])),
	    'shot_audio_in':  ('take_in + pre_silence: '+        '%i + %i = %i'       % (take_in,     pre_silence,                 data['all_data']['shot_audio_in'])),
	    'shot_audio_out': ('take_out - post_silence: '+      '%i - %i = %i'       % (take_out,    post_silence,                data['all_data']['shot_audio_out'])),
	    'seq_audio_out':  (('seq_out + tail - seq_offset: '+ '%i + %i - %i = %i') % (seq_out,     tail,          seq_offset,   data['all_data']['seq_audio_out'])),
	    'shot_in':        ('%i + %i + %i = %i'      % (pre_silence, head,          shot_offset,  data['shot_in'])),
	    'shot_out':       ('%i + %i = %i'           % (shot_in,     length_shot,                 data['shot_out'])),
	    'length_shot':    ('%i + %i = %i'           % (shot_in,     length_shot,                 data['all_data']['length_shot'])),
	    'length_take':    ('%i - %i + 1 = %i'       % (take_out,    take_in,                     data['all_data']['length_take'])),
	    'offset_sec':     ('(%i - %i) / -%i = %s'   % (seq_in,      head,         fps,           data['all_data']['offset_sec_str']))
	}
	data['calculations'] = calculations

	return data

def get_cutlist(projectname='', seqname='', shots=None, use_path_cache=True):#, creating_xsheet_anm6_HACK=False):
	"""
	Fetch shotlist from Qshot, and extract all data that may be required to create a take,
	including heads and tail, audio, etc. ::

        {'all_data': {'is_last': False,
                      'length_shot': 41L,
                      'length_take': 41L,
                      'offset_sec_str': '-0.000',
                      'post_silence': 0,
                      'seq_audio_in': 0L,
                      'seq_audio_out': 40L,
                      'seq_in': 0L,
                      'seq_out': 40L,
                      'shot_audio_in': 0,
                      'shot_audio_out': 40L,
                      'shot_offset': 0,
                      'take_in': 0},
         'calculations': {'length_shot': '0 + 41 = 41',
                          'length_take': '40 - 0 + 1 = 41',
                          'offset_sec': '(0 - 0) / -24 = -0.000',
                          'seq_audio_in': 'seq_in - head - seq_offset: 0 - 0 - 0 = 0',
                          'seq_audio_out': 'seq_out + tail - seq_offset: 40 + 0 - 0 = 40',
                          'shot_audio_in': 'take_in + pre_silence: 0 + 0 = 0',
                          'shot_audio_out': 'take_out - post_silence: 40 - 0 = 40',
                          'shot_in': '0 + 0 + 0 = 0',
                          'shot_out': '0 + 41 = 40',
                          'take_out': 'shot_out + tail + post_silence:  40 + 0 + 0 = 40'},
         'fps': 24,
         'head': 0,
         'is_first': True,
         'length_audio': 41L,
         'offset_sec': -0.0,
         'pre_silence': 0,
         'shot': Shot(code='q666.0_s001.0', id=46062),
         'shot_in': 0,
         'shot_out': 40L,
         'shotname': u'q666.0_s001.0',
         'tail': 0,
         'take_out': 40L}
	"""
	# todo 2015-03-06: All kinds of overrides - audio, for example
	# 2016-01-07 modded to work with Odd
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
		cut = _get_lotsa_data(s.projectname,
				            s.seqname,
				            s.code,
				            s.edit_in,
				            s.edit_out,
				            project_root,
				            is_first = is_first,
				            is_last = is_last,
				            shot = s,
				            get_audio = True,
		                    use_path_cache = use_path_cache)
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