#!/usr/bin/env python

#=======================================
#  $Revision: #3 $
#  $Change: 17358 $
#=======================================


import qb
import qbCache
import qbSignals
import qbUtils
import submit
import modifyDialog
import qbPrefs
from jobList import JobFilterDependsCB
from jobAgendaList import taskOutputPathsExternalViewer, taskOutputPathsBrowseDirs  # Note: remove this to decouple these script files
from jobList import getRecursiveJobDependencies, getRecursiveJobFrameDependencies
import qb.utils.regex

import logging
import sys
import os
import re
import time
if sys.version_info < (2,4): from sets import Set as set   # 2.3 compatibility for build-in sets for 2.4
import socket

import wx

# -------------
# Helpers
# -------------
def confirmAction(action, datalist):
    if len(datalist) == 1:
        confirmQuestion = "%s job %s?" % (action.capitalize(), datalist[0])
    else:
        confirmQuestion = "%s %i jobs?" % (action.capitalize(), len(datalist))
    confirmDlg = wx.MessageDialog(None, confirmQuestion,
            '%s Jobs Confirmation'%(action.capitalize()),
            wx.YES | wx.YES_DEFAULT | wx.NO
        )
    confirmation = (confirmDlg.ShowModal() == wx.ID_YES)
    confirmDlg.Destroy()
    return confirmation


def checkResultsAndRefresh(action, targetslist, resultslist):
    actionSuccessful = True
    # Check and report on results
    actioning = action
    if actioning[-1] == 'e': actioning = actioning[0:-1]
    actioning += 'ing'
    logging.info( "Results of %s jobs: %s" % (actioning, resultslist))
    # Check that the requested items matches the returned items for the action
    if len(targetslist) != len(resultslist):
        missingslist = list( set(targetslist)-set(resultslist) )
        logging.warning("Failed to %s the following jobs: %s" % (action, missingslist))
        actionSuccessful = False

    # Refresh cache
    if len(resultslist) > 0:
        request = qbCache.QbServerRequest(action='jobinfo', value=resultslist, method='reload')
        qbCache.QbServerRequestQueue.put( request )
        
    return actionSuccessful


def checkResultsAndRefresh_tasks(action, targetslist, resultslist):
    # Check and report on results
    logging.info( "Results of %sing tasks: %s" % (action, resultslist))
    actionSuccessful = True
    if len(targetslist) != len(resultslist):
        missingslist = list( set(targetslist)-set(resultslist) )
        logging.warning("Failed to %s the following tasks: %s" % (action, missingslist))
        actionSuccessful = False

    # Refresh cache
    if len(resultslist) > 0:
        resultjobids = [int(i.split(':')[0]) for i in resultslist]
        request = qbCache.QbServerRequest(action='jobinfo', value=resultjobids, method='reload')
        qbCache.QbServerRequestQueue.put( request )
        
    return actionSuccessful


def JobRetryTasksInState(selectedJobids, stateFilters):
    # checks
    if len(selectedJobids) == 0:
        logging.error("No jobids specified for retry.  Skipping.")
        return
    
    # -- Set Wait cursor --
    wx.SetCursor( wx.StockCursor(wx.CURSOR_ARROWWAIT) )

    jobsAffected = []
    jobidsAffected = []
    for jobid in sorted(selectedJobids):
        # Update tasks (so have latest info to work with for filters)
        logging.debug('Retrieving latest info for jobid %s' % (str(jobid)))
        job  = qb.jobinfo(['agenda', 'subjobs'], {'id': jobid})[0]
        
        # filter tasks by state
        jobTaskIds   = []
        # see if task state is in "stateFilters"
        tasks = job.get('agenda', [])
        for task in tasks:
            if task['status'] in stateFilters:
                jobTaskIds.append('%s:%s' % (jobid, task['name']))

        if len(jobTaskIds):
            jobidsAffected.append(jobid)

        logging.debug('Filtered taskids %s' % (str(jobTaskIds)))
        logging.debug('Filtered jobids  %s' % (str(jobidsAffected))) # TODO: Use generator instead
        
        
        # Perform action on tasks
        if len(jobTaskIds) == 0:
            logging.error("No tasks to retry that match the states %s." % stateFilters)
        else:
            #=========================
            # retry the work
            #=========================
            logging.info( "Retrying tasks: %s" % jobTaskIds)
            taskIdArgs = tuple(jobTaskIds)
            retriedTasks = qb.retrywork( *taskIdArgs )
            # Check results
            if len(retriedTasks) != len(jobTaskIds):
                missingslist = list( set(jobTaskIds)-set(retriedTasks) )
                logging.warning("Failed to retry the following tasks: %s" % (missingslist))

            # Have to manually unblock or retry subjobs so that it will do the work (otherwise they will remain stopped)
            # Determine all subjobs affected -- use non-running subjobs to match up to the number of failed frames
            
            instanceRetryCount = len(retriedTasks)

            #=========================
            # try unblocking instances first
            #=========================
            subjobIds = ["%i.%i" % (job['id'], i['id']) for i in job.get('subjobs', []) if i['status'] == 'blocked'][:instanceRetryCount]
            if len(subjobIds) > 0:
                subjobIdArgs = tuple(subjobIds)
                logging.info( "Unblocking %s subjobs (necessary to retry tasks): %s" % (len(subjobIds), subjobIds) )
                unblockedSubjobs = qb.unblock( *subjobIdArgs )
                logging.debug( "Results of unblocking subjobs: %s" % (unblockedSubjobs))

                # decrement the number of instances to retry by the number of unblocked instances
                instanceRetryCount -= len(unblockedSubjobs)

                if len(unblockedSubjobs):
                    jobsAffected.append(jobid)

            #=========================
            # retry additional instances if necessary
            #=========================
            if instanceRetryCount > 0:
                subjobIds = ["%i.%i" % (job['id'], i['id']) for i in job.get('subjobs', []) if i['status'] in ['complete','failed','killed']][:instanceRetryCount]
                # Convert to tuple and perform action
                if len(subjobIds) > 0:
                    subjobIdArgs = tuple(subjobIds)
                    logging.info( "Retrying %s subjobs (necessary to retry tasks): %s" % (len(subjobIds), subjobIds) )
                    retriedSubjobs = qb.retry( *subjobIdArgs )
                    logging.debug( "Results of retrying subjobs: %s" % (retriedSubjobs))
                    if len(subjobIds) != len(retriedSubjobs):
                        missingslist = list( set(subjobIds)-set(retriedSubjobs) )
                        logging.warning("Failed to retry the following subjobs: %s" % (missingslist))

                    if len(retriedSubjobs):
                        jobsAffected.append(jobid)

    # Refresh cache
    if len(jobsAffected) > 0:
        request = qbCache.QbServerRequest(action='jobinfo', value=jobsAffected, method='reload')
        qbCache.QbServerRequestQueue.put( request )

    # -- Restore cursor --
    wx.SetCursor( wx.StockCursor(wx.CURSOR_DEFAULT) )


