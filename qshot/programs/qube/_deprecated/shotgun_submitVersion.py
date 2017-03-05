#!/usr/bin/env python

# example usage:
# ./shotgun_submitVersion.py --shotgun_url https://myserver.shotgunstudio.com --shotgun_script qube --shotgun_key 0123456789abcdef0123456789abcdef01234567 --jobid 123

# ====================================
# VARIABLES - change these to match your Shotgun configuration
# ====================================
"""
These are the Version field names where the information will be stored.
For path information, this script will automatically determine the field type 
(currently supports text and url (File/Link) fields including local file linking).

Below is a description of the keys identifying data being submited with the valid
Shotgun field data types for each in []'s listed in recommended order:

    frames [text|url]: Path to frames (if available)
    movie [url|text]: Path to movie (if available) or uploaded movie (see sg_upload_movie)
    first_frame [number|text]: first frame number
    last_frame [number|text]: last frame number
    frame_count [number|text]: number of frames (may not be correct if rendering every n-th frame)
    frame_range [text]: frame range in the format "first frame-last_frame"
  * job_id [number|text]: associated Qube job id
  * avg_frame_time [number|float|text]: average render time per frame in seconds
  * total_render_time [number|float|text]: total render time for job in seconds

  * There aren't matching standard fields in Shotgun by default to store this info. If you'd like 
    to use them you may have to create new fields in Shotgun with the correct data type.



The standard default Shotgun fields for tracking this information are:
  sg_fields = {
      'frames':           'sg_path_to_frames',
      'movie':            'sg_path_to_movie',
      'first_frame':      'sg_first_frame',
      'last_frame':       'sg_last_frame',
      'frame_count':      'frame_count',
      'frame_range':      'frame_range',
      'job_id':            None,
      'avg_frame_time':    None,
      'total_render_time': None
      }

If you do not want to track a particular item, set its value to None.
All of these keys are REQUIRED. 
"""

sg_fields = {
    'frames':           'sg_path_to_frames',
    'movie':            'sg_path_to_movie',
    'first_frame':      'sg_first_frame',
    'last_frame':       'sg_last_frame',
    'frame_count':      'frame_count',
    'frame_range':      'frame_range',
    'job_id':           None,
    'avg_frame_time':   None,
    'total_render_time':None
    }

"""
if you are storing low-res movie paths, and are using a url (File/Link) field, you can
store the info as a local file link (default) or upload the movie to the Shotgun server.
This is ignored if the sg_fields['movie'] field is not a url field type.
"""
sg_upload_movie = False

# ====================================
# END VARIABLES 
# ====================================


# ====================================
# TODO & QA
# ====================================

import sys
import os
import pprint
import optparse
import re
import datetime
import logging
import shotgun_api3  # for Shotgun

# Determine qbdir (currently used for locating qb module and docs)
if os.environ.get('QBDIR', '') != '':  # if QBDIR exists and is not empty
    qbdir = os.environ['QBDIR'].strip()
else:
    # Determine QBDIR from platform defaults
    if sys.platform == 'darwin': # mac
        qbdir = '/Applications/pfx/qube'
    elif sys.platform[:5] == 'linux': # matches linux*
        qbdir = '/usr/local/pfx/qube'
    elif sys.platform[:3] == 'win':
        qbdir = 'c:/Program Files/pfx/qube'
    else:
        print ("ERROR: Unknown platform %s" % sys.platform)
        sys.exit(-1)
sys.path.append('%s/api/python' % qbdir)
import qb


# ====================================
# UTILITIES
# ====================================

# NOTE: From jobAgendaList.py in the QubeGUI
def extractStartEndFramesFromChunkedTaskName(taskname):
    """Extract the start and end frame number from a taskname that follows pattern ###-###"""
    matchObj = re.search('^\s*([-]?\d+)-([-]?\d+)', taskname)
    if matchObj != None:
        regrp = matchObj.groups()
        if len(regrp) == 2:
            return (int(regrp[0]), int(regrp[1]))
    # If here then failed
    raise ValueError, "Invalid task name.  Not in ###-### format.  Cannot derive start-end frame"


