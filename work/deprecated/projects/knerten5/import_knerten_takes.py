"""
Scans a folder with background plates and creates takes and versions based
on what is found.

This is currently set up to work with Knerten 5 and the way footage was delivered
by Storyline on that movie. You will need to edit this script to make it work on
other movies.

We have 3 shots - for anim, ball and clean plates - and create the corresponding
takes and versions as children of those shots. They are then reassigned to the
actual production shots by another script.
"""
from __future__ import print_function

import qshot.sql.model as m
from qshot.sql.model import Project, Sequence, Shot, Take, Version
from qshot import Path
import qshot.lib.qpath.file_sequence as file_sequence
from qshot.lib.qpath.fastwalk import fastwalk
import qshot.lib.qpath._scandir.scandir as scandir
import qshot.entities.version.scan_folders4 as scanfolders
from qshot.editorial import f2t
from qshot.qsix import map2


class ImportTakes(object):
	def __init__(self, project, sequence, shot, rootdir, step, existing_takes, fps, takedirs=None):
		self.common_data = {
		    'seqname':     sequence['code'],
		    'sequence_id': sequence['id'],
		    'projectname': project['code'],
		    'project_id':  project['id'],
		    'shot_id':     shot['id'],
		    'shotname':    shot['code'],
		}
		self.new_takes_data = []
		self.new_versions_data = []
		if takedirs:
			self.takedirs = map2(Path, takedirs)
		else:
			self.takedirs = []
		self.layerdirs = []
		self.image_sequences = {}
		self.file_versions = {}
		self.db_records = []
		self.activities = []
		self.project, self.sequence, self.shot, self.rootdir, self.step, self.existing_takes, self.fps \
		    = project, sequence, shot, rootdir, step, existing_takes, fps

	def run(self):
		if not self.takedirs:
			self.takedirs = self.get_subdirs()

		for takedir in self.takedirs:
			takes, versions = self.scan_takedir(takedir)
			self.new_takes_data.extend(takes)
			self.new_versions_data.extend(versions)

		if self.new_takes_data:
			records = self.create_db_records()
			self.db_records.extend(records)

	def scan_takedir(self, takedir):
		NEW_TAKES, NEW_VERSIONS = [], []
		layerdirs = takedir.dirs()
		self.layerdirs.extend(layerdirs)
		for layer in layerdirs:
			layer = Path(layer)
			scanner = scandir.scandir(layer)
			files = [x for x in scanner]

			imseqs = file_sequence.extract_sequences(files,
		                                          minimum_length = 1,
		                                          get_size = False,
		                                          get_date = True,
		                                          exclude_filetypes = None)
			fileversion = scanfolders.extract_filesystem_version(imseqs, 'shoot')
			self.image_sequences[layer] = imseqs
			self.file_versions[layer] = fileversion

			for imseq in imseqs:
				code = self.get_take_name(layer)
				if code in self.existing_takes:
					continue
				take_data = dict(code        = code,
			                     name        = layer.parent.name,
			                     layer       = layer.name,
				                 tagstr      = self.step,
			                     cut_in      = imseq.start,
			                     cut_out     = imseq.end,
			                     cut_in_tc   = f2t(imseq.start, self.fps),
			                     cut_out_tc  = f2t(imseq.end, self.fps),
			                     started     = imseq.dates['oldest'],
			                     finished    = imseq.dates['newest']
			                     )
				take_data.update(self.common_data)
				NEW_TAKES.append(take_data)

				version_data = dict(code       = take_data['code'],
			                        name       = take_data['name'],
			                        layer      = self.step,
			                        step       = 'shoot',
			                        source_in  = imseq.start,
			                        source_out = imseq.end,
			                        newest     = imseq.dates['newest'],
			                        oldest     = imseq.dates['oldest'],
			                        #take       = take_data,
			                        master     = True,
			                        path_root  = r'N:/knerten5/transfer/toQ/storyline/20190412/plates/PNG',
			                        path_base  = fileversion.path_base.split('/PNG/')[1],
			                        _filetypes = 'exr,png'
			                        )
				take_data['version'] = version_data
				version_data.update(self.common_data)
				NEW_VERSIONS.append(version_data)
		return NEW_TAKES, NEW_VERSIONS

	def get_subdirs(self):
		if not Path(self.rootdir).exists():
			return []
		subdirs = Path(self.rootdir).dirs()
		return subdirs

	def get_take_name(self, layer):
		# This assumes we're using the Storyline folder structure on Knerten 5
		return '%s-%s' % (layer.parent.name, layer.name)

	def create_db_records(self, commit=True):
		records = []
		for t in self.new_takes_data:
			version_data = t.pop('version')
			take_record = Take(**t)
			version_data['take'] = take_record

			version_record = Version(**version_data)
			take_record.add_to_session()
			records.append((take_record, version_record))
		if commit:
			Take.commit()
		return records

	def create_activities(self):
		for take, version in self.db_records:
			text = 'Created %i %s take%s' % (len(self.new_takes_data), self.step,
		                                     ('s' if len(self.new_takes_data)>1 else ''))
			args = {'code':        'knerten5_takes-%s' % take.code,
		            'group':       'knerten5_takes',
		            'projectname': 'knerten5',
		            'data':         {'take':take.id, 'version': version.id},
		            'text':         text,
		            'project_id':   self.project['id'],
		            'projectname': 'knerten5',
		            'version_code': version.code,
		            'version_id':   version.id,
		            'take_code':    take.code,
		            'take_id':      take.id,
		            'entity_type': 'Take',
		            'entity_id':    take.id
		            }
			ac = m.Activity(**args)
			ac.add_to_session()
		ac.commit()

		args = {'code':         'knerten5_takes-%s' %take.code,
	            'group':        'knerten5_takes',
	            'projectname':  'knerten5',
	            'data':          [{'take':take.id, 'version': version.id} for take, version in self.db_records],
	            'text':          text,
	            'project_id':    self.project['id'],
	            'seqname':       self.sequence['code'],
	            'sequence_id':   self.sequence['id'],
	            'entity_id':     self.sequence['id'],
	            'shot_id':       self.shot['id'],
	            'entity_type':  'Sequence'
	            }
		ac2 = m.Activity(**args)
		ac2.add_to_session()
		ac2.commit()
		self.activities.extend((ac, ac2))

	def print_(self):
		import qshot.projectpaths.version_path as vpaths
		versions = [v for t,v in self.db_records if v.entity_type=='Version']
		if versions:
			print('-'*100)
			print(self.rootdir)
			for v in versions:
				print('{vname}\n    {path}\n    {take}\n    {version}'
				      .format(vname=v.code,
				              path=vpaths.get_path(v),
				              take=v.take,
				              version=v))
			print('-'*100)
		else:
			print('No new versions found under %s' % self.rootdir)


