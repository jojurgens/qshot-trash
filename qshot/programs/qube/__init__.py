"""
Qshot Qube Scripts
************************

qube_cache
----------------------------

Usually called by qshot\scripts\maintenance\run_qube_batch_scripts.py.
This runs every 5 minutes on Stasjon70.

Saves various info about Qube jobs in Qshot's RenderJob table. Given a list
of job ids, creates Renderjob records for any jobs that haven't been
cached previously. Then calls ``update_jobcache()`` to update both new
cache entries and existing ones:

 * Convert Qube timestamps to datetime (should use both)
 * Update tally columns - running, complete, waiting etc
 * Saves a pickle of the job data - including agendas and subjobs
 * Runs  arnie.extract_arnold_info_from_agenda() in order to extract max cpu
   use and total memory peak values


arnold_info
--------------------

**arnold_info.extract_arnold_info_from_agenda()**
Extracts data from a job's agenda. For example: ::

  {'average_cpu_use': 90,
	'average_peak': 14682,
	'highest_cpu_use': 97,
	'highest_peak': 15318,
	'id': 204489,
	'lowest_cpu_use': 83,
	'lowest_peak': 11722,
	'name': 'kutoppen: q030.0_s007.0 - custom_fg v001 (arnold, borja) [15.3/15.3]',

Extracts info on peak memory and max cpu usage from the log for each Arnold
frame. Qube highlighting regexes must be set up for this to work.

**arnold_info.main()**

Runs ``extract_arnold_info_from_agenda()`` on all jobs since the point in
time specified by ``updatedAfter``. This can be given as number of minutes or
as a datetime instance.


arnold_read_log
----------------------------------

Extract the *machine utilization* and *total peak* entries from Arnold log files.
This is insanely slow and should not be used except on jobs that are missing
highlight regex in Qube.


scripts/qube_set_memorylimit
----------------------------------

Sets memory restriction on Arnold jobs to max value used while rendering
job up til this point

scripts/extract_jobinfo
----------------------------------
Collects bunch of info. Used by ``qube_set_memorylimit`` - can optionally add
info to job's note in Qube. Info is also displayed in Qshot's render panel - I think

scripts/set_rendertask_status_test
----------------------------------
Some kind'a system for setting statuses on render jobs in Qshot.
Don't remember quite how it works. This probably isn't in use.

qube_jobinfo
----------------------------------
Enormous pile of poo for for extracting info about jobs, subjobs and agendas
from Qube's db. This was used on Elias for various pivot table and Pandas/Jupyter
stuff, but needs a MASSIVE cleanup. Not currently in use.


qube_jobinfo3
----------------------------------
Used by render page, Qube page

## qube_db
----------------------------------
 execute_query
Execute a database query. Username and password is the same as for Qshot' database
on QMan, database name is usually 'qube' or 'pfx_dw


## commands
Various Qube commands, partly based on original Qube API code. These are
used by the Render Page.
 - JobBlockPassiveCB
 - refresh_cache
 - open_outputdir
 - play

"""

# Note to self - Qube env vars:
#   QBJOBID....................... 207228
#   QBPGRPID...................... 207228
#   QBSUBID....................... 0
#   QB_ALLOCATIONS................ host.processors=1
#   QB_DIR........................ C:\Program Files\pfx\qube\
#   QB_DOMAIN..................... qube
#   QB_JOBSLOTS................... 1
#   QB_SUPERVISOR................. qb.qvisten.no