# NOTE: Derived from jobAgendaList.taskOutputPathsExternalViewer() in the QubeGUI
def extractStartEndFramesForJobTasks(tasks):
    frames = []
    for task in tasks:
        # Fill in extra parameters (if is a task as opposed to a subjob)
        if task.has_key('name'):  # subjobs have 'id', tasks have 'name'        
            # get the start and end frames (also check within chunked tasknames like 1-20, 21-40)
            try:
                frames.append(int(task.name())) # convert to int
            except ValueError:
                try:
                    frames.extend(extractStartEndFramesFromChunkedTaskName(task.name()))  # first task number
                except ValueError:
                    pass # skipping
    if len(frames) > 0:
        return (min(frames), max(frames))
    else:
        return (None, None)


# NOTE: Almost identical to the script in images_to_movie.py.  Consider consolidating.
def calcImagePathFromJobid(outputPaths, frameSyntax, idx=0):
    imagePath = ''
    moviePath = ''    
    if len(outputPaths) > 0:
        imagePath = outputPaths[idx]
        pad = 1
        # == Replace frame numbers with #
        # Assume /path/base.1234.jpg format, replace with #  %%(pad)id
        pathlen_orig = len(imagePath)
        imagePath = re.sub('\.\d+\.', '.%s.'%frameSyntax, imagePath)
        pathlen_new  = len(imagePath)
        if pathlen_orig != pathlen_new:
            pad = pathlen_orig - pathlen_new + len(frameSyntax)
        
        # AfterEffects
        # If reach [####] as output by AfterEffects replace with #
        # ALTERNATIVE: If problematic, scan for the jobtype and then do this check
        pathlen_orig = len(imagePath)
        imagePath = re.sub('\[#+\]', frameSyntax, imagePath)
        pathlen_new  = len(imagePath)
        if pathlen_orig != pathlen_new:
            pad = pathlen_orig - pathlen_new + len(frameSyntax)
        # If have universal paths with : separator, switch to / and skip the first item
        if len(imagePath) > 2 and imagePath[2] != ':' and ':' in imagePath:
            imagePath = '/'+'/'.join(imagePath.split(':')[1:])
        
        # Add pad string replacement
        imagePath = imagePath.replace('__PADDING__', str(pad))
        frameSyntax = frameSyntax.replace('__PADDING__', str(pad))
        
    return (imagePath, frameSyntax)


def getMovieFilePath(jobid):
    movieFilePath = ''
    jobinfo = qb.jobinfo(id=jobid)[0]
    jobStdout = qb.stdout('%s.0' % jobid)[0]['data']
    
    rgx = re.compile(jobinfo['package']['regex_outputPaths'])
    m = rgx.search(jobStdout)
    if m:
        movieFilePath = m.group(1)
        
    return movieFilePath


def testShotgunConfig(shotgunURL, shotgunScript, shotgunKey):
    '''Check the connection to Shotgun and validate the existance and data 
    types for fields used by this script'''
    valid_types = {
        'frames':['text','url'],
        'movie':['text','url'],
        'first_frame':['text','number'],
        'last_frame':['text','number'],
        'frame_count':['text','number'],
        'frame_range':['text'],
        'job_id':['text','number'],
        'avg_frame_time':['text','number','float'],
        'total_render_time':['text','number','float'],
        }
    
    def check_errors(errors):
        if len(errors) > 0:
            logging.debug("FAILED", extra=j)
            logging.debug("Some errors occurred", extra=j)
            for e in errors:
                logging.error("- %s", e, extra=j)
            return 1
        else:
            logging.debug("ok", extra=j)

    errors = []
    
    # Test connection to Shotgun and pull field info from Versions
    try:
        logging.debug("testing connection to Shotgun... ", extra=j)
        sg = shotgun_api3.Shotgun(shotgunURL, shotgunScript, shotgunKey)
        v = sg.schema_field_read('Version')
    except shotgun_api3.Fault, e:
        errors.append("Error connecting to Shotgun: (%s) Possible solution: Check your Script name and Application Key are correct" % e.faultString)
    except shotgun_api3.socket.gaierror, e:
        errors.append("Error connecting to Shotgun: (%s) Possible solution: Check that your Shotgun URL is correct" % e)
    except shotgun_api3.ProtocolError, e:
        errors.append("Error connecting to Shotgun: (%s) Possible solution: Sometimes this error is caused by using http instead of https or "\
                    "by issues with a proxy server" % e)
    if check_errors(errors):
        return -1

    # verify every specified field exists and is a valid data type
    logging.debug("checking Version fields... ", extra=j)
    for fn, fv in sg_fields.iteritems():
        if fv:
            if fv not in v:
                errors.append("sg_fields: the field specified for %s: '%s' doesn't exist on the Version entity" % (fn, fv))
            else:
               if v[fv]['data_type']['value'] not in valid_types[fn]:
                    errors.append("sg_fields: The data type '%s' is not valid for %s field '%s'. Valid types are: %s " \
                                    % (v[fv]['data_type']['value'], fn, fv, valid_types[fn]))
    
    if check_errors(errors):
        return -1
    else:
        logging.debug('Shotgun configuration looks good!', extra=j)
        return 0


