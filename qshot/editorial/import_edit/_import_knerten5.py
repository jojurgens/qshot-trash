"""
C:\qvisten_pipeline\programfiles\rv-7.2.0\src\python\sgtk\bundle_cache\manual\tk-multi-importcut\v1.0.42\python\tk_multi_importcut\edl_cut.py
"""
import qshot
from qshot import Path
from qshot.sql.model import Shot, Take, Version
import app, support
support.PRINT_LOG = False

SEQNAME = 'q000.1'
PROJECTNAME = 'knerten5'
DRY_RUN = True

import qshot.loggers2 as loggers
LOG = loggers.getLogger(loggers.getLogName(__file__))

def import_edl():
	ARGS = {
		    'project':          PROJECTNAME,
		    'sequence':         SEQNAME,
		    'enforce_start_on_zero': False,
		    'fps':              25,
		    'edit_name': 'animatic3.5',
		    'version_number':  1,
		    'dry_run':         False,
		}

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
			#shot.code = '%s-%i' % (cut.reel, cut.number)
################			if cut.reel!=cut.clip_name:
################				print('cut.reel!=cut.clip_name: %s / %s' % (cut.reel, cut.clip_name))
			shot.location = cut.reel

			# Find matching takes
			for column, links in (('takes', self.TAKES), ('versions', self.VERSIONS)):
				###################FUCKBUNNY = (('A005C039_180822_R0QR' in cut.reel or 'A005C039_180822_R0QR' in cut.clip_name)
				###################             and column=='versions')
				###################if FUCKBUNNY:
				###################	cut
				cut_in  = 'cut_in'  if column=='takes' else 'source_in'
				cut_out = 'cut_out' if column=='takes' else 'source_out'
				step    = 'tagstr' if column=='takes' else 'layer'
				for x in links:
					if x[step] != 'anim':
						continue
					match_name = x.name==cut.reel
					############match_in  = x[cut_in]  <= int(cut.source_in)
					############match_out = x[cut_out] >= cut.source_out
					match_in  = x[cut_in] == cut.source_in
					match_out = x[cut_out] == cut.source_out-1
					##if x.name==cut.reel:
					###########if (x.name=='A005C039_180822_R0QR' and cut.reel=='A005C039_180822_R0QR' and column=='versions'):
					###########	shot
##					else:
##						continue
					if all([match_name, match_in, match_out]):
						################print '%s %s %s' % ('sh/vrs: %s/%s' % (shot.code, x.code),
						################                    'c/v: %s/%s, %s/%s' % (cut.source_in_fr, x[cut_in],  cut.source_out_fr, x[cut_out]),
						################                    str([match_name, match_in, match_out]))

						match_in  = x[cut_in] == cut.source_in_fr
						match_out = x[cut_out] == cut.source_out
						shot[column].append(x)
						changes[column] = qshot._entity_hash(x)
				##if column not in changes and cut.reel not in ('SIGNATURE_SOURCE_MOB','UNTITLED.01'):
				##	x
			return changes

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

		def create_cutlist(self):
			from qshot.editorial import create_cutlist_knerten as knark
			knark.create_cutlist(self.importer.project,
			                     self.importer.sequence,
			                     self.importer.shots_all,
			                     self.args['version_number'],
			                     self.paths)

	# -------------------------------------------------------------

	cutapp = ImportKnertenEdl(**ARGS)
	result = cutapp.import_sequence(export_thumbnails = False,
	                                create_versions = False,
	                                auto_name_shots = True,
	                                export_audio = False)
	cutapp.create_cutlist()
	return cutapp


##from qshot.sql.model import Shot, Take, Version, CutItem
##SHOTS = Shot.find(Shot.project_id==1006)
##TAKES = Take.find(Take.project_id==1006)
##VRSNS = Version.find(Version.project_id==1006)
##CUTS  = CutItem.find(CutItem.project_id==1006)
##CUTS
##
##frames = {}
##for s in SHOTS:
##	framerange =
##
##takes, versions, cuts = {}, {}, {}
##for x in takes:
##	x

if __name__=='__main__':
	import_edl()