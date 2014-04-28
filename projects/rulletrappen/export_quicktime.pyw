from qshot.apps.export_movie.gui import ExportMovieWindow
from qshot.sql.model import Shot

if __name__=='__main__':
	shots = Shot.find(Shot.projectname=='rulletrappen', joinedload=['versions'])
	cutlist = []
	for shot in shots:
		V = shot.versions[0]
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
	ExportMovieWindow.launch(**ARGS)