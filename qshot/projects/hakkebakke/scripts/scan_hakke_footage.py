import time
from qshot.sql.model import Shot
import qshot.sm.footage.scan_footage as smscan
import qshot.entities.version.scan_folders4 as vscan


#import qshot.reader2 as read2
#SEQS = read2.get_seqnames('hakkebakke')
tm = time.time()
SEQNAMES = []
SHOTNAMES = []#[u'q001.0_s004.0']

if SEQNAMES:
	shots = Shot.find(Shot.seqname.in_(SEQNAMES),
	                  Shot.projectname=='hakkebakke',
	                  joinedload=['takes'])
elif SHOTNAMES:
	shots = Shot.find(Shot.code.in_(SHOTNAMES),
	                  Shot.projectname=='hakkebakke',
	                  joinedload=['takes'])
else:
	shots = Shot.find(Shot.projectname=='hakkebakke',
	                  joinedload=['takes'])

project = shots[0].project
for shot in shots:
	for take in shot.takes:
		args = {'projectname': project, 'refresh_thumbnail': None, 'commit': True}
		smscan.scan_platedir(take, five_k=False, **args)
		smscan.scan_platedir(take, five_k=True, **args)
	vscan.scan_shot(project, shot, 'comp')

print 'FINISHED SCAN IN', round(time.time()-tm, 3)

