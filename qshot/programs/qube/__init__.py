"""
# Qshot Qube Scripts
----------------------------------

## arnold_info

### extract_arnold_info_from_agenda()
  Extracts data from a job's agenda

### extract_from_arnold_logs()
  Extract the *machine utilization* and *total peak* entries from Arnold logs.
  This is insanely slow and should not be useed except on job that are missing
  proper Job Highlights.

 ### main()
   Collects bunch of info, using `extract_arnold_info_from_agenda()`. For example:

	   204507 kutoppen: q030.0_s009.0 - custom_fg v001 (arnold, borja)

	   Highest peak: 15327
	   Lowest peak:  7706
	   Average peak: 14124

	   Highest cpu use: 96
	   Lowest cpu use:  29
	   Average cpu use: 87
	   +------------+--------+-----+
	   | host       | frames | avg |
	   +------------+--------+-----+
	   | RB11       |      5 |  70 |
	   | RB14       |      7 |  47 |
	   | RB19       |      9 |  40 |
	   | RB23       |      9 |  67 |
	   | RB25       |      1 |  42 |
	   | RWS06      |      2 | 732 |
	   +------------+--------+-----+

	   +------+------------+-------+-----+------+
	   | name | host       |  peak | cpu | time |
	   +------+------------+-------+-----+------+
	   | 2801 | Rb23       | 15230 |  91 |  280 |
	   | 2802 | Stasjon46  | 14270 |  92 |  244 |
	   | 2803 | Stasjon92  | 15232 |  90 |  128 |
	   | 2804 | Stasjon92  | 15244 |  89 |   21 |
	   | 2805 | Rws06      | 15234 |  90 | 1439 |
	   +------+------------+-------+-----+------+

----------------------------------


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

## qube_cache2
Does a lot o stuff. I always forget what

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
"""