class InstanceCountSliderDialog(wx.Dialog):
    '''
    A dialog box with a slider and an "All" checkbox; checking the box sets the slider to max,
    unchecking the box sets the slider to min, moving the slider when the box is checked unchecks it.

    If the 'All' box is checked, return a value of 0 (think wildcard) to indicate ALL job instances
    for the selected job ids.
    '''
    def __init__(self, title, maxSliderValue=10):
        wx.Dialog.__init__(self, None, -1, title, size=(300,100))
               
        vSizer = wx.BoxSizer(wx.VERTICAL)

        label = wx.StaticText(self, -1, 'Interrupt 1 or more running job instances')
        vSizer.Add(label, 0, wx.ALIGN_LEFT|wx.LEFT|wx.TOP, 10)
        label = wx.StaticText(self, -1, 'Shortest-running instances will be interrupted first')
        vSizer.Add(label, 0, wx.ALIGN_LEFT|wx.LEFT|wx.BOTTOM|wx.RIGHT, 10)

        hSizer = wx.BoxSizer(wx.HORIZONTAL)

        if maxSliderValue == 1:
           self.slider = None
        else:
            # slider minValue = maxValue seems to throw an error on linux and Windows
            self.slider = wx.Slider(self, -1, value=1, minValue=1, maxValue=maxSliderValue, style=wx.SL_HORIZONTAL | wx.SL_AUTOTICKS | wx.SL_LABELS)
            self.slider.SetTickFreq(5, 1)
            hSizer.Add(self.slider, 1, wx.ALL, 5)

            self.Bind(wx.EVT_SLIDER, self.OnSlider, self.slider)

            self.interruptAllChkBox = wx.CheckBox(self, -1, 'All instances')
            self.interruptAllChkBox.SetValue(False)
            hSizer.Add(self.interruptAllChkBox, 0, wx.ALL, 5)

            self.Bind(wx.EVT_CHECKBOX, self.OnAllInstancesChecked, self.interruptAllChkBox)

            vSizer.Add(hSizer, 0, wx.GROW|wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5)

        btnSizer = wx.StdDialogButtonSizer()
        
        btn = wx.Button(self, wx.ID_OK)
        btnSizer.AddButton(btn)

        btn = wx.Button(self, wx.ID_CANCEL)
        btn.SetDefault()
        btnSizer.AddButton(btn)

        btnSizer.Realize()

        vSizer.Add(btnSizer, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5)

        self.SetSizer(vSizer)
        vSizer.Fit(self)

    def GetValue(self):
        instanceCount = -1
        if self.slider:
            if self.interruptAllChkBox.GetValue() == True:
                instanceCount = 0
            else:
                instanceCount = self.slider.GetValue()
        else:
            instanceCount = 0

        return instanceCount
        
    def OnAllInstancesChecked(self, evt):
        chkBox = evt.GetEventObject()
        if self.slider:
            if chkBox.GetValue() == True:
                self.slider.SetValue(self.slider.GetMax())
            else:
                self.slider.SetValue(self.slider.GetMin())

    def OnSlider(self, evt):
        slider = evt.GetEventObject()
        self.interruptAllChkBox.SetValue(False)


# =================================
# JobList menu callbacks
# =================================

def JobRefreshCB(selectedJobids):
    request = qbCache.QbServerRequest(action='jobinfo', value=selectedJobids, method='reload')
    qbCache.QbServerRequestQueue.put( request )


def JobSelectCB(selectedJobids):
    qbSignals.signalSelectionChanged_job( selectedJobids )


def JobRetryCB(selectedJobids):
    # Confirm Action
    if not confirmAction('retry', selectedJobids): return

    # Confirm requeue of dependent jobs Action
    selDepends_jobs = getRecursiveJobDependencies(selectedJobids, upstream=False)  # recurse for list (downstream)
    selDepends_tasks = set()
    selDepends = getRecursiveJobFrameDependencies([(i,'') for i in selectedJobids], upstream=False)  # recurse for list (downstream)

    # Sort the job and frame dependencies into their relative sets    
    for jobid,task in selDepends:
        if task == '':
            selDepends_jobs.add(jobid)
        else:
            selDepends_tasks.add((jobid,task))
            
    # Additionally, requeue all frames for job dependencies
    selDepends_tasks.update([(i,'') for i in list(selDepends_jobs)])

    # Massage the data into the correct form
    selDepends_jobs  = [int(i) for i in list(selDepends_jobs)]  # WORKAROUND: make sure jobids are all ints (and not longs, as returned through qb.query)
    selDepends_tasks = ['%i:%s'%(int(i[0]),i[1]) for i in list(selDepends_tasks) if i[1] != '']  # WORKAROUND: make sure jobids are all ints (and not longs, as returned through qb.query)
    
    if len(selDepends_jobs) > 0 or len(selDepends_tasks) > 0:
        if confirmAction('additionally requeue dependent', selDepends_jobs+selDepends_tasks):
            # Requeue Jobs
            if len(selDepends_jobs) > 0:
                requeued_jobs = qb.requeue(*selDepends_jobs)
                requeued_jobs = list(set([int(float(i)) for i in requeued_jobs]))
                checkResultsAndRefresh('requeue', selDepends_jobs, requeued_jobs)
            # Requeue Frames
            if len(selDepends_tasks) > 0:
                requeued_tasks = qb.requeuework(*selDepends_tasks)
                requeued_tasks = list(set(requeued_tasks))
                checkResultsAndRefresh_tasks('requeue', selDepends_tasks, requeued_tasks)

    # Execute
    # Note: have to qb.retrywork() and also qb.retry() to have retry work as expected.
    logging.info( "Retrying jobs: %s" % selectedJobids)

    # Retry all job tasks
    taskIdArgs = tuple(['%s:'%i for i in selectedJobids])
    logging.info( "Retrying tasks: %s" % str(taskIdArgs))
    retryTasks = qb.retrywork( *taskIdArgs )
    logging.info( "Retried tasks: %s" % (retryTasks))

    # Retry all job subjobs
    logging.info( "Retrying all subjobs for jobs (necessary to retry tasks): %s" % selectedJobids)
    jobidArgs = tuple(selectedJobids)
    retrySubjobs = qb.retry( *jobidArgs )
    logging.info( "Results of retrying subjobs: %s" % (retrySubjobs))

    # Convert to a unique list of jobs since job.subjob array is returned from qb.retry()
    retryJobs = list(set([int(float(i)) for i in retrySubjobs]))
    # Check the results with the inputs to qb.retry()
    checkResultsAndRefresh('retry', selectedJobids, retryJobs)


