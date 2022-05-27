import sys
from qshot import api, Path
import qshot.projectpaths.fix_paths as fp
import qshot.projectpaths.version_path as vp
import qshot.apps.export_versions_to_mov.deadline_jobtypes as jobtypes

try:
	from Deadline.DeadlinesConnect import DeadlineCon
except ImportError:
	sys.path.append(r'\\qfile02\repository\api\python')
	from Deadline.DeadlineConnect import DeadlineCon

def undo_aaneruds_stupid_crap(version_id, projectname, seqname, step, source, dest, dry_run=False):
	name = Path(source).stem
	jobname = '%s: version_mov %s (%%s)'  % (projectname, name)

	batchname = projectname + ' convert %s %s (rvio)' % (seqname, step)
	batchname = projectname + ' convert rvio ---bl-o-c-k @#(@)@!_'

	source, dest = Path(source), Path(dest)
	jobdata = jobtypes._JOB_DEFAULTS.copy()

	jobdata.update({
		'Name':             jobname % 'rvio',
		'OutputDirectory0': dest.parent.str,
		'OutputFilename0':  dest.name,
		'OutputDirectory1': source.parent.str,
		'BatchName':        batchname,
		'Priority':         99,
		'Plugin': 'CommandLine'
	})

	deststr = dest.replace('FRAMENUMBER',  '%05d')
	plugindata = {
		'Executable': r"C:\qvisten_pipeline\programfiles\rv\bin\rvio_hw.exe",
		'Arguments': (' "{source}"  -v -err-to-out -o "{deststr}"'
	                  ).format(**locals())

	}
	print('{Executable} {Arguments}'.format(**plugindata))

	con = DeadlineCon('deadline.qvisten.no', 8082)

	rvio_job = con.Jobs.SubmitJob(jobdata, plugindata)
	if isinstance(rvio_job, basestring):
		raise RuntimeError(rvio_job)
	dest.parent.mkdir()

	audio_jobdata = jobdata.copy()
	audio_jobdata['Name'] = jobname % 'wav'

	audio_plugindata = plugindata.copy()
	audio_path = dest.split('FRAMENUMBER')[0].split('.%0')[0] + '.wav'
	audio_plugindata = {
		'Executable': r"C:\qvisten_pipeline\programfiles\rv\bin\rvio_hw.exe",
		'Arguments': (' "{source}" -v -err-to-out -o "{audio_path}"'
	                  ).format(**locals())}
	audio_job = con.Jobs.SubmitJob(audio_jobdata, audio_plugindata)


	qshot_jobdata = jobdata.copy()
	qshot_jobdata.update({
		'Name': jobname % 'qshot',
		'Plugin': 'Python',
		'JobDependency0': rvio_job['_id'],
		'JobDependency1': audio_job['_id']
		})

	qshot_plugindata = {
		'ScriptFile': r'S:\pipeline\qscripts\qshot\qshot-3.7.0\qshot\apps\export_versions_to_mov\scripts\mayamov_export__update_qshot.py',
		'Arguments': '-version %i -source %s -dest %s -audio %s' % (version_id, source, deststr, audio_path),
		'Version': 2.7
	}
	qshot_job = con.Jobs.SubmitJob(qshot_jobdata, qshot_plugindata)

	print('Submit Rvio job %s'
		  '\n\tsource: %s'
		  '\n\t  dest: %s'
		  % (rvio_job['_id'], source, dest))


