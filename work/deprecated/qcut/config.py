from qshot import Path
xml_dir = Path(r'P:\%s\editorial\publish\xml') # todo 2016-05-04: P or N (olsenbanden)


import os

class UserError(Exception):
	pass

class ShotgunError(Exception):
	pass

default_project = 'solan'
default_projects = ('solan', 'pelle')

icons = os.path.dirname(__file__) + '/ui/icons'
icons2 = 'S:/pipeline/qScripts/qScripts_current/qscripts/packages/qcut/aiOnline/image'
icons3 = 'S:/pipeline/qscripts/qScripts_current/qscripts/packages/gui/resources'
icons4 = 'S:/pipeline/qscripts/qScripts_current/qscripts/packages/gui/treeview/ui/icons'

allow_frame_offsets = True
auto_rename_shots = False
auto_set_imseq = True
get_seqname_from = 'filename'


columns  = [
            #'create',
            'cut_order',
            #'thumbnail',
            'id',
##            'sg',
            'name',
            'name_orig',

            #'cut',
            'cut_in',
            'cut_out',
            #'cut_orig',
            'cut_in_orig',
            'cut_out_orig',

            #'edit',
            'edit_in',
            'edit_out',
            'edit_in_orig',
            'edit_out_orig',

            'source_in',
            'source_out',

            #'global_in',
            #'global_out',

            'duration',
            'duration_orig',

            'seconds',
            'duration_summary',

##            'audio_offset',
##            'audio_in',
##            'audio_out',

            #'head/tail',
            #'head_in',
            #'tail_out',

            'xml',

            'gap',
            'gap_before',
            'gap_after',

            #'messages',
            #'transition',
            #'mute',
            'extra',
##            'audio',
            #'clip',
            #'clip_orig',
##            'imseq',
            'zero_offset'
            ]

columns_show = ('create thumbnail name name_orig cut_in cut_out edit_in edit_out duration '
                'seconds gap_before gap_after clip').split(' ')
columns_hide = [k for k in columns if k not in columns_show]

columns_hide.extend([k for k in columns if '_orig' in k and k not in ('name_orig','clip_orig')])

column_widths = {'gap_after': 70, 'edit_in': 43, 'clip': 162, 'duration': 54,
                 'gap_before': 87, 'messages': 60, 'edit_out': 55, 'source_out': 66,
                 'id': 82, 'xml': 221, 'create': 30, 'mute': 37, 'file_info': 80, 'audio_offset': 75,
                 'edit_out_orig': 77, 'name_orig': 200, 'clip_orig': 81, 'zero_offset': 31,
                 'thumbnail': 77, 'extra': 36, 'cut_out_orig': 74, 'cut_in': 43, 'imseq': 313,
                 'cut_in_orig': 65, 'name': 96, 'transition': 60, 'cut_order': 61,
                 'edit_in_orig': 71, 'source_in': 61, 'cut_out': 50, 'sg': 39}


translate_keys = dict(
    cutOrder             = ('cutOrder',          'cut_order'),
    name                 = ('name',              'name'),
    startTime            = ('startTime',         'cut_in'),
    endTime              = ('endTime',           'cut_out'),
    startTime_orig       = ('startTime_orig',    'cut_in_orig'),
    endTime_orig         = ('endTime_orig',      'cut_out_orig'),
    sequenceStartTime    = ('sequenceStartTime', 'edit_in'),
    sequenceEndTime      = ('sequenceEndTime',   'edit_out'),
    sequenceStartTime_orig=('sequenceStartTime_orig', 'edit_in_orig'),
    sequenceEndTime_orig = ('sequenceEndTime_orig',   'edit_out_orig'),
    length               = ('length',            'length'),
    mute                 = ('mute',              'mute'),
    clipZeroOffset       = ('clipZeroOffset',    'zero_offset'),
    clip                 = ('clip',              'clip'),
    clipOrig             = ('clipOrig',          'clip_orig'),
    thumbnail            = ('thumbnail',         'thumbnail'),
    imseq                = ('imseq',             'imseq')
)
