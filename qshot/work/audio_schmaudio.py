##from qshot.sql.model import Shot
##from qshot import Path
##shots = Shot.find(Shot.projectname=='solan2', Shot.audio.like('%audio/q%'))
###shots = Shot.find(Shot.projectname=='solan2', Shot.seqname=='q020.0')
##shots = Shot.find(Shot.projectname=='solan2', Shot.seqname=='q020.0')
##for i,s in enumerate(shots):
##	if 'N:/solan2/C:/' in s.audio:
##		new_path = s.audio.replace('N:/solan2/C:/','C:/')
##		if Path(new_path).exists():
##			print new_path
##			s.audio = new_path
##		else:
##			print 'MISSING', s.audio
##	if i != 0:
##		s.audio_offset = 10
##	#print s.code, s.audio_offset
##Shot.commit()
##
##
from qshot.sql.model import Shot, Sequence
from qshot import Path
seqs = Sequence.find(Sequence.projectname=='solan2', joinedload=['shots'])#, Shot.audio.like('%audio/q%')
##print '\n'.join([s.code for s in shots])
##s
for seq in seqs:
	shots = sorted(seq.shots, key=lambda s: s.code)
	for i,s in enumerate(shots):
		if i == 0 and s.audio_offset==10:
			s.audio_offset = 0
			print -10, s
		if i != 0 and s.audio_offset==0:
			s.audio_offset = 10
			print s
##	new = (r"C:\QVISTEN\solan2\editorial\sequences\%s\audio\shots\%s_v001.wav"\
##	       % (s.code.split('_')[0], s.code))
##	if Path(new).exists():
##		print s.code, new
##	#s.audio = (r"C:\QVISTEN\solan2\editorial\sequences\%s\audio\shots\%s_v001.wav"\
##	#           % (s.code.split('_')[0], s.code))
##	#print s, s.audio


