"""
Utility to script to import a wrongly named take into the Qshot pipeline.
Qshot has fairly strict rules about naming of takes, which do not correspond
with DragonFrame's default naming scheme. Therefore, takes that have been created
manually through DragonFrame are not visible to Qshot by default. This is an
annoying limitation perhaps, but not as annoying as DragonFrame enforcing
their naming conventions on everyone.
"""
import time

# ------------------------------------------------------------------------------
# set sys.path
import imp, os, sys
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

from qshot import Path
import qshot.programs.dragon.paths as take_paths

def import_take(take, sourcedir):
	"""
	Copies and renames the content of a DragonFrame folder into a corresponding
	Qshot take folder. The take must have been created in Qshot.

	Copies the contents of
	  * feed
	  * feed/hq
	  * X1, X2 etc

	Limitations:
	  * Manually copy backup frames - too much hassle to rename
	  * Don't bother with thumbnails, they're recreated by Dragon
	"""
	paths = take_paths.get_paths('hakkebakke', 'q012.5', 'q012.5_s030.0', 'anim1', 2)
	exposures = len(Path(sourcedir).dirs('*X*'))

	backup     = sourcedir.dirs('*_backup')
	feed       = sourcedir.dirs('*_feed')
	exposures  = sourcedir.dirs('*X*')

	MOVE = {}
	if backup:
		MOVE['backup'] = [backup[0], paths['backup_dir']]

	if feed:
		MOVE['feed'] = [backup[0], paths['feed_dir']]

	if exposures:
		MOVE['exposures'] = []

	if paths['xml'].exists():
		paths['xml'].rename(paths['xsheet']+'.backup')
	Path(sourcedir, 'take.xml').copy(paths['xml'])


	if feed:
		sourcefiles = feed[0].files(['*.jpg'])
		for f in sourcefiles:
			base, num, ext = f.splitnum()
			target = Path(paths['frame_feed'] % (int(num), ext[1:]))

			print 'copy feed', f.bslash
			print '         ', target.bslash
			f.copy(target)
			print

		hq = feed[0] / 'hq'
		if hq.exists():
			for exposure in exposures:
				pairs = []
				x_num = int(exposure[-1])
				sourcefiles = hq.files(['*X%i*.jpg' % x_num])

				for f in sourcefiles:
					base, num, ext = f.splitnum()
					target = Path(paths['frame_hq_x'] % (x_num, int(num), ext[1:]))
					pairs.append((f, target))
				pairs
				for source, dest in pairs:
					print 'copy hq X%i' % x_num, source.bslash
					print '         ', dest.bslash
					source.copy(dest)
					print

	for exposure in exposures:
		x_num = int(exposure[-1])

		targetdir = paths['exposure_dir'][-2] + str(x_num)
		sourcefiles = exposure.files(['*.cr2','*.jpg','*.nef'])
		for f in sourcefiles:
			base, frame_num, ext = f.splitnum()
			target = Path(paths['frame_x'] % (x_num, int(frame_num), ext[1:]))

			print ('copy X%i' % x_num), f.bslash
			print '      ', target.bslash
			f.copy(target)
			print


if __name__=='__main__':
	paths = take_paths.get_paths({'projectname': 'hakkebakke',
	                              'seqname': 'q012.5',
	                              'shotname': 'q012.5_s030.0',
	                              'layer': 'anim1',
	                              'takenum': 2})
	# source takedir (the one containing backup, feed, x1, etc)
	sourcedir = Path(r'\\Smunit12\qvisten\hakkebakke\shooting\q012-5_s030-0.dgn\q012-5_s030-0_Take_02')