##"C:/python27/python.exe" c:/qvisten_pipeline/qshot-dev/qshot/sm/footage/scan_footage.py denoise hakkebakke q001.0_s003.0 x x
##mysql_hostname: qman.qvisten.no:3306 - user: Qshot_root
##Script:         c:/qvisten_pipeline/qshot-dev/qshot/sm/footage/scan_footage.py
##Python version: 2.7.11 (v2.7.11:6d1b6a68f775, Dec  5 2015, 20:32:19) [MSC v.1500 32 bit (Intel)]
##Python exe:     C:\python27\python.exe
##Qshot:          <module 'qshot' from 'c:/qvisten_pipeline/qshot-dev\qshot\__init__.pyc'>
##................................................................................
##
##"c:/qvisten_pipeline/qshot-dev/qshot/sm/footage/scan_footage.py" "denoise" "hakkebakke" "q001.0_s003.0" "x" "x"
##
##scan_platedir(**{'five_k': False, 'projectname': 'hakkebakke', 'start_time': 0, '_args': {'five_k': False, 'projectname': 'hakkebakke', 'start_time': 0, 'local_shoot': None, 'take': Take(code='q001.0_s003.0_anim1_t1', id=4523), 'thumbnail_subprocess': False, 'commit': True, 'refresh_thumbnail': None, 'verbosity': 3}, 'local_shoot': None, 'take': Take(code='q001.0_s003.0_anim1_t1', id=4523), 'thumbnail_subprocess': False, 'refresh_thumbnail': None, 'commit': True, 'verbosity': 3})
##c:/qvisten_pipeline/qshot-dev\qshot\entities\version\scan_folders4.pyc
##['denoise', 'hakkebakke', 'q001.0_s003.0', 'x', 'x']
##
##scanning 1 of 1 subdirs: G:/hakkebakke/footage/q001.0/shots/q001.0_s003.0/plate/anim1_t1/v001
##120 files - fullres: 60, proxy: 60
##save_versions(**{'layer': u'anim1', 'code': u'q001.0_s003.0_anim1_t1_denoise_5k', 'shot': Shot(code='q001.0_s003.0', id=24703), 'name': u'q001.0_s003.0_anim1_t1_denoise_5k', 'projectdir': 'N:/solan2', 'sequence': None, 'args': {'layer': u'anim1', 'code': u'q001.0_s003.0_anim1_t1_denoise_5k', 'shot': Shot(code='q001.0_s003.0', id=24703), 'name': u'q001.0_s003.0_anim1_t1_denoise_5k', 'projectdir': 'N:/solan2', 'sequence': None, 'project': Project(name='Hakkebakkeskogen', code='hakkebakke', id=958), 'step': 'denoise', 'master': False, 'take': Take(code='q001.0_s003.0_anim1_t1', id=4523), 'commit': False, 'db_versions': [Version(code='q001.0_s003.0_anim1_t1_shoot', id=40513), Version(code='q001.0_s003.0_anim1_t1_denoise', id=40667)], 'versions_on_disk': [<FileSystemVersion ".%s" at 0x50fd4b0>]}, 'project': Project(name='Hakkebakkeskogen', code='hakkebakke', id=958), 'step': 'denoise', 'master': False, 'take': Take(code='q001.0_s003.0_anim1_t1', id=4523), 'db_versions': [Version(code='q001.0_s003.0_anim1_t1_shoot', id=40513), Version(code='q001.0_s003.0_anim1_t1_denoise', id=40667)], 'commit': False, 'versions_on_disk': [<FileSystemVersion ".%s" at 0x50fd4b0>]})
##scan_platedir(**{'five_k': True, 'projectname': 'hakkebakke', 'start_time': 0, '_args': {'five_k': True, 'projectname': 'hakkebakke', 'start_time': 0, 'local_shoot': None, 'take': Take(code='q001.0_s003.0_anim1_t1', id=4523), 'thumbnail_subprocess': False, 'commit': True, 'refresh_thumbnail': None, 'verbosity': 3}, 'local_shoot': None, 'take': Take(code='q001.0_s003.0_anim1_t1', id=4523), 'thumbnail_subprocess': False, 'refresh_thumbnail': None, 'commit': True, 'verbosity': 3})
##scan_platedir(**{'five_k': False, 'projectname': 'hakkebakke', 'start_time': 0, '_args': {'five_k': False, 'projectname': 'hakkebakke', 'start_time': 0, 'local_shoot': None, 'take': Take(code='q001.0_s003.0_fg1_t1', id=4560), 'thumbnail_subprocess': False, 'commit': True, 'refresh_thumbnail': None, 'verbosity': 3}, 'local_shoot': None, 'take': Take(code='q001.0_s003.0_fg1_t1', id=4560), 'thumbnail_subprocess': False, 'refresh_thumbnail': None, 'commit': True, 'verbosity': 3})
##
##scanning 1 of 1 subdirs: G:/hakkebakke/footage/q001.0/shots/q001.0_s003.0/plate/fg1_t1/v001
##8 files - fullres: 4, proxy: 4
##save_versions(**{'layer': u'fg1', 'code': u'q001.0_s003.0_fg1_t1_denoise_5k', 'shot': Shot(code='q001.0_s003.0', id=24703), 'name': u'q001.0_s003.0_fg1_t1_denoise_5k', 'projectdir': 'N:/solan2', 'sequence': None, 'args': {'layer': u'fg1', 'code': u'q001.0_s003.0_fg1_t1_denoise_5k', 'shot': Shot(code='q001.0_s003.0', id=24703), 'name': u'q001.0_s003.0_fg1_t1_denoise_5k', 'projectdir': 'N:/solan2', 'sequence': None, 'project': Project(name='Hakkebakkeskogen', code='hakkebakke', id=958), 'step': 'denoise', 'master': False, 'take': Take(code='q001.0_s003.0_fg1_t1', id=4560), 'commit': False, 'db_versions': [Version(code='q001.0_s003.0_fg1_t1_shoot', id=40525), Version(code='q001.0_s003.0_fg1_t1_denoise', id=40668), Version(code='q001.0_s003.0_fg1_t1_denoise_5k', id=50757)], 'versions_on_disk': [<FileSystemVersion ".%s" at 0x50fd630>]}, 'project': Project(name='Hakkebakkeskogen', code='hakkebakke', id=958), 'step': 'denoise', 'master': False, 'take': Take(code='q001.0_s003.0_fg1_t1', id=4560), 'db_versions': [Version(code='q001.0_s003.0_fg1_t1_shoot', id=40525), Version(code='q001.0_s003.0_fg1_t1_denoise', id=40668), Version(code='q001.0_s003.0_fg1_t1_denoise_5k', id=50757)], 'commit': False, 'versions_on_disk': [<FileSystemVersion ".%s" at 0x50fd630>]})
##scan_platedir(**{'five_k': True, 'projectname': 'hakkebakke', 'start_time': 0, '_args': {'five_k': True, 'projectname': 'hakkebakke', 'start_time': 0, 'local_shoot': None, 'take': Take(code='q001.0_s003.0_fg1_t1', id=4560), 'thumbnail_subprocess': False, 'commit': True, 'refresh_thumbnail': None, 'verbosity': 3}, 'local_shoot': None, 'take': Take(code='q001.0_s003.0_fg1_t1', id=4560), 'thumbnail_subprocess': False, 'refresh_thumbnail': None, 'commit': True, 'verbosity': 3})
##
##scanning 1 of 1 subdirs: G:/hakkebakke/footage/q001.0/shots/q001.0_s003.0/plate_5k/fg1_t1/v001
##8 files - fullres: 4, proxy: 4
##save_versions(**{'layer': u'fg1', 'code': u'q001.0_s003.0_fg1_t1_denoise_5k', 'shot': Shot(code='q001.0_s003.0', id=24703), 'name': u'q001.0_s003.0_fg1_t1_denoise_5k', 'projectdir': 'N:/solan2', 'sequence': None, 'args': {'layer': u'fg1', 'code': u'q001.0_s003.0_fg1_t1_denoise_5k', 'shot': Shot(code='q001.0_s003.0', id=24703), 'name': u'q001.0_s003.0_fg1_t1_denoise_5k', 'projectdir': 'N:/solan2', 'sequence': None, 'project': Project(name='Hakkebakkeskogen', code='hakkebakke', id=958), 'step': 'denoise', 'master': False, 'take': Take(code='q001.0_s003.0_fg1_t1', id=4560), 'commit': False, 'db_versions': [Version(code='q001.0_s003.0_fg1_t1_shoot', id=40525), Version(code='q001.0_s003.0_fg1_t1_denoise', id=40668), Version(code='q001.0_s003.0_fg1_t1_denoise_5k', id=50757)], 'versions_on_disk': [<FileSystemVersion ".%s" at 0x50b9e10>]}, 'project': Project(name='Hakkebakkeskogen', code='hakkebakke', id=958), 'step': 'denoise', 'master': False, 'take': Take(code='q001.0_s003.0_fg1_t1', id=4560), 'db_versions': [Version(code='q001.0_s003.0_fg1_t1_shoot', id=40525), Version(code='q001.0_s003.0_fg1_t1_denoise', id=40668), Version(code='q001.0_s003.0_fg1_t1_denoise_5k', id=50757)], 'commit': False, 'versions_on_disk': [<FileSystemVersion ".%s" at 0x50b9e10>]})
##c:/qvisten_pipeline/qshot-dev\qshot\entities\version\scan_folders4.py:52: UserWarning: Deprecated argument to find_versions_on_disk: cut_in
##  warnings.warn(message)
##c:/qvisten_pipeline/qshot-dev\qshot\entities\version\scan_folders4.py:52: UserWarning: Deprecated argument to find_versions_on_disk: cut_out
##  warnings.warn(message)
##
##
##
##
##"C:/python27/python.exe" c:/qvisten_pipeline/qshot-dev/qshot/sm/footage/scan_footage.py cleanup hakkebakke q001.0_s003.0 x x
##mysql_hostname: qman.qvisten.no:3306 - user: Qshot_root
##Script:         c:/qvisten_pipeline/qshot-dev/qshot/sm/footage/scan_footage.py
##Python version: 2.7.11 (v2.7.11:6d1b6a68f775, Dec  5 2015, 20:32:19) [MSC v.1500 32 bit (Intel)]
##Python exe:     C:\python27\python.exe
##Qshot:          <module 'qshot' from 'c:/qvisten_pipeline/qshot-dev\qshot\__init__.pyc'>
##................................................................................
##
##"c:/qvisten_pipeline/qshot-dev/qshot/sm/footage/scan_footage.py" "cleanup" "hakkebakke" "q001.0_s003.0" "x" "x"
##
##scan_platedir(**{'five_k': False, 'projectname': 'hakkebakke', 'start_time': 0, '_args': {'five_k': False, 'projectname': 'hakkebakke', 'start_time': 0, 'local_shoot': None, 'take': Take(code='q001.0_s003.0_anim1_t1', id=4523), 'thumbnail_subprocess': False, 'commit': True, 'refresh_thumbnail': None, 'verbosity': 3}, 'local_shoot': None, 'take': Take(code='q001.0_s003.0_anim1_t1', id=4523), 'thumbnail_subprocess': False, 'refresh_thumbnail': None, 'commit': True, 'verbosity': 3})
##c:/qvisten_pipeline/qshot-dev\qshot\entities\version\scan_folders4.pyc
##['cleanup', 'hakkebakke', 'q001.0_s003.0', 'x', 'x']
##
##scanning 1 of 1 subdirs: G:/hakkebakke/footage/q001.0/shots/q001.0_s003.0/plate/anim1_t1/v001
##120 files - fullres: 60, proxy: 60
##save_versions(**{'layer': u'anim1', 'code': u'q001.0_s003.0_anim1_t1_denoise_5k', 'shot': Shot(code='q001.0_s003.0', id=24703), 'name': u'q001.0_s003.0_anim1_t1_denoise_5k', 'projectdir': 'N:/solan2', 'sequence': None, 'args': {'layer': u'anim1', 'code': u'q001.0_s003.0_anim1_t1_denoise_5k', 'shot': Shot(code='q001.0_s003.0', id=24703), 'name': u'q001.0_s003.0_anim1_t1_denoise_5k', 'projectdir': 'N:/solan2', 'sequence': None, 'project': Project(name='Hakkebakkeskogen', code='hakkebakke', id=958), 'step': 'denoise', 'master': False, 'take': Take(code='q001.0_s003.0_anim1_t1', id=4523), 'commit': False, 'db_versions': [Version(code='q001.0_s003.0_anim1_t1_shoot', id=40513), Version(code='q001.0_s003.0_anim1_t1_denoise', id=40667)], 'versions_on_disk': [<FileSystemVersion ".%s" at 0x470f490>]}, 'project': Project(name='Hakkebakkeskogen', code='hakkebakke', id=958), 'step': 'denoise', 'master': False, 'take': Take(code='q001.0_s003.0_anim1_t1', id=4523), 'db_versions': [Version(code='q001.0_s003.0_anim1_t1_shoot', id=40513), Version(code='q001.0_s003.0_anim1_t1_denoise', id=40667)], 'commit': False, 'versions_on_disk': [<FileSystemVersion ".%s" at 0x470f490>]})
##scan_platedir(**{'five_k': True, 'projectname': 'hakkebakke', 'start_time': 0, '_args': {'five_k': True, 'projectname': 'hakkebakke', 'start_time': 0, 'local_shoot': None, 'take': Take(code='q001.0_s003.0_anim1_t1', id=4523), 'thumbnail_subprocess': False, 'commit': True, 'refresh_thumbnail': None, 'verbosity': 3}, 'local_shoot': None, 'take': Take(code='q001.0_s003.0_anim1_t1', id=4523), 'thumbnail_subprocess': False, 'refresh_thumbnail': None, 'commit': True, 'verbosity': 3})
##scan_platedir(**{'five_k': False, 'projectname': 'hakkebakke', 'start_time': 0, '_args': {'five_k': False, 'projectname': 'hakkebakke', 'start_time': 0, 'local_shoot': None, 'take': Take(code='q001.0_s003.0_fg1_t1', id=4560), 'thumbnail_subprocess': False, 'commit': True, 'refresh_thumbnail': None, 'verbosity': 3}, 'local_shoot': None, 'take': Take(code='q001.0_s003.0_fg1_t1', id=4560), 'thumbnail_subprocess': False, 'refresh_thumbnail': None, 'commit': True, 'verbosity': 3})
##
##scanning 1 of 1 subdirs: G:/hakkebakke/footage/q001.0/shots/q001.0_s003.0/plate/fg1_t1/v001
##8 files - fullres: 4, proxy: 4
##save_versions(**{'layer': u'fg1', 'code': u'q001.0_s003.0_fg1_t1_denoise_5k', 'shot': Shot(code='q001.0_s003.0', id=24703), 'name': u'q001.0_s003.0_fg1_t1_denoise_5k', 'projectdir': 'N:/solan2', 'sequence': None, 'args': {'layer': u'fg1', 'code': u'q001.0_s003.0_fg1_t1_denoise_5k', 'shot': Shot(code='q001.0_s003.0', id=24703), 'name': u'q001.0_s003.0_fg1_t1_denoise_5k', 'projectdir': 'N:/solan2', 'sequence': None, 'project': Project(name='Hakkebakkeskogen', code='hakkebakke', id=958), 'step': 'denoise', 'master': False, 'take': Take(code='q001.0_s003.0_fg1_t1', id=4560), 'commit': False, 'db_versions': [Version(code='q001.0_s003.0_fg1_t1_shoot', id=40525), Version(code='q001.0_s003.0_fg1_t1_denoise', id=40668), Version(code='q001.0_s003.0_fg1_t1_denoise_5k', id=50757)], 'versions_on_disk': [<FileSystemVersion ".%s" at 0x475c1d0>]}, 'project': Project(name='Hakkebakkeskogen', code='hakkebakke', id=958), 'step': 'denoise', 'master': False, 'take': Take(code='q001.0_s003.0_fg1_t1', id=4560), 'db_versions': [Version(code='q001.0_s003.0_fg1_t1_shoot', id=40525), Version(code='q001.0_s003.0_fg1_t1_denoise', id=40668), Version(code='q001.0_s003.0_fg1_t1_denoise_5k', id=50757)], 'commit': False, 'versions_on_disk': [<FileSystemVersion ".%s" at 0x475c1d0>]})
##scan_platedir(**{'five_k': True, 'projectname': 'hakkebakke', 'start_time': 0, '_args': {'five_k': True, 'projectname': 'hakkebakke', 'start_time': 0, 'local_shoot': None, 'take': Take(code='q001.0_s003.0_fg1_t1', id=4560), 'thumbnail_subprocess': False, 'commit': True, 'refresh_thumbnail': None, 'verbosity': 3}, 'local_shoot': None, 'take': Take(code='q001.0_s003.0_fg1_t1', id=4560), 'thumbnail_subprocess': False, 'refresh_thumbnail': None, 'commit': True, 'verbosity': 3})
##
##scanning 1 of 1 subdirs: G:/hakkebakke/footage/q001.0/shots/q001.0_s003.0/plate_5k/fg1_t1/v001
##8 files - fullres: 4, proxy: 4
##save_versions(**{'layer': u'fg1', 'code': u'q001.0_s003.0_fg1_t1_denoise_5k', 'shot': Shot(code='q001.0_s003.0', id=24703), 'name': u'q001.0_s003.0_fg1_t1_denoise_5k', 'projectdir': 'N:/solan2', 'sequence': None, 'args': {'layer': u'fg1', 'code': u'q001.0_s003.0_fg1_t1_denoise_5k', 'shot': Shot(code='q001.0_s003.0', id=24703), 'name': u'q001.0_s003.0_fg1_t1_denoise_5k', 'projectdir': 'N:/solan2', 'sequence': None, 'project': Project(name='Hakkebakkeskogen', code='hakkebakke', id=958), 'step': 'denoise', 'master': False, 'take': Take(code='q001.0_s003.0_fg1_t1', id=4560), 'commit': False, 'db_versions': [Version(code='q001.0_s003.0_fg1_t1_shoot', id=40525), Version(code='q001.0_s003.0_fg1_t1_denoise', id=40668), Version(code='q001.0_s003.0_fg1_t1_denoise_5k', id=50757)], 'versions_on_disk': [<FileSystemVersion ".%s" at 0x47949d0>]}, 'project': Project(name='Hakkebakkeskogen', code='hakkebakke', id=958), 'step': 'denoise', 'master': False, 'take': Take(code='q001.0_s003.0_fg1_t1', id=4560), 'db_versions': [Version(code='q001.0_s003.0_fg1_t1_shoot', id=40525), Version(code='q001.0_s003.0_fg1_t1_denoise', id=40668), Version(code='q001.0_s003.0_fg1_t1_denoise_5k', id=50757)], 'commit': False, 'versions_on_disk': [<FileSystemVersion ".%s" at 0x47949d0>]})
##c:/qvisten_pipeline/qshot-dev\qshot\entities\version\scan_folders4.py:52: UserWarning: Deprecated argument to find_versions_on_disk: cut_in
##  warnings.warn(message)
##c:/qvisten_pipeline/qshot-dev\qshot\entities\version\scan_folders4.py:52: UserWarning: Deprecated argument to find_versions_on_disk: cut_out
##  warnings.warn(message)
##
##
##
##
##"C:/python27/python.exe" c:/qvisten_pipeline/qshot-dev/qshot/entities/version/scan_folders_command_4.py hakkebakke comp q001.0_s003.0
##mysql_hostname: qman.qvisten.no:3306 - user: Qshot_root
##c:/qvisten_pipeline/qshot-dev\qshot\entities\version\scan_folders4.pyc
##['hakkebakke', 'comp', 'q001.0_s003.0']
##
##
##--------------------------------------------------------------------------------
##Search hakkebakke for comp versions in q001.0_s003.0
##
##scanning 1 of 1 subdirs: G:/hakkebakke/footage/q001.0/shots/q001.0_s003.0/output_comp/v001
##181 files - fullres: 60, proxy: 60
##save_versions(**{'layer': None, 'code': None, 'shot': Shot(code='q001.0_s003.0', id=24703), 'name': None, 'projectdir': u'G:/hakkebakke', 'sequence': Sequence(code='q001.0', id=2608), 'args': {'layer': None, 'code': None, 'shot': Shot(code='q001.0_s003.0', id=24703), 'name': None, 'projectdir': u'G:/hakkebakke', 'sequence': Sequence(code='q001.0', id=2608), 'project': Project(name='Hakkebakkeskogen', code='hakkebakke', id=958), 'step': 'comp', 'master': False, 'take': None, 'commit': True, 'db_versions': [Version(code='q001.0_animatic1_v001', id=37190), Version(code='q001.0_s003.0_anim1_t1_shoot', id=40513), Version(code='q001.0_s003.0_fg1_t1_shoot', id=40525), Version(code='q001.0_s003.0_anim1_t1_denoise', id=40667), Version(code='q001.0_s003.0_fg1_t1_denoise', id=40668), Version(code='q001.0_s003.0_animatic1_v003', id=43112), Version(code='q001.0_s003.0_comp_v001', id=44116), Version(code='q001.0_s003.0_fg1_t1_denoise_5k', id=50757)], 'versions_on_disk': [<FileSystemVersion ".%s" at 0x5b7d410>]}, 'project': Project(name='Hakkebakkeskogen', code='hakkebakke', id=958), 'step': 'comp', 'master': False, 'take': None, 'db_versions': [Version(code='q001.0_animatic1_v001', id=37190), Version(code='q001.0_s003.0_anim1_t1_shoot', id=40513), Version(code='q001.0_s003.0_fg1_t1_shoot', id=40525), Version(code='q001.0_s003.0_anim1_t1_denoise', id=40667), Version(code='q001.0_s003.0_fg1_t1_denoise', id=40668), Version(code='q001.0_s003.0_animatic1_v003', id=43112), Version(code='q001.0_s003.0_comp_v001', id=44116), Version(code='q001.0_s003.0_fg1_t1_denoise_5k', id=50757)], 'commit': True, 'versions_on_disk': [<FileSystemVersion ".%s" at 0x5b7d410>]})
##Version(code='q001.0_s003.0_comp_v001', id=44116) 2016-02-01 15:44:53, 60 files
##Updated Qshot versions on q001.0_s003.0 comp in 1.3 seconds
##....................................................................................................
##FINISHED SCANNING IN 2 SECONDS
##c:/qvisten_pipeline/qshot-dev/qshot/entities/version/scan_folders_command_4.py