def fuckUglyHack(version):
	mov = Path(version['path_movie_resolved'])
	if not mov:
		if version['path_proxy'].endswith('.mov'):
			return version['path_proxy'], True
		else:
			return version['path_proxy'], False
	if version['path_proxy']:
		if mov == version['path_proxy']:
			CONVERT = mov # path_proxy is already set to mov
		else:
			# If both imseq and movie on version, check date on both and play newest.
			# This is just a temp fix while we're switching from img seq to mov based playback
			img = Path(version['path_proxy'])
			try:
				if sorted(version['_filetypes'].split(',')) == [u'exr', u'mov']:
					# Seems path_proxy is set to the exr path if no proxy actually
					# exists, so need to get dates on those when comparing to movie date
					imgfiles = img.parent.listdir(['*.exr'])
				else:
					imgfiles = img.parent.listdir(['*.jpg', '*png'])
			except:
				imgfiles = []

			if imgfiles:
				if mov: # check if imgfiles are newer than mov
					newest = max([img.modified().datetime for img in imgfiles])
					if newest < mov.modified().datetime:
						CONVERT =  mov # mov is newer
					else:
						CONVERT = version['path_proxy'] # mov is older
				else:
					CONVERT = version['path_proxy']
			else:
				CONVERT = version['path_proxy'] # no imgfiles
			#else:
			#	CONVERT = version['path_proxy']
	else:
		CONVERT = mov
	if '.mov' not in CONVERT:
		print('not mov', CONVERT)
		return CONVERT, False
	return CONVERT, CONVERT.endswith('.mov')

