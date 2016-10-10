import sys
import qshot.apps.export_movie.gui as export_movie_gui
from qshot.sql.model import Shot

if __name__=='__main__':
	step = sys.argv[1]
	shots = Shot.find(Shot.projectname=='rulletrappen',
	                  joinedload=['versions'])
	cutlist = []
	for shot in shots:
		if step=='comp':
			versions = [v for v in shot.versions if v.step=='comp']
			if not versions:
				versions = [v for v in shot.versions if v.step=='anim']
		else:
			versions = [v for v in shot.versions if v.step==step]
		if not versions:
			continue
		V = sorted(versions, key=lambda v: v.code)[-1]

		cut = {
		    #'shot': {
		    'audio':        shot.audio,
		    'audio_offset_frames': shot.audio_offset,
		    'edit_in':      shot.edit_in,
		    'edit_out':     shot.edit_out,
		    'cut_in':       shot.cut_in,
		    'cut_out':      shot.cut_out,
		    'duration':     shot.cut_duration,
		    'thumbnail':    shot.thumbnail,#['thumbnail_path'],
		    'image_sequence': V.pathXX(),
		    #'image_sequence_info': shot.data.image_sequence_info,
		    'seqname':      shot.seqname,
		    'projectname':  'rulletrappen',
		    'step':         V.step,
		    'name':         shot.code,
		    # 'imseq_age': shot.image_sequence.modified_age,
		    #'movie': shot.movie,
		    #'movie_age': shot.movie.modified_age
		}
		cutlist.append(cut)
	#cache = Path('N:/rulletrappen/footage/.config/cutlist_test.pcw')
	#cache.write(cutlist, pickle=True)
	#cutlist = cache.read(pickle=True)

	ARGS = dict(projectname='rulletrappen',
	            #seqname='q019.0',
	            shots=cutlist,
	            #step='light',
	            standalone=False,
	            output = 'default',
	            allow_drop = False,
	            dark=True)
	export_movie_gui.ExportMovieWindow.launch(**ARGS)