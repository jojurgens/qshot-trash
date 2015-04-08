"""
Contains scripts for converting raw frames to exr, using Adobe DNG
Converter and ImageMagick. This is deprecated, as doing the whole thing with
Nuke is more practical, now that Nuke supports raw.
"""

##import sys
##import convert_frame
##from qshot import Path
##if __name__=='__main__':
##	frame_tpl = sys.argv[1]
##	start = int(sys.arg[2])
##	end = int(sys.arg[2])
##	for i in range(1,214):
##		frame = frame_tpl % i
##		convert_frame.convert_frame(frame, False, True)
##	Path(frame).parent.startfile()
##
##
if __name__=='__main__':
	import sys
	import convert_frames
	from qshot.sql.model import Take
	from qshot import Path
	import qshot.programs.dragon.paths as take_paths

	take = Take.find_one(Take.id==sys.argv[1]).extract()
	paths = take_paths.get_paths(**take)
	raw_frame = Path(paths['frame'].replace('%04d', 'QB_FRAME_NUMBER') % 'cr2')
	#raw_frame = Path(raw_frame.replace('C:/qvisten/','N:/'))
	exr_frame = Path(raw_frame.parent.parent, raw_frame.parent.name+'_exr',
	                 raw_frame.stem.replace('QB_FRAME_NUMBER','#.exr'))
	jpeg_frame = Path(raw_frame.parent.parent, raw_frame.parent.name+'_exr',
	                 raw_frame.stem.replace('QB_FRAME_NUMBER','#.jpeg'))
	movie_path = raw_frame.parent.parent.parent + '/' + raw_frame.parent.name+'.mov'

	print take
	print raw_frame
	print exr_frame
	print jpeg_frame
	print movie_path

	exr_job = convert_frames.submit_exr_job(take, raw_frame, True)
##	mov_job = convert_frames.submit_movie(take['code'], exr_frame, movie_path, exr_job['id'])
	jpg_job = convert_frames.submmit_jpeg(take['code'], exr_frame, jpeg_frame, exr_job['id'])
	qsh_job = convert_frames.submit_qshot(take['projectname'], take['code'], mov_job['id'],jpg_job['id'])

	print 'Submitted jobs', exr_job['id'], mov_job['id'], jpg_job['id'], qsh_job['id']
	time.sleep(1)