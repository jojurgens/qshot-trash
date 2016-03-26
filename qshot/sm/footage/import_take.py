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

def import_take(target_take, sourcedir, dry_run=False):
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
	sourcedir = Path(sourcedir)
	targetpaths = take_paths.get_paths(target_take['projectname'],
	                                   target_take['seqname'],
	                                   target_take['shotname'],
	                                   target_take['layer'],
	                                   target_take['takenum'])
	exposures = len(Path(sourcedir).dirs('*X*'))

	backup     = sourcedir.dirs('*_backup')
	feed       = sourcedir.dirs('*_feed')
	exposures  = sourcedir.dirs('*X*')

	if not dry_run:
		sourcedir.startfile()
		targetpaths['take_dir'].mkdir()
		targetpaths['take_dir'].startfile()

	MOVE = {}
	if backup:
##		print 'Move backup:%s\n%s\n' % (backup[0].fslash, targetpaths['backup_dir'])
		MOVE['backup'] = [backup[0], targetpaths['backup_dir']]

	if feed:
##		print 'Move feed:%s\n%s\n' % (backup[0], targetpaths['feed_dir'])
		MOVE['feed'] = [backup[0], targetpaths['feed_dir']]

	if exposures:
		MOVE['exposures'] = []

	# make backup of any existing take/.xml file in target dir
	_copy_take_xml(targetpaths, sourcedir, dry_run)
	print '-'*120

	# copy feed and hq
	if feed:
		_copy_feed(feed, targetpaths, dry_run)
		print '-'*120
		_copy_hq(feed, exposures, targetpaths, dry_run)
		print '-'*120

	# copy exposure folders
	_copy_exposures(exposures, targetpaths, dry_run)


def _copy_take_xml(targetpaths, sourcedir, dry_run):
	print 'Copy take.xml:\n    %s/take.xml\n    %s' % (sourcedir, targetpaths['xml'])
	if not dry_run:
		if targetpaths['xml'].exists():
			xml_backup = Path(targetpaths['xsheet'] + '.backup%i' % 1)
			i = 1
			for i in range(2,100):
				if not xml_backup.exists():
					break
				xml_backup = Path(targetpaths['xsheet'] + '.backup%i' % i)
			targetpaths['xml'].rename(xml_backup)
		Path(sourcedir, 'take.xml').copy(targetpaths['xml'])


def _copy_feed(feed, targetpaths, dry_run):
	sourcefiles = feed[0].files(['*.jpg'])
	for i, f in enumerate(sourcefiles):
		base, num, ext = f.splitnum()
		target = Path(targetpaths['frame_feed'] % (int(num), ext[1:]))

		print 'Copy feed (%i of %i)\n\t%s\n\t%s' \
		      % (i+1, len(sourcefiles),f.bslash,target.bslash)
		if not dry_run:
			f.copy(target) ##a print f.bslash,'\n',target.bslash


def _copy_hq(feed, exposures, targetpaths, dry_run):
	hq = feed[0] / 'hq'
	if hq.exists():
		for ex, exposure in enumerate(exposures):
			pairs = []
			x_num = int(exposure[-1])
			sourcefiles = hq.files(['*X%i*.jpg' % x_num])

			for i, f in enumerate(sourcefiles):
				base, num, ext = f.splitnum()
				target = Path(targetpaths['frame_hq_x'] % (x_num, int(num), ext[1:]))
##				pairs.append((f, target))
##
##			for i, (source, dest) in enumerate(pairs):
				print ('Copy hq X{x_num} (exposure {ex} of {len_exposures} - '
				       'file {i} of {len_files})\n\t{source}\n\t{dest}') \
				      .format(x_num=x_num, ex=ex+1, len_exposures=len(exposures),
				              i=i+1, len_files=len(sourcefiles),
				              source=f.bslash, dest=target.bslash)
				if not dry_run:
					f.copy(target)


def _copy_exposures(exposures, targetpaths, dry_run):
	for ex, exposure in enumerate(exposures):
		x_num = int(exposure[-1])

		targetdir = targetpaths['exposure_dir'][-2] + str(x_num)
		sourcefiles = exposure.files(['*.cr2','*.jpg','*.nef'])

		for i, f in enumerate(sourcefiles):
			base, frame_num, ext = f.splitnum()
			target = Path(targetpaths['frame_x'] % (x_num, x_num, int(frame_num), ext[1:]))

			print ('Copy X{x_num} (exposure {ex} of {len_exposures} - '
		           'file {i} of {len_files})\n\t{source}\n\t{dest}') \
		          .format(x_num=x_num, ex=ex+1, len_exposures=len(exposures),
		                  i=i+1, len_files=len(sourcefiles),
		                  source=f.bslash, dest=target.bslash)
			if not dry_run:
				f.copy(target)


if __name__=='__main__':
	target_take = {'projectname': 'hakkebakke',
	               'seqname':  'q021.0',
	               'shotname': 'q021.0_s009.0',
	               'layer':    'anim1',
	               'takenum': 1}
	import_take(target_take,
	            sourcedir = r'G:\hakkebakke\footage\q021.0\shots\q021.0_s009.0\take\q021-0_s009-0.dgn\q021-0_s009-0_Take_fg1-t1',
	            dry_run = False)