# copied from qbCache.py
def calculateAvgFrameDurationValue(job):
    '''Calculate Average Frame Times from the Tasks or Subjobs
    Requirements: Retrieve qb.jobinfo(...,Agenda=True,Subjobs=True)
    '''
    # Use either Tasks or Subjobs if no tasks
    if job['todo'] > 0:   # Use Tasks
        itemField = 'agenda'
        tallyField = 'todotally'
    else: # Use Subjobs: No agenda items, so must just have subjobs
        itemField = 'subjobs'
        tallyField = 'cpustally'

    agenda = job[itemField]
    elapsedSeconds_avg = 0
    numCompleteTasks = job[tallyField]['complete']
    if numCompleteTasks > 0:
        for a in agenda:
            if a['status'] == 'complete':
                elapsedSeconds = a['timecomplete'] - a['timestart']
                elapsedSeconds_avg += elapsedSeconds
        elapsedSeconds_avg /= numCompleteTasks
        return datetime.timedelta(seconds=elapsedSeconds_avg)
    else:
        return datetime.timedelta.min


# copied from qbCache.py
def calculateETA(job, now=None):
    # Use either Tasks or Subjobs if no tasks
    if job['todo'] > 0:   # Use Tasks
        itemField = 'agenda'
        tallyField = job['todotally']
    else: # Use Subjobs: No agenda items, so must just have subjobs
        itemField = 'subjobs'
        tallyField = job['cpustally']

    if tallyField['complete'] > 0 and tallyField['running'] > 0: # has both complete items and is running
        avgFrame = job.get('avg', datetime.timedelta.min)
        if avgFrame == datetime.timedelta.min:
            return datetime.datetime.fromtimestamp(0)  # if avg frame not specified then return 0 
        if now==None:
            now = datetime.datetime.now()
        # Multiply pending by frame average
        eta  = avgFrame * tallyField['pending']
        eta += avgFrame * tallyField['running']
        # Reduce by running frames elapsed time (cap at avg frame time)
        agenda = job.get(itemField, [])
        for a in agenda:
            if a['status'] == 'running':
                runningDuration = now - datetime.datetime.fromtimestamp(a['timestart'])
                eta -= min(runningDuration,avgFrame)
        eta /= tallyField['running']
        return now+eta
    else:
        return datetime.datetime.fromtimestamp(0)  #datetime.timedelta(seconds=0) #'' #'inactive' (not running or pending)


def calculateTotalRenderTime(job):
    '''Calculate running time for job from timestart to timecomplete in seconds'''
    elapsed_secs = job['timecomplete'] - job['timestart']
    return datetime.timedelta(seconds=elapsed_secs)
 
