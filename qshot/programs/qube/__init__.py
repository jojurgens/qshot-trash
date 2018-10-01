"""
Qshot Qube Scripts
************************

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

## qube_cache
Does a lot of stuff. I always forget what

qube_jobinfo3
----------------------------------
A lot of code for extracting info about jobs subjobs and agendas from Qube's db. Not currently in use.


qube_jobinfo3
----------------------------------
Figures out which project and shot a render belongs to. Deprecated. We use a much simpler batch SQL script now.

----------------------------------
## qube_cache
Does a lot of stuff. I always forget what

## qube_jobinfo
Old versions - still used by api.gallery

## qube_jobinfo3
Used by render page, Qube page

## _qube_jobinfo2
Oh man what a mess

## resolve
### entities_from_jobname
Qvisten specific - attempt to figure out project, shot and pipeline step from
all the different ways Qube renders are named

### get_jobs
Funky job query that use jobinfo.py in Qube api

## qube_db
## execute_query
Execute a database query. Username and password is the same as for Qshot' database
on QMan, database name is usually 'qube' or 'pfx_dw


## commands
Various Qube commands, partly based on original Qube API code. These are
used by the Render Page. Some are deprecated.
 - qube_gui_command
 - search_versions
 - set_task_status
 - entities_from_jobname
 - __load_notes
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


##
##	   204507 kutoppen: q030.0_s009.0 - custom_fg v001 (arnold, borja)
##
##	   Highest peak: 15327
##	   Lowest peak:  7706
##	   Average peak: 14124
##
##	   Highest cpu use: 96
##	   Lowest cpu use:  29
##	   Average cpu use: 87
##	   +------------+--------+-----+
##	   | host       | frames | avg |
##	   +------------+--------+-----+
##	   | RB11       |      5 |  70 |
##	   | RB14       |      7 |  47 |
##	   | RB19       |      9 |  40 |
##	   | RB23       |      9 |  67 |
##	   | RB25       |      1 |  42 |
##	   | RWS06      |      2 | 732 |
##	   +------------+--------+-----+
##
##	   +------+------------+-------+-----+------+
##	   | name | host       |  peak | cpu | time |
##	   +------+------------+-------+-----+------+
##	   | 2801 | Rb23       | 15230 |  91 |  280 |
##	   | 2802 | Stasjon46  | 14270 |  92 |  244 |
##	   | 2803 | Stasjon92  | 15232 |  90 |  128 |
##	   | 2804 | Stasjon92  | 15244 |  89 |   21 |
##	   | 2805 | Rws06      | 15234 |  90 | 1439 |
##	   +------+------------+-------+-----+------+