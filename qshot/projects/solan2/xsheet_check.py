from qshot import Path
from qshot.api.db import execute
from qshot.sql.model import Shot
import qshot.programs.dragon.paths as takepaths
import qshot.programs.dragon.xml_read as xml_read

##xdir = r'C:\qvisten\solan2\footage\q078.0\xsheets\xsheet_q078.0.dgn\xsheet_q078.0_Take_s001-0'
##xdir = r'C:\qvisten\solan2\footage\{seqname}\xsheets\xsheet_{seqname}.dgn\xsheet_{seqname}_Take_{shotname}\take.xml'

##shots = execute('SELECT code, shotname from Shot WHERE projectname="solan2" and retired=0')

"""
q003.0_s002.0.xsheet_audio_offset: 10 > 0
q016.0_s010.0.xsheet_audio_offset: 10 > 0
q025.0_s001.1.xsheet_audio_offset: 10 > 0
q027.0_s013.0.xsheet_audio_offset: 10 > 0
q034.0_s002.0.xsheet_audio_offset: 10 > 0
q034.0_s003.0.xsheet_audio_offset: 10 > 0
q034.0_s004.0.xsheet_audio_offset: 10 > 0
q034.0_s005.0.xsheet_audio_offset: 10 > 0
q036.0_s005.0.xsheet_audio_offset: 10 > 0
q036.0_s010.5.xsheet_audio_offset: 10 > 0
q036.0_s024.0.xsheet_audio_offset: 10 > 0
q036.0_s026.0.xsheet_audio_offset: 10 > 0
q041.0_s003.0.xsheet_audio_offset: 10 > 0
q076.0_s002.0.xsheet_audio_offset: 10 > 0
q078.0_s007.0.xsheet_audio_offset: 10 > 0
q080.0_s003.0.xsheet_audio_offset: 10 > 0
q080.0_s005.5.xsheet_audio_offset: 10 > 0
q080.0_s006.0.xsheet_audio_offset: 10 > 0
q080.0_s007.5.xsheet_audio_offset: 10 > 0
q082.0_s002.0.xsheet_audio_offset: 10 > 0
q082.0_s008.0.xsheet_audio_offset: 10 > 0
q084.0_s004.0.xsheet_audio_offset: 10 > 0
q084.0_s010.0.xsheet_audio_offset: 10 > 0
q092.0_s030.0.xsheet_audio_offset: 10 > 0
q098.0_s004.0.xsheet_audio_offset: 10 > 0
q098.0_s006.0.xsheet_audio_offset: 10 > 0
q098.0_s007.0.xsheet_audio_offset: 10 > 0
q098.0_s009.0.xsheet_audio_offset: 10 > 0
q110.3_s001.1.xsheet_audio_offset: 10 > 0
q119.0_s003.0.xsheet_audio_offset: 10 > 0
q122.0_s010.0.xsheet_audio_offset: 10 > 0
q125.0_s014.5.xsheet_audio_offset: 10 > 0
q126.0_s030.5.xsheet_audio_offset: None > 0
q126.0_s070.0.xsheet_audio_offset: None > 0
q127.0_s002.5.xsheet_audio_offset: 10 > 0
q127.0_s038.0.xsheet_audio_offset: 10 > 0
"""
CHANGES = []
DT = '%Y-%m-%d'
if __name__=='__main__':
	shots = Shot.find_by(projectname='solan2')#, seqname='q078.0')
	XSHEETS = []
	SET_DATES = False
	for shot in shots:
##		shotname =  shot['code'].split('_')[1].replace('.','-')
##		seqname =  shot['code'].split('_')[1].replace('.','-')
##		xsheet = Path(xdir.format(shotname=shot.code.split('_')[1].replace('.','-'),
##			                      seqname=shot.seqname))

		paths = takepaths.get_paths(**shot.extract())
		xsheet = paths['xsheet']

		#if SET_DATES:
		if not xsheet.exists():
			print 'FUCK', xsheet.str
			continue

##		created = xsheet.modified().datetime
##		#XSHEETS.append([created.format(DT), xsheet.str])
##		if not shot.xsheet_created:
##			shot.xsheet_created = created
##			CHANGES.append('%s.%s: %s' \
##		                   % (shot.code, 'xsheet_created', created))
##		elif shot.xsheet_created.strftime(DT) != created.strftime(DT):
##			CHANGES.append('%s.%s: %s > %s' \
##		                   % (shot.code, 'xsheet_created',
##			                  shot.xsheet_created.strftime(DT), created.strftime(DT)))
##			shot.xsheet_created = created

##		audio = Path(shot.audio)
##		if audio.exists():
##			shot.audio_created = audio.created().datetime
##		#else:
		xml = xml_read.read(xsheet)
		try:
			offset = int(round(xml['audio']['microsecondOffset'] * 24 /  1000000.0))
			if shot.xsheet_audio_offset != offset:
				CHANGES.append('%s.xsheet_audio_offset: %s > %s' \
		                   % (shot.code, shot.xsheet_audio_offset, offset))
			shot.xsheet_audio_offset = offset
		except Exception as err:
			print repr(err)

	print '\n'.join(sorted(CHANGES))
	Shot.commit()
	xdir