def JobRetryFailedCB(selectedJobids):
    # Confirm Action
    if not confirmAction('retry (failed frames)', selectedJobids): return
    return JobRetryTasksInState(selectedJobids, ['failed', 'killed', 'badlogin'])

def JobInterruptCB(jobids):
    resultingJobs   = []

    runningJobs = [x for x in jobids if qbCache.jobInfos.get(x, {}).get('status', '') == 'running']
    if runningJobs:
        maxInstanceCount = max([
            max(qbCache.jobInfos[x].get('cpus', 0), qbCache.jobInfos[x].get('running', 0))
             for x in runningJobs
        ])

        dlg = InstanceCountSliderDialog('Interrupt Running Job Instances...', maxSliderValue=maxInstanceCount)
        dlg.CenterOnScreen()

        dlgReturn = dlg.ShowModal()
        interruptCount = dlg.GetValue()

        dlg.Destroy()
        
        if dlgReturn == wx.ID_OK:
            instancesToInterrupt = []

            for jobid in runningJobs:
                if interruptCount == 0:
                    instancesToInterrupt.append(jobid)
                else:
                    # find the shortest-running work
                    runningWork = {} # k: v is startTime: instanceId so we can quickly sort it

                    agenda = qbCache.jobDetails.get(jobid, {}).get('agenda', [])
                    for work in agenda:
                        if work['status'] == 'running':
                            runningWork[ work['timestart'] ] = '%s.%s' % (jobid, work['subid'])
                        
                    # stash the instance id's for the N shortest-running frames
                    instancesToInterrupt.extend([ x[1] for x in sorted(runningWork.items(), key=lambda x: x[0], reverse=True)[:interruptCount] ])

            logging.debug('Interrupting the following: %s' % instancesToInterrupt.__repr__())
            interrupted = qb.interrupt(*instancesToInterrupt)
            interrupted.sort()
            logging.info('Interrupted the following instances: %s' % interrupted.__repr__())

def JobViewTaskOutputsCB(jobids):
    # Get tasks per selected job
    for jobid in jobids:
        # Get tasks
        tasks = []
        if qbCache.jobDetails.has_key(jobid) and qbCache.jobDetails[jobid].has_key('agenda'):
            logging.debug('Retrieving info for jobid %s' % (str(jobid)))
            wx.SetCursor( wx.StockCursor(wx.CURSOR_ARROWWAIT) )
            tasks = qbCache.jobDetails[jobid]['agenda']
            wx.SetCursor( wx.StockCursor(wx.CURSOR_DEFAULT) )
        else:
            tasks  = qb.jobinfo(['agenda'], {'id': jobid})[0]['agenda']
        # View
        taskOutputPathsExternalViewer(tasks)        

    # Get tasks per selected job
    for jobid in jobids:
        # Get subjobs
        subjobs = []
        if qbCache.jobDetails.has_key(jobid) and qbCache.jobDetails[jobid].has_key('subjobs'):
            logging.debug('Retrieving info for jobid %s' % (str(jobid)))
            wx.SetCursor( wx.StockCursor(wx.CURSOR_ARROWWAIT) )
            subjobs = qbCache.jobDetails[jobid]['subjobs']
            wx.SetCursor( wx.StockCursor(wx.CURSOR_DEFAULT) )
        else:
            subjobs  = qb.jobinfo(['subjobs'], {'id': jobid})[0]['subjobs']
        # View
        taskOutputPathsExternalViewer(subjobs)        


def JobBrowseDirsTaskOutputCB(jobids):
    # Get tasks per selected job
    for jobid in jobids:
        # Get tasks
        tasks = []
        if qbCache.jobDetails.has_key(jobid) and qbCache.jobDetails[jobid].has_key('agenda'):
            logging.debug('Retrieving info for jobid %s' % (str(jobid)))
            wx.SetCursor( wx.StockCursor(wx.CURSOR_ARROWWAIT) )
            tasks = qbCache.jobDetails[jobid]['agenda']
            wx.SetCursor( wx.StockCursor(wx.CURSOR_DEFAULT) )
        else:
            tasks  = qb.jobinfo(['agenda'], {'id': jobid})[0]['agenda']
        # Browse dirs
        taskOutputPathsBrowseDirs(tasks)   

    # Get subjobs per selected job
    for jobid in jobids:
        # Get subjobs
        subjobs = []
        if qbCache.jobDetails.has_key(jobid) and qbCache.jobDetails[jobid].has_key('subjobs'):
            logging.debug('Retrieving info for jobid %s' % (str(jobid)))
            wx.SetCursor( wx.StockCursor(wx.CURSOR_ARROWWAIT) )
            subjobs = qbCache.jobDetails[jobid]['subjobs']
            wx.SetCursor( wx.StockCursor(wx.CURSOR_DEFAULT) )
        else:
            subjobs  = qb.jobinfo(['subjobs'], {'id': jobid})[0]['subjobs']
        # Browse dirs
        taskOutputPathsBrowseDirs(subjobs)   


def JobResubmitCB(selectedJobids):
    # reset the global which enables the showing of submission dialogs
    # - may have been set to False by a prior submission
    wx.GetApp().showSubmitDialogs = True
    resultingJobs   = []
    if len(selectedJobids) > 1:
        confirmDlg = wx.MessageDialog(None, "Resubmit the %i selected jobs?" % len(selectedJobids),
                   'Multiple Resubmit Confirm',
                   wx.OK | wx.YES_DEFAULT | wx.CANCEL
                   )
        if (confirmDlg.ShowModal() == wx.ID_OK):
            confirmDlg.Destroy()
        else:
            confirmDlg.Destroy()
            return

    # Confirm resubmit of dependent jobs Action
    # QUESTION: Should there be a loop to handle each job's dependencies separately?
    #           Otherwise all have the same pgrp
    #selDepends = list( getRecursiveJobDependencies(selectedJobids, upstream=False) )  # recurse for list (downstream)
    #if len(selDepends) > 0:
    #    if confirmAction('additionally resubmit dependent', selDepends):
    #        selectedJobids.extend(selDepends)
    #        selectedJobids.sort() # put in low-to-high order as originally submitted (Needed to guarantee proper dependency substitution)
    
    # NOTE: See jobMetaList.py for similar resubmit
    # NOTE: Modifying pgrp and dependency fields
    logging.info( "Resubmitting new jobs derived from jobs: %s" % selectedJobids)
    pgrp = 0 # NOTE: pgrp modified
    jobs  = qb.jobinfo(['agenda', 'callbacks'], {'id':selectedJobids}) # make sure info is most current
    jobidsOldToNew = {}
    
    if len(jobs) > 1:
        showAutoSubmit = True
    else:
        showAutoSubmit = False

    for job in jobs:
        # Replace pgrp with new one (Done in jobMetaList resubmit)
        job['pgrp'] = pgrp
        # Update dependencies (Replace old jobids with new jobids)
        deps = [i.strip() for i in job['dependency'].split(',')]
        for i in range(len(deps)): 
            if jobidsOldToNew.has_key(deps[i]):  # replace if just have a jobid without prefixes
                deps[i] = jobidsOldToNew[deps[i]]      # old->new jobid value
            else: # replace jobids following a structure like (complete-job-###), with the # at the end of the string
                for j0,j1 in jobidsOldToNew.items():
                    deps[i] = re.sub('-%s$'%j0, '-%s'%j1, deps[i])  # replace old->new jobid value
        job['dependency'] = ','.join(deps) # Set 'dependency' field to the updated values
        submitResults = submit.resubmitFromJob(job, showAutoSubmit=showAutoSubmit)
        if len(submitResults) > 0:
            resultingJobs.extend( submitResults )
            # Update pgrp and jobid map for dependencies
            if pgrp == 0:  pgrp = submitResults[0]['pgrp']  # Update to new pgrp
            jobidsOldToNew[job['id']] = resultingJobs[0]['id']


