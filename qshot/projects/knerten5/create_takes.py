from qshot.sql.model import Project, Sequence, Shot, Take, Version
from qshot import Path
import qshot.lib.qpath.imseq_fast as imseq_fast
from qshot.lib.qpath.fastwalk import fastwalk
import qshot.lib.qpath._scandir.scandir as scandir
import qshot.entities.version.scan_folders4 as scanfolders
from qshot.editorial import f2t

##takedirs = {
##    'anim': Path(r'N:\knerten5\transfer\toQ\storyline\20190412\plates\PNG\cleanplates'),

#using fastwalk directly
##for layer in layerdirs:
##	files = []
##	for x, xx, filenames in fastwalk(layer, False):
##		for f, stat in filenames:
##			if f!='Thumbs.db':
##				files.append('%s\\%s' % (layer, f))
##	imseq = Imseq(files)
##	imseq
WHAT = 'anim'
NEW_TAKES = []
NEW_VERSIONS = []

SHOTS = {
    'anim':  {'id': 41342, 'code': 'q000.0_s001.0'},
    'ball':  {'id': 41343, 'code': 'q000.0_s002.0'},
    'clean': {'id': 41344, 'code': 'q000.0_s003.0'},
    }

COMMON_DATA = {
    'seqname':     'q000.0',
    'sequence_id': 3443,
    'projectname': 'knerten5',
    'project_id':  1006,
    'shot_id':     SHOTS[WHAT]['id'],
    'shotname':    SHOTS[WHAT]['code'],
}
EXISTING_TAKES = dict((t.code, t) for t in
                      Take.find(Take.project_id==COMMON_DATA['project_id']))

if __name__=='__main__':
	takedirs = Path(r'N:\knerten5\transfer\toQ\storyline\20190412\plates\PNG\animasjon').dirs()
	for takedir in takedirs:
		layerdirs = takedir.dirs()
		for layer in layerdirs:
			scanner = scandir.scandir(layer)
			files = [x for x in scanner]

			imseqs = imseq_fast.extract_sequences(files,
				                                  minimum_length = 1,
				                                  get_size = False,
				                                  get_date = True,
				                                  exclude_filetypes = None)
			fileversion = scanfolders.extract_filesystem_version(imseqs, 'shoot')

			for imseq in imseqs:
				code = '%s-%s' % (layer.parent.name, layer.name)
				if code in EXISTING_TAKES:
					continue
				# Make a nice take for daddy
				layer = Path(layer)
				take_data = dict(code        = '%s-%s' % (layer.parent.name, layer.name),
					             name        = layer.parent.name,
					             layer       = layer.name,
					             tagstr      = WHAT,
					             cut_in      = imseq.start,
					             cut_out     = imseq.end,
					             cut_in_tc   = f2t(imseq.start, 25),
					             cut_out_tc  = f2t(imseq.end, 25),
					             started     = imseq.dates['oldest'],
					             finished    = imseq.dates['newest']
					             )
				take_data.update(COMMON_DATA)
				#take_record = Take(**take_data)
				#take_record.add_to_session()
				NEW_TAKES.append(take_data)

				version_data = dict(code       = take_data['code'],
					                name       = take_data['name'],
					                layer      = WHAT,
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
				version_data.update(COMMON_DATA)
				#version_record = Version(**version_data)
				NEW_VERSIONS.append(version_data)

	RECORDS = []
	for t in NEW_TAKES:
		version_data = t.pop('version')
		take_record = Take(**t)
		version_data['take'] = take_record

		version_record = Version(**version_data)
		take_record.add_to_session()
		RECORDS.append((take_record, version_record))


	Take.commit()
	take_record

	import qshot.sql.model as m
	for take, version in RECORDS:
		text = 'Created %i %s take%s' % (len(NEW_TAKES), WHAT,
			                             ('s' if len(NEW_TAKES)>1 else ''))
		args = {'code':        'knerten5_takes-%s' %take.code,
			    'group':       'knerten5_takes',
			    'projectname': 'knerten5',
			    'data':         {'take':take.id, 'version': version.id},
			    'text':         text,
			    'project_id':   COMMON_DATA['project_id'],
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
		    'data':          [{'take':take.id, 'version': version.id} for take, version in RECORDS],
		    'text':          text,
		    'project_id':    COMMON_DATA['project_id'],
		    'seqname':       'q000.0',
		    'sequence_id':   COMMON_DATA['sequence_id'],
		    'entity_id':     COMMON_DATA['sequence_id'],
		    'shot_id':       COMMON_DATA['shot_id'],
		    'entity_type':  'Sequence'
		    }
	ac = m.Activity(**args)
	ac.add_to_session()
	ac.commit()
	ac