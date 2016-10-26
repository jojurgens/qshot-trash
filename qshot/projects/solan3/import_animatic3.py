DO_IT = 1 # Set DO_IT to True to actually save anything to Qshot

SEQNAME = 'q900.0'
ARGS = {
    'project':          'solan3',
    'sequence':         SEQNAME,
    'import_dir':       r'N:\solan3\editorial\qshot_import\animatic_03_test_q1',

    # path override arguments are only needed when import folder contains more than one
    # file of that type. If only file exists, Qshot finds it automatically
    'path_movie':      '', # eg SEQNAME+'_animatic1_v001.mov',
    'path_audio':      '',
}

import sys
if r'C:\qvisten_pipeline\qshot-dev' not in sys.path:
    sys.path.insert(0, r'C:\qvisten_pipeline\qshot-dev')
import qshot
import qshot.api as api
import qshot.editorial.cutlist as cutlist
import qshot.editorial.import_edit_07 as import_edit_07
#wing, table, task_summary, display, HTML = qshot.setup_ipython()

if __name__=='__main__':
    importer = import_edit_07.ImportSequence(**ARGS)
    importer.analyze()

    importer.execute(overwrite_data = True,
                     auto_name_shots = True,
                     dry_run = False,
                     create_thumbnails=False)