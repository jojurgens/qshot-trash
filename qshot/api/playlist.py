from qshot.sql.model import sq, Shot,Playlist,Playlistentry


def create(shots, code='', name=''):
	shotcodes = [s.code for s in shots]
	if not name:
		name = shotcodes[0]
		if len(shotcodes) > 1:
			name += ' + %i more' % (len(shotcodes)-1)

	playlist = Playlist(code = code or name,
		                type = 'collection',
		                name = name,
		                length = 0,
		                count = 0,
		                project = shots[0].project,
		                shots = shots)

	for s in shots:
		add_shot(playlist, s)

	playlist.add_to_session()
	playlist._thumbnail = shots[0]._thumbnail
	playlist.commit()
	return playlist


def add_shot(playlist, shot):
	count = playlist.count + 1
	entry = Playlistentry(code      = '%03d/%s/%s' % (count, shot.projectname, shot.code),
	                      project   = shots[0].project,
	                      link_type = 'Shot',
	                      link_code = shot.code,
	                      length    = shot.cut_duration or 0,
	                      shot      = shot,
	                      order = count)
	playlist.shots.append(shot)
	playlist.playlistentries.append(entry)
	playlist.length += entry.length
	playlist.count += 1
	return playlist


def find(shots, type='', _joinedload='playlistentries>shot>versions'):
	from sqlalchemy.orm import joinedload
	shot_ids = [s.id for s in shots]
	query = Playlist.query()\
	               .join(Playlistentry, Playlist.playlistentries)\
	                   .filter(Playlistentry.shot_id.in_(shot_ids))
	if type:
		query = query.filter(Playlist.type==type)

	query = query.options(
	                joinedload('playlistentries')\
	                    .joinedload('shot')\
	                        .joinedload('versions'))
	result = query.all()
##	sqh.print_query(query)
	result = query.all()
##	print
##	print [p.code for p in result]
##	extr = result[0].extract()
##	for p in result:
##		print '      ',p.playlistentries
##	print '-'*80
	return result

def solan_collection(*shots):
	import qshot.api._base as api
	shots = api.resolve('Shot', shots)
	playlists = find(shots, type='same_as')
	#if len(playlists) > 1:
	#	playlist
	if not playlists:
		playlist = create(shots)
		playlist.type = 'same_as'
	else:
		if len(playlists) != 1:
			raise ValueError('playlist ahaha')
		playlist = playlists[0]
		for s in shots:
			if s not in playlist.shots:
				add_shot(playlist, s, )
	return playlist




if __name__=='__main__':
	import qshot.sql.helpers as sqh
	shots = Shot.find(Shot.projectname=='solan2',
	                    Shot.seqname=='q002.0')

	coll_1  = solan_collection(shots[0], shots[1])
	coll_1b = solan_collection(shots[0], shots[2])

	coll_2 = solan_collection(shots[3], shots[4])
	coll_2b = solan_collection(shots[0], shots[3])



	q4_shots = Shot.find(Shot.projectname=='solan2',
	                    Shot.seqname=='q004.0')

##	q2_playlist = create(code='q2_playlist',
##	                     shots=[q2_shots[0],q2_shots[3],q2_shots[5]])
##	q2b_playlist = create(code='q2b_playlist',
##	                     shots=[q2_shots[3],q2_shots[4],q2_shots[5]])
##	q4a_playlist = create(code='q4a_playlist',
##	                      shots=q4_shots[1:5])
##	q_2_4_playlist = create(code='q_2_4_playlist',
##	                        shots=[q2_shots[0],q4_shots[10]])


	q2_find = find(q2_shots)
	q4_find = find(q4_shots)
	q2_find

##if __name__=='__main__':
##	import qshot.sql.helpers as sqh
##	q2_shots = Shot.find(Shot.projectname=='solan2',
##	                    Shot.seqname=='q002.0')
##
##
##
##	q4_shots = Shot.find(Shot.projectname=='solan2',
##	                    Shot.seqname=='q004.0')
##
####	q2_playlist = create(code='q2_playlist',
####	                     shots=[q2_shots[0],q2_shots[3],q2_shots[5]])
####	q2b_playlist = create(code='q2b_playlist',
####	                     shots=[q2_shots[3],q2_shots[4],q2_shots[5]])
####	q4a_playlist = create(code='q4a_playlist',
####	                      shots=q4_shots[1:5])
####	q_2_4_playlist = create(code='q_2_4_playlist',
####	                        shots=[q2_shots[0],q4_shots[10]])
##
##
##	q2_find = find(q2_shots)
##	q4_find = find(q4_shots)
##	q2_find

