SELECT
    IF ( LENGTH(TaskGroup.category) > 0,
	     TaskGroup.category,
		 TaskGroupDefault.category_label )
		 AS category,
	IF ( LENGTH(TaskGroup.label) > 0,
	     TaskGroup.label,
		 TaskGroupDefault.label )
		 AS label,
	TaskGroupDefault.number,
	TaskWork.created_by_str,
	TaskWork.taskgroup_id,
	TaskWork.id,
	TaskWork.`code`,
	TaskWork.`name`,
	TaskWork.`date`,
	TaskWork.username,
	TaskWork.step,
	TaskWork.hours,
	TaskWork.comment,
	TaskWork._metadata,
	TaskWork.project_id,
	TaskWork.taskgroup_id,
	TaskWork.task_id,
	TaskWork.user_id,
	Project.id         AS "project.id",
	Project.`code`     AS "project.code",
	Project.`name`     AS "project.name",
	Project.tb         AS "project.tb",
	Project.fm         AS "project.fm",
	Project.start_date AS "project.start_`date`",
	Project.due_date   AS "project.due_`date`",
	`User`.id          AS "user.id",
	`User`.tb          AS "user.tb",
	`User`.shortname   AS "user.shortname",
	Task.id            AS "task.id",
	Task._thumbnail    AS "task.id",
	Task.`code`        AS "task.code",
	Task.step          AS "task.id",
	Task.`status`      AS "task.status",
	Task.bid_days      AS "task.bid_days",
	Task.days_adjust   AS "task.days_adjust",
	Task.worked        AS "task.worked",
	Task.remaining     AS "task.remaining",
	Sequence.id        AS "sequence.id",
	Sequence.`code`    AS "sequence.code",
	Asset.id           AS "asset.id",
	Asset.`code`       AS "asset.code",
	Asset.type         AS "asset.type"
FROM `TaskWork`
	LEFT OUTER JOIN Project          ON Taskwork.project_id = Project.id
	LEFT OUTER JOIN `User`           ON Taskwork.user_id    = `User`.id
	LEFT OUTER JOIN Task             ON Taskwork.task_id    = Task.id
	LEFT OUTER JOIN Sequence         ON Task.sequence_id    = Sequence.id
	LEFT OUTER JOIN Asset            ON Task.asset_id       = Asset.id
	LEFT OUTER JOIN TaskGroup        ON TaskWork.taskgroup_id = TaskGroup.id
	LEFT OUTER JOIN TaskGroupDefault ON TaskGroup.taskgroupdefault_id = TaskGroupDefault.id
WHERE
	TaskWork.retired = FALSE
	AND TaskWork.`date` >= :start_date
	AND TaskWork.`date` <= :end_date
	AND `User`.shortname = :username
	GROUP BY taskwork.id
ORDER BY TaskWork.`code` DESC

