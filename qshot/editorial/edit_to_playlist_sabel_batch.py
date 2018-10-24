import os, time
import datetime as dt

import qshot
from qshot import constants as c
from qshot import Path
from qshot.sql.model import Sequence, Shot, Playlist, PlayItem, Version, Cutlist, CutItem
from qshot.sql.helpers import print_query
from qshot.lib.helpers import run_test
import qshot.reader_new as read4

IMPORT_DIR = (r'N:\sabeltann\editorial\qshot_import\animatic3.5'
              r'\{SEQNAME}_animatic3.5_v{VERSION:03d}')

def create_sabel_playlist(project, sequence, version_number):
	COMMIT_EACH = False
	shotlist = Shot.find(Shot.project_id==project.id,
		                 Shot.sequence_id==sequence.id,
		                 order_by=Shot.cut_in,
	                     precommit=c.precommit_false)
	if not shotlist:
		return None, None
	versions = read4.add_master_version_to_shot(shotlist)
	versions = Version.find(Version.id.in_([v['id'] for v in versions.values()]),
	                        precommit=c.precommit_false)
	versions = dict((v.shot_id, v) for v in versions)

	playitems = []
	cutitems = []
	for i, shot in enumerate(shotlist):
		version = versions.get(shot.id)
		if version:
			versiondata = version.__dict__
		else:
			#versiondata = {
			#    'code': shot.code+' (no version)',
			#
			#}
			versiondata = {}
		if not versiondata.get('code'):
			PISSEKUKEN = i
			print 'pissekuken', i
		PLAYITEM_ARGS = dict(
		    code       = versiondata.get('code', shot.code+' (no version)'),
		    project    = project,
		    shot       = shot,
		    sequence   = sequence,
		    version    = version,
		    link_type  = 'Version',
		    _thumbnail = versiondata.get('_thumbnail', ''),
		    cut_order  = (i+1)*100,
		    cut_in     = shot.cut_in,
		    cut_out    = shot.cut_out,
		    edit_in    = shot.edit_in,
		    edit_out   = shot.edit_out,
		    source_in  = versiondata.get('source_in'),
		    source_out = versiondata.get('source_out'),
		    audio      = shot.audio,
		    audio_offset = shot.audio_offset,
		    cut_duration = shot.cut_duration
		)
		_cheCkColuNmS(PlayItem, PLAYITEM_ARGS)
		playitem = PlayItem(**PLAYITEM_ARGS)
		if COMMIT_EACH:
			playitem.add_to_session(True)
		playitems.append(playitem)

		CUTITEM_ARGS = PLAYITEM_ARGS.copy()
		CUTITEM_ARGS.pop('link_type')
		CUTITEM_ARGS['playitem'] = playitem
		_cheCkColuNmS(CutItem, CUTITEM_ARGS)
		cutitem = CutItem(**CUTITEM_ARGS)
		if COMMIT_EACH:
			cutitem.add_to_session(True)
		cutitems.append(cutitem)

	import_dir = IMPORT_DIR.format(SEQNAME=seq.code,  VERSION=version_number)

	PLAYLIST_ARGS = dict(
	    code = '%s_edit_v%03d' % (seq.code, version_number),
	    name = '%s_edit_v%03d' % (seq.code, version_number),
	    project = shotlist[0].project,
	    shots = shotlist,

	    sequences = [shotlist[0].sequence],
	    versions = versions.values(),
	    playitems = playitems,
	    _thumbnail = playitems[0]._thumbnail)

	_cheCkColuNmS(Playlist, PLAYLIST_ARGS)
	playlist = Playlist(**PLAYLIST_ARGS)
	if COMMIT_EACH:
		playlist.add_to_session(True)

	CUTLIST_ARGS = PLAYLIST_ARGS.copy()
	paths = {
	    'audio': import_dir + r"\%s_animatic3.5_v001.wav" % sequence.code,
	    'movie': import_dir + r"\%s_animatic3.5_v001_stb.mov" % sequence.code,
	    'edl':   import_dir + r"\%s_animatic3.5_v001.edl" % sequence.code,
	    'xml':   import_dir + r"\%s_animatic3.5_v001.xml" % sequence.code
	}
	for k, path in paths.items():
		path = Path(path)
		if path.exists():
			CUTLIST_ARGS[k] = path
			CUTLIST_ARGS[k+'_date'] = path.modified().datetime

	CUTLIST_ARGS['playlist'] = playlist
	CUTLIST_ARGS['cutitems'] = cutitems
	CUTLIST_ARGS['revision_number'] = version_number
	CUTLIST_ARGS.update(paths)

	_cheCkColuNmS(Cutlist, CUTLIST_ARGS)
	cutlist = Cutlist(**CUTLIST_ARGS)
##	if COMMIT_EACH:
	cutlist.add_to_session(True)


	##code = '%s_edit_v%03d' % (seq.code, version_number),
	##              revision_number = version_number,
	##              project = project,
	##              sequence = sequence,
	##              playlist = playlist,
	##              playitems = playitems,
	##              _thumbnail = playlist._thumbnail,
	##              **paths)
	#Cutlist.add_to_session(commit=True)
	return playlist, cutlist

def _cheCkColuNmS(table, args):
	columns = table.columns()
	for k in sorted(args):
		if k not in columns:
			print('Unknown column: %s.%s' % (table.__tablename__, k))


if __name__=='__main__':
	#create_sabel_playlist({'code': 'sabeltann'}, 'q014.0', 1)
	seqs = Sequence.find(Sequence.projectname=='sabeltann')
	for seq in seqs[1:]:
		playlist, cutlist = create_sabel_playlist(seq.project, seq, 1)