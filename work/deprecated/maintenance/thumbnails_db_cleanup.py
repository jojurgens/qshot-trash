##import time, datetime
##from qshot import Path
##from qshot.api.db import execute
##from qshot.sql.model import Version, Thumbnail
##import qshot.sql.events
##qshot.sql.events.NO_EVENTS2 = True
##
##LIMIT = 1000
##versions = Version.find(Version.projectname=='big_buck_bunny')
##
##for i, v in enumerate(versions):
##    t = v.thumbnail
##    if t:
##        t_dir =
##        TMB = Thumbnail(
##                         code = '%s/Version/%s-' % (v.project.id, v.id,v.code),
##                         entity_type = 'Version',
##                         projectname = v.project.code,
##                         project_id  = v.project.id,
##                         entity_code = v.code,
##                         entity_id   = v.id,
##                         shot_id     = v.shot_id,
##                         missing     = t.get('MISSING',False),
##                         t_path      = t.get('thumbnail_path',''),
##                         t_sizes     = str(t.get('thumbnail_sizes','')),
##                         t_sourceframe = t.get('thumbnail_sourceframe',''),
##                         t_date      = None,
##                         t_exists    = None,
##                         t_error     = None,
##                         ext         = t.get('ext',''),
##                         f_path      = t.get('filmstrip_path',''),
##                         f_frames    = t.get('filmstrip_frames',''),
##                         f_gapsize   = t.get('filmstrip_gapsize',''),
##                         f_sizes     = str(t.get('filmstrip_sizes','')),
##                         f_date      = None,
##                         f_exists    = None,
##                         f_error     = t.get('filmstrip_error',None),
##                         source      = t.get('source',''),
##                         source_date = None,
##                         source_in   = t.get('source_in'),
##                         source_out  = t.get('source_out'),
##                         #step        = t.get('xxx',''),
##                         #location    = t.get('xxx',''),
##                         time_convert= t.get('time_convert'))
##
####        if TMB.t_path:
####            files = Path(TMB.t_path).parent.files(['*jpg','*jpeg','*png'])
####            filmstrip = any(['filmstrip' in f for f in files])
####            if not filmstrip:
####                TMB.f_path, f_exists, f_date = '', False, None
####                TMB.f_exists = False
####            else:
####                TMB.f_date = filmstrip[0].modified().datetime
####            thumbnails = [f for f in files if 'filmstrip' not in f]
####            if not thumbnails:
####                TMB.t_path = ''
####                TMB.t_sizes = ''
####                TMB.t_date = None
####                TMB.t_exists = False
####            else:
####                sizes = sorted(map(int, [f.stem.split('_')[-1] for f in files]))
####                TMB.t_sizes = ','.join(map(str,sizes))
####                TMB.t_date = files[0].modified().datetime
##
##
##
##
##        TMB.add_to_session()
##        v.thumb = TMB
##        #v.thumbdata = 't:%s/f:%s' % ((t_sizes or 0), (f_sizes or 0))
##        v.thm = TMB
##
##        if 'storage2' in TMB.t_path\
##           or 'storage2' in TMB.f_path:
##            v.thm = 2
##            TMB.location = 2
##        else:
##            v.thm = 1
##            TMB.location = 1
##    if i % 100 == 0:
##        print 'commit %i/%i' % (i, len(versions))
##        Version.commit()
##    Version.commit()
##
##
##
##
##
##
##"""
##MISSING,
##15208         created_at,ext,                filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,              source,source_in,source_out,     thumbnail_path,thumbnail_sizes,thumbnail_sourceframe
## 7297         created_at,ext,                filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,moved,shot_id,source,source_in,source_out,step,thumbnail_path,thumbnail_sizes,thumbnail_sourceframe,time_convert,version_id
## 6522         created_at,ext,                filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,moved,        source,source_in,source_out,     thumbnail_path,thumbnail_sizes,thumbnail_sourceframe
## 3323         created_at,ext,                filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,moved,shot_id,source,source_in,source_out,step,thumbnail_path,thumbnail_sizes,thumbnail_sourceframe,version_id
## 1689         created_at,ext,filmstrip_error,filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,moved,        source,source_in,source_out,     thumbnail_path,thumbnail_sizes,thumbnail_sourceframe
##  441         created_at,ext,                filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,      shot_id,source,source_in,source_out,step,thumbnail_path,thumbnail_sizes,thumbnail_sourceframe,version_id
##  302 MISSING,created_at,ext,filmstrip_error,filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,              source,source_in,source_out,     thumbnail_path,thumbnail_sizes,thumbnail_sourceframe
##   47 MISSING,created_at,ext,                filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,moved,        source,source_in,source_out,     thumbnail_path,thumbnail_sizes,thumbnail_sourceframe
##   34         created_at,ext,                                                                                  moved,        source,source_in,source_out,     thumbnail_path,thumbnail_sizes,thumbnail_sourceframe
##   31 MISSING,created_at,ext,filmstrip_error,filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,      shot_id,source,source_in,source_out,step,thumbnail_path,thumbnail_sizes,thumbnail_sourceframe,version_id
##   25 MISSING,created_at,ext,filmstrip_error,filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,      shot_id,source,source_in,source_out,step,thumbnail_path,thumbnail_sizes,thumbnail_sourceframe,time_convert,version_id
##   19 MISSING,created_at,ext,                filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,      shot_id,source,source_in,source_out,step,thumbnail_path,thumbnail_sizes,thumbnail_sourceframe,version_id
##   18         created_at,ext,                filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,      shot_id,source,source_in,source_out,step,thumbnail_path,thumbnail_sizes,thumbnail_sourceframe,time_convert,version_id
##   13 MISSING,created_at,ext,                filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,              source,source_in,source_out,     thumbnail_path,thumbnail_sizes,thumbnail_sourceframe
##    4 created_at,ext,filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,moved,shot_id,source,source_in,source_out,step,thumbnail_error,thumbnail_path,thumbnail_sizes,thumbnail_sourceframe,time_convert,version_id
##    2 created_at,ext,filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,moved,movie,shot_id,source,source_in,source_out,step,thumbnail_path,thumbnail_sizes,thumbnail_sourceframe,version_id
##    1 created_at,ext,filmstrip_frames,filmstrip_gapsize,filmstrip_path,filmstrip_sizes,shot_id,source,source_in,source_out,step,thumbnail_error,thumbnail_path,thumbnail_sizes,thumbnail_sourceframe,time_convert,version_id
##"""
##
##
##"""
### figure out what keys are used
####tm = time.time()
####versions = execute('SELECT id, _thumbnail from Version')
####print 'Found %i versions in %s sec' % (len(versions), round(time.time()-tm, 3))
####tm = time.time()
####ERRORS = []
####HAPPY = []
####COLS = {}
####for v in versions:
####    if v['_thumbnail']:
####        try:
####            v['thumbnail'] = eval(v['_thumbnail'])
####            HAPPY.append(v)
####            key = ','.join(sorted(v['thumbnail'].keys()))
####            COLS.setdefault(key, [])
####            COLS[key].append(v)
####        except:
####            ERRORS.append(v)
####
####print 'Evalled in %s sec' % round(time.time()-tm, 3)
####print len(ERRORS),'errors'
####print len(HAPPY),'happy'
####
####count_cols = dict((len(cols), key) for key,cols in COLS.items())
####counts = sorted(count_cols.keys())
####counts.reverse()
####for count in counts:
####    print str(count).rjust(10), count_cols[count]
##"""