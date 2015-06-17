import time, datetime
from qshot import Path
from qshot.api.db import execute
from qshot.sql.model import Version, Thumbnail
import qshot.sql.events
qshot.sql.events.NO_EVENTS2 = True

versions = Version.find()

for i, v in enumerate(versions):
    t = v.thumbnail
    if t:
        thumbrecord = Thumbnail(
                         entity_type = 'Version',
                         projectname = v.project.code,
                         project_id  = v.project.id,
                         entity_code = v.code,
                         entity_id   = v.id,
                         missing     = t.get('MISSING',False),
                         t_sizes     = t.get('thumbnail_sizes',''),
                         t_sourceframe = t.get('thumbnail_sourceframe',''),
                         t_date      = None,
                         t_exists    = None,
                         t_error     = None,
                         ext         = t.get('ext',''),
                         f_path      = t.get('filmstrip_path',''),
                         f_frames    = t.get('filmstrip_frames',''),
                         f_gapsize   = t.get('filmstrip_gapsize',''),
                         f_sizes     = t.get('filmstrip_sizes',''),
                         f_date      = None,
                         f_exists    = None,
                         f_error     = t.get('filmstrip_error',None),
                         source      = t.get('source',''),
                         source_date = None,
                         source_in   = t.get('xxx',''),
                         source_out  = t.get('xxx',''),
                         step        = t.get('xxx',''),
                         location    = t.get('xxx',''),
                         time_convert= t.get('xxx',''))
        thumbrecord.add_to_session()

        print thumbdata['created_at']



"""
MISSING,

15208         created_at,ext,                filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,              source,source_in,source_out,     thumbnail_path,thumbnail_sizes,thumbnail_sourceframe
 7297         created_at,ext,                filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,moved,shot_id,source,source_in,source_out,step,thumbnail_path,thumbnail_sizes,thumbnail_sourceframe,time_convert,version_id
 6522         created_at,ext,                filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,moved,        source,source_in,source_out,     thumbnail_path,thumbnail_sizes,thumbnail_sourceframe
 3323         created_at,ext,                filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,moved,shot_id,source,source_in,source_out,step,thumbnail_path,thumbnail_sizes,thumbnail_sourceframe,version_id
 1689         created_at,ext,filmstrip_error,filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,moved,        source,source_in,source_out,     thumbnail_path,thumbnail_sizes,thumbnail_sourceframe
  441         created_at,ext,                filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,      shot_id,source,source_in,source_out,step,thumbnail_path,thumbnail_sizes,thumbnail_sourceframe,version_id
  302 MISSING,created_at,ext,filmstrip_error,filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,              source,source_in,source_out,     thumbnail_path,thumbnail_sizes,thumbnail_sourceframe
   47 MISSING,created_at,ext,                filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,moved,        source,source_in,source_out,     thumbnail_path,thumbnail_sizes,thumbnail_sourceframe
   34         created_at,ext,                                                                                  moved,        source,source_in,source_out,     thumbnail_path,thumbnail_sizes,thumbnail_sourceframe
   31 MISSING,created_at,ext,filmstrip_error,filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,      shot_id,source,source_in,source_out,step,thumbnail_path,thumbnail_sizes,thumbnail_sourceframe,version_id
   25 MISSING,created_at,ext,filmstrip_error,filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,      shot_id,source,source_in,source_out,step,thumbnail_path,thumbnail_sizes,thumbnail_sourceframe,time_convert,version_id
   19 MISSING,created_at,ext,                filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,      shot_id,source,source_in,source_out,step,thumbnail_path,thumbnail_sizes,thumbnail_sourceframe,version_id
   18         created_at,ext,                filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,      shot_id,source,source_in,source_out,step,thumbnail_path,thumbnail_sizes,thumbnail_sourceframe,time_convert,version_id
   13 MISSING,created_at,ext,                filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,              source,source_in,source_out,     thumbnail_path,thumbnail_sizes,thumbnail_sourceframe
    4 created_at,ext,filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,moved,shot_id,source,source_in,source_out,step,thumbnail_error,thumbnail_path,thumbnail_sizes,thumbnail_sourceframe,time_convert,version_id
    2 created_at,ext,filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,moved,movie,shot_id,source,source_in,source_out,step,thumbnail_path,thumbnail_sizes,thumbnail_sourceframe,version_id
    1 created_at,ext,filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,shot_id,source,source_in,source_out,step,thumbnail_error,thumbnail_path,thumbnail_sizes,thumbnail_sourceframe,time_convert,version_id
"""


"""
# figure out what keys are used
##tm = time.time()
##versions = execute('SELECT id, _thumbnail from Version')
##print 'Found %i versions in %s sec' % (len(versions), round(time.time()-tm, 3))
##tm = time.time()
##ERRORS = []
##HAPPY = []
##COLS = {}
##for v in versions:
##    if v['_thumbnail']:
##        try:
##            v['thumbnail'] = eval(v['_thumbnail'])
##            HAPPY.append(v)
##            key = ','.join(sorted(v['thumbnail'].keys()))
##            COLS.setdefault(key, [])
##            COLS[key].append(v)
##        except:
##            ERRORS.append(v)
##
##print 'Evalled in %s sec' % round(time.time()-tm, 3)
##print len(ERRORS),'errors'
##print len(HAPPY),'happy'
##
##count_cols = dict((len(cols), key) for key,cols in COLS.items())
##counts = sorted(count_cols.keys())
##counts.reverse()
##for count in counts:
##    print str(count).rjust(10), count_cols[count]
"""