"""
Unit testing with a hammer.
"""

import app, support
support.PRINT_LOG = False

SEQNAME = 'q000.0c'
PROJECTNAME = 'qshot_test_project'
DRY_RUN = False

import qshot.loggers2 as loggers
LOG = loggers.getLogger(loggers.getLogName(__file__))

ARGS = {
        'project':          PROJECTNAME,
        'sequence':         SEQNAME,
        'import_dir':       r'S:\pipeline\test_projects\qshot_test_project\editorial\qshot_import',
        'enforce_start_on_zero': False,
        'fps':              24,
        'edit_name': 'animatic3.5',
        'version_number':  1,
        'path_movie':      'q001_chop.mp4',
        'path_edl':        'q000.0_chop.edl',
        'path_audio':      'q000.0_chop.wav',
        #'visitors':        Visitors()
    }
if __name__=='__main__':
	cutapp = app.ImportEdlApp(**ARGS)
	result = cutapp.import_sequence(dry_run=DRY_RUN,
	                                create_thumbnails=not DRY_RUN,
	                                export_audio=not DRY_RUN)