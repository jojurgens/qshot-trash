from apps.shotgun.schema import SchemaError, Schema, ShotgunSchema


SCHEMA = {
    'Sequence': {
          'code': {'data_type': 'text', 'mandatory': True, 'name': 'Name', 'alias': 'name'},
          'name': {'data_type': 'text', 'mandatory': True, 'name': 'Name', 'alias': 'name'},
          'title':    {'data_type': 'text', 'name': 'Title'},
          'description': {'data_type': 'text', 'name': 'Animator'},
          'assigned_to': {'data_type': 'text', 'name': 'Animator'}
    },

    'Shot': {
          'code': {'data_type': 'text', 'mandatory': True, 'name': 'Name', 'alias': 'name'},
          #'cut_duration': {'data_type': 'number', 'name': 'Duration'},
          'duration': {'data_type': 'number', 'name': 'Length'},
          'cut_in':   {'data_type': 'number', 'name': 'Cut In'},
          'cut_out':  {'data_type': 'number', 'name': 'Cut Out'},
          'edit_in':  {'data_type': 'number', 'name': 'Edit In'},
          'edit_out': {'data_type': 'number', 'name': 'Edit Out'},
          'head_in':  {'data_type': 'number', 'name': 'Head In'},
          'tail_out': {'data_type': 'number', 'name': 'Head Out'},
          'id':       {'data_type': 'number', 'editable': False, 'name': 'Id'},
          #'project':  {'data_type': 'entity', 'name': 'Project', 'valid_types': ['Project']},

          #'scene':    {'data_type': 'entity', 'name': 'Scene',    'valid_types': ['Scene']},
          #'sequence': {'data_type': 'entity', 'name': 'Sequence', 'valid_types': ['Sequence']},
          'title':    {'data_type': 'text', 'name': 'Title'},
          'status_list':{'data_type': 'status_list',
                             'default_value': 'wtg',
                             'name': 'Status',
                             'valid_values': ['cbb', 'fin', 'ip', 'omt', 'hld',
                                              'rdy', 'wtg', 'apr', 'cmpt', 'rej']},

          # none shotgun fields
          'name':         {'data_type': 'text', 'name': 'Name'},
          'projectname':  {'data_type': 'text', 'name': 'Project'},
          'seqname':      {'data_type': 'text', 'name': 'Sequence'},
          'scenename':    {'data_type': 'text', 'name': 'Scene'},

          'audio':        {'data_type': 'text', 'name': 'Audio'},
          'audio_in':     {'data_type': 'text', 'name': 'Audio In'},
          'audio_offset_frames': {'data_type': 'text', 'name': 'Audio Offset'},
          'audio_offset_seconds': {'data_type': 'text', 'name': 'Audio Offset Seconds'},
          'audio_out':    {'data_type': 'text', 'name': 'Audio Out'},

          #'playblast':      {'data_type': 'text', 'name': 'Playblast'},
          #'render':         {'data_type': 'text', 'name': 'Render'},
          'published':      {'data_type': 'text', 'name': 'Published'},
          'seconds':        {'data_type': 'text', 'name': 'Seconds'},
          'sg':             {'data_type': 'number', 'name': 'sg'},
          'step':           {'data_type': 'text', 'name': 'Step', 'sql': False},
          'thumbnail':      {'data_type': 'text', 'name': 'Thumbnail', 'sql': False},
          #'track':          {'data_type': 'text', 'name': 'Track'},

          #'create':        {'data_type': 'text', 'name': 'Create'},
          #'gap_after':     {'data_type': 'text', 'name': 'Gap After'},
          #'gap_before':    {'data_type': 'text', 'name': 'Gap Before'},
          #'global_in':     {'data_type': 'text', 'name': 'global_in'},
          #'global_out':    {'data_type': 'text', 'name': 'global_out'},
          #'messages': {'data_type': 'text', 'name': 'messages'},
          #'duration_summary': {'data_type': 'text', 'name': 'duration_summary'},

          # export gui shitfuck
          'imseq_name': {'data_type': 'text', 'name': 'Imseq_Name'},

          # more shitfuck
          'image_sequence': {'data_type': 'text', 'name': 'Image Sequence', 'sql': False},
          'image_sequence_info': {'data_type': 'dict', 'name': 'Image Sequence Info', 'sql': False},
          'takes': {'data_type': 'text', 'name': 'Takes'}, # solan only
          'rendered':   {'data_type': 'text', 'name': 'Rendered', 'sql': False},


    },

    'Take': {
       'animator':    {'data_type': 'text', 'name': 'Animator'}, # HumanUSer
       'aperture':    {'data_type': 'float', 'name': 'Aperture'},
       'aspect':      {'data_type': 'float', 'name': 'Aspect'},
       'audio_path':  {'data_type': 'text', 'name': 'Audio_path'},
       'camera':      {'data_type': 'text', 'name': 'Camera'},
       'camera_assistant': {'data_type': 'text', 'name': 'Camera Assistant'},# HumanUser
       'camera_motion': {'data_type': 'text', 'name': 'Camera Motion'},# HumanUser
       'code':       {'data_type': 'text', 'name': 'Code'},
       'cut_in':     {'data_type': 'number', 'name': 'Cut_in'},
       'cut_out':    {'data_type': 'number', 'name': 'Cut_out'},
       'duration':   {'data_type': 'number', 'name': 'Duration'},
       'edit_in':    {'data_type': 'number', 'name': 'Edit_in'},
       'edit_out':   {'data_type': 'number', 'name': 'Edit_out'},
       'finished':   {'data_type': 'text', 'name': 'Finished'},# status_list
       'fps':        {'data_type': 'number', 'name': 'fps'},
       'id':         {'data_type': 'number', 'name': 'id'},
       'image_sequence': {'data_type': 'text', 'name': 'Image Sequence'},
       'image_sequence_info': {'data_type': 'dict', 'name': 'Image Sequence Info'},
       'imseq_status': {'data_type': 'text', 'name': 'Image Sequence'},
       'iso':       {'data_type': 'text', 'name': 'Iso'}, # change to int
       'layer':     {'data_type': 'text', 'name': 'Layer'},
       'lens':      {'data_type': 'text', 'name': 'Lens'},
       'lighting_camera': {'data_type': 'text', 'name': 'Lighting Camera'}, # HumanUser
       'name':      {'data_type': 'text', 'name': 'Name'},
       'notes':     {'data_type': 'text', 'name': 'Notes'},
       'published': {'data_type': 'datetime', 'name': 'Published'},
       'pushin':    {'data_type': 'float', 'name': 'Pushin'},
       'scene':     {'data_type': 'text', 'name': 'Scene'},
       'seconds':   {'data_type': 'text', 'name': 'Seconds'},
       'sequence':  {'data_type': 'text', 'name': 'Sequence'}, # entity
       'shortname': {'data_type': 'text', 'name': 'Shortname'},
       'shot':      {'data_type': 'text', 'name': 'Shot'}, # entity
       'shutter':   {'data_type': 'text', 'name': 'Shutter'},
       'started':   {'data_type': 'datetime', 'name': 'Started'},
       'status':    {'data_type': 'text', 'name': 'Status'},
       'take':      {'data_type': 'text', 'name': 'Take'},
       'tech':      {'data_type': 'text', 'name': 'Tech'},
       'thumbnail': {'data_type': 'text', 'name': 'Thumbnail'},


    }
}