PROJECTNAME = 'qshot_test_project'
SEQNAME = 'q030.0'
EDITNAME = 'animatic3.5'
DRY_RUN = True

VERSION = 3 # REALLY FUCKING IMPORTANT!
CREATE_NEW_SEQUENCE = VERSION == 1

# -----------------------------------------------------------------------------

import sys
import app, support

import qshot.loggers2 as loggers
LOG = loggers.getLogger(loggers.getLogName(__file__))

support.PRINT_LOG = False

_loc = locals().copy()

ARGS = {
    'project':          PROJECTNAME,
    'sequence':         SEQNAME,
    'import_dir':       (r'S:\pipeline\test_projects\qshot_test_project\editorial\qshot_import'
                         r'\{EDITNAME}\{SEQNAME}_{EDITNAME}_v{VERSION:03d}').format(**_loc),
    'enforce_start_on_zero': True,
    'fps':              24,
    'edit_name':        EDITNAME,
    'version_number':   VERSION,
    #'path_movie':      '{SEQNAME}_{EDITNAME}_v001.mov'.format(**_loc),
    'path_movie':      '{SEQNAME}_{EDITNAME}_v{VERSION:03d}_stb.mov'.format(**_loc),
    'path_edl':        '{SEQNAME}_{EDITNAME}_v{VERSION:03d}.edl'.format(**_loc),
    'path_audio':      '{SEQNAME}_{EDITNAME}_v{VERSION:03d}.wav'.format(**_loc),
    'dry_run':         DRY_RUN
}

if __name__=='__main__':
	cutapp = app.ImportEdl(**ARGS)
	preview = cutapp.preview()
	preview._repr_html_()
	#resuilt = cutapp.export_audio(overwrite=True, skip_existing=False)
	#resuilt._repr_html_()
	result = cutapp.import_sequence(auto_name_shots=CREATE_NEW_SEQUENCE,
	                                export_thumbnails=False,
	                                export_audio=False,
	                                create_cutlist=False)
	cutapp.export_audio(execute=True, overwrite=True, skip_existing=False)
	cutapp.export_thumbnails(overwrite=True)
	cutapp.create_cutlist()

	result