from __future__ import print_function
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
import qshot.thumbnail.modify_thumbnail as modify_thumbnail
from qshot.sql.model import Version
from qshot import Path
LOG = Path(r'S:\pipeline\qscripts\logs\maintenance\log.txt')\
    .append_date(now=True, format='%Y-%m-%d')


IGNORE = [46911, 46912, 46991, 46765, 47548, 40664, 40901, 40900, 40899,
          40280, 40897, 46066, 46087, 47456, 48666, 45434, 40501, 40741,
          40765, 40491, 40789, 45737, 48502]

def create_missing_filmstrips(projectname, check_exists=True):
	versions = api._fnd('Version',
	                    #[['projectname','is',projectname],
		                # ['status','is_not',['omt','purge', 'purged', 'moved']]],
	                    projectname=projectname)
##	                     _thumbnail=None)#, step='denoise'
##	versions = Version.find(Version.projectname==projectname,
##	                        Version.step=='denoise',
##	                        Version.code.like('q011.0%'))
	missing_filmstrips = []
	missing_thumbnails = []
	for v in versions.records:
		match_length = True
		if v.length == 1: # huh, not thumbnail?
			continue
		if v.id in (40536,40732, 40539, 43710,40532):
			continue
		thumb = v.thumbnail
		if thumb:
			if 'source_in' not in thumb:
				print('no source', v)
				continue
			elif thumb['source_in'] != v.source_in or thumb['source_out'] != v.source_out:
				print('fuckboing', v, (thumb['source_in'], thumb['source_out']),  (v.source_in, v.source_out))
				match_length = False

			if v.length > 1 or match_length is False:
				filmstrip = thumb['filmstrip_path']
				if filmstrip:
					if '%' not in filmstrip:
						filmstrip # breakpoint
					else:
						filmstrip = Path(filmstrip % 320)
					if not match_length or (check_exists and not filmstrip.exists()):
						missing_filmstrips.append(v)
						print(v, filmstrip)
				else:
					missing_filmstrips.append(v)

			if v not in missing_filmstrips: #
				thumb_path = thumb['thumbnail_path']
				if thumb_path:
					if '%' in thumb_path:
						thumb_path = Path(thumb_path % thumb['thumbnail_sizes'][0])
					if check_exists and not thumb_path.exists():
						missing_thumbnails.append(v)
						#print v, thumb_path
				else:
					missing_thumbnails.append(v)
		else:
			missing_filmstrips.append(v)
			missing_thumbnails.append(v)

	print('DO %i thumbnails' % len(missing_filmstrips))
	prent = ['%s - %s' % (v.newest, v.code) for v in missing_filmstrips]
	print('\n'.join(sorted(prent)))
	print('DOING %i thumbnails' % len(missing_filmstrips))
	print('-'*80)
	missing_both = []
	all_missing = set(missing_filmstrips + missing_thumbnails)
	for v in all_missing:
		if v in missing_filmstrips and v in missing_thumbnails:
			missing_both.append(v)
			missing_filmstrips.pop(missing_filmstrips.index(v))
			missing_thumbnails.pop(missing_thumbnails.index(v))

	if missing_both:
		modify_thumbnail.refresh_thumbnails2('Version', missing_both,
		                                      refresh_thumbnail=True,
		                                      refresh_filmstrip=True)

	if missing_filmstrips:
		modify_thumbnail.refresh_thumbnails2('Version', missing_filmstrips,
		                                      refresh_thumbnail=False,
		                                      refresh_filmstrip=True)
	if missing_thumbnails:
		modify_thumbnail.refresh_thumbnails2('Version', missing_thumbnails,
		                                      refresh_thumbnail=True,
		                                      refresh_filmstrip=False)
	return missing_thumbnails, missing_filmstrips


# knutsen 55
def main(projectname):
	tm = time.time()
	now = dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
	LOG.write('\n%s - create_missing_filmstrips %s'  % (now, projectname), append=True)
	create_missing_filmstrips(projectname)
	LOG.write(' - %s' % round(time.time()-tm, 3), append=True)

	import qshot.thumbnail
	ERRORS = qshot.thumbnail._ERRORS
	ERRORS

if __name__=='__main__':
	import time
	while 1:
		tm = time.time()
		if len(sys.argv)>1:
			main(sys.argv[1])
		else:
			main('kutoppen')
			main('solan3')
		time.sleep(900)
	print(round(time.time()-tm, 3))