def JobModifyCB(selectedJobids):
    logging.debug( "Selected items to modify: %s " % selectedJobids)

    # Call submit/modify dialog and execute
    resultingJobs = modifyDialog.createModifyDialog(jobids=selectedJobids)
    # NOTE: Logging and updates all handled in the modifyDialog.createModifyDialog()


def JobBlockCB(selectedJobids):
    # Execute
    logging.debug( "Blocking jobs %s" % selectedJobids )
    jobidArgs = tuple(selectedJobids)
    resultingJobs = qb.block( *jobidArgs )
    # Convert to a unique list of jobs since job.subjob array is returned
    resultingJobs = list(set([int(float(i)) for i in resultingJobs]))  # convert from string ###.# to int
    checkResultsAndRefresh('block', selectedJobids, resultingJobs)


def JobBlockPassiveCB(selectedJobids):
    # Execute
    logging.debug( "Blocking jobs %s" % selectedJobids )
    jobidArgs = tuple(selectedJobids)

    resultingJobs = []

    # get an updated view of the agenda for the selected jobs
    infoList = qb.jobinfo(id=jobidArgs, agenda=True)

    if infoList:
        # convert it to a dict for quicker lookup - avoid having to scan the list multiple times
        info = dict( [(x['id'], x) for x in infoList] )
        
        for jobid in jobidArgs:
            # simply block non-agenda-based jobs
            if info[jobid]['todo'] == 0:
                if qb.block(jobid):
                    resultingJobs.append(jobid)
            else:
                # block all pending work in the job
                pendingWork = ['%s:%s' %(jobid, x['name']) for x in info[jobid]['agenda'] if x['status'] == 'pending']
                if pendingWork:
                    blockedWork = qb.blockwork( *pendingWork )
                if not(pendingWork and blockedWork):
                    logging.warning('No pending work found, unable to block job: %s' % jobid)
                resultingJobs.append(jobid)

        checkResultsAndRefresh('block', selectedJobids, resultingJobs)

    else:
        logging.error('Supervisor returned no information about job ids: %s' % ', '.join([str(x) for x in jobidArgs]))


def JobUnblockCB(selectedJobids):
    # Execute
    logging.debug( "Unblocking jobs %s" % selectedJobids )
    jobidArgs = tuple(selectedJobids)
    resultingJobs = qb.unblockwork( *jobidArgs )
    resultingJobs = qb.unblock( *jobidArgs )
    
    # unblocking a job with qb.unblock() doesn't force a re-evaluation, so shove it instead
    # http://jira.pipelinefx.com:8080/browse/QUBE-77
    time.sleep(1)
    qb.shove( *jobidArgs )

    # Convert to a unique list of jobs since job.subjob array is returned
    resultingJobs = list(set([int(float(i)) for i in resultingJobs]))  # convert from string ###.# to int
    checkResultsAndRefresh('unblock', selectedJobids, resultingJobs)

def JobShoveCB(selectedJobids):
    logging.debug('Shoving jobs %s' % selectedJobids)
    jobidArgs = tuple(selectedJobids)
    resultingJobs = qb.shove(*jobidArgs)

    # Convert to a unique list of jobs since job.subjob array is returned
    resultingJobs = list(set([int(float(i)) for i in resultingJobs]))  # convert from string ###.# to int
    checkResultsAndRefresh('shove', selectedJobids, resultingJobs)


def JobKillCB(selectedJobids):
    # Confirm Action
    if not confirmAction('kill', selectedJobids): return
    # Execute
    logging.info( "Killing jobs %s" % selectedJobids )
    jobidArgs = tuple(selectedJobids)
    killedJobs = qb.kill( *jobidArgs )
    killedJobs = [int(float(i)) for i in killedJobs]  # convert from string ###.# to int

    # find all active work in the selected jobs, not just the ones that just got killed
    # - this allows killing of work within jobs that are already in a terminal state.
    workToKill = []
    jobsWithWorkToKill = []
    activeStatus =  ['running', 'pending', 'blocked', 'badlogin']

    for jobID in sorted(list(set(selectedJobids))):
        # check all agenda-based jobs...
        if qbCache.jobInfos[jobID]['todo'] > 0:

            # check their agendas for active work to kill
            todotally = qbCache.jobInfos[jobID]['todotally']
            if sum([ todotally[x] for x in todotally if x in activeStatus ]):

                # use the cached job agenda if we have it
                if jobID in qbCache.jobDetails:
                    agenda = qbCache.jobDetails.get(jobID, {}).get('agenda', [])
                else:
                    # fetch the agenda from the supervisor
                    agenda = qb.jobinfo(id=jobID, agenda=True)[0].get('agenda', [])
                
                # get the list of actual active work
                activeWork = [ '%s:%s' % (jobID,x['name']) for x in agenda  if x['status'] in activeStatus ] 
                if len(activeWork):
                    jobsWithWorkToKill.append(jobID)
                    workToKill.extend(activeWork)

    if len(workToKill):
        logging.info('Killing work for jobs %s' % jobsWithWorkToKill)
        logging.debug('Killing work %s' % workToKill)
        killedWork = qb.killwork( *workToKill )
        logging.info('Killed %s agendaItems' % len(killedWork))

    checkResultsAndRefresh('kill', selectedJobids, killedJobs)


