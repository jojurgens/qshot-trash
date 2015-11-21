from qshot.sql.model import sq, Shot,Playlist,Playlistentry


def create(name, entries, commit=True):
##	shotcodes = [s.code for s in shots]
##	if not name:
##		name = shotcodes[0]
##		if len(shotcodes) > 1:
##			name += ' + %i more' % (len(shotcodes)-1)

	playlist = Playlist(code = name.lower(),
	                    #type = 'collection',
	                    name = name,
	                    length = 0,
	                    count = 0,
	                    project = entries[0][0].project,
	                    #shots = [e[0] for e in entries],
	                    #versions = versions)
	                    )
	for entry in entries:
		add_entry(playlist, entry[0], entry[1])

	playlist.add_to_session()
	#playlist._thumbnail = shots[0]._thumbnail
	if commit:
		playlist.commit()
	return playlist


def add_entry(playlist, shot, version, cut=None, link_type='Version'):
	playlist.count += 1

	entry = Playlistentry(code      = '%s/%04d/%s' % (shot.projectname, playlist.count, version.code),
	                      project   = shot.project,
	                      link_type = link_type,
	                      link_code = version.code,
	                      shot      = shot,
	                      version   = version,
	                      order     = playlist.count,
	                      cut_in    = shot.cut_in,
	                      cut_out   = shot.cut_out,
	                      edit_in   = shot.edit_in,
	                      edit_out  = shot.edit_out,
	                      length    = shot.cut_duration or 0,)

	#playlist.shots.append(shot)
	playlist.playlistentries.append(entry)
	playlist.length += entry.length
	return entry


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




if __name__=='__main__':
	import qshot.sql.helpers as sqh
	shots = Shot.find(Shot.projectname=='knutsen',
	                  Shot.seqname=='q005.0',
	                  joinedload=['versions'])
	shots = dict((s.code,s) for s in shots)

	entries = {'anim':[],'render':[],'comp':[]}
	for step in entries.keys():
		for shotname in ('q005.0_s001.0', 'q005.0_s007.0', 'q005.0_s010.0',
		                 'q005.0_s020.0', 'q005.0_s030.0'):
			shot = shots[shotname]
			versions   = [v for v in shot.versions if v.step==step]
			if versions:
				# todo: how to handle when no corresponding version
				entries[step].append((shot,
				                      sorted(versions, key=lambda x: x.code[0])[-1]))

		playlist = create('q5_playlist_01_'+step, entries[step])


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