def lookupShotgunEntities(sg, pkg, entities_preloaded):
    # we already have the entity hashes so just return those
    if entities_preloaded:
        logging.debug("Shotgun entity hashes stored in job", extra=j)
        sg_entities = {
            'user': pkg.get('shotgun_login_entity', None),
            'project': pkg.get('shotgun_project_entity', None),
            'entity': pkg.get('shotgun_shot_entity', None),
            'sg_task': pkg.get('shotgun_task_entity', None),
        }
        # stored entity hash values are all types as strings, Shotgun requires ints for ids 
        for k,v in sg_entities.iteritems():
            if v and 'id' in v:
                sg_entities[k]['id'] = int(v['id'])
    else:
    # we only have the names of things in Shotgun so we need to lookup the entity hashes from Shotgun
    # this is legacy code to handle this workflow for versions < v6.2.0. Later versions of Qube
    # should use the code above which is much cleaner.
        logging.warning("attempting to use name matching for entities which requires uniquely named entities. Qube v6.2 will support entity hashes", extra=j)
        sg_userName = jobinfo['user']
        sg_projectName = pkg.get('shotgun_project', '')
        sg_shotName = pkg.get('shotgun_shot', '')
        sg_taskName = pkg.get('shotgun_task', '')
	sg_task = None
        t = re.search('/\s*(\w*)\s*\(\w*\)$', sg_taskName)
        if t:
            sg_taskName = t.groups()[0]

        # perform the lookups
        sg_user = sg.find_one("HumanUser", [["login", "is", sg_userName]]) 
        sg_project = sg.find_one("Project", [["name", "is", sg_projectName]]) 
        # Shot/Asset: Try and lookup the selected Task. If we find more than one, don't link it since we're not sure it's right.
        if sg_shotName:
            sg_shot = sg.find("Shot", [["project", "is", sg_project], ["code", "is", sg_shotName]])
            if len(sg_shot) > 1:
                logging.warning("More than one Shot found named '%s' in Project '%s'. Will not link Version to the Shot since we don't "\
                                "know which one it is.", sg_shotName, sg_projectName, extra=j)
            elif len(sg_shot) == 0:
                sg_shot = sg.find("Asset", [["project", "is", sg_project], ["code", "is", sg_shotName]])
                if len(sg_shot) > 1:
                    logging.warning("More than one Asset found named '%s' in Project '%s'. Will not link Version to the Asset since we don't "\
                                    "know which one it is.", sg_shotName, sg_projectName, extra=j)
            if len(sg_shot) == 1:
                sg_shot = sg_shot[0]
            else:
                sg_shot = None
        # Task: Try and lookup the selected Task. If we find more than one, don't link it since we're not sure it's right.
        if sg_taskName:
            filters = [["task_assignees", "is", sg_user], ["content", "is", sg_taskName]]
            if sg_shot:
                filters.append(['entity', 'is', sg_shot])
            sg_task = sg.find("Task", filters, ['step'])
            if len(sg_task) > 1:
                logging.warning("More than one Task found named '%s' for %s %s. Will not link Task to Version since we don't "\
                                "know which one it is.", sg_taskName, sg_shot['type'], sg_shotName, extra=j)
                sg_task = None
            elif sg_task:
                sg_task = sg_task[0]
            else:
                sg_task = None

        sg_entities = {
            'user': sg_user,
            'project': sg_project,
            'entity': sg_shot,
            'sg_task': sg_task,
        }
    
    return sg_entities

    
    
# ====================================
# MAIN FUNCTION
# ====================================