##s
Shot.commit()
##
##"""
##Shot(code='q020.0_s001.0', id=22235) C:\QVISTEN\solan2\editorial\sequences\q020.0\audio\shots\q020.0_s001.0_v001.wav
##Shot(code='q020.0_s002.0', id=22236) C:\QVISTEN\solan2\editorial\sequences\q020.0\audio\shots\q020.0_s002.0_v001.wav
##Shot(code='q020.0_s003.0', id=22237) C:\QVISTEN\solan2\editorial\sequences\q020.0\audio\shots\q020.0_s003.0_v001.wav
##Shot(code='q020.0_s004.0', id=22238) C:\QVISTEN\solan2\editorial\sequences\q020.0\audio\shots\q020.0_s004.0_v001.wav
##Shot(code='q020.0_s005.0', id=22239) C:\QVISTEN\solan2\editorial\sequences\q020.0\audio\shots\q020.0_s005.0_v001.wav
##Shot(code='q020.0_s006.0', id=22240) C:\QVISTEN\solan2\editorial\sequences\q020.0\audio\shots\q020.0_s006.0_v001.wav
##Shot(code='q020.0_s007.0', id=22241) C:\QVISTEN\solan2\editorial\sequences\q020.0\audio\shots\q020.0_s007.0_v001.wav
##Shot(code='q020.0_s008.0', id=22242) C:\QVISTEN\solan2\editorial\sequences\q020.0\audio\shots\q020.0_s008.0_v001.wav
##Shot(code='q023.0_s001.0', id=21727) C:\QVISTEN\solan2\editorial\sequences\q023.0\audio\shots\q023.0_s001.0_v001.wav
##Shot(code='q024.0_s001.0', id=21728) C:\QVISTEN\solan2\editorial\sequences\q024.0\audio\shots\q024.0_s001.0_v001.wav
##Shot(code='q024.0_s002.0', id=21729) C:\QVISTEN\solan2\editorial\sequences\q024.0\audio\shots\q024.0_s002.0_v001.wav
##Shot(code='q029.0_s001.0', id=22164) C:\QVISTEN\solan2\editorial\sequences\q029.0\audio\shots\q029.0_s001.0_v001.wav
##Shot(code='q032.0_s001.0', id=22165) C:\QVISTEN\solan2\editorial\sequences\q032.0\audio\shots\q032.0_s001.0_v001.wav
##Shot(code='q032.0_s002.0', id=22166) C:\QVISTEN\solan2\editorial\sequences\q032.0\audio\shots\q032.0_s002.0_v001.wav
##Shot(code='q032.0_s003.0', id=22167) C:\QVISTEN\solan2\editorial\sequences\q032.0\audio\shots\q032.0_s003.0_v001.wav
##Shot(code='q032.0_s004.0', id=22168) C:\QVISTEN\solan2\editorial\sequences\q032.0\audio\shots\q032.0_s004.0_v001.wav
##Shot(code='q033.0_s001.0', id=22211) C:\QVISTEN\solan2\editorial\sequences\q033.0\audio\shots\q033.0_s001.0_v001.wav
##Shot(code='q033.0_s002.0', id=22212) C:\QVISTEN\solan2\editorial\sequences\q033.0\audio\shots\q033.0_s002.0_v001.wav
##Shot(code='q033.0_s003.0', id=22213) C:\QVISTEN\solan2\editorial\sequences\q033.0\audio\shots\q033.0_s003.0_v001.wav
##Shot(code='q033.0_s004.0', id=22214) C:\QVISTEN\solan2\editorial\sequences\q033.0\audio\shots\q033.0_s004.0_v001.wav
##Shot(code='q033.0_s005.0', id=22215) C:\QVISTEN\solan2\editorial\sequences\q033.0\audio\shots\q033.0_s005.0_v001.wav
##Shot(code='q033.0_s006.0', id=22216) C:\QVISTEN\solan2\editorial\sequences\q033.0\audio\shots\q033.0_s006.0_v001.wav
##Shot(code='q033.0_s007.0', id=22217) C:\QVISTEN\solan2\editorial\sequences\q033.0\audio\shots\q033.0_s007.0_v001.wav
##Shot(code='q033.0_s008.0', id=22218) C:\QVISTEN\solan2\editorial\sequences\q033.0\audio\shots\q033.0_s008.0_v001.wav
##Shot(code='q033.0_s009.0', id=22219) C:\QVISTEN\solan2\editorial\sequences\q033.0\audio\shots\q033.0_s009.0_v001.wav
##Shot(code='q033.0_s010.0', id=22220) C:\QVISTEN\solan2\editorial\sequences\q033.0\audio\shots\q033.0_s010.0_v001.wav
##Shot(code='q033.0_s011.0', id=22221) C:\QVISTEN\solan2\editorial\sequences\q033.0\audio\shots\q033.0_s011.0_v001.wav
##Shot(code='q033.0_s012.0', id=22222) C:\QVISTEN\solan2\editorial\sequences\q033.0\audio\shots\q033.0_s012.0_v001.wav
##Shot(code='q033.0_s013.0', id=22223) C:\QVISTEN\solan2\editorial\sequences\q033.0\audio\shots\q033.0_s013.0_v001.wav
##Shot(code='q033.0_s014.0', id=22224) C:\QVISTEN\solan2\editorial\sequences\q033.0\audio\shots\q033.0_s014.0_v001.wav
##Shot(code='q033.0_s015.0', id=22225) C:\QVISTEN\solan2\editorial\sequences\q033.0\audio\shots\q033.0_s015.0_v001.wav
##Shot(code='q033.0_s016.0', id=22226) C:\QVISTEN\solan2\editorial\sequences\q033.0\audio\shots\q033.0_s016.0_v001.wav
##Shot(code='q033.0_s017.0', id=22227) C:\QVISTEN\solan2\editorial\sequences\q033.0\audio\shots\q033.0_s017.0_v001.wav
##Shot(code='q033.0_s018.0', id=22228) C:\QVISTEN\solan2\editorial\sequences\q033.0\audio\shots\q033.0_s018.0_v001.wav
##Shot(code='q033.0_s019.0', id=22229) C:\QVISTEN\solan2\editorial\sequences\q033.0\audio\shots\q033.0_s019.0_v001.wav
##Shot(code='q033.0_s020.0', id=22230) C:\QVISTEN\solan2\editorial\sequences\q033.0\audio\shots\q033.0_s020.0_v001.wav
##Shot(code='q033.0_s021.0', id=22231) C:\QVISTEN\solan2\editorial\sequences\q033.0\audio\shots\q033.0_s021.0_v001.wav
##Shot(code='q033.0_s022.0', id=22232) C:\QVISTEN\solan2\editorial\sequences\q033.0\audio\shots\q033.0_s022.0_v001.wav
##Shot(code='q033.0_s023.0', id=22233) C:\QVISTEN\solan2\editorial\sequences\q033.0\audio\shots\q033.0_s023.0_v001.wav
##Shot(code='q033.0_s024.0', id=22234) C:\QVISTEN\solan2\editorial\sequences\q033.0\audio\shots\q033.0_s024.0_v001.wav
##Shot(code='q036.0_s001.0', id=21749) C:\QVISTEN\solan2\editorial\sequences\q036.0\audio\shots\q036.0_s001.0_v001.wav
##Shot(code='q036.0_s002.0', id=21750) C:\QVISTEN\solan2\editorial\sequences\q036.0\audio\shots\q036.0_s002.0_v001.wav
##Shot(code='q036.0_s003.0', id=21751) C:\QVISTEN\solan2\editorial\sequences\q036.0\audio\shots\q036.0_s003.0_v001.wav
##Shot(code='q036.0_s004.0', id=21752) C:\QVISTEN\solan2\editorial\sequences\q036.0\audio\shots\q036.0_s004.0_v001.wav
##Shot(code='q036.0_s005.0', id=21753) C:\QVISTEN\solan2\editorial\sequences\q036.0\audio\shots\q036.0_s005.0_v001.wav
##Shot(code='q036.0_s006.0', id=21754) C:\QVISTEN\solan2\editorial\sequences\q036.0\audio\shots\q036.0_s006.0_v001.wav
##Shot(code='q036.0_s007.0', id=21755) C:\QVISTEN\solan2\editorial\sequences\q036.0\audio\shots\q036.0_s007.0_v001.wav
##Shot(code='q036.0_s008.0', id=21756) C:\QVISTEN\solan2\editorial\sequences\q036.0\audio\shots\q036.0_s008.0_v001.wav
##Shot(code='q036.0_s009.0', id=21757) C:\QVISTEN\solan2\editorial\sequences\q036.0\audio\shots\q036.0_s009.0_v001.wav
##Shot(code='q036.0_s010.0', id=21758) C:\QVISTEN\solan2\editorial\sequences\q036.0\audio\shots\q036.0_s010.0_v001.wav
##Shot(code='q036.0_s011.0', id=21759) C:\QVISTEN\solan2\editorial\sequences\q036.0\audio\shots\q036.0_s011.0_v001.wav
##Shot(code='q036.0_s012.0', id=21760) C:\QVISTEN\solan2\editorial\sequences\q036.0\audio\shots\q036.0_s012.0_v001.wav
##Shot(code='q036.0_s013.0', id=21761) C:\QVISTEN\solan2\editorial\sequences\q036.0\audio\shots\q036.0_s013.0_v001.wav
##Shot(code='q036.0_s014.0', id=21762) C:\QVISTEN\solan2\editorial\sequences\q036.0\audio\shots\q036.0_s014.0_v001.wav
##Shot(code='q036.0_s015.0', id=21763) C:\QVISTEN\solan2\editorial\sequences\q036.0\audio\shots\q036.0_s015.0_v001.wav
##Shot(code='q036.0_s016.0', id=21764) C:\QVISTEN\solan2\editorial\sequences\q036.0\audio\shots\q036.0_s016.0_v001.wav
##Shot(code='q036.0_s017.0', id=21765) C:\QVISTEN\solan2\editorial\sequences\q036.0\audio\shots\q036.0_s017.0_v001.wav
##Shot(code='q036.0_s018.0', id=21766) C:\QVISTEN\solan2\editorial\sequences\q036.0\audio\shots\q036.0_s018.0_v001.wav
##Shot(code='q036.0_s019.0', id=21767) C:\QVISTEN\solan2\editorial\sequences\q036.0\audio\shots\q036.0_s019.0_v001.wav
##Shot(code='q036.0_s020.0', id=21768) C:\QVISTEN\solan2\editorial\sequences\q036.0\audio\shots\q036.0_s020.0_v001.wav
##Shot(code='q036.0_s021.0', id=21769) C:\QVISTEN\solan2\editorial\sequences\q036.0\audio\shots\q036.0_s021.0_v001.wav
##Shot(code='q036.0_s022.0', id=21770) C:\QVISTEN\solan2\editorial\sequences\q036.0\audio\shots\q036.0_s022.0_v001.wav
##Shot(code='q036.0_s023.0', id=21771) C:\QVISTEN\solan2\editorial\sequences\q036.0\audio\shots\q036.0_s023.0_v001.wav
##Shot(code='q036.0_s024.0', id=21772) C:\QVISTEN\solan2\editorial\sequences\q036.0\audio\shots\q036.0_s024.0_v001.wav
##Shot(code='q036.0_s025.0', id=21773) C:\QVISTEN\solan2\editorial\sequences\q036.0\audio\shots\q036.0_s025.0_v001.wav
##Shot(code='q036.0_s026.0', id=21774) C:\QVISTEN\solan2\editorial\sequences\q036.0\audio\shots\q036.0_s026.0_v001.wav
##Shot(code='q036.0_s027.0', id=21775) C:\QVISTEN\solan2\editorial\sequences\q036.0\audio\shots\q036.0_s027.0_v001.wav
##Shot(code='q036.0_s028.0', id=21776) C:\QVISTEN\solan2\editorial\sequences\q036.0\audio\shots\q036.0_s028.0_v001.wav
##Shot(code='q036.0_s029.0', id=21777) C:\QVISTEN\solan2\editorial\sequences\q036.0\audio\shots\q036.0_s029.0_v001.wav
##Shot(code='q036.0_s030.0', id=21778) C:\QVISTEN\solan2\editorial\sequences\q036.0\audio\shots\q036.0_s030.0_v001.wav
##Shot(code='q036.0_s031.0', id=21779) C:\QVISTEN\solan2\editorial\sequences\q036.0\audio\shots\q036.0_s031.0_v001.wav
##Shot(code='q036.0_s032.0', id=21780) C:\QVISTEN\solan2\editorial\sequences\q036.0\audio\shots\q036.0_s032.0_v001.wav
##Shot(code='q036.0_s033.0', id=21781) C:\QVISTEN\solan2\editorial\sequences\q036.0\audio\shots\q036.0_s033.0_v001.wav
##Shot(code='q036.0_s034.0', id=21782) C:\QVISTEN\solan2\editorial\sequences\q036.0\audio\shots\q036.0_s034.0_v001.wav
##Shot(code='q036.0_s035.0', id=21783) C:\QVISTEN\solan2\editorial\sequences\q036.0\audio\shots\q036.0_s035.0_v001.wav
##Shot(code='q036.0_s036.0', id=21784) C:\QVISTEN\solan2\editorial\sequences\q036.0\audio\shots\q036.0_s036.0_v001.wav
##Shot(code='q036.0_s037.0', id=21785) C:\QVISTEN\solan2\editorial\sequences\q036.0\audio\shots\q036.0_s037.0_v001.wav
##Shot(code='q036.0_s038.0', id=21786) C:\QVISTEN\solan2\editorial\sequences\q036.0\audio\shots\q036.0_s038.0_v001.wav
##Shot(code='q036.0_s039.0', id=21787) C:\QVISTEN\solan2\editorial\sequences\q036.0\audio\shots\q036.0_s039.0_v001.wav
##Shot(code='q063.0_s001.0', id=21788) C:\QVISTEN\solan2\editorial\sequences\q063.0\audio\shots\q063.0_s001.0_v001.wav
##Shot(code='q063.0_s002.0', id=21789) C:\QVISTEN\solan2\editorial\sequences\q063.0\audio\shots\q063.0_s002.0_v001.wav
##Shot(code='q063.0_s003.0', id=21790) C:\QVISTEN\solan2\editorial\sequences\q063.0\audio\shots\q063.0_s003.0_v001.wav
##Shot(code='q064.0_s001.0', id=22243) C:\QVISTEN\solan2\editorial\sequences\q064.0\audio\shots\q064.0_s001.0_v001.wav
##Shot(code='q064.0_s002.0', id=22244) C:\QVISTEN\solan2\editorial\sequences\q064.0\audio\shots\q064.0_s002.0_v001.wav
##Shot(code='q064.0_s003.0', id=22245) C:\QVISTEN\solan2\editorial\sequences\q064.0\audio\shots\q064.0_s003.0_v001.wav
##Shot(code='q064.0_s004.0', id=22246) C:\QVISTEN\solan2\editorial\sequences\q064.0\audio\shots\q064.0_s004.0_v001.wav
##Shot(code='q064.0_s005.0', id=22247) C:\QVISTEN\solan2\editorial\sequences\q064.0\audio\shots\q064.0_s005.0_v001.wav
##Shot(code='q064.0_s006.0', id=22248) C:\QVISTEN\solan2\editorial\sequences\q064.0\audio\shots\q064.0_s006.0_v001.wav
##Shot(code='q064.0_s007.0', id=22249) C:\QVISTEN\solan2\editorial\sequences\q064.0\audio\shots\q064.0_s007.0_v001.wav
##Shot(code='q064.0_s008.0', id=22250) C:\QVISTEN\solan2\editorial\sequences\q064.0\audio\shots\q064.0_s008.0_v001.wav
##Shot(code='q064.0_s009.0', id=22251) C:\QVISTEN\solan2\editorial\sequences\q064.0\audio\shots\q064.0_s009.0_v001.wav
##Shot(code='q064.0_s010.0', id=22252) C:\QVISTEN\solan2\editorial\sequences\q064.0\audio\shots\q064.0_s010.0_v001.wav
##Shot(code='q064.0_s011.0', id=22253) C:\QVISTEN\solan2\editorial\sequences\q064.0\audio\shots\q064.0_s011.0_v001.wav
##Shot(code='q064.0_s012.0', id=22254) C:\QVISTEN\solan2\editorial\sequences\q064.0\audio\shots\q064.0_s012.0_v001.wav
##Shot(code='q064.0_s013.0', id=22255) C:\QVISTEN\solan2\editorial\sequences\q064.0\audio\shots\q064.0_s013.0_v001.wav
##Shot(code='q064.0_s014.0', id=22256) C:\QVISTEN\solan2\editorial\sequences\q064.0\audio\shots\q064.0_s014.0_v001.wav
##Shot(code='q064.0_s015.0', id=22257) C:\QVISTEN\solan2\editorial\sequences\q064.0\audio\shots\q064.0_s015.0_v001.wav
##Shot(code='q064.0_s016.0', id=22258) C:\QVISTEN\solan2\editorial\sequences\q064.0\audio\shots\q064.0_s016.0_v001.wav
##Shot(code='q064.0_s017.0', id=22259) C:\QVISTEN\solan2\editorial\sequences\q064.0\audio\shots\q064.0_s017.0_v001.wav
##Shot(code='q111.0_s001.0', id=21797) C:\QVISTEN\solan2\editorial\sequences\q111.0\audio\shots\q111.0_s001.0_v001.wav
##Shot(code='q111.0_s002.0', id=21798) C:\QVISTEN\solan2\editorial\sequences\q111.0\audio\shots\q111.0_s002.0_v001.wav
##Shot(code='q111.0_s003.0', id=21799) C:\QVISTEN\solan2\editorial\sequences\q111.0\audio\shots\q111.0_s003.0_v001.wav
##Shot(code='q111.0_s004.0', id=21800) C:\QVISTEN\solan2\editorial\sequences\q111.0\audio\shots\q111.0_s004.0_v001.wav
##"""
##
####
##### 2 11
