import sys
import convert_frame
from qshot import Path
if __name__=='__main__':
	frame_tpl = sys.argv[1]
	start = int(sys.arg[2])
	end = int(sys.arg[2])
	for i in range(1,214):
		frame = frame_tpl % i
		convert_frame.convert_frame(frame, False, True)
	Path(frame).parent.startfile()