def submitShotgunVersion(jobid, shotgunURL, shotgunScript, shotgunKey, outputPathsIdx=0):
    # Gather Qube Data
    jobinfo = dict(qb.jobinfo(id=jobid, agenda=True)[0])
    pkg = jobinfo['package']

    # Init Connection to Shotgun Database
    sg = shotgun_api3.Shotgun(shotgunURL, shotgunScript, shotgunKey)    

    # Construct Version Data
    # 
    # version = {
    #     'project': sg_project,
    #     'code': 'aaa',                          # SET BELOW (Version)
    #     'description': '%s'%(pkg.get('shotgun_description', '')), # SET BELOW (To get Value Dict)
    #     'sg_path_to_frames': '',                # SET BELOW (uses sg_fields['frames'] variable for field name, set above)
    #     'sg_first_frame': options.first_frame,  # SET BELOW
    #     'sg_last_frame': options.last_frame,    # SET BELOW
    #     'frame_count' :  123,                   # SET BELOW
    #     'sg_path_to_movie': options.path_movie, # (uses sg_fields['movie'] variable for field name, set above if imagesToMovie called)
    #     'sg_frames_aspect_ratio':1.2,           # unused
    #     'sg_status_list': 'rev',                # Shotgun's default is 'rev'
    #     'sg_department' : options.department,
    #     'entity': sg_shot,
    #     'user': sg_user, 
    #     }
    # Lookup Values from Shotgun Database
    shotgun_data = lookupShotgunEntities( sg, pkg, pkg.get('shotgun_login_entity', False) )    
    
    # == Optional Information
    # Job ID
    shotgun_data[sg_fields['job_id']] = jobid

    # Frame Range
    frame_range = jobinfo.get('package', {}).get('range', '')
    if frame_range != '':
        shotgun_data[sg_fields['frame_range']] = frame_range

    # Thumbnail and Frames
    # (thumbnail, first_frame, last_frame, frame_range, frame_count, frames)
    agenda = jobinfo.get('agenda', [])
    thumbnail = ''
    if len(agenda) > 0:
        outputPathStr = agenda[0].get('resultpackage', {}).get('outputPaths', '')
        if outputPathStr != '':
            outputPaths = outputPathStr.split(',')
            if len(outputPaths) > 0:
                # if os.path.exists(outputPaths[outputPathsIdx]):
		thumbnail = outputPaths[outputPathsIdx]
		# Replace frame number (.1234.) with ".#." for path to frames [use first task to derive value]
		frames_path = calcImagePathFromJobid(outputPaths, '#', outputPathsIdx)[0]
		# detect what kind of field we're storing frame info in
		field_def = sg.schema_field_read('Version',sg_fields['frames'])
		field_type = field_def[sg_fields['frames']]['data_type']['value']
		if field_type not in ['url','text']:
		    msg = "image path info can only be stored in text or url (file/link) fields in Shotgun. The specified field \"%s\" is a %s field" % (sg_fields['frames'], field_type)
		    logging.error(msg, extra=j)
		elif field_type == 'text':
		    shotgun_data[sg_fields['frames']] = frames_path
		else:
		    shotgun_data[sg_fields['frames']] = {'local_path': frames_path}
		# Handle first and last frames (assuming getting frame number from agenda name)
		(sg_first_frame, sg_last_frame) = extractStartEndFramesForJobTasks(agenda)
		if sg_first_frame != None:
		    shotgun_data[sg_fields['first_frame']] = sg_first_frame
		if sg_last_frame != None:
		    shotgun_data[sg_fields['last_frame']] = sg_last_frame
        
        # Frame Count                
        shotgun_data[sg_fields['frame_count']] = len(agenda)  # NOTE: This is not accurate unless each agenda item has 1 frame

        # Total Render Time
        shotgun_data[sg_fields['total_render_time']] = (calculateTotalRenderTime(jobinfo).seconds)
        
        # Average Frame Time
        shotgun_data[sg_fields['avg_frame_time']] = (calculateAvgFrameDurationValue(jobinfo).seconds)

    # add proxy movie info to existing Version (or create a new one if this wasn't spawned from another job)
    elif pkg.get('simpleCmdType', '').count('imagesToMovie'):
        logging.debug("attempting to update existing Shotgun Version with path to movie", extra=j)
        movieFile = getMovieFilePath(jobid)
        parent_job = qb.jobinfo(id=jobinfo['id'])[0]['package'].get('jobid',0)
        shotgun_version_id = int(qb.jobinfo(id=parent_job)[0]['package'].get('shotgun_version_id',0))
        if shotgun_version_id:
            # detect what kind of field we're storing movie info in
            field_def = sg.schema_field_read('Version', sg_fields['movie'])
            field_type = field_def[sg_fields['movie']]['data_type']['value']
            if field_type not in ['url','text']:
                msg = "movie path info can only be stored in text or url (file/link) fields in Shotgun. The specified field \"%s\" is a %s field" % (sg_fields['movie'], field_type)
                logging.error(msg, extra=j)
            elif field_type == 'text':
                shotgun_data = {sg_fields['movie']: movieFile}
            else:
                # check to see if we're uploading the movie
                if sg_upload_movie:
                    v = sg.upload('Version', shotgun_version_id, movieFile, sg_fields['movie'])
                    logging.info("uploaded movie to Version %d from '%s'", shotgun_version_id, movieFile, extra=j)
                    return
                else:
                    shotgun_data[sg_fields['movie']] = {'local_path': movieFile}
            
            v = sg.update('Version', shotgun_version_id, shotgun_data)
            logging.info("updated Version %d with path to movie '%s'", shotgun_version_id, shotgun_data[sg_fields['movie']], extra=j)
            return
        else:
            shotgun_data[sg_fields['movie']] = movieFile
            logging.warning("No Version id info found in dependent job #%s. This job will create a new Version", jobinfo['pgrp'], extra=j)
            
    # Construct Dict for values (to be used to populate remaining values)
    valueDict = {}
    valueDict.update( dict([('job.%s'%k,str(v)) for k,v in jobinfo.iteritems()]) )
    valueDict.update( dict([('package.%s'%k,str(v)) for k,v in jobinfo.get('package', {}).iteritems()]) )
    valueDict.update( dict([('shotgun.%s'%k,str(v)) for k,v in shotgun_data.iteritems()]) )

    # == Set Shotgun values that have variable substitution
    # Description
    shotgun_data['description'] = pkg.get('shotgun_description', '')%(valueDict)
    
    # Code (Version Name)
    try:
        shotgun_data['code'] = pkg.get('shotgun_versionName', '')%(valueDict)
    except:
        shotgun_data['code'] = 'jobId: %(id)-8s jobName: %(name)s' % jobinfo
    
    # remove any fields not configured
    if None in shotgun_data:
        del shotgun_data[None]

    # == Submit Shotgun Version    
    logging.debug("creating new Version: %s", shotgun_data, extra=j)
    try:
        new_version = sg.create('Version', shotgun_data)
    except shotgun_api3.Fault, e:
        logging.error("creating Shotgun Version record: %s", e, extra=j)
        sys.exit(-1)
    else:
        logging.info("created new Version (#%d)", new_version['id'], extra=j)

    # == Save Version id to allow imagesToMovie job to use it to update existing Version record
    if new_version:
        jobinfo['package']['shotgun_version_id'] = new_version['id']
        qb.modify(jobinfo, jobinfo['id'])
        logging.debug("updated job record in Qube with new Version id", extra=j)
        
    # == Post Submit Actions
    # Upload thumbnail
    if thumbnail != '':
        try:
            sg.upload_thumbnail('Version',new_version['id'], thumbnail)
            logging.info("uploaded thumbnail '%s' for Version #%d", thumbnail, new_version['id'], extra=j)
	except Exception,e:
	    logging.error("Could not find image for thumbnail generation. Skipping thumbnail. %s '%s'" % (str(e),thumbnail))


