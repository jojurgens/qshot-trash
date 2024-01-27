SELECT /* hello 29272 */
    IF ( LENGTH(TaskGroup.category) > 0,
	     TaskGroup.category,
		 TaskGroupDefault.category_label ) AS "taskgroup.category",
	IF ( LENGTH(TaskGroup.label) > 0,
	     TaskGroup.label,
		 TaskGroupDefault.label ) AS "taskgroup.label",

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

	SUM(hours) AS total,
	SUM(hours) / 7.5 AS total_days,

	TaskGroupDefault.id AS "taskgroupdefault_id",
	TaskGroupDefault.number AS "taskgroup.number",
    SUBSTRING_INDEX(TaskGroupDefault.category, ' ', 1) as "taskgroup.category_number",

    TaskGroup.id           AS "id",
	TaskGroup.ended        AS "taskgroup.ended",
	TaskGroup.projectname  AS "taskgroup.projectname",

	TaskWork.code AS taskgroup_name,
	TaskWork.code,
    TaskWork.username,
    TaskWork.step,

	Project.id           AS "project.id",
	Project.code         AS "project.code",
	Project.name         AS "project.name",
	Project.project_type AS "project.type",
	Project.brand        AS "project.brand",
	Project.department   AS "project.department",
	Project.status       AS "project.status",

	User.id             AS "user.id",
	User.tb             AS "user.tb",
	User.shortname      AS "user.shortname",

	Task.id             AS "task.id",
    Task.code           AS "task.code",
    Task.status         AS "task.status",
    Task.link_type      AS "task.link_type",
    Task.sequence_id    AS "task.sequence_id",
    Task.asset_id       AS "task.asset_id",

	IF ( LENGTH(Task._thumbnail) > 0,
	     Task._thumbnail,
		 TaskGroupDefault._thumbnail ) AS "_thumbnail"

FROM TaskWork
	LEFT OUTER JOIN Project          ON TaskWork.project_id           = Project.id
	LEFT OUTER JOIN User             ON TaskWork.user_id              = User.id
	LEFT OUTER JOIN Task             ON TaskWork.task_id              = Task.id
	LEFT OUTER JOIN TaskGroup        ON TaskWork.taskgroup_id         = TaskGroup.id
	LEFT OUTER JOIN TaskGroupDefault ON TaskGroup.taskgroupdefault_id = TaskGroupDefault.id
WHERE
	TaskWork.retired = FALSE
	AND TaskWork.date >= '{year}-{month}-01'
	AND TaskWork.date <= '{year}-{month}-31'
GROUP BY TaskGroup.id, TaskWork.user_id
ORDER BY TaskWork.code DESC
