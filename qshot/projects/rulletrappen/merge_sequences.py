import time
from qshot import Path
from socket import gethostname
ROOT = 'N:/rulletrappen/editorial'
SEQUENCES = 'N:/rulletrappen/editorial/sequences'
CONVERT = 'N:/rulletrappen/editorial/sequences/convert'
OUTPUT = Path('N:/rulletrappen/editorial/rulletrappen_anim_%s.mov' % gethostname()).append_date(now=True, format='%Y-%m-%d__%H.%M')

def merge_sequences():
	tempfiles = Path(CONVERT).files(['*.mov','*.wav','*.mp4'])
	for f in tempfiles:
		f.remove()

	COMMAND = ('''"{CONVERT}/ffmpeg.exe" -i "{SEQUENCES}/q001.0/q001.0_anim.mov" -c copy -bsf:v h264_mp4toannexb -f mpegts "{CONVERT}/temp1.mp4"
	"{CONVERT}/ffmpeg.exe" -i "{SEQUENCES}/q002.0/q002.0_anim.mov" -c copy -bsf:v h264_mp4toannexb -f mpegts "{CONVERT}/temp2.mp4"
	"{CONVERT}/ffmpeg.exe" -i "{SEQUENCES}/q003.0/q003.0_anim.mov" -c copy -bsf:v h264_mp4toannexb -f mpegts "{CONVERT}/temp3.mp4"
	"{CONVERT}/ffmpeg.exe" -i "{SEQUENCES}/q004.0/q004.0_anim.mov" -c copy -bsf:v h264_mp4toannexb -f mpegts "{CONVERT}/temp4.mp4"
	"{CONVERT}/ffmpeg.exe" -i "{SEQUENCES}/q005.0/q005.0_anim.mov" -c copy -bsf:v h264_mp4toannexb -f mpegts "{CONVERT}/temp5.mp4"
	"{CONVERT}/ffmpeg.exe" -i "{SEQUENCES}/q006.0/q006.0_anim.mov" -c copy -bsf:v h264_mp4toannexb -f mpegts "{CONVERT}/temp6.mp4"
	"{CONVERT}/ffmpeg.exe" -i "concat:{CONVERT}/temp1.mp4|{CONVERT}/temp2.mp4|{CONVERT}/temp3.mp4|{CONVERT}/temp4.mp4|{CONVERT}/temp5.mp4|{CONVERT}/temp6.mp4" -c copy -bsf:a aac_adtstoasc {CONVERT}/temp_joined.mov


	"{CONVERT}/ffmpeg.exe" -i "{SEQUENCES}/q001.0/q001.0_anim.mov" -vn -acodec copy {CONVERT}/temp1.wav
	"{CONVERT}/ffmpeg.exe" -i "{SEQUENCES}/q002.0/q002.0_anim.mov" -vn -acodec copy {CONVERT}/temp2.wav
	"{CONVERT}/ffmpeg.exe" -i "{SEQUENCES}/q003.0/q003.0_anim.mov" -vn -acodec copy {CONVERT}/temp3.wav
	"{CONVERT}/ffmpeg.exe" -i "{SEQUENCES}/q004.0/q004.0_anim.mov" -vn -acodec copy {CONVERT}/temp4.wav
	"{CONVERT}/ffmpeg.exe" -i "{SEQUENCES}/q005.0/q005.0_anim.mov" -vn -acodec copy {CONVERT}/temp5.wav
	"{CONVERT}/ffmpeg.exe" -i "{SEQUENCES}/q006.0/q006.0_anim.mov" -vn -acodec copy {CONVERT}/temp6.wav
	{CONVERT}/sox.exe  {CONVERT}/temp1.wav {CONVERT}/temp2.wav {CONVERT}/temp3.wav {CONVERT}/temp4.wav {CONVERT}/temp5.wav {CONVERT}/temp6.wav {CONVERT}/temp_joined_audio.wav

	{CONVERT}/ffmpeg -i {CONVERT}/temp_joined.mov -i {CONVERT}/temp_joined_audio.wav -c:v copy -c:a aac -strict experimental -map 0:v:0 -map 1:a:0 {OUTPUT}
	START {ROOT}''')
	COMMAND = COMMAND.format(**globals())

	bat = Path().tempfile(suffix='.bat').write(COMMAND)
	bat.startfile()
	time.sleep(2)
	OUTPUT.parent.startfile()