def JobRemoveCB(selectedJobids):
    # Confirm Action
    if not confirmAction('remove', selectedJobids): return
    # Execute
    logging.info( "Removing jobs %s" % selectedJobids )
    jobidArgs = tuple(selectedJobids)
    removedJobs = qb.remove( *jobidArgs )
    removedJobs = [int(float(i)) for i in removedJobs]  # convert from string ###.# to int
    
    # Blacklist jobs tagged for removal so they can be removed immediately from GUI
    if len(removedJobs) > 0:
        qbCache.jobBlacklist.update(removedJobs)
        # Remove from Cache
        for k in removedJobs:
            # Clear items out of metajob cache
            if qbCache.jobInfos.has_key(k):
                pgrp = qbCache.jobInfos[k].get('pgrp',-1)
                if qbCache.jobPgrpInfos.has_key(pgrp):
                    qbCache.jobPgrpInfos[pgrp]['jobids'].discard(k)
                    if len(qbCache.jobPgrpInfos[pgrp]['jobids']) == 0:
                        del qbCache.jobPgrpInfos[pgrp]
            # Clear items out of job cache
            if qbCache.jobInfos.has_key(k):
                del qbCache.jobInfos[k]
            if qbCache.jobDetails.has_key(k):
                del qbCache.jobDetails[k]
        qbSignals.signalCacheChanged_job( removedJobs )
        
    # Clear selected jobids (NOTE: This is done before the refresh) Should look into
    #self.DeselectAll(signal=True, callbacks=True)
    if len(removedJobs) > 0:
        # Select only the unremoved jobs
        selected_unremovedJobs = list(set(selectedJobids)-set(removedJobs))
        if len(selected_unremovedJobs) > 0:
            qbSignals.signalSelectionChanged_job( selected_unremovedJobs )
        else:
            qbSignals.signalSelectionChanged_job( [-1] )  # REVISIT: Make [] work  
    # Check results
    checkResultsAndRefresh('remove', selectedJobids, removedJobs)


def JobPrioritizeCB(selectedJobids):
    logging.debug( "JobIDs to reprioritize: %s" % selectedJobids )
    # Get Priority
    dlg = wx.TextEntryDialog(None, 'Please enter the new job priority for the selected jobs', 'Job Priority', 'Python')
    #priority = 1000
    jobid = selectedJobids[0]
    priority = qbCache.jobInfos[jobid]['priority']  # use cache value
    dlg.SetValue(str(priority))
    dlgReturnValue = dlg.ShowModal()
    # Get priority and handle if not valid
    try:
        priority = int( dlg.GetValue() )
        # Cap priority
        if priority > 9999:
            priority = 9999
            logging.warning("Capping priority to 9999")
        if priority < 1:
            priority = 1
            logging.warning("Capping minimum priority at 1")
    except ValueError:
        logging.error("Invalid priority '%s'." % dlg.GetValue())
        priority = None
    dlg.Destroy()
    if dlgReturnValue != wx.ID_OK or priority == None: return

    # execute
    logging.info( "Reprioritizing jobs to priority %i: %s" % (priority,  selectedJobids))
    selectedJobidsArgs = tuple(selectedJobids)
    resultingJobs = qb.modify({'priority':priority}, *selectedJobidsArgs)
    if resultingJobs == None: resultingJobs = []
    resultingJobs = [int(float(i)) for i in resultingJobs]  # convert from string ###.# to int
    checkResultsAndRefresh('reprioritize', selectedJobids, resultingJobs)


def JobSaveAsCB(selectedJobids):
    logging.debug( "JobIDs to save: %s" % selectedJobids )

    # Get selected jobid
    if len(selectedJobids) != 1:
        logging.error("Only 1 job can be saved at a time.  Skipping action.")
        return
    jobid = selectedJobids[0] # since only 1 selected

    # Get Job
    jobs = qb.jobinfo(['agenda', 'subjobs', 'callbacks'], {'id':jobid})
    if len(jobs) != 1:
        logging.error("Could not retrieve job %s.  Skipping action." % jobid)
        return

    # Refresh cache (do it whether the file saves or not)
    request = qbCache.QbServerRequest(action='jobinfo', value=[jobid], method='reload')
    qbCache.QbServerRequestQueue.put( request )

    # save job
    return submit.saveJobDialog(jobs[0], None)


def JobExecuteInShellCB(jobids):
    '''Execute the selected job(s) in a terminal shell on the current machine.
    Especially useful for troubleshooting.'''
    # Determine commands to run
    cmds = []
    for jobid in jobids:
        jobinfo = qbCache.jobInfos.get(jobid, {})

        if jobinfo['prototype'] in ['cmdline', 'cmdrange', 'pyCmdline', 'pyCmdrange']:
            pkg = jobinfo.get('package', {})
            cmd = pkg.get('cmdline', '')

            worker_path_map = qb.workerpathmap()
            for m in qb.utils.regex.RGX_CONVERT_PATH_TOKEN.finditer(cmd):
                if m.groups():
                    convertedPath = qb.convertpath(m.group(1), worker_path_map).encode('string_escape')

                    # trailing single backslashes cause the re module to throw a fit...
                    if convertedPath.endswith('\\'):
                        convertedPath += '\\'
                    # double-quote the path if it contains spaces and is not already quoted
                    if convertedPath.count(' ') and not re.search('^".*"$', convertedPath):
                        convertedPath = '"%s"' % convertedPath

                    cmd = qb.utils.regex.RGX_CONVERT_PATH_TOKEN.sub(convertedPath, cmd, count=1)

            if jobinfo['prototype'] in ['cmdline', 'pyCmdline']:
                cmds.append(cmd)
            elif jobinfo['prototype'] in ['cmdrange', 'pyCmdrange']:
                if jobid in qbCache.jobDetails:
                    # run first chunk
                    agenda = qbCache.jobDetails[jobid].get('agenda', [])
                    frames = [agenda[0]['name']]
                else:
                    # NOTE: Running just on first frame
                    frames = qb.rangesplit( pkg.get('range', '1') )[0]
                # KNOWN LIMITATION: Using same # for start,end,step,range
                #   This could be addressed if needed
                for f in [str(x) for x in frames]:
                    f_start = f_number = qb.rangesplit(f)[0]
                    f_end = qb.rangesplit(f)[-1]
                    if 'x' in f:
                        f_step = f.split('x')[-1]
                    else:
                        f_step = '1'
                    cmdf = cmd
                    cmdf = cmdf.replace("QB_FRAME_NUMBER", f_number)
                    cmdf = cmdf.replace("QB_FRAME_START", f_start)
                    cmdf = cmdf.replace("QB_FRAME_END", f_end)
                    cmdf = cmdf.replace("QB_FRAME_STEP", f_step)
                    cmdf = cmdf.replace("QB_FRAME_RANGE", f)
                    cmds.append(cmdf)
        else:
            logging.error("Can only execute in a shell the jobs that are cmdline or cmdrange jobtypes")
            continue

    # remove empty commands
    cmds = [i for i in cmds if len(i) > 0]

    # Launch terminal and execute command(s)
    if sys.platform[:3] == 'win':
        # Launch shell and remain (/K option)
        shellcmd = ('start "Qube Shell Execution" cmd.exe /K "%s"'% ' && '.join(cmds))
    elif sys.platform == 'darwin':
        shellcmd = ('osascript '
                             '-e \'tell application "Terminal"\' '
                             '-e \'activate\' '                                 
                             '-e \'do script with command "%s"\' '
                             '-e \'end tell\'' % ';'.join(cmds).replace('"', r'\"'))
    elif sys.platform == 'linux':
        shellcmd = ('xterm -e %s' % ';'.join(cmds)) # may want to include >/dev/null 2>&1  &
    else:
        logging.error('Unknown platform %s' % sys.platform)
    # Execute
    if shellcmd != '':
        logging.info(shellcmd)
        os.system(shellcmd)
    