# This is what we used to import takes on Knerten 5. We merged takes in db afterwards
##if __name__=='__main__':
##	PROJECT = {'code': 'knerten5', 'id': 1006, 'fps': 25}
##	SHOTS = {
##		'anim':  {'id': 41342, 'code': 'q000.0_s001.0'},
##		'ball':  {'id': 41343, 'code': 'q000.0_s002.0'},
##		'clean': {'id': 41344, 'code': 'q000.0_s003.0'},
##		}
##	EXISTING_TAKES = dict((t.code, t) for t in
##		                  Take.find(Take.project_id==PROJECT['id']))
##
##	for date_folder in (20190424, 20190425, 20190412, ):
##		for what, subdir in [('anim', 'animasjon'), ('clean', 'cleanplates'), ('ball', 'ball')]:
##			rootdir = r'N:\knerten5\transfer\toQ\storyline\{date_folder}\plates\PNG\{subdir}'.format(**locals())
##			if Path(rootdir).exists():
##				importer = ImportTakes(project = PROJECT,
##					                   sequence = {'code': 'q000.0', 'id': 3443},
##					                   shot = SHOTS[what],
##					                   rootdir = rootdir,
##					                   step = what,
##					                   existing_takes = EXISTING_TAKES,
##					                   fps = 25)
##				importer.run()
##				importer.print_()

if __name__=='__main__':
	# This is what we used to import takes on Knerten 5. We merged takes in db afterwards
	PROJECT = {'code': 'knerten5', 'id': 1006, 'fps': 25}
	SHOTS = {
		'anim':  {'id': 41342, 'code': 'q000.0_s001.0'},
		'ball':  {'id': 41343, 'code': 'q000.0_s002.0'},
		'clean': {'id': 41344, 'code': 'q000.0_s003.0'},
		}
	EXISTING_TAKES = dict((t.code, t) for t in
		                  Take.find(Take.project_id==PROJECT['id']))

	what = 'clean'
	rootdir = r'N:\knerten5\transfer\toQ\storyline\20190507\plates\cleanplate'
	if Path(rootdir).exists():
		importer = ImportTakes(project = PROJECT,
	                           sequence = {'code': 'q000.0', 'id': 3443},
	                           shot = SHOTS[what],
	                           rootdir = None,
		                       takedirs = [r'N:\knerten5\transfer\toQ\storyline\20190507\plates\cleanplate\EXR\A021_C017_180904'],
	                           step = what,
	                           existing_takes = EXISTING_TAKES,
	                           fps = 25)
		importer.run()
		importer.print_()