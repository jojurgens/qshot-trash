"""
Import a wrongly named take into the Qshot pipeline.

Qshot has fairly strict rules about naming of takes, which do not correspond
with DragonFrame's default naming scheme. Therefore, takes that have been created
manually through DragonFrame are not visible to Qshot by default. This is an
annoying limitation perhaps, but not as annoying as DragonFrame enforcing
their naming conventions on everyone in the first place!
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

def _print(x):
	print x
	sys.stdout.flush()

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
		MOVE['feed'] = [feed[0], targetpaths['feed_dir']]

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

	# Update Take database record
	from qshot.sql.model import Take
	take = Take.find_by(**target_take)
	if take:
		print 'Using take %s' % take
	else:
		print 'Could not find matching take in database: %s' % target_take

	if not dry_run and take:
		take = take[0]; isinstance(take, Take)
		comment = 'Footage copied from %s' % sourcedir
		if take.comment and take.comment.strip():
			take.comment += '\n'+comment
		else:
			take.comment = comment

		take.moved = True
		take.commit()

		import qshot.programs.dragon.scan_scene as scan
		scan.scan_takedir(take, refresh_thumbnail=True)



def _copy_take_xml(targetpaths, sourcedir, dry_run):
	#if Path(sourcedir, 'take.xml') == targetpaths['xml']:
	#	raise OSError('The source and target takes appear to be the same')
	_print('Copy take.xml:\n    %s/take.xml\n    %s' % (sourcedir, targetpaths['xml']))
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

		_print('Copy feed (%i of %i)\n'
		       '    from:  %s\n'
		       '    to:    %s' \
		       % (i+1, len(sourcefiles),f.bslash,target.bslash))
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
				_print(('Copy hq X{x_num} (exposure {ex} of {len_exposures} - '
				       'file {i} of {len_files})\n'
				       '    from:  {source}\n'
				       '    to:    {dest}') \
				      .format(x_num=x_num, ex=ex+1, len_exposures=len(exposures),
				              i=i+1, len_files=len(sourcefiles),
				              source=f.bslash, dest=target.bslash))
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

			_print(('Copy X{x_num} (exposure {ex} of {len_exposures} - '
		           'file {i} of {len_files})\n'
			       '    from:  {source}\n'
			       '    to:    {dest}') \
			       .format(x_num=x_num, ex=ex+1, len_exposures=len(exposures),
			               i=i+1, len_files=len(sourcefiles),
			               source=f.bslash, dest=target.bslash))
			if not dry_run:
				f.copy(target)


##def move_takes_action(parent):
##	from qshot.qt import QtCore, QtGui, Qt
##	class ImportTakeDialog(QtGui.QDialog):
##		def __init__(self, parent)

##if __name__=='__main__':
##	target_take = {'projectname': 'hakkebakke',
##	               'seqname':  'q013.0',
##	               'shotname': 'q013.0_s003.0',
##	               'layer':    'anim1',
##	               'takenum': 1}
##	import_take(target_take,
##	            sourcedir = r'\\Smunit06\qvisten\hakkebakke\shooting\q013-0_s003-0.dgn\q013-0_s003-0_Take_Test-t1',
##	            dry_run = True)

if __name__=='__main__':
	print sys.argv
	# 'solan3', 'q020.0', 'q020.0_s018.0', 'anim1', '1', 'G:/solan3/footage/q001.0/shots/q001.0_s019.0/take/q001-0_s019-0.dgn/q001-0_s019-0_Take_anim1-t1', 'True']
	# solan3 q020.0 q020.0_s018.0 anim1 1 G:/solan3/footage/q001.0/shots/q001.0_s019.0/take/q001-0_s019-0.dgn/q001-0_s019-0_Take_anim1-t1 True
	projectname, seqname, shotname, layer, takenum, sourcedir, dry_run = sys.argv[1:]
	targettake = {'projectname': projectname,
	              'seqname':  seqname,
	              'shotname': shotname,
	              'layer':    layer,
	              'takenum': int(takenum)}

	dry_run = dry_run in ('True','1')
	import_take(targettake, sourcedir, dry_run)
	if dry_run:
		print '\n', '-' * 80
		print 'The above is just a preview of what files will be imported.'
		print 'If all looks good, go ahead and do it for real\n'
		print '-' * 80
	else:
		print '\n', '-' * 80
		print 'DONE!'
		print 'Please run Refresh Take in Qshot and check the footage in Rv'
		print 'Also not that the source footage has been copied, not moved, '
		print 'so you should delete it if you\'re absolutely sure it\'s safe.'
		print '-' * 80