def getJobLogRootPath():
    '''
    on supervisor, use supervisor_logpath or default value if undefined

    on worker, only use worker_logpath if logmode is "mounted"

    otherwise, use client_logpath, no default value
    '''
    log_path = qbCache.jobLogRootPath
    
    if log_path is None:
        local_config = qb.localconfig()
        
        if local_config.get('client_logpath') is not None:
            log_path = local_config['client_logpath']
            
        elif qbUtils.isLocalSupervisorRunning():
            # on supervisor
            log_path = local_config.get('supervisor_logpath', qb.QB_SUPERVISOR_CONFIG_DEFAULT_LOGPATH)

        elif qbUtils.isLocalWorkerRunning():
            worker_config = qb.workerconfig(socket.gethostname())

            # don't use this as an AND in the above conditional, don't want to have to fetch the
            # workerconfig if there's not a worker running locally
            if worker_config.get('worker_logmode', '') == 'mounted':
                # on worker, running logmode == 'mounted'
                log_path = worker_config.get('worker_logpath', '')
        
        qbCache.jobLogRootPath = log_path
        logging.info('Setting job log directory to %s' % qbCache.jobLogRootPath)

    return log_path


def JobLogDirCB(jobids):
    '''Open the job log directory for the selected jobs'''
    logPath = getJobLogRootPath()
    
    for jobid in jobids:
        jobLogDir = os.path.join(logPath, 'job', str((jobid/1000)*1000), str(jobid))
        if os.path.exists(jobLogDir):
            logging.info('opening job log directory: %s' % jobLogDir)
            qbUtils.os_specific_file_browser(jobLogDir)
        else:
            logging.warning('LogPath directory exists, but specific job log directory not found: %s' % jobLogDir)


def JobLogZipCB(jobids):
    '''Zip the job log directory for the selected jobs'''
    import zipfile
    import glob

    logPath = getJobLogRootPath()
    
    for jobid in jobids:
        jobLogDir = os.path.join(logPath, 'job', str((jobid/1000)*1000), str(jobid))
        if os.path.exists(jobLogDir):
            # Create zip file
            zipfilename = os.path.join(jobLogDir, '%i.zip'%jobid)
            z = zipfile.ZipFile(zipfilename, 'w')
            logfiles = [i for i in glob.glob(os.path.join(jobLogDir, '*.*')) if not i.endswith('.zip')]
            logging.info('Creating zip file %s with %i files.' % (zipfilename, len(logfiles)))
            for f in logfiles:
                z.write(f, arcname=os.path.basename(f))
            z.close()
            qbUtils.os_specific_file_browser(jobLogDir)
        else:
            logging.error('Unable to open directory "%s"'%jobLogDir)


def jobLogPathExists(jobids, *args, **kwargs):
    '''
    return False if more than 1 job selected - disable menu item for multi-selected jobs
    '''
    if len(jobids) > 1:
        return False

    else:
        pathExists = False
            
        jobid = jobids[0]
        logPath = getJobLogRootPath()
        
        if logPath:
            jobLogDir = os.path.join(logPath, 'job', str((jobid/1000)*1000), str(jobid))
            pathExists = os.path.exists(jobLogDir)

        return pathExists


def jobLogPathIsWriteable(jobids, *args, **kwargs):
    canWrite = False

    logPath = getJobLogRootPath()
    if logPath and jobLogPathExists(jobids, args, kwargs):
        jobid = jobids[0]
        jobLogDir = os.path.join(logPath, 'job', str((jobid/1000)*1000), str(jobid))
        if os.access(jobLogDir, os.W_OK):
            canWrite = True

    return canWrite
    

def JobActionPermittedCB(jobids, helperFunc, *pArgs):
    actionPermitted = False

    userHasQubePermission = helperFunc
    permission = pArgs[-1][-1]

    if qbCache.localUserIsAdmin:
        # admins can do anything
        actionPermitted = True

    else:
        user_list = list(set([qbCache.jobInfos.get(x, {}).get('user', '') for x in jobids]))
        if '' in user_list:
            user_list.remove('')
        actionPermitted = userHasQubePermission(permission, user_list)
        
        if permission == 'remove':
            # -----------------------------------------------------------
            # non-admin users can't remove jobs not in a terminal state
            # -----------------------------------------------------------
            job_statuses = set([qbCache.jobInfos.get(x, {}).get('status', '') for x in jobids])
            terminal_statuses = ['complete', 'failed', 'killed']
            if len(job_statuses.difference(terminal_statuses)) > 0:
                actionPermitted = False

    return actionPermitted


def JobActionIsValidAndPermittedCB(jobids, *pArgs):
    isValid = False

    action = [pArgs[1][0]]

    if len(pArgs[1]) == 2:
        status = pArgs[1][1]
    else:
        status = ['running']
    if isinstance(status, str):
        # convert to a tuple
        status = (status, )

    if JobActionPermittedCB(jobids, qbUtils.userHasQubePermission, action):
        for i in jobids:
            if qbCache.jobInfos.get(i, {}).get('status', '') in status:
                isValid = True
                break

    return isValid


def JobIdCopyCB(jobids):
    dataSep = {
        'space': ' ',
        'comma': ',',
        'new line': '\n'}[qbPrefs.preferences.get('clipboardDataSeparator', 'space')]
    data = wx.TextDataObject()
    data.SetText(dataSep.join([str(x) for x in jobids]))
    wx.TheClipboard.Open()
    wx.TheClipboard.SetData(data)
    wx.TheClipboard.Close()

# ====================================
# UI Creation Hook
# ====================================

