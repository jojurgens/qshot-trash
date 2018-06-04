"""
Unit testing with a hammer.
"""

import app, support
support.PRINT_LOG = False

SEQNAME = 'q000.0'
PROJECTNAME = 'qshot_test_project'
DRY_RUN = True

import qshot.loggers2 as loggers
LOG = loggers.getLogger(loggers.getLogName(__file__))

ARGS = {
        'project':          PROJECTNAME,
        'sequence':         SEQNAME,
        'import_dir':       r'N:\sabeltann\editorial\qshot_import\Pipeline_Test',
        'enforce_start_on_zero': False,
        'fps':              24,
        'edit_name': 'animatic3.5',
        'version_number':  1,
        'path_movie':      'q001.0_s001.mov',
        'path_edl':        'q001.0_t001.edl',
        'path_audio':      'q001.0_s001.wav',
        #'visitors':        Visitors()
    }

importer = app.ImportEdlApp(**ARGS)
result = importer.import_sequence(dry_run=DRY_RUN, create_thumbnails=not DRY_RUN)
result