import os
HEAD = 10
TAIL = 10
FPS = int(os.getenv('FPS', 24))
STARTFRAME = 0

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
