from __future__ import print_function
from qshot.api._base import resolve, NothingFoundError
from qshot.sql.model import Shot, Sequence
from qshot.qsix import long




def move_shot_to_sequence(sequence_id, shot_ids):
	"""
	Move shots with ids ``shot_ids`` to sequence with id ``sequence_id``
	"""
	# FixMe: Functionality overlaps with api.retire.restore_shots AND with shot_commands move_to_sequence
	assert isinstance(sequence_id, (int,long)), TypeError('sequence_id - expected int')
	assert isinstance(shot_ids, (list, tuple)), TypeError('shot_ids - expected list')
	assert all([isinstance(x, (int,long)) for x in shot_ids]), TypeError('shot_ids - expected list of ints')

	sequence = resolve('Sequence', sequence_id)
	shots = resolve('Shot', shot_ids)

	for s in shots: # s = shots[0]
		s.project = sequence.project
		s.sequence = sequence
		for attr in ('versions', 'takes', 'tasks', 'files', 'notes', 'movies'):
			linked_entities = getattr(s, attr)
			if linked_entities:
				print('Reassign project on Shot.%s:' % attr)
				for linked in linked_entities:
					print('\t%s = %s - was %s' % (linked, sequence.project, linked.project))
					linked.project = sequence.project
					del(linked)
		del(linked_entities)
		print()
		for attr in ('versions', 'takes', 'tasks', 'files', 'notes', 'movies'):
			linked_entities = getattr(s, attr)
			for linked in linked_entities:
				if not hasattr(linked, 'sequence'):
					pass
				elif linked.sequence:
					print('Reassign sequence on Shot.%s:' % attr) # % '\n\t'.join(map(str, linked_entities))
					for linked in linked_entities:
						print('\t%s = %s - was %s' % (linked, sequence, linked.sequence))
						linked.sequence = sequence
						del(linked)

	sequence.commit()
	return shots

# [v.project for v in s.versions] [v.sequence for v in s.versions]
# [t.project for t in s.takes]   [t.versions for t in s.takes] [t.sequence for t in s.takes]
# [f.project for f in s.files]  [f.sequence for f in s.files]

# s.columns(relationships=True, columns=False)
"""
# dont change:
   'assets': <RelationshipProperty at 0x704e8f0; assets>,
   'audio_file': <RelationshipProperty at 0x7556e10; audio_file>,
   'children': <RelationshipProperty at 0x743be70; children>,
   'created_by': <RelationshipProperty at 0x6c45990; created_by>,
   {'_thumbnail_data': <RelationshipProperty at 0x70348b0; _thumbnail_data>,
	'children': <RelationshipProperty at 0x743be70; children>,
	'media': <RelationshipProperty at 0x6fdc950; media>,
	'parent': <RelationshipProperty at 0x6c453f0; parent>,
	'playlistentries': <RelationshipProperty at 0x7e30bd0; playlistentries>,
	'playlists': <RelationshipProperty at 0x705b990; playlists>,
	'shotgroup': <RelationshipProperty at 0x6ce3cd0; shotgroup>,
	'updated_by': <RelationshipProperty at 0x6c45870; updated_by>,

'project': <RelationshipProperty at 0x6c331d0; project>,
'sequence': <RelationshipProperty at 0x705b590; sequence>,

# change
	#'audio_file': <RelationshipProperty at 0x7556e10; audio_file>,
	'files': <RelationshipProperty at 0x7139a70; files>,
	'movies': <RelationshipProperty at 0x7e8fa50; movies>,
	'notes': <RelationshipProperty at 0x711d810; notes>,
	#'project_files': <RelationshipProperty at 0x6f39890; project_files>,
	#'publish_events': <RelationshipProperty at 0x6f326d0; publish_events>,
	#'scene': <RelationshipProperty at 0x705ba10; scene>,
	'takes': <RelationshipProperty at 0x706ee70; takes>,
	'tasks': <RelationshipProperty at 0x7141c10; tasks>,
	'versions': <RelationshipProperty at 0x7034570; versions>}
"""