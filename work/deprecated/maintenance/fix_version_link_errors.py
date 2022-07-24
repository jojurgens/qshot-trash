from __future__ import print_function
# ran this 2018-04-21. No errors found
import pprint
from qshot.api import find, execute, batch_update


def fix_version_sequence_link():
	versions = execute('SELECT id, projectname, code,sequence_id,project_id, shot_id, retired'
	                   ' FROM Version'
	                   ' WHERE retired=0 AND project_id NOT IN (869,409,1002)'
	                   ' AND NOT code LIKE "q349%"')
	seqs = execute('SELECT id,projectname,project_id,code,retired FROM Sequence')
	shots = execute('SELECT id, projectname,sequence_id,project_id, code,retired FROM Shot')
	#versions = dict((x['id'],x) for x in versions)
	seqs = dict((x['id'],x) for x in seqs)
	shots = dict((x['id'],x) for x in shots)

	MISMATCH = []
	MISMATCH2 = []
	VERSION_NO_SHOT = []
	PROJECT_MISMATCH = []
	SHOTS_NO_SEQ = []
	VERY_WRONG = {'version_shot__Project_mismatch':[],
		         'version_seq__Project_mismatch':[], }

	for i, v in enumerate(versions):
		print(i)
		version_shot = shots.get(v['shot_id'])
		version_seq = seqs.get(v['sequence_id'])
		if version_seq and version_seq['code']=='q349.8':
			continue
		if not version_shot:
			VERSION_NO_SHOT.append((v, version_seq))
		elif version_shot:# and version_shot['sequence_id']:

			if version_shot['project_id'] != v['project_id']:
				VERY_WRONG['version_shot__Project_mismatch'].append(
					([(v['project_id'],v),
					  (version_shot['project_id'], version_shot)]))
				continue

			shot_seq = seqs.get(version_shot['sequence_id'])
			if not shot_seq:
				SHOTS_NO_SEQ.append((v, version_shot))
			else:
				if version_seq and version_seq['project_id'] != v['project_id']:
					VERY_WRONG['version_seq__Project_mismatch'].append(
						([(v['project_id'],v),
						  (version_shot['project_id'], version_shot)]))
					continue

				if version_seq != shot_seq:
					MISMATCH.append({'version':v,
						             'version_seq': version_seq,
						             'version_shot': version_shot,
						             'shot_seq':shot_seq})
		#elif v['sequence_id']:
		#	MISMATCH2.append((v, version_seq, shot_seq))

	updates = []
	ids = []
	if MISMATCH:
		print('Found %s versions with sequence/shot mismatch' % len(MISMATCH))
	for mis in MISMATCH:
		#print 'proj: shot_seq[projectname]}, shot: %s, seq: %s, version: %s'
		updates.append({'__x': [mis['shot_seq']['projectname'],mis['shot_seq']['code'],mis['version']['code']],
		                'id': mis['version']['id'],
			            'sequence_id': mis['version_shot']['sequence_id']})
		ids.append(mis['version']['id'])

##	from qshot.sql.model import Version
##	versions = Version.find(Version.id.in_(ids), joinedload=['shot','sequence'])
##	versions
	#batch_update('Version', updates)


if __name__=='__main__':
	fix_version_sequence_link()
