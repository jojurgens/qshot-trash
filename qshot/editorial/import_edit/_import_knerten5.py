"""
C:\qvisten_pipeline\programfiles\rv-7.2.0\src\python\sgtk\bundle_cache\manual\tk-multi-importcut\v1.0.42\python\tk_multi_importcut\edl_cut.py
"""
import qshot
from qshot import Path
import app, support
support.PRINT_LOG = False

SEQNAME = 'q000.6'
PROJECTNAME = 'knerten5'
DRY_RUN = True

import qshot.loggers2 as loggers
LOG = loggers.getLogger(loggers.getLogName(__file__))

ARGS = {
        'project':          PROJECTNAME,
        'sequence':         SEQNAME,
        'enforce_start_on_zero': False,
        'fps':              25,
        'edit_name': 'animatic3.5',
        'version_number':  1,
        'dry_run':         True,
    }


class KnertenImporter(app.Importer):
	pass
class KnertenPaths(app.EditPaths):
	def main(self, *x, **xx):
		self.__dict__.update({
		    'root':        'N:/knerten5',
		    'import_dir':  '',
		    'edl':         Path(r"N:\knerten5\transfer\toQ\storyline\20190412\plates\EDL til online"
                                r"\KnertenogSjoormen_v35_20190405_softlock_v01_file32_trck6_v01.edl"),
		    'xml':         '',
		    'audio':       '',
		    'movie':       '',
		    'premiere':    '',
		})

class ImportKnertenEdl(app.ImportEdl):
	id_2018 = (qshot.__id2__,'ImportKnertenEdl-%s')
	_path_class = KnertenPaths
	_importer_class = KnertenImporter

if __name__=='__main__':
	cutapp = ImportKnertenEdl(**ARGS)
	result = cutapp.import_sequence(export_thumbnails = False,
	                                create_versions = False,
	                                export_audio = False)
	result