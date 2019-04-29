"""
C:\qvisten_pipeline\programfiles\rv-7.2.0\src\python\sgtk\bundle_cache\manual\tk-multi-importcut\v1.0.42\python\tk_multi_importcut\edl_cut.py
"""
import qshot
from qshot import Path
from qshot.sql.model import Shot, Take, Version
import app, support
from qshot.editorial import create_cutlist
support.PRINT_LOG = False

SEQNAME = 'q000.1'
PROJECTNAME = 'knerten5'
DRY_RUN = False
TRACK = 6
EDL = Path(r"N:\knerten5\transfer\toQ\storyline\20190412\plates\EDL til online"
           r"\KnertenogSjoormen_v35_20190405_softlock_v01_file32_trck%i_v01.edl" % TRACK)
ARGS = {
    'project':          PROJECTNAME,
    'sequence':         SEQNAME,
    'enforce_start_on_zero': False,
    'fps':              25,
    'edit_name':       'StoryLine softlock v01 trck%i' % TRACK,
    'version_number':  1,
    'dry_run':         DRY_RUN,
}

import qshot.loggers2 as loggers
LOG = loggers.getLogger(loggers.getLogName(__file__))

def import_edl():

	class KnertenImporter(app.Importer):

		def __init__(self, *args, **kwargs):
			super(KnertenImporter, self).__init__(*args, **kwargs)
			self.TAKES = Take.find(Take.project_id==1006)
			self.VERSIONS = Version.find(Version.project_id==1006)

		def _set_shotnames(self, cuts):
			names = []
			for i, cut in enumerate(cuts):
				cut.CODE = '%s-%i' % (cut.reel, cut.source_in)
				names.append(cut.CODE)
			return names

		def _set_main_shotdata(self, cut, shot):
			changes = super(KnertenImporter, self)._set_main_shotdata(cut, shot)
			shot.location = cut.reel

			# Find matching takes
			for column, links in (('takes', self.TAKES), ('versions', self.VERSIONS)):
				cut_in  = 'cut_in'  if column=='takes' else 'source_in'
				cut_out = 'cut_out' if column=='takes' else 'source_out'
				step    = 'tagstr'  if column=='takes' else 'layer'
				for x in links:
					if x[step] != 'anim':
						continue
					match_name = x.name==cut.reel
					match_in  = x[cut_in] == cut.source_in
					match_out = x[cut_out] == cut.source_out-1
					if all([match_name, match_in, match_out]):
						match_in  = x[cut_in] == cut.source_in_fr
						match_out = x[cut_out] == cut.source_out
						shot[column].append(x)
						changes[column] = qshot._entity_hash(x)
			return changes

	class KnertenPaths(app.EditPaths):
		def main(self, *x, **xx):
			self.__dict__.update({
				'root':        'N:/knerten5',
				'edl':         EDL,
				'edl_date':    EDL.created().datetime
			})

	class ImportKnertenEdl(app.ImportEdl):
		id_2018 = (qshot.__id2__,'ImportKnertenEdl-%s')
		_path_class = KnertenPaths
		_importer_class = KnertenImporter


		def create_cutlist(self):
			versions = dict((s.id, s.versions[0])
			                for s in self.importer.shots_all if s.versions)
			create_cutlist(name = ARGS['edit_name'],
			               project = self.importer.project,
			               sequence = self.importer.sequence,
			               shots = self.importer.shots_all,
			               versions = versions,
			               revision_number=self.args['version_number'],
			               paths = self.paths)

	# -------------------------------------------------------------

	cutapp = ImportKnertenEdl(**ARGS)
	result = cutapp.import_sequence(export_thumbnails = False,
	                                create_versions = False,
	                                auto_name_shots = True,
	                                export_audio = False)
	cutapp.create_cutlist()
	return cutapp

if __name__=='__main__':
	if DRY_RUN:
		print('Warning: DRY_RUN is True, so no changes will be saved')
	import_edl()