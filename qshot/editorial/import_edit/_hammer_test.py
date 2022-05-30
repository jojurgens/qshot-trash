"""
Brute force unit testing with a hammer. We just want to make sure that nothing has changed
"""
from __future__ import print_function, absolute_import

from qshot.editorial.import_edit import app, support
support.PRINT_LOG = False

SEQNAME = 'q882.0'
PROJECTNAME = 'qshot_test_project'
DRY_RUN = True
EDIT_DIR = (r"S:\pipeline\test_projects\qshot_test_project\editorial"
            r"\qshot_import\animatic3.5\q030.0_animatic3.5_v001")

ARGS = {
        'project':          PROJECTNAME,
        'sequence':         SEQNAME,
        'dry_run':          DRY_RUN,
        'import_dir':       '',#r'G:\solan3\editorial\qshot_import\animatic2\q301.0_animatic4_v001',
        'enforce_start_on_zero': True,
        'fps':              24,
        'path_audio':      EDIT_DIR+r"\q030.0_animatic3.5_v001.wav",
        'path_movie':      EDIT_DIR+r"\q030.0_animatic3.5_v001_stb.mov",
        'path_edl':        EDIT_DIR+r"\q030.0_animatic3.5_v001.edl",
        'version_number':  1
        ##'cut_range':       [0,20]
    }

importer = app.ImportEdl(**ARGS)
importer.import_sequence(export_thumbnails=not DRY_RUN, export_audio=not DRY_RUN)

importer.args

ARGS_EXPECT = {
    'cut_range': None,
    'edit_name': '',
    'enforce_start_on_zero': True,
    'fps': 24,
    'import_dir': '',
    #'path_audio': EDIT_DIR + '\\q030.0_animatic3.5_v001.wav',
    'path_overrides': {
        'audio': EDIT_DIR + r"\q030.0_animatic3.5_v001.wav",
        'edl':   EDIT_DIR + r"\q030.0_animatic3.5_v001.edl",
        'movie': EDIT_DIR + r"\q030.0_animatic3.5_v001_stb.mov"},
    'projectname': 'qshot_test_project',
    'seqname': 'q882.0',
    'version_number': 1,
    #'visitors': None
}

for k, v in importer.args.items():
	if k in ARGS_EXPECT and k!='_args':
		#assert paths_expect[k] == v
		if ARGS_EXPECT[k] != v:
			print('Args mismatch on %s\n%s\n%s' % (k, v, ARGS_EXPECT[k]))

assert importer.args == ARGS_EXPECT
assert len(importer.importer.changes) == 5
# -----------------------------------------------------------------------------

PATHS_EXPECT = {
    '_path_overrides': {'audio': EDIT_DIR + r'\q030.0_animatic3.5_v001.wav',
                        'edl':   EDIT_DIR + r'\q030.0_animatic3.5_v001.edl',
                        'movie': EDIT_DIR + r'\q030.0_animatic3.5_v001_stb.mov'},
    'audio': (EDIT_DIR + r'\q030.0_animatic3.5_v001.wav'),
    'audio_output': r'N:\qshot_test_project\footage\q882.0\audio\SHOTNAME_v001.wav',
    'edl': (EDIT_DIR + '\q030.0_animatic3.5_v001.edl'),
    'import_dir': '',
    'movie': (EDIT_DIR + r'\q030.0_animatic3.5_v001_stb.mov'),
    'root': r'N:\qshot_test_project',
    'seq_dir': 'N:\qshot_test_project\editorial\sequences\q882.0',
    'shot_output': r'N:\qshot_test_project\editorial\sequences\q882.0\SHOTNAME_v001.mov'
}

for k, v in importer.paths.items():
	if k in PATHS_EXPECT and k!='_args':
		assert PATHS_EXPECT[k] == v

SHOTS_EXPECT = {
    'code': 'q882.0_s001.0',
    'cut_duration': 100,
    'cut_in': 0,
    'cut_out': 99,
    'edit_in': 0,
    'edit_out': 99,
    'projectname': u'qshot_test_project',
    'seqname': 'q882.0'
}
SHOT = importer.importer.shots_all[0].DATA

for k, v in SHOTS_EXPECT.items():
	assert SHOT[k] == v
assert SHOT['project'].id == 943
assert SHOT['sequence'].code == 'q882.0'
assert SHOT['sequence'].id == None

assert len(SHOT['versions']) == 1
VERSION = SHOT['versions'][0].DATA

VERSION_EXPECT = {
    'code': 'q882.0_s001.0--v001',
    'layer': 'main',
    'length': None,
    'master': True,
    'modified': None,
    'name': 'animatic3.5',
    'path_base': EDIT_DIR + r'\q030.0_animatic3.5_v001_stb.%s',
    'path_root': r'N:\qshot_test_project',
    'projectname': u'qshot_test_project',
    'seqname': 'q882.0',
    'shotname': 'q882.0_s001.0',
    'size': 16462189L,
    'source_in': 0,
    'source_out': 99,
    'step': 'animatic'
}
for k, v in VERSION_EXPECT.items():
	assert VERSION[k] == v