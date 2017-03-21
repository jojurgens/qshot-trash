import os,sys,imp

# ------------------------------------------------------------------------------
# set sys.path
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

from qshot import Path

def to_jpeg(FILE):
	source = Path(FILE).splitnum('%', join=True)
	dest   = source.splitext()[0] + '.jpeg'
	#print source
	#print dest
	#print

	command = ('"S:/pipeline/programfiles/rv/rv-win32-x86-3.12.20/bin/rvio.exe"'
		       ' "%s"'
		       ' -rthreads 6  -v'
		       ' -o "%s"') % (source, dest)
	print command
	import subprocess
	subprocess.Popen(command)

FILES = """N:/knerten4/footage/q066.0/shots/q066.0_s001.0/output_render/main-v013/q066.0_s001.0-main-v013-beauty.01001.exr
N:/knerten4/footage/q066.0/shots/q066.0_s001.0/output_render/main-v016/q066.0_s001.0-main-v016-beauty.01001.exr
N:/knerten4/footage/q066.0/shots/q066.0_s001.0/output_render/main-v017/q066.0_s001.0-main-v017-beauty.01001.exr
N:/knerten4/footage/q066.0/shots/q066.0_s001.0/output_render/main-v018/q066.0_s001.0-main-v018-beauty.01001.exr
N:/knerten4/footage/q066.0/shots/q066.0_s001.0/output_render/main-v019/q066.0_s001.0-main-v019-beauty.01001.exr
N:/knerten4/footage/q066.0/shots/q066.0_s002.0/output_render/main-v013/q066.0_s002.0-main-v013-beauty.01201.exr
N:/knerten4/footage/q066.0/shots/q066.0_s002.0/output_render/main-v016/q066.0_s002.0-main-v016-beauty.01201.exr
N:/knerten4/footage/q066.0/shots/q066.0_s002.0/output_render/main-v017/q066.0_s002.0-main-v017-beauty.01201.exr
N:/knerten4/footage/q066.0/shots/q066.0_s002.0/output_render/main-v018/q066.0_s002.0-main-v018-beauty.01201.exr
N:/knerten4/footage/q066.0/shots/q066.0_s002.0/output_render/main-v019/q066.0_s002.0-main-v019-beauty.01201.exr
N:/knerten4/footage/q066.0/shots/q066.0_s003.0/output_render/main-v013/q066.0_s003.0-main-v013-beauty.01501.exr
N:/knerten4/footage/q066.0/shots/q066.0_s003.0/output_render/main-v016/q066.0_s003.0-main-v016-beauty.01501.exr
N:/knerten4/footage/q066.0/shots/q066.0_s003.0/output_render/main-v017/q066.0_s003.0-main-v017-beauty.01501.exr
N:/knerten4/footage/q066.0/shots/q066.0_s003.0/output_render/main-v018/q066.0_s003.0-main-v018-beauty.01501.exr
N:/knerten4/footage/q066.0/shots/q066.0_s003.0/output_render/main-v019/q066.0_s003.0-main-v019-beauty.01501.exr
N:/knerten4/footage/q066.0/shots/q066.0_s004.0/output_render/main-v001/q066.0_s004.0-main-v001-beauty.01801.exr
N:/knerten4/footage/q066.0/shots/q066.0_s004.0/output_render/main-v006/q066.0_s004.0-main-v006-beauty.01801.exr
N:/knerten4/footage/q066.0/shots/q066.0_s004.0/output_render/main-v007/q066.0_s004.0-main-v007-beauty.01801.exr
N:/knerten4/footage/q066.0/shots/q066.0_s004.0/output_render/main-v008/q066.0_s004.0-main-v008-beauty.01801.exr
N:/knerten4/footage/q066.0/shots/q066.0_s004.0/output_render/main-v009/q066.0_s004.0-main-v009-beauty.01801.exr
N:/knerten4/footage/q066.0/shots/q066.0_s005.0/output_render/main-v001/q066.0_s005.0-main-v001-beauty.02001.exr
N:/knerten4/footage/q066.0/shots/q066.0_s005.0/output_render/main-v002/q066.0_s005.0-main-v002-beauty.02001.exr
N:/knerten4/footage/q066.0/shots/q066.0_s005.0/output_render/main-v006/q066.0_s005.0-main-v006-beauty.02001.exr
N:/knerten4/footage/q066.0/shots/q066.0_s005.0/output_render/main-v007/q066.0_s005.0-main-v007-beauty.02001.exr
N:/knerten4/footage/q066.0/shots/q066.0_s005.0/output_render/main-v008/q066.0_s005.0-main-v008-beauty.02001.exr
N:/knerten4/footage/q066.0/shots/q066.0_s005.0/output_render/main-v009/q066.0_s005.0-main-v009-beauty.02001.exr
N:/knerten4/footage/q066.0/shots/q066.0_s006.0/output_render/main-v001/q066.0_s006.0-main-v001-beauty.02201.exr
N:/knerten4/footage/q066.0/shots/q066.0_s006.0/output_render/main-v006/q066.0_s006.0-main-v006-beauty.02201.exr
N:/knerten4/footage/q066.0/shots/q066.0_s006.0/output_render/main-v007/q066.0_s006.0-main-v007-beauty.02201.exr
N:/knerten4/footage/q066.0/shots/q066.0_s006.0/output_render/main-v008/q066.0_s006.0-main-v008-beauty.02201.exr
N:/knerten4/footage/q066.0/shots/q066.0_s006.0/output_render/main-v009/q066.0_s006.0-main-v009-beauty.02201.exr
N:/knerten4/footage/q066.0/shots/q066.0_s007.0/output_render/main-v001/q066.0_s007.0-main-v001-beauty.02401.exr
N:/knerten4/footage/q066.0/shots/q066.0_s007.0/output_render/main-v006/q066.0_s007.0-main-v006-beauty.02401.exr
N:/knerten4/footage/q066.0/shots/q066.0_s007.0/output_render/main-v007/q066.0_s007.0-main-v007-beauty.02401.exr
N:/knerten4/footage/q066.0/shots/q066.0_s007.0/output_render/main-v008/q066.0_s007.0-main-v008-beauty.02401.exr
N:/knerten4/footage/q066.0/shots/q066.0_s007.0/output_render/main-v009/q066.0_s007.0-main-v009-beauty.02401.exr
N:/knerten4/footage/q066.0/shots/q066.0_s008.0/output_render/main-v001/q066.0_s008.0-main-v001-beauty.02660.exr
N:/knerten4/footage/q066.0/shots/q066.0_s008.0/output_render/main-v002/q066.0_s008.0-main-v002-beauty.02660.exr
N:/knerten4/footage/q066.0/shots/q066.0_s008.0/output_render/main-v018/q066.0_s008.0-main-v018-beauty.02660.exr
N:/knerten4/footage/q066.0/shots/q066.0_s009.0/output_render/main-v001/q066.0_s009.0-main-v001-beauty.02877.exr
N:/knerten4/footage/q066.0/shots/q066.0_s009.0/output_render/main-v002/q066.0_s009.0-main-v002-beauty.02877.exr
N:/knerten4/footage/q066.0/shots/q066.0_s009.0/output_render/main-v018/q066.0_s009.0-main-v018-beauty.02877.exr
N:/knerten4/footage/q066.0/shots/q066.0_s010.0/output_render/main-v001/q066.0_s010.0-main-v001-beauty.03101.exr
N:/knerten4/footage/q066.0/shots/q066.0_s010.0/output_render/main-v002/q066.0_s010.0-main-v002-beauty.03101.exr
N:/knerten4/footage/q066.0/shots/q066.0_s010.0/output_render/main-v003/q066.0_s010.0-main-v003-beauty.03101.exr
N:/knerten4/footage/q066.0/shots/q066.0_s010.0/output_render/main-v018/q066.0_s010.0-main-v018-beauty.03101.exr
N:/knerten4/footage/q066.0/shots/q066.0_s011.0/output_render/main-v001/q066.0_s011.0-main-v001-beauty.03301.exr
N:/knerten4/footage/q066.0/shots/q066.0_s011.0/output_render/main-v002/q066.0_s011.0-main-v002-beauty.03301.exr
N:/knerten4/footage/q066.0/shots/q066.0_s011.0/output_render/main-v018/q066.0_s011.0-main-v018-beauty.03301.exr
N:/knerten4/footage/q066.0/shots/q066.0_s012.0/output_render/main-v001/q066.0_s012.0-main-v001-beauty.03501.exr
N:/knerten4/footage/q066.0/shots/q066.0_s012.0/output_render/main-v002/q066.0_s012.0-main-v002-beauty.03501.exr
N:/knerten4/footage/q066.0/shots/q066.0_s012.0/output_render/main-v018/q066.0_s012.0-main-v018-beauty.03501.exr
N:/knerten4/footage/q066.0/shots/q066.0_s013.0/output_render/main-v001/q066.0_s013.0-main-v001-beauty.03701.exr
N:/knerten4/footage/q066.0/shots/q066.0_s013.0/output_render/main-v002/q066.0_s013.0-main-v002-beauty.03701.exr
N:/knerten4/footage/q066.0/shots/q066.0_s013.0/output_render/main-v018/q066.0_s013.0-main-v018-beauty.03701.exr
N:/knerten4/footage/q066.0/shots/q066.0_s014.0/output_render/main-v001/q066.0_s014.0-main-v001-beauty.03901.exr
N:/knerten4/footage/q066.0/shots/q066.0_s014.0/output_render/main-v002/q066.0_s014.0-main-v002-beauty.03901.exr
N:/knerten4/footage/q066.0/shots/q066.0_s014.0/output_render/main-v003/q066.0_s014.0-main-v003-beauty.03901.exr
N:/knerten4/footage/q066.0/shots/q066.0_s015.0/output_render/main-v001/q066.0_s015.0-main-v001-beauty.04101.exr
N:/knerten4/footage/q066.0/shots/q066.0_s015.0/output_render/main-v002/q066.0_s015.0-main-v002-beauty.04101.exr
N:/knerten4/footage/q066.0/shots/q066.0_s015.0/output_render/main-v003/q066.0_s015.0-main-v003-beauty.04101.exr
N:/knerten4/footage/q066.0/shots/q066.0_s015.0/output_render/main-v004/q066.0_s015.0-main-v004-beauty.04101.exr
N:/knerten4/footage/q066.0/shots/q066.0_s016.0/output_render/main-v001/q066.0_s016.0-main-v001-beauty.04301.exr
N:/knerten4/footage/q066.0/shots/q066.0_s016.0/output_render/main-v002/q066.0_s016.0-main-v002-beauty.04301.exr
N:/knerten4/footage/q066.0/shots/q066.0_s016.0/output_render/main-v003/q066.0_s016.0-main-v003-beauty.04301.exr
N:/knerten4/footage/q066.0/shots/q066.0_s016.0/output_render/main-v004/q066.0_s016.0-main-v004-beauty.04301.exr
N:/knerten4/footage/q066.0/shots/q066.0_s017.0/output_render/main-v001/q066.0_s017.0-main-v001-beauty.04501.exr
N:/knerten4/footage/q066.0/shots/q066.0_s017.0/output_render/main-v002/q066.0_s017.0-main-v002-beauty.04501.exr
N:/knerten4/footage/q066.0/shots/q066.0_s017.0/output_render/main-v003/q066.0_s017.0-main-v003-beauty.04501.exr
N:/knerten4/footage/q066.0/shots/q066.0_s018.0/output_render/main-v001/q066.0_s018.0-main-v001-beauty.04901.exr
N:/knerten4/footage/q066.0/shots/q066.0_s018.0/output_render/main-v002/q066.0_s018.0-main-v002-beauty.04901.exr
N:/knerten4/footage/q066.0/shots/q066.0_s018.0/output_render/main-v003/q066.0_s018.0-main-v003-beauty.04901.exr
N:/knerten4/footage/q066.0/shots/q066.0_s019.0/output_render/main-v001/q066.0_s019.0-main-v001-beauty.05201.exr
N:/knerten4/footage/q066.0/shots/q066.0_s019.0/output_render/main-v002/q066.0_s019.0-main-v002-beauty.05201.exr
N:/knerten4/footage/q066.0/shots/q066.0_s019.0/output_render/main-v003/q066.0_s019.0-main-v003-beauty.05201.exr
N:/knerten4/footage/q066.0/shots/q066.0_s020.0/output_render/main-v001/q066.0_s020.0-main-v001-beauty.05501.exr
N:/knerten4/footage/q066.0/shots/q066.0_s020.0/output_render/main-v002/q066.0_s020.0-main-v002-beauty.05501.exr
N:/knerten4/footage/q066.0/shots/q066.0_s020.0/output_render/main-v003/q066.0_s020.0-main-v003-beauty.05501.exr
N:/knerten4/footage/q066.0/shots/q066.0_s020.0/output_render/main-v004/q066.0_s020.0-main-v004-beauty.05501.exr
N:/knerten4/footage/q066.0/shots/q066.0_s021.0/output_render/main-v001/q066.0_s021.0-main-v001-beauty.05901.exr
N:/knerten4/footage/q066.0/shots/q066.0_s021.0/output_render/main-v002/q066.0_s021.0-main-v002-beauty.05901.exr
N:/knerten4/footage/q066.0/shots/q066.0_s021.0/output_render/main-v003/q066.0_s021.0-main-v003-beauty.05901.exr
N:/knerten4/footage/q066.0/shots/q066.0_s021.0/output_render/main-v004/q066.0_s021.0-main-v004-beauty.05901.exr
N:/knerten4/footage/q066.0/shots/q066.0_s022.0/output_render/main-v001/q066.0_s022.0-main-v001-beauty.06201.exr
N:/knerten4/footage/q066.0/shots/q066.0_s022.0/output_render/main-v002/q066.0_s022.0-main-v002-beauty.06201.exr
N:/knerten4/footage/q066.0/shots/q066.0_s022.0/output_render/main-v003/q066.0_s022.0-main-v003-beauty.06201.exr
N:/knerten4/footage/q066.0/shots/q066.0_s022.0/output_render/main-v004/q066.0_s022.0-main-v004-beauty.06201.exr
N:/knerten4/footage/q066.0/shots/q066.0_s023.0/output_render/main-v001/q066.0_s023.0-main-v001-beauty.06501.exr
N:/knerten4/footage/q066.0/shots/q066.0_s023.0/output_render/main-v002/q066.0_s023.0-main-v002-beauty.06501.exr
N:/knerten4/footage/q066.0/shots/q066.0_s024.0/output_render/main-v001/q066.0_s024.0-main-v001-beauty.06901.exr
N:/knerten4/footage/q066.0/shots/q066.0_s024.0/output_render/main-v002/q066.0_s024.0-main-v002-beauty.06901.exr"""
for f in FILES.split('\n'):
	to_jpeg(f)