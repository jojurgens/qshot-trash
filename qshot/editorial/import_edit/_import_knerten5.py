"""
C:\qvisten_pipeline\programfiles\rv-7.2.0\src\python\sgtk\bundle_cache\manual\tk-multi-importcut\v1.0.42\python\tk_multi_importcut\edl_cut.py

"""
from __future__ import print_function
import qshot
from qshot import Path
from qshot.sql.model import Shot, Take, Version
import app, support
from qshot.editorial import create_cutlist
support.PRINT_LOG = False

import qshot.loggers2 as loggers
LOG = loggers.getLogger(__name__)


# fixme: project fps

class KnertenImporter(app.Importer):
	def __init__(self, *args, **kwargs):
		super(KnertenImporter, self).__init__(*args, **kwargs)
		self.TAKES = Take.find(Take.project_id==1006)
		self.VERSIONS = Version.find(Version.project_id==1006)

	def _set_shotnames(self, cuts):
 		names = []
		for i, cut in enumerate(cuts):
			cut.CODE = '%04d-%s' % (int(cut.number), cut.reel)
			names.append(cut.CODE)
			LOG.nag2('Set shotname %s' % cut.CODE)
		return names

	def _set_main_shotdata(self, cut, shot):
		changes = super(KnertenImporter, self)._set_main_shotdata(cut, shot)
		shot.location = cut.reel

		# Find matching takes
		for column, links in (('takes', self.TAKES), ('versions', self.VERSIONS)):
			column_cut_in  = 'cut_in'  if column=='takes' else 'source_in'
			column_cut_out = 'cut_out' if column=='takes' else 'source_out'
			column_step    = 'tagstr'  if column=='takes' else 'layer'
			for x in links:
				if x[column_step] == step:
					match_name = x.name==cut.reel
					match_in  = x[column_cut_in] == cut.source_in
					match_out = x[column_cut_out] == cut.source_out-1

					if all([match_name, match_in, match_out]):
						LOG.debug('Add {x} to {shot}'.format(**locals()))
						shot[column].append(x)
						changes[column] = (None, qshot._entity_hash(x, include_name=False,
						                                            include_projectname=False))
					else:
						match_out += 1
						if all([match_name, match_in, match_out]):
							LOG.debug('Add {x} to {shot}'.format(**locals()))
							LOG.warn('Check length of {x}'.format(**locals()))
							shot[column].append(x)
							changes[column] = (None, qshot._entity_hash(x, include_name=False,
						                                            include_projectname=False))
							if x.tagstr:
								x.tagstr += '#Check Length'
							else:
								x.tagstr = 'Check Length'

		return changes

class KnertenPaths(app.EditPaths):
	def main(self, *x, **xx):
		self.__dict__.update({
	        'root':        'N:/knerten5',
	        'edl':         ARGS['path_edl'],
	        'edl_date':    Path(ARGS['path_edl']).created().datetime,
		    'movie':       r'N:\knerten5\transfer\toQ\storyline\20190412\plates\KnertenogSjoormen_v35_20190405_softlock_v01.mov',
		    'movie_date':  Path(r'N:\knerten5\transfer\toQ\storyline\20190412\plates'
		                        r'\KnertenogSjoormen_v35_20190405_softlock_v01.mov').created().datetime,
	    })

class ImportKnertenEdl(app.ImportEdl):
	id_2018 = (qshot.__id2__,'ImportKnertenEdl-%s')
	_path_class = KnertenPaths
	_importer_class = KnertenImporter

	def create_cutlist(self):
		LOG.info("Create cutlist '%s'" %  ARGS['edit_name'])
		versions = dict((s.id, s.versions[0])
	                    for s in self.importer.shots_all if s.versions)
		self.cutlist = create_cutlist(name = ARGS['edit_name'],
	                                  project = self.importer.project,
	                                  sequence = self.importer.sequence,
	                                  shots = self.importer.shots_all,
	                                  versions = versions,
	                                  revision_number=self.args['version_number'],
	                                  paths = self.paths)

if __name__=='__main__':
	root = r'\\storage01.qvisten.no\knerten5\transfer\toQ\storyline\20190412\plates\EDL til online'
	app_instances = []
	for track, name, step, edl in [
	    #(1, 'main',        ''     , ''),
	    #(2, 'flipsResize', ''     , ''),
	    #(3, 'ball',        'ball' , ''),
	    (4, 'ball',        'ball' , ''),
	    (5, 'clean',       'clean', ''),
	    #(6, 'anim',        'anim' , (root+r"\KnertenogSjoormen_v35_20190405_softlock_v01_file32_trck6_v02_carl.edl"))
	    #(6, 'anim',        'anim' , (root+r"\KnertenogSjoormen_v35_20190405_softlock_v01_file32_trck6_v01_storyline.edl"))
	    ]:
		if not edl:
			edl = (root+r"\KnertenogSjoormen_v35_20190405_softlock_v01_file32_trck%i_v01.edl") % track
		ARGS = {
			'project':         'knerten5',
			'sequence':        'q000.%i' % track,
			'dry_run':          False,
			'path_edl':         Path(edl),
			'enforce_start_on_zero': False,
			'fps':              25,
			'edit_name':       'StoryLine %i %s' % (track, name),
			'version_number':  1,
		}

		if ARGS['dry_run']:
			print('Warning: dry_run is True, so no changes will be saved')
		print('%s %s' (ARGS['path_edl'].exists(), ARGS['path_edl']))

		cutapp = ImportKnertenEdl(**ARGS)
		result = cutapp.import_sequence(export_thumbnails = False,
			                            create_versions = track in (1, 2),
			                            auto_name_shots = True,
			                            export_audio = False)
		cutapp.create_cutlist()
		cutapp.dump()
		app_instances.append(cutapp)
	app_instances