def createUI():
    # Create table for job popup menu
    menus = [
        #===========================================
        #   job menu
        #===========================================
        #-------------------------------------------
        dict(menu='JobList', order=11, 
            label="Refresh", 
            callback=JobRefreshCB, 
            help='Query Supervisor for updated to selected Job(s)'),

        dict(menu='JobList', order=11, 
            label="Filter Dependencies", 
            callback=JobFilterDependsCB, 
            help='Set the search filter to display the upstream and downstream dependencies for the selected jobs'),
        #-------------------------------------------

        #-------------------------------------------
        dict(menu='JobList', order=20, label="-"),                  
        dict(menu='JobList', order=21, 
            label="Retry...", 
            callback=JobRetryCB, 
            enabled=(JobActionPermittedCB, qbUtils.userHasQubePermission, 'retry'),
            help='Retry selected Job(s)'), 
                
        dict(menu='JobList.Qshot', order=1, 
             label="Set Status: In Progress", 
             callback=lambda jobid: qshotCommand('set_status', 'ip',jobid), 
             enabled=True),
                
        dict(menu='JobList.Qshot', order=2, 
             label="Set Status: Rejected", 
             callback=lambda jobid: qshotCommand('set_status', 'rej',jobid), 
             enabled=True),

        dict(menu='JobList.Qshot', order=3, 
             label="Set Status: TechFix", 
             callback=lambda jobid: qshotCommand('set_status', 'tfix',jobid), 
             enabled=True),

        dict(menu='JobList.Qshot', order=4, 
             label="Set Status: View", 
             callback=lambda jobid: qshotCommand('set_status', 'view',jobid), 
             enabled=True),

        dict(menu='JobList.Qshot', order=5, 
             label="Set Status: To Approval", 
             callback=lambda jobid: qshotCommand('set_status', 'rev',jobid), 
             enabled=True),

        dict(menu='JobList.Qshot', order=6, 
             label="Set Status: Approved", 
             callback=lambda jobid: qshotCommand('set_status', 'apr',jobid), 
             enabled=True),

        dict(menu='JobList', order=7, label="-"), 

        dict(menu='JobList.Qshot', order=8, 
             label="Search for new versions", 
             callback=lambda jobid: qshotCommand('search_versions', '', jobid), 
             enabled=True),

        dict(menu='JobList.Qshot', order=9, 
             label="Create Note", 
             callback=lambda jobid: qshotCommand('create_note', '', jobid), 
             enabled=True),

        dict(menu='JobList', order=22, 
            label="Retry Failed Frames...", 
            callback=JobRetryFailedCB, 
            enabled=(JobActionPermittedCB, qbUtils.userHasQubePermission, 'retry'),
            help='Retry failed frames for selected Job(s)'),

        dict(menu='JobList', order=23, 
            label="Interrupt...", 
            callback=JobInterruptCB, 
            enabled=(JobActionIsValidAndPermittedCB, 'interrupt'),
            help='Interrupt some or all instances for selected Job(s)'),

        dict(menu='JobList', order=24, 
            label="Block (+ Purge)", 
            callback=JobBlockCB, 
            enabled=(JobActionIsValidAndPermittedCB, 'block', ('running','pending','suspended')),
            help='Block and remove selected Job(s) from queue'),

        dict(menu='JobList', order=24, 
            label="Block (+ Finish Current)", 
            callback=JobBlockPassiveCB, 
            enabled=(JobActionIsValidAndPermittedCB, 'block', ('running','pending','suspended')),
            help='Block selected Job(s) from queue'),

        dict(menu='JobList', order=25, 
            label="Unblock", 
            callback=JobUnblockCB, 
            enabled=(JobActionIsValidAndPermittedCB, 'unblock', 'blocked'),
            help='Unblock and put selected Job(s) back into queue'),

        dict(menu='JobList', order=26,
             label="Shove...",
             callback=JobShoveCB,
             enabled=(JobActionIsValidAndPermittedCB, 'admin', ('running','pending','suspended')),
             help='Shove Job(s)'),

        dict(menu='JobList', order=26.2,
            label="Kill...",
            callback=JobKillCB, 
            enabled=(JobActionIsValidAndPermittedCB, 'kill', ('running','pending','blocked','suspended', 'waiting')),
            help='Kill Job(s)'),

        dict(menu='JobList', order=27, 
            label="Remove...", 
            callback=JobRemoveCB, 
            enabled=(JobActionPermittedCB, qbUtils.userHasQubePermission, 'remove'),
            help='Remove Job(s) from database'),
        #-------------------------------------------

        #-------------------------------------------
        dict(menu='JobList', order=30, label="-"),                  
        dict(menu='JobList', order=31, 
            label="Prioritize...", 
            callback=JobPrioritizeCB, 
            enabled=(JobActionPermittedCB, qbUtils.userHasQubePermission, 'modify'),
            help='Adjust priority of Job(s) in queue'),

        dict(menu='JobList', order=32, 
            label="Modify...", 
            callback=JobModifyCB, 
            enabled=(JobActionPermittedCB, qbUtils.userHasQubePermission, 'modify'),
            help='Modify properties of selected Job(s)'),

        dict(menu='JobList', order=33, 
            label="Resubmit...", 
            callback=JobResubmitCB, 
            help='Submit new Job with properties of selected Job'),
        #-------------------------------------------

        #-------------------------------------------
        dict(menu='JobList', order=40, label="-"),                   
        dict(menu='JobList', order=41, 
            label="View Output...", 
            callback=JobViewTaskOutputsCB, 
            help='View output images of Job (if specified) in external viewer'),

        dict(menu='JobList', order=42, 
            label="Browse Output Dirs...", 
            callback=JobBrowseDirsTaskOutputCB, 
            help='Open filebrowser for image directories of selected jobs'),
        #-------------------------------------------

        #-------------------------------------------
        dict(menu='JobList', order=50, label="-"),                   
        dict(menu='JobList', order=51, 
            label="Execute in Local Shell...", 
            callback=JobExecuteInShellCB, 
            help='Execute the selected job from a terminal shell on the local machine.  Recommended to use Worker and logged in as rendering user.'),
        #-------------------------------------------

        #-------------------------------------------
        dict(menu='JobList', order=60, label="-"),                   
        dict(menu='JobList', order=61, 
            label="Open Job Log Dir...", 
            callback=JobLogDirCB, 
            help='Open the job log directory for this job', enabled=(jobLogPathExists,)),

        dict(menu='JobList', order=62, 
            label="Zip and Open Job Log Dir...", 
            callback=JobLogZipCB, 
            help='Zip and open containing directory for the job log of the selected job', enabled=(jobLogPathIsWriteable,)),
        #-------------------------------------------

        #-------------------------------------------
        dict(menu='JobList', order=70, label="-"),                  

        dict(menu='JobList', order=71,
             label="Copy Id's to clipboard...",
             callback=JobIdCopyCB,
             help='Copy Job Id\'s to the clipboard'),

        dict(menu='JobList', order=72,
             label="Save As...",
             callback=JobSaveAsCB,
             help='Save Job properties to file'),
        #-------------------------------------------


        #===========================================
        #   dependencyGraph menu
        #===========================================
        #-------------------------------------------
        dict(menu='JobDependencyGraph', order=11, 
            label="Refresh", 
            callback=JobRefreshCB, 
            help='Query Supervisor for updated to selected Job(s)'),

        dict(menu='JobDependencyGraph', order=11, 
            label="Select", 
            callback=JobSelectCB, 
            help='Select the specified Job for the other panels'),

        dict(menu='JobDependencyGraph', order=11, 
            label="Filter Dependencies", 
            callback=JobFilterDependsCB, 
            help='Set the search filter to display the upstream and downstream dependencies for the selected jobs'),
        #-------------------------------------------

        #-------------------------------------------
        dict(menu='JobDependencyGraph', order=20, label="-"),                  
        dict(menu='JobDependencyGraph', order=21, 
            label="Retry...", 
            callback=JobRetryCB, 
            enabled=(JobActionPermittedCB, qbUtils.userHasQubePermission, 'retry'),
            help='Retry selected Job(s)'),

        dict(menu='JobDependencyGraph', order=22, 
            label="Retry Failed Frames...", 
            callback=JobRetryFailedCB, 
            enabled=(JobActionPermittedCB, qbUtils.userHasQubePermission, 'retry'),
            help='Retry failed frames for selected Job(s)'),

        dict(menu='JobDependencyGraph', order=23, 
            label="Block (+ Remove)", 
            callback=JobBlockCB, 
            enabled=(JobActionPermittedCB, qbUtils.userHasQubePermission, 'block'),
            help='Block and remove selected Job(s) from queue'),

        dict(menu='JobDependencyGraph', order=23, 
            label="Block (+ Finish Current)", 
            callback=JobBlockPassiveCB, 
            enabled=(JobActionPermittedCB, qbUtils.userHasQubePermission, 'block'),
            help='Block selected Job(s) from queue'),

        dict(menu='JobDependencyGraph', order=24, 
            label="Unblock", 
            callback=JobUnblockCB, 
            enabled=(JobActionPermittedCB, qbUtils.userHasQubePermission, 'unblock'),
            help='Unblock and put selected Job(s) back into queue'),

        dict(menu='JobDependencyGraph', order=25, 
            label="Kill...", 
            callback=JobKillCB, 
            enabled=(JobActionPermittedCB, qbUtils.userHasQubePermission, 'kill'),
            help='Kill Job(s)'),

        dict(menu='JobDependencyGraph', order=26, 
            label="Remove...", 
            callback=JobRemoveCB, 
            enabled=(JobActionPermittedCB, qbUtils.userHasQubePermission, 'remove'),
            help='Remove Job(s) from database'),
        #-------------------------------------------
        
        #-------------------------------------------
        dict(menu='JobDependencyGraph', order=30, label="-"),                  
        dict(menu='JobDependencyGraph', order=31, 
            label="Prioritize...", 
            callback=JobPrioritizeCB, 
            enabled=(JobActionPermittedCB, qbUtils.userHasQubePermission, 'modify'),
            help='Adjust priority of Job(s) in queue'),

        dict(menu='JobDependencyGraph', order=32, 
            label="Modify...", 
            callback=JobModifyCB, 
            enabled=(JobActionPermittedCB, qbUtils.userHasQubePermission, 'modify'),
            help='Modify properties of selected Job(s)'),

        dict(menu='JobDependencyGraph', order=33, 
            label="Resubmit...", 
            callback=JobResubmitCB, 
            enabled=(JobActionPermittedCB, qbUtils.userHasQubePermission, 'submit_job'),
            help='Submit new Job with properties of selected Job'),
        #-------------------------------------------

        #-------------------------------------------
        dict(menu='JobDependencyGraph', order=40, label="-"),                   
        dict(menu='JobDependencyGraph', order=41, 
            label="View Output...", 
            callback=JobViewTaskOutputsCB, 
            help='View output images of Job (if specified) in external viewer'),

        dict(menu='JobDependencyGraph', order=42, 
            label="Browse Output Dirs...", 
            callback=JobBrowseDirsTaskOutputCB, 
            help='Open filebrowser for image directories of selected jobs'),
        #-------------------------------------------

        #-------------------------------------------
        dict(menu='JobDependencyGraph', order=50, label="-"),                   
        dict(menu='JobDependencyGraph', order=51, 
            label="Execute in Local Shell...", 
            callback=JobExecuteInShellCB, 
            help='Execute the selected job from a terminal shell on the local machine.  Recommended to use Worker and logged in as rendering user.'),
        #-------------------------------------------
        
        #-------------------------------------------
        dict(menu='JobDependencyGraph', order=60, label="-"),                   
        dict(menu='JobDependencyGraph', order=61, 
            label="Open Job Log Dir...", 
            callback=JobLogDirCB, 
            help='Open the job log directory for this job', enabled=(jobLogPathExists,)),

        dict(menu='JobDependencyGraph', order=62, 
            label="Zip and Open Job Log Dir...", 
            callback=JobLogZipCB, 
            help='Zip and open containing directory for the job log of the selected job', enabled=(jobLogPathIsWriteable,)),
        #-------------------------------------------

        #-------------------------------------------
        dict(menu='JobDependencyGraph', order=70, label="-"),                  
        dict(menu='JobDependencyGraph', order=71,
             label="Copy Id's to clipboard...",
             callback=JobIdCopyCB,
             help='Copy Job Id\'s to the clipboard'),

        dict(menu='JobDependencyGraph', order=72,
             label="Save As...",
             callback=JobSaveAsCB,
             help='Save Job properties to file'),
        #-------------------------------------------

        ]
    return menus