def run(ids):
	versions = api.find('Version', id=ids)
	versions.fetch_shots()

	for i, v in enumerate(versions): # q065.7_s022.0_anim_v001 DUPLICATE (kardemommeby/182718)
		if i % 100 == 0:
			print('%i of %i - %s' % (i+1, len(versions), v['code']))
		#if v['path_movie'] is None:
		#	print('movie is none', v)
		#	continue

		if v._metadata and 'converted_mov' in v._metadata:
			continue
		if 'output' in v['path_proxy']:
			continue

		#if v.path_movie:
		path_movie, is_mov = fuckUglyHack(v)
		if not is_mov:
			print('no movie ', path_movie)
			continue

		sourcepath = fp.join_projectdir(v['project']['path_root'],
			                            path_movie)
		sourcepath = sourcepath.replace('dnxhd', 'maya')
		outpath = vp._ugly_mayamov_hack__output_path(v.shot, v)
		if not outpath: #'photojpg' not in v.code and 'DUPLICATE' not in v.code
			outpath = vp._ugly_mayamov_hack__output_path(v.shot, v)
			continue

		#if '.mov' not in sourcepath:
		#	print('FUCK NO', sourcepath)
		#else:
		#	print('       ', sourcepath)
		"""
		187334 187651 187652 187447 187562 187459 187481 187519 187520 187521 187522 187561 187793 187959 187923 187799 187810 187962 186937 187812 187811 186938 187813 186939 187814 187817 187819 187924 186946 187925 187827 187818 187826 187956 187829 187843 187836 187828 186947 187929 187837 187930 187839 187852 187853 187844 187976 187854 187845 187855 187958 187847 187856 188081 187857 187842 188109 187840 187841 188082 187858 188015 188011 188012 186959 187012 187006 187069 188157 191836 191837 191838 191820 191839 191851 191853 191854 191855 191856 191857 191859 191860 191861 191862 191863 191864 191865 191866 191867 191868 193102 193103 193104 193105 193106 193107 193108 193109 193110 193111 193112 193113 193114 193115 193116 193117 193118 193119 193120 193121 193122 193123 193124 193125 193126 193127 193128 193129 193130 193131 193132 193133 193134 193135 193136 193137 196115 196116 196117 196118 196119 196120 196121 196122 196123 196124 196125 196126 196127 196128 196129 196130 196131 196132 196133 196134 196135 196136 196137 196139 196140 196141 196142 196143 196144 196145 196146 196147 196148 196149 196150 196151 196152 196153 196154 196155 195928 195929 195930 195932 195933 195934 195935 195936 195937 195938 195939 195940 195941 195942 187916 187917 187918 187919 187920 187921 187922 184775 184779 184557 184563 184583 184754 184777 184781 184755 184785 184756 184606 184757 184787 184788 184789 184691 184621 184790 184690 184599 184602 191561 191562 190927 191333 191334 190822 191575 191579 191337 191338 191564 191339 191565 191340 191566 191349 190758 190803 191563 191507 191550 193259 193260 193261 193262 193263 193264 193265 193266 193267 193268 193269 193270 193271 193272 193273 193274 194498 194499 194500 194501 194502 194503 194504 194505 194506 194507 194508 194509 194510 194511 194512 194513 194514 194515 194516 194517 194518 194519 194520 194521 194522 194523 194524 194525 194526 194527 194528 194529 194530 194531 194532 194533 194534 194535 194536 194537 194538 194539 194540 194541 194542 194543 194544 194545 194546 194547 194548 194549 194550 194551 194552 194553 194554 194555 194556 194557 194558 195696 195697 195698 195699 195700 195701 195702 195703 195704 195705 195706 195707 195708 195709 195710 195711 195712 195713 195714 195715 195716 195717 195718 195719 195720 195721 195722 195723 195724 195725 195726 195727 195728 195729 192944 192945 192946 192947 192948 192949 192950 192951 192952 192953 192954 192955 192956 192822 192823 192824 192825 192829 192830 192831 192832 192834 192835 192836 193364 193365 193367 193374 193376 193378 193380 193381 193385 193386 193388 193390 193394 193398 193401 193403 193404 193405 193406 193407 193408 193409 193410 193411 196025 196026 196027 196112 196028 196029 196030 196033 196032 192933 192937 192847 192854 192855 192848 192856 192857 192532 192849 192529 192528 192423 192858 192859 192513 192693 192967 192533 192860 192850 192861 192851 192862 192846 192958 192959 192863 192838 192852 192853 192864 192462 192845 192367 192366 193361 193362 193363 193366 193368 193369 193370 193371 193373 193375 193377 193379 193382 193383 193384 193387 193389 193391 193393 193395 193397 193399 193400 193402 185186 185187 185188 185189 185190 185191 185192 185193 185194 185195 185196 185197 185198 185199 185200 185201 185202 185203 185204 185205 186130 186132 186133 186134 186135 186136 186137 186138 186139 186140 186141 186142 186143 186144 186145 184857 183612 183613 184858 184859 184860 195574 183465 183469 185778 185779 185780 185781 185782 185783 185784 185785 185786 185787 185788 182328   184792 184780 193372 186131 182332 182716 182717 182285 182329 182331 183170 183251 183233 183268 183380 183511 183819 183720 183736 183743 183512 183676 183677 183678 183679 183680 183681 183682 183683 183684 183685 183686 183687 183688 183689 183690 183691 183692 183693 183694 183707 183721 195002 194990 194991 194992 194993 194994 194995 194996 194997 194998 194999 195000 195001 194597 194598 194599 194600 194601 194602 194603 194604 194605 194606 194607 194608 194609 195578 195580 192076 192077 192078 192079 192080 192081 192082 192083 192087 192088 192091 192092 192093 192094 192095 192096 186129 186114 186103 186104 186105 186106 186169 186107 186108 186109 186112 186113 186110 186111 190741 190742 190743 190744 190745 190746 190747 190748 190749 190750 190751 190752 190753 190754 190755 190756 190757 192628 192629 192630 192631 192632 192633 192634 192635 192637 192638 192655 192656 192657 192658 192659 192660 192661 192662 192663 192664 192665
		"""
		if outpath.parent.exists():
			files = outpath.parent.listdir('*.jpg')
			if files:
				dates = []
				for f in files:
					d = f.modified().datetime
					dates.append((d.year, d.month, d.day))
				dates = sorted(set(dates))
				if dates in [
					[(2021, 11, 3)],
					[(2021, 11, 3), (2022, 5, 1)],
					[(2022, 5, 1)]]:
					print('Removing old conversion: %s' % files[0])
					for f in files:
						f.remove()
				else:
					#print('Skip '+outpath)
					continue
		print(outpath)
		undo_aaneruds_stupid_crap(v.id, v.projectname, v.seqname, v.step, sourcepath, outpath)

if __name__=='__main__':
	from qshot.api import execute_query
	querystr = "SELECT id from Version WHERE projectname='kardemommeby' and Step ='previz'"
	ids = [x['id'] for x in execute_query(querystr)]
	run(ids)