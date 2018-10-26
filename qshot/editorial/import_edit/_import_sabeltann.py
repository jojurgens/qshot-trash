##import sys
##import app, support
##
##import qshot.loggers2 as loggers
##LOG = loggers.getLogger(loggers.getLogName(__file__))
##
##support.PRINT_LOG = False
##
##SEQNAME = sys.argv[1]
##PROJECTNAME = 'sabeltann'
##EDITNAME = 'animatic3.5'
##VERSION = 1
##DRY_RUN = False
##_loc = locals().copy()
##
##ARGS = {
##    'project':          PROJECTNAME,
##    'sequence':         SEQNAME,
##    'import_dir':       (r'N:\{PROJECTNAME}\editorial\qshot_import\{EDITNAME}'
##                         r'\{SEQNAME}_{EDITNAME}_v{VERSION:03d}').format(**_loc),
##    'enforce_start_on_zero': True,
##    'fps':              24,
##    'edit_name':        EDITNAME,
##    'version_number':   1,
##    #'path_movie':      '{SEQNAME}_{EDITNAME}_v001.mov'.format(**_loc),
##    'path_movie':      '{SEQNAME}_{EDITNAME}_v001_stb.mov'.format(**_loc),
##    'path_edl':        '{SEQNAME}_{EDITNAME}_v001.edl'.format(**_loc),
##    'path_audio':      '{SEQNAME}_{EDITNAME}_v001.wav'.format(**_loc),
##    'dry_run':         DRY_RUN
##}
##
##if __name__=='__main__':
##	cutapp = app.ImportEdlApp(**ARGS)
##	result = cutapp.import_sequence(create_thumbnails=True,
##	                                export_audio=True)
##	#cutapp.create_thumbnails(overwrite=True)
####	del(cutapp._logfile)
####	del(cutapp.importer.app)
####	del(cutapp.importer._log)
####	from qshot import Path
####	pickl = Path('c:\qvisten_pipeline\qshot-dev\qshot\editorial\import_edit\_import_sabeltann.pickle')
####	pickl.write(cutapp.importer.cuts, pickle=True)
####
##	#cutapp.pickle()