def qshotCommand(operation, status, jobids):
    logging.info( "setQshotStatus: %s %s, %s" % (operation, status, jobids))
    command = (r'c:\python27\python.exe c:\qvisten_pipeline\qshot-dev\qshot\programs\qube\commands.py "%s" "%s" "%s"'\
               % (operation, status, ','.join(map(str,jobids))))
    logging.info(command)
    try:
        import tempfile
        f = tempfile.gettempdir()+'/qube-%i.bat' % time.time()
        with open(f, 'w') as w:
            w.write(command)
    except Exception as err:
        logging.critical(repr(err))
    logging.info('command: '+command)

    os.startfile(f)
    logging.info("setQshotStatus done - %s" % f)
    
    ##try:
    ##    if not any(['qshot' in p for p in sys.path]):
    ##        if os.getenv('USERNAME'):
    ##            sys.path.append(r'c:\qvisten_pipeline\qshot-dev')
    ##        else:
    ##            sys.path.append(r'c:\qvisten_pipeline\qshot-dev')
    ##
    ##    import qshot.programs.qube.commands as qc
    ##    reload(qc)
    ##    import wing
    ##    wing.wing()
    ##    qc.qube_gui_command(operation, status, jobids)
    ##    logging.info( "setQshotStatus done")
    ##except Exception as err:
    ##    logging.critical(repr(err))
        


#rws04,stasjon52,rws03,sm06,rws02,sm01