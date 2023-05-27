SELECT /* hello 29272 */
    IF ( LENGTH(TaskGroup.category) > 0,
	     TaskGroup.category,
		 TaskGroupDefault.category_label )
		 AS "taskgroup.category",
	IF ( LENGTH(TaskGroup.label) > 0,
	     TaskGroup.label,
		 TaskGroupDefault.label )
		 AS "taskgroup.label",


    IFNULL(MAX(CASE WHEN DATE = '{year}-{month}-01' THEN HOURS END), '') AS "1",
    IFNULL(MAX(CASE WHEN DATE = '{year}-{month}-02' THEN HOURS END), '') AS "2",
    IFNULL(MAX(CASE WHEN DATE = '{year}-{month}-03' THEN HOURS END), '') AS "3",
    IFNULL(MAX(CASE WHEN DATE = '{year}-{month}-04' THEN HOURS END), '') AS "4",
    IFNULL(MAX(CASE WHEN DATE = '{year}-{month}-05' THEN HOURS END), '') AS "5",
    IFNULL(MAX(CASE WHEN DATE = '{year}-{month}-06' THEN HOURS END), '') AS "6",
    IFNULL(MAX(CASE WHEN DATE = '{year}-{month}-07' THEN HOURS END), '') AS "7",
    IFNULL(MAX(CASE WHEN DATE = '{year}-{month}-08' THEN HOURS END), '') AS "8",
    IFNULL(MAX(CASE WHEN DATE = '{year}-{month}-09' THEN HOURS END), '') AS "9",
    IFNULL(MAX(CASE WHEN DATE = '{year}-{month}-10' THEN HOURS END), '') AS "10",
    IFNULL(MAX(CASE WHEN DATE = '{year}-{month}-11' THEN HOURS END), '') AS "11",
    IFNULL(MAX(CASE WHEN DATE = '{year}-{month}-12' THEN HOURS END), '') AS "12",
    IFNULL(MAX(CASE WHEN DATE = '{year}-{month}-13' THEN HOURS END), '') AS "13",
    IFNULL(MAX(CASE WHEN DATE = '{year}-{month}-14' THEN HOURS END), '') AS "14",
    IFNULL(MAX(CASE WHEN DATE = '{year}-{month}-15' THEN HOURS END), '') AS "15",
    IFNULL(MAX(CASE WHEN DATE = '{year}-{month}-16' THEN HOURS END), '') AS "16",
    IFNULL(MAX(CASE WHEN DATE = '{year}-{month}-17' THEN HOURS END), '') AS "17",
    IFNULL(MAX(CASE WHEN DATE = '{year}-{month}-18' THEN HOURS END), '') AS "18",
    IFNULL(MAX(CASE WHEN DATE = '{year}-{month}-19' THEN HOURS END), '') AS "19",
    IFNULL(MAX(CASE WHEN DATE = '{year}-{month}-20' THEN HOURS END), '') AS "20",
    IFNULL(MAX(CASE WHEN DATE = '{year}-{month}-21' THEN HOURS END), '') AS "21",
    IFNULL(MAX(CASE WHEN DATE = '{year}-{month}-22' THEN HOURS END), '') AS "22",
    IFNULL(MAX(CASE WHEN DATE = '{year}-{month}-23' THEN HOURS END), '') AS "23",
    IFNULL(MAX(CASE WHEN DATE = '{year}-{month}-24' THEN HOURS END), '') AS "24",
    IFNULL(MAX(CASE WHEN DATE = '{year}-{month}-25' THEN HOURS END), '') AS "25",
    IFNULL(MAX(CASE WHEN DATE = '{year}-{month}-26' THEN HOURS END), '') AS "26",
    IFNULL(MAX(CASE WHEN DATE = '{year}-{month}-26' THEN HOURS END), '') AS "26",
    IFNULL(MAX(CASE WHEN DATE = '{year}-{month}-27' THEN HOURS END), '') AS "27",
    IFNULL(MAX(CASE WHEN DATE = '{year}-{month}-28' THEN HOURS END), '') AS "28",
    IFNULL(MAX(CASE WHEN DATE = '{year}-{month}-29' THEN HOURS END), '') AS "29",
    IFNULL(MAX(CASE WHEN DATE = '{year}-{month}-30' THEN HOURS END), '') AS "30",
    IFNULL(MAX(CASE WHEN DATE = '{year}-{month}-31' THEN HOURS END), '') AS "31",


	TaskGroupDefault.number AS "taskgroup.number",
    SUBSTRING_INDEX(TaskGroupDefault.category, ' ', 1) as "taskgroup.category_number",

TaskGroup.id            AS "id",
	#TaskGroup.start_date    AS "taskgroup.start_date",
	#TaskGroup.end_date      AS "taskgroup.end_date",
	TaskGroup.ended         AS "taskgroup.ended",

	#TaskWork.created_by_str,
	#TaskWork.taskgroup_id,
	#TaskWork.id,
TaskWork.code AS taskgroup_name,
TaskWork.code ,
	#TaskWork.name,
	#TaskWork.date,
TaskWork.username,
TaskWork.step,
	#TaskWork.hours,
	#TaskWork.comment,
	#TaskWork._metadata,

	Project.id         AS "project.id",
	Project.code       AS "project.code",
	Project.name       AS "project.name",
	Project.project_type       AS "project.type",
	Project.brand      AS "project.brand",
	#Project.tb         AS "project.tb",
	#Project.fm         AS "project.fm",
	#Project.start_date AS "project.start_date",
	#Project.due_date   AS "project.due_date",

	User.id          AS "user.id",
	#User.tb          AS "user.tb",
	User.shortname   AS "user.shortname",

	Task.id            AS "task.id",
	#Task._thumbnail    AS "task.thumbnail",
	Task.code          AS "task.code",
	Task.step          AS "task.step",
	#Task.retired       AS "task.retired",
	#Task.status        AS "task.status",
	#Task.bid_days      AS "task.bid_days",
	#Task.days_adjust   AS "task.days_adjust",
	#Task.worked        AS "task.worked",
	#Task.remaining     AS "task.remaining",
	#Task.link_type     AS "task.link_type",

	Sequence.id        AS "sequence.id",
	Sequence.code      AS "sequence.code",
	Sequence.title      AS "sequence.title",

	Asset.id           AS "asset.id",
	Asset.code         AS "asset.code",
	Asset.type         AS "asset.type"

FROM TaskWork
	LEFT OUTER JOIN Project          ON TaskWork.project_id = Project.id
	LEFT OUTER JOIN User             ON TaskWork.user_id    = User.id
	LEFT OUTER JOIN Task             ON TaskWork.task_id    = Task.id
	LEFT OUTER JOIN Sequence         ON Task.sequence_id    = Sequence.id
	LEFT OUTER JOIN Asset            ON Task.asset_id       = Asset.id
	LEFT OUTER JOIN TaskGroup        ON TaskWork.taskgroup_id = TaskGroup.id
	LEFT OUTER JOIN TaskGroupDefault ON TaskGroup.taskgroupdefault_id = TaskGroupDefault.id
WHERE
	TaskWork.retired = FALSE
	AND TaskWork.date >= '{year}-{month}-01'
	AND TaskWork.date <= '{year}-{month}-31'
GROUP BY taskgroup.id
ORDER BY TaskWork.code DESC