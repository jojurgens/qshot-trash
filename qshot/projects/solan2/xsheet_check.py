from qshot import Path
from qshot.api.db import execute
from qshot.sql.model import Shot
import qshot.programs.dragon.paths as takepaths
import qshot.programs.dragon.xml_read as xml_read

##xdir = r'C:\qvisten\solan2\footage\q078.0\xsheets\xsheet_q078.0.dgn\xsheet_q078.0_Take_s001-0'
##xdir = r'C:\qvisten\solan2\footage\{seqname}\xsheets\xsheet_{seqname}.dgn\xsheet_{seqname}_Take_{shotname}\take.xml'

##shots = execute('SELECT code, shotname from Shot WHERE projectname="solan2" and retired=0')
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
		if SET_DATES:
			if xsheet.exists():
				created = xsheet.created().datetime
				#XSHEETS.append([created.format('%Y-%m-%d'), xsheet.str])
				shot.xsheet_created = created
			else:
				print 'FUCK', xsheet.str
			audio = Path(shot.audio)
			if audio.exists():
				shot.audio_created = audio.created().datetime
		else:
			paths = takepaths.get_paths(**shot.extract())
			xsheet = paths['xsheet']
			if Path(xsheet).exists():
				xml = xml_read.read(xsheet)
				try:
					shot.xsheet_audio_offset = int(round(xml['audio']['microsecondOffset'] * 24 /  1000000.0))
				except Exception as err:
					print repr(err)

##	XSHEETS.sort()
##
##	for dt, xs in XSHEETS:
##		print dt, xs
	Shot.commit()
	xdir