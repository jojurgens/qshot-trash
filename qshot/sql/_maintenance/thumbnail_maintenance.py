# ------------------------------------------------------------------------------
# set sys.path
import datetime as dt
import time
import os,sys,imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------


from qshot import Path
from qshot.api.find import fancyfind
import qshot.api.thumbnail2 as api_thumbnail
from qshot import Path
LOG = Path(r'S:\pipeline\qscripts\logs\maintenance\log.txt')\
    .append_date(now=True, format='%Y-%m-%d')

def create_missing_filmstrips(projectname):
	versions = fancyfind('Version', projectname=projectname, seqname='q002.5')
	missing_filmstrips = []
	missing_thumbnails = []
	for v in versions.records:
		thumb = v.thumbnail
		if thumb:
			filmstrip = thumb['filmstrip_path']
			if filmstrip:
				if '%' not in filmstrip:
					filmstrip
				else:
					filmstrip = Path(filmstrip % 320)
				if not filmstrip.exists():
					missing_filmstrips.append(v)
					print v, filmstrip
			else:

				missing_filmstrips.append(v)

			thumb_path = thumb['thumbnail_path']
			if thumb_path:
				if '%' in thumb_path:
					thumb_path = Path(thumb_path % thumb['thumbnail_sizes'][0])
				if not thumb_path.exists() and v not in missing_filmstrips:
					missing_filmstrips.append(v)
					print v, thumb_path
			elif v not in missing_filmstrips:
				missing_filmstrips.append(v)



	#api_thumbnail.refresh_thumbnails2('Version', missing_filmstrips,
	#	                              refresh_thumbnail=False)
	api_thumbnail.refresh_thumbnails2('Version', missing_filmstrips,
		                              refresh_thumbnail=True,
		                              refresh_filmstrip=True)

def main(projectname):
	tm = time.time()
	now = dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
	LOG.write('\n%s - create_missing_filmstrips %s'  % (now, projectname), append=True)
	create_missing_filmstrips(projectname)
	LOG.write(' - %s' % round(time.time()-tm, 3), append=True)

if __name__=='__main__':
	import time
	main(sys.argv[1])