if __name__ == '__main__':
    
    # setup logging
    # note that this currently logs to stderr instead of stdout and stderr
    # see the bug report http://pipelinefx.zendesk.com/requests/3261
    log_format = "%(asctime)s %(jobid)-8s %(levelname)-8s: %(message)s"
    log_date_format = "%Y-%m-%d %H:%M:%S"
    logging.basicConfig(format=log_format, datefmt=log_date_format, level=logging.DEBUG)

    # Options  
    # Parse the command-line options
    parser = optparse.OptionParser()
    parser.add_option("--jobid" , type="int")
    parser.add_option("--shotgun_url" , type="string")
    parser.add_option("--shotgun_script"  , type="string")
    parser.add_option("--shotgun_key"   , type="string")
    parser.add_option("--shotgun_test"   , action="store_true", default=False)
    (options, args) = parser.parse_args()

    if options.jobid == None and options.shotgun_test == False:
        raise "Job ID (--jobid) must be specified."
    if options.shotgun_url == None:
        raise "Shotgun URL (--shotgun_url) must be specified."
    if options.shotgun_script == None:
        raise "Shotgun Script (--shotgun_script) must be specified."
    if options.shotgun_key == None:
        raise "Shotgun Key (--shotgun_key) must be specified."
    
    if options.shotgun_test:
        options.jobid = "sgtest"
    
    j = {'jobid': options.jobid}

    # test the shotgun config, will print out info to stdout for initial config testing 
    if options.shotgun_test:
        # remove standard handler
        logging.getLogger().removeHandler(logging.getLogger().handlers[0])
        # create console handler and set level to debug
        ch = logging.StreamHandler(sys.stdout)
        ch.setLevel(logging.DEBUG)
        logging.getLogger().addHandler(ch)
 
        logging.debug('running Shotgun configuration test', extra=j)
        ret = testShotgunConfig(options.shotgun_url,
                            options.shotgun_script,
                            options.shotgun_key)
        sys.exit(ret)

    logging.debug(sys.argv, extra=j)
    logging.debug("using qbdir: %s", qbdir, extra=j)
    logging.info("submit initiated", extra=j)
    jobinfo = dict(qb.jobinfo(id=options.jobid, agenda=True)[0])
    agenda = jobinfo.get('agenda', [])

    if len(agenda) == 0:
        outputPaths = ['']
    else:
        outputPaths = agenda[0].get('resultpackage', {}).get('outputPaths', '').split(',')

    for n in range(len(outputPaths)):
        submitShotgunVersion(options.jobid,
                         options.shotgun_url,
                         options.shotgun_script,
                         options.shotgun_key,
                         outputPathsIdx=n)

        # bail unless the 'submitAll' checkBox ticked
        if not jobinfo['package'].get('shotgun_submitAllOutputs', 0):
            break
    
    

