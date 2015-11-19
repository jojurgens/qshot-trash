import os,sys
import time
import datetime as dt
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

from qshot import Path
import qshot.config
qshot.config.RAISE_ON_THUMBNAIL_FAIL = True
import qshot.api as api
import qshot.api.thumbnail2 as api_thumbnail
from qshot.sql.model import Version
from qshot import Path
LOG = Path(r'S:\pipeline\qscripts\logs\maintenance\log.txt')\
    .append_date(now=True, format='%Y-%m-%d')

def create_missing_filmstrips(projectname):
	versions = api.find('Version', projectname=projectname)
##	                     _thumbnail=None)#, step='denoise'
##	versions = Version.find(Version.projectname==projectname,
##	                        Version.step=='denoise',
##	                        Version.code.like('q011.0%'))
	missing_filmstrips = []
	missing_thumbnails = []
	for v in versions.records:
		if v.id in [20305L, 18377L, 20160L, 20450L, 12683L, 21568L, 21597L, 21598L, 27727L, 12578L,
		            12642L, 12643L, 22046L, 24301L, 19414L, 22423L, 23570L, 18725L, 12325L, 19105L, 19356L, 19411L, 24749L, 24763L,
		            26088L, 26089L, 26090L, 26091L, 26092L, 26093L, 26094L, 26099L, 26096L, 26097L,
		            24024L, 22050L, 21882L, 25972L, 26727L, 27046L, 26938L, 27741L, 27742L, 23308L,
		            23309L, 27348L, 27400L, 27786L, 26730L, 26668L, 26666L, 24306L, 24339L, 24375L, 26924L]:
			continue

		if v.length == 1:
			continue
		thumb = v.thumbnail
		if thumb:
			if v.length > 1:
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
				if not thumb_path.exists() and v not in missing_thumbnails:
					missing_thumbnails.append(v)
					#print v, thumb_path
			elif v not in missing_thumbnails:
				missing_thumbnails.append(v)
		else:
			missing_filmstrips.append(v)
			missing_thumbnails.append(v)

	print 'DO %i thumbnails' % len(missing_filmstrips)
	prent = ['%s - %s' % (v.newest, v.code) for v in missing_filmstrips]
	print '\n'.join(sorted(prent))
	print 'DOING %i thumbnails' % len(missing_filmstrips)
	print '-'*80
	if missing_filmstrips:
		api_thumbnail.refresh_thumbnails2('Version', missing_filmstrips,
			                              refresh_thumbnail=False,
			                              refresh_filmstrip=True)
	if missing_thumbnails:
		api_thumbnail.refresh_thumbnails2('Version', missing_thumbnails,
			                              refresh_thumbnail=True,
			                              refresh_filmstrip=False)
# knutsen 55
def main(projectname):
	tm = time.time()
	now = dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
	LOG.write('\n%s - create_missing_filmstrips %s'  % (now, projectname), append=True)
	create_missing_filmstrips(projectname)
	LOG.write(' - %s' % round(time.time()-tm, 3), append=True)

if __name__=='__main__':
	import time
	while 1:
		tm = time.time()
		if len(sys.argv)>1:
			main(sys.argv[1])
		else:
			main('solan2')
		#time.sleep(900)
	print round(time.time()-tm, 3)

