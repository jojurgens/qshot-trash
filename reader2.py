import time
import qshot.lib.helpers as h
import qshot.sql.model as m
import qshot.sql.find
import qshot.entities.version.version as version
reload(version)

def get_seqnames(projectname, title=False, status=False, caller=''):
	Q = m.Sequence
	fields = [Q.id, Q.code]
	if title:
		fields.append(Q.title)
	if status:
		fields.append(Q.status)

	return Q.find_fields(fields, [Q.projectname==projectname, Q.exclude_omit()])


def find_seqs(*args, **kwargs):
	return _find_seqshot('Shot', *args, **kwargs)

def find_shots(*args, **kwargs):
	return _find_seqshot('Shot', *args, **kwargs)

def find_seqs(*args, **kwargs):
	db_entities = find._find_seqshot('Shot', *args, **kwargs)

def _find_seqshot(entity_type, *args, **kwargs):
	import qshot.sql._find.find_shots as find_shots
	#reload(find_shots)
	if entity_type=='Sequence':
		db_entities = find_shots.find_seqs(*args, **kwargs)
	else:
		db_entities = find_shots.find_shots(*args, **kwargs)

	reload(version)

	entities = []
	for s in db_entities:
		shotdata = s.extract()
		shotdata['_sql'] = s

		# extract task fields
		#shotdata['tasks'] = [.extra_do_task_thing(shotdata)

		# Add a few required fields that aren't part of the database - mostly stuff
		# that is fetched separately, usually in separate threads after loading
		# the main data.
		# Todo: Separate this from straightforward sql stuff. This needs cleanup bigtime
		shotdata.update({
		    'type': entity_type,
		    'image_sequence': None,
		    'code': s.code
		})

		if entity_type=='Shot':
			shotdata.update({
			    'READER2': True,
				#'cut_duration': shotdata['cut_duration'],
				'thumbnail': None,
				#'image_sequence_info': {},
				#'playblast': s.get('playblast', {}),
				#'render': s.get('render', {}),
				'shotname': s.code,
				'name': s.code,
				'scene': s.scenename
			})

		if shotdata['cut_duration'] in (None, ''):
			shotdata['seconds'] = ''
		else:
			shotdata['seconds'] = h.sec2str(float(shotdata['cut_duration']) / 24, shortname=True, decimals=1)

		# versions (joined)
		shotdata['versions'] = s.versions
		shotdata['version_latest'] = version.latest_version(s.versions)

		entities.append(shotdata)

	return entities




if __name__=='__main__':
	tm = time.time()
	shots2 = _find_seqshot('Shot', projectname='solan', seqname='q012.0')
	print time.time()-tm

	tm = time.time()
	shots3 = _find_seqshot('Shot', projectname='pelle2', seqname='q003.0')
	print time.time()-tm
	123
