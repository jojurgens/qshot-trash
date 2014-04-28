import os,sys, time

#-------------------------------------------------------------------------------
# modify sys.path for this Python session, so that this version of qshot will load
here = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
for i, p in enumerate(sys.path):
	if 'qshot' in p and p!=here:
		sys.path[i] = here
		break
if not any(['qshot' in x for x in sys.path]):
	sys.path.append(here)
#-------------------------------------------------------------------------------

from qshot.lib.qpath import Path
from qshot.shotlist import ShotList, get_sequences

CACHEDIR = 'N:/pelle2/edit/publish/cache'
CACHEFILE = Path(CACHEDIR, 'quicktime_updates.pcw').append_date()


def get_latest_cachefile():
	files = Path(CACHEDIR).files('*.pcw')
	return files[-1]


DISCARD_OK = True
def batch(save_cache=True):
	tm = time.time()
	versions_ok = []
	versions_outdated = []
	versions_missing = []
	versions_not_rendered = []

	for seqname in get_sequences('pelle2'):
		for step in ('block', 'light', 'comp'):
			print '\nChecking %s %s' % (seqname, step)

			seq = ShotList(projectname='pelle2', seqname=seqname,
				           step=step, get_image_sequence=True,
			               get_thumbnails=True,get_movie=True)

			for shot in seq:
				data = {
				    #'shot': {
					'audio':        shot.data.audio,
					'audio_offset_frames': shot.data.get('audio_offset', shot.data.get('audio_offset_frames')),
					'edit_in':      shot.data.edit_in,
					'edit_out':     shot.data.edit_out,
					'cut_in':       shot.data.cut_in,
					'cut_out':      shot.data.cut_out,
					'duration':     shot.data.duration,
					'thumbnail':    shot.data.thumbnail,
					'image_sequence': unicode(shot.data.image_sequence),
					'image_sequence_info': shot.data.image_sequence_info,
					'seqname':      seqname,
					'projectname':  'pelle2',
					'step':         step,
					'name':         shot.name,
				    'imseq_age': shot.image_sequence.modified_age,
				    'movie': shot.movie,
				    'movie_age': shot.movie.modified_age
				}
				if shot.image_sequence.missing:
					data['status'] = 'not rendered'
					versions_not_rendered.append(data)
				else:
					if shot.movie.missing:
						data['status'] = 'movie missing'
						versions_missing.append(data)
						print '\tmissing: %s %s' % (data['name'], data['step'])
					elif (shot.image_sequence._modified > shot.movie._modified):
						data['status'] = 'movie old'
						versions_outdated.append(data)
						print '\toutdated: %s %s: %s/%s' \
						      % (data['name'], data['step'],
						         data['imseq_age'], data['movie_age'])
					elif not DISCARD_OK:
						data['status'] = 'ok'
						versions_ok.append(data)

	lengths = (len(versions_ok), len(versions_outdated),
	           len(versions_missing), len(versions_not_rendered))
	print 'Checked %i folders in %s seconds' % (sum(lengths),
	                                            round(time.time()-tm))
	print 'Ok: %i\nOutdated: %i\nMissing: %i\nNot rendered: %i' % lengths

	# gotta remove imseq info, no str(imseq)
	result = dict(
	    versions_ok = versions_ok,
	    versions_outdated = versions_outdated,
	    versions_missing = versions_missing,
	    versions_not_rendered = versions_not_rendered
	)
	if save_cache:
		print 'Saving cache'
		CACHEFILE.write(result, pickle=True)
	return result


def main(scan):
	# batch first shot of everything
	if scan:
		print 'Scanning shots...'
		shitfuckers = batch()
	else:
		cachefile = get_latest_cachefile()
		print 'Reading cache (%s)' % cachefile
		shitfuckers  = cachefile.read(pickle=True)

	shotdata = shitfuckers['versions_outdated'][:]
	shotdata.extend(shitfuckers['versions_missing'])
	shotdata = sorted(shotdata, key=lambda x: (x['name'],x['step']))

	for s in shotdata:
		if 'audio_offset' in s:
			s['audio_offset_frames'] = s.pop('audio_offset')
	import qshot.programs.rv.gui as export

	print 'Loading gui'
	export.ExportWindow.launch(
	    projectname = 'pelle2',
        shots = shotdata,
	    standalone = False,
        dark=True,
	    sysexit=scan
    )



if __name__=='__main__':
	#args = sys.argv
	#scan = len(args)==2 and args[1] or 9
	main(True)

##	# batch first shot of everything
##	#cachefile = Path(CACHEDIR, 'quicktime_updates.pcw')
##	shitfuckers = batch()
##	#shitfuckers  = CACHEFILE.read(pickle=True)
##
####	shotdata = [s['shot'] for s in shitfuckers['versions_outdated']]
####	shotdata.extend([s['shot'] for s in shitfuckers['versions_ok']])
####	shotdata.extend([s['shot'] for s in shitfuckers['versions_missing']])
##	shotdata = shitfuckers['versions_outdated'][:]
##	shotdata.extend(shitfuckers['versions_missing'])
##	#shotdata.extend(shitfuckers['versions_ok'])
##	shotdata = sorted(shotdata, key=lambda x: (x['name'],x['step']))
##	for s in shotdata:
##		if 'audio_offset' in s:
##			s['audio_offset_frames'] = s.pop('audio_offset')
##	import qshot.gui.export_gui as export
##
##	export.ExportWindow.launch(
##	    projectname = 'pelle2',
##        shots = shotdata,
##	    standalone = False,
##        dark=True
##    )