class MsPropertyMixin(object):

	def AppendNotes(self):
		return self.obj.AppendNotes()
	def Delete(self):
		return self.obj.Delete()
	def GetField(self):
		return self.obj.GetField()
	def LinkPredecessors(self):
		return self.obj.LinkPredecessors()
	def LinkSuccessors(self):
		return self.obj.LinkSuccessors()
	def OutlineHideSubTasks (self):
		return self.obj.OutlineHideSubTasks()
	def OutlineIndent (self):
		return self.obj.OutlineIndent()
	def OutlineOutdent(self):
		return self.obj.OutlineOutdent()
	def OutlineShowAllTasks(self):
		return self.obj.OutlineShowAllTasks()
	def OutlineShowSubTasks(self):
		return self.obj.OutlineShowSubTasks()
	def SetField(self):
		return self.obj.SetField()
	def Split(self):
		return self.obj.Split()

	def TimeScaleData(self):
		"""
		Sets options for displaying timephased data for the task.
		https://msdn.microsoft.com/en-us/VBA/Project-VBA/articles/task-timescaledata-method-project
		"""
		return self.obj.TimeScaleData()

	def UnlinkPredecessors(self):
		"""https://msdn.microsoft.com/en-us/VBA/Project-VBA/articles/task-unlinkpredecessors-method-project"""
		return self.obj.UnlinkPredecessors()
	def UnlinkSuccessors(self):
		return self.obj.UnlinkSuccessors()

	# PROPERTIES
	@property
	def ACWP(self):
		return self.__getattr__('ACWP')
	@ACWP.setter
	def ACWP(self, value):
		self.__setattr__('ACWP', value)

	@property
	def Active(self):
		return self.__getattr__('Active')
	@Active.setter
	def Active(self, value):
		self.__setattr__('Active', value)

	@property
	def ActualCost(self):
		return self.__getattr__('ActualCost')
	@ActualCost.setter
	def ActualCost(self, value):
		self.__setattr__('ActualCost', value)

	@property
	def ActualDuration(self):
		return self.__getattr__('ActualDuration')
	@ActualDuration.setter
	def ActualDuration(self, value):
		self.__setattr__('ActualDuration', value)

	@property
	def ActualFinish(self):
		return self.__getattr__('ActualFinish')
	@ActualFinish.setter
	def ActualFinish(self, value):
		self.__setattr__('ActualFinish', value)

	@property
	def ActualOvertimeCost(self):
		return self.__getattr__('ActualOvertimeCost')
	@ActualOvertimeCost.setter
	def ActualOvertimeCost(self, value):
		self.__setattr__('ActualOvertimeCost', value)

	@property
	def ActualOvertimeWork(self):
		return self.__getattr__('ActualOvertimeWork')
	@ActualOvertimeWork.setter
	def ActualOvertimeWork(self, value):
		self.__setattr__('ActualOvertimeWork', value)

	@property
	def ActualOvertimeWorkProtected(self):
		return self.__getattr__('ActualOvertimeWorkProtected')
	@ActualOvertimeWorkProtected.setter
	def ActualOvertimeWorkProtected(self, value):
		self.__setattr__('ActualOvertimeWorkProtected', value)

	@property
	def ActualStart(self):
		return self.__getattr__('ActualStart')
	@ActualStart.setter
	def ActualStart(self, value):
		self.__setattr__('ActualStart', value)

	@property
	def ActualWork(self):
		return self.__getattr__('ActualWork')
	@ActualWork.setter
	def ActualWork(self, value):
		self.__setattr__('ActualWork', value)

	@property
	def ActualWorkProtected(self):
		return self.__getattr__('ActualWorkProtected')
	@ActualWorkProtected.setter
	def ActualWorkProtected(self, value):
		self.__setattr__('ActualWorkProtected', value)

	@property
	def Application(self):
		return self.__getattr__('Application')
	@Application.setter
	def Application(self, value):
		self.__setattr__('Application', value)

	@property
	def Assignments(self):
		return self.__getattr__('Assignments')
	@Assignments.setter
	def Assignments(self, value):
		self.__setattr__('Assignments', value)

	@property
	def BCWP(self):
		return self.__getattr__('BCWP')
	@BCWP.setter
	def BCWP(self, value):
		self.__setattr__('BCWP', value)

	@property
	def BCWS(self):
		return self.__getattr__('BCWS')
	@BCWS.setter
	def BCWS(self, value):
		self.__setattr__('BCWS', value)

	@property
	def Baseline10BudgetCost(self):
		return self.__getattr__('Baseline10BudgetCost')
	@Baseline10BudgetCost.setter
	def Baseline10BudgetCost(self, value):
		self.__setattr__('Baseline10BudgetCost', value)

	@property
	def Baseline10BudgetWork(self):
		return self.__getattr__('Baseline10BudgetWork')
	@Baseline10BudgetWork.setter
	def Baseline10BudgetWork(self, value):
		self.__setattr__('Baseline10BudgetWork', value)

	@property
	def Baseline10Cost(self):
		return self.__getattr__('Baseline10Cost')
	@Baseline10Cost.setter
	def Baseline10Cost(self, value):
		self.__setattr__('Baseline10Cost', value)

	@property
	def Baseline10DeliverableFinish(self):
		return self.__getattr__('Baseline10DeliverableFinish')
	@Baseline10DeliverableFinish.setter
	def Baseline10DeliverableFinish(self, value):
		self.__setattr__('Baseline10DeliverableFinish', value)

	@property
	def Baseline10DeliverableStart(self):
		return self.__getattr__('Baseline10DeliverableStart')
	@Baseline10DeliverableStart.setter
	def Baseline10DeliverableStart(self, value):
		self.__setattr__('Baseline10DeliverableStart', value)

	@property
	def Baseline10Duration(self):
		return self.__getattr__('Baseline10Duration')
	@Baseline10Duration.setter
	def Baseline10Duration(self, value):
		self.__setattr__('Baseline10Duration', value)

	@property
	def Baseline10DurationEstimated(self):
		return self.__getattr__('Baseline10DurationEstimated')
	@Baseline10DurationEstimated.setter
	def Baseline10DurationEstimated(self, value):
		self.__setattr__('Baseline10DurationEstimated', value)

	@property
	def Baseline10DurationText(self):
		return self.__getattr__('Baseline10DurationText')
	@Baseline10DurationText.setter
	def Baseline10DurationText(self, value):
		self.__setattr__('Baseline10DurationText', value)

	@property
	def Baseline10Finish(self):
		return self.__getattr__('Baseline10Finish')
	@Baseline10Finish.setter
	def Baseline10Finish(self, value):
		self.__setattr__('Baseline10Finish', value)

	@property
	def Baseline10FinishText(self):
		return self.__getattr__('Baseline10FinishText')
	@Baseline10FinishText.setter
	def Baseline10FinishText(self, value):
		self.__setattr__('Baseline10FinishText', value)

	@property
	def Baseline10FixedCost(self):
		return self.__getattr__('Baseline10FixedCost')
	@Baseline10FixedCost.setter
	def Baseline10FixedCost(self, value):
		self.__setattr__('Baseline10FixedCost', value)

	@property
	def Baseline10FixedCostAccrual(self):
		return self.__getattr__('Baseline10FixedCostAccrual')
	@Baseline10FixedCostAccrual.setter
	def Baseline10FixedCostAccrual(self, value):
		self.__setattr__('Baseline10FixedCostAccrual', value)

	@property
	def Baseline10Start(self):
		return self.__getattr__('Baseline10Start')
	@Baseline10Start.setter
	def Baseline10Start(self, value):
		self.__setattr__('Baseline10Start', value)

	@property
	def Baseline10StartText(self):
		return self.__getattr__('Baseline10StartText')
	@Baseline10StartText.setter
	def Baseline10StartText(self, value):
		self.__setattr__('Baseline10StartText', value)

	@property
	def Baseline10Work(self):
		return self.__getattr__('Baseline10Work')
	@Baseline10Work.setter
	def Baseline10Work(self, value):
		self.__setattr__('Baseline10Work', value)

	@property
	def Baseline1BudgetCost(self):
		return self.__getattr__('Baseline1BudgetCost')
	@Baseline1BudgetCost.setter
	def Baseline1BudgetCost(self, value):
		self.__setattr__('Baseline1BudgetCost', value)

	@property
	def Baseline1BudgetWork(self):
		return self.__getattr__('Baseline1BudgetWork')
	@Baseline1BudgetWork.setter
	def Baseline1BudgetWork(self, value):
		self.__setattr__('Baseline1BudgetWork', value)

	@property
	def Baseline1Cost(self):
		return self.__getattr__('Baseline1Cost')
	@Baseline1Cost.setter
	def Baseline1Cost(self, value):
		self.__setattr__('Baseline1Cost', value)

	@property
	def Baseline1DeliverableFinish(self):
		return self.__getattr__('Baseline1DeliverableFinish')
	@Baseline1DeliverableFinish.setter
	def Baseline1DeliverableFinish(self, value):
		self.__setattr__('Baseline1DeliverableFinish', value)

	@property
	def Baseline1DeliverableStart(self):
		return self.__getattr__('Baseline1DeliverableStart')
	@Baseline1DeliverableStart.setter
	def Baseline1DeliverableStart(self, value):
		self.__setattr__('Baseline1DeliverableStart', value)

	@property
	def Baseline1Duration(self):
		return self.__getattr__('Baseline1Duration')
	@Baseline1Duration.setter
	def Baseline1Duration(self, value):
		self.__setattr__('Baseline1Duration', value)

	@property
	def Baseline1DurationEstimated(self):
		return self.__getattr__('Baseline1DurationEstimated')
	@Baseline1DurationEstimated.setter
	def Baseline1DurationEstimated(self, value):
		self.__setattr__('Baseline1DurationEstimated', value)

	@property
	def Baseline1DurationText(self):
		return self.__getattr__('Baseline1DurationText')
	@Baseline1DurationText.setter
	def Baseline1DurationText(self, value):
		self.__setattr__('Baseline1DurationText', value)

	@property
	def Baseline1Finish(self):
		return self.__getattr__('Baseline1Finish')
	@Baseline1Finish.setter
	def Baseline1Finish(self, value):
		self.__setattr__('Baseline1Finish', value)

	@property
	def Baseline1FinishText(self):
		return self.__getattr__('Baseline1FinishText')
	@Baseline1FinishText.setter
	def Baseline1FinishText(self, value):
		self.__setattr__('Baseline1FinishText', value)

	@property
	def Baseline1FixedCost(self):
		return self.__getattr__('Baseline1FixedCost')
	@Baseline1FixedCost.setter
	def Baseline1FixedCost(self, value):
		self.__setattr__('Baseline1FixedCost', value)

	@property
	def Baseline1FixedCostAccrual(self):
		return self.__getattr__('Baseline1FixedCostAccrual')
	@Baseline1FixedCostAccrual.setter
	def Baseline1FixedCostAccrual(self, value):
		self.__setattr__('Baseline1FixedCostAccrual', value)

	@property
	def Baseline1Start(self):
		return self.__getattr__('Baseline1Start')
	@Baseline1Start.setter
	def Baseline1Start(self, value):
		self.__setattr__('Baseline1Start', value)

	@property
	def Baseline1StartText(self):
		return self.__getattr__('Baseline1StartText')
	@Baseline1StartText.setter
	def Baseline1StartText(self, value):
		self.__setattr__('Baseline1StartText', value)

	@property
	def Baseline1Work(self):
		return self.__getattr__('Baseline1Work')
	@Baseline1Work.setter
	def Baseline1Work(self, value):
		self.__setattr__('Baseline1Work', value)

	@property
	def Baseline2BudgetCost(self):
		return self.__getattr__('Baseline2BudgetCost')
	@Baseline2BudgetCost.setter
	def Baseline2BudgetCost(self, value):
		self.__setattr__('Baseline2BudgetCost', value)

	@property
	def Baseline2BudgetWork(self):
		return self.__getattr__('Baseline2BudgetWork')
	@Baseline2BudgetWork.setter
	def Baseline2BudgetWork(self, value):
		self.__setattr__('Baseline2BudgetWork', value)

	@property
	def Baseline2Cost(self):
		return self.__getattr__('Baseline2Cost')
	@Baseline2Cost.setter
	def Baseline2Cost(self, value):
		self.__setattr__('Baseline2Cost', value)

	@property
	def Baseline2DeliverableFinish(self):
		return self.__getattr__('Baseline2DeliverableFinish')
	@Baseline2DeliverableFinish.setter
	def Baseline2DeliverableFinish(self, value):
		self.__setattr__('Baseline2DeliverableFinish', value)

	@property
	def Baseline2DeliverableStart(self):
		return self.__getattr__('Baseline2DeliverableStart')
	@Baseline2DeliverableStart.setter
	def Baseline2DeliverableStart(self, value):
		self.__setattr__('Baseline2DeliverableStart', value)

	@property
	def Baseline2Duration(self):
		return self.__getattr__('Baseline2Duration')
	@Baseline2Duration.setter
	def Baseline2Duration(self, value):
		self.__setattr__('Baseline2Duration', value)

	@property
	def Baseline2DurationEstimated(self):
		return self.__getattr__('Baseline2DurationEstimated')
	@Baseline2DurationEstimated.setter
	def Baseline2DurationEstimated(self, value):
		self.__setattr__('Baseline2DurationEstimated', value)

	@property
	def Baseline2DurationText(self):
		return self.__getattr__('Baseline2DurationText')
	@Baseline2DurationText.setter
	def Baseline2DurationText(self, value):
		self.__setattr__('Baseline2DurationText', value)

	@property
	def Baseline2Finish(self):
		return self.__getattr__('Baseline2Finish')
	@Baseline2Finish.setter
	def Baseline2Finish(self, value):
		self.__setattr__('Baseline2Finish', value)

	@property
	def Baseline2FinishText(self):
		return self.__getattr__('Baseline2FinishText')
	@Baseline2FinishText.setter
	def Baseline2FinishText(self, value):
		self.__setattr__('Baseline2FinishText', value)

	@property
	def Baseline2FixedCost(self):
		return self.__getattr__('Baseline2FixedCost')
	@Baseline2FixedCost.setter
	def Baseline2FixedCost(self, value):
		self.__setattr__('Baseline2FixedCost', value)

	@property
	def Baseline2FixedCostAccrual(self):
		return self.__getattr__('Baseline2FixedCostAccrual')
	@Baseline2FixedCostAccrual.setter
	def Baseline2FixedCostAccrual(self, value):
		self.__setattr__('Baseline2FixedCostAccrual', value)

	@property
	def Baseline2Start(self):
		return self.__getattr__('Baseline2Start')
	@Baseline2Start.setter
	def Baseline2Start(self, value):
		self.__setattr__('Baseline2Start', value)

	@property
	def Baseline2StartText(self):
		return self.__getattr__('Baseline2StartText')
	@Baseline2StartText.setter
	def Baseline2StartText(self, value):
		self.__setattr__('Baseline2StartText', value)

	@property
	def Baseline2Work(self):
		return self.__getattr__('Baseline2Work')
	@Baseline2Work.setter
	def Baseline2Work(self, value):
		self.__setattr__('Baseline2Work', value)

	@property
	def Baseline3BudgetCost(self):
		return self.__getattr__('Baseline3BudgetCost')
	@Baseline3BudgetCost.setter
	def Baseline3BudgetCost(self, value):
		self.__setattr__('Baseline3BudgetCost', value)

	@property
	def Baseline3BudgetWork(self):
		return self.__getattr__('Baseline3BudgetWork')
	@Baseline3BudgetWork.setter
	def Baseline3BudgetWork(self, value):
		self.__setattr__('Baseline3BudgetWork', value)

	@property
	def Baseline3Cost(self):
		return self.__getattr__('Baseline3Cost')
	@Baseline3Cost.setter
	def Baseline3Cost(self, value):
		self.__setattr__('Baseline3Cost', value)

	@property
	def Baseline3DeliverableFinish(self):
		return self.__getattr__('Baseline3DeliverableFinish')
	@Baseline3DeliverableFinish.setter
	def Baseline3DeliverableFinish(self, value):
		self.__setattr__('Baseline3DeliverableFinish', value)

	@property
	def Baseline3DeliverableStart(self):
		return self.__getattr__('Baseline3DeliverableStart')
	@Baseline3DeliverableStart.setter
	def Baseline3DeliverableStart(self, value):
		self.__setattr__('Baseline3DeliverableStart', value)

	@property
	def Baseline3Duration(self):
		return self.__getattr__('Baseline3Duration')
	@Baseline3Duration.setter
	def Baseline3Duration(self, value):
		self.__setattr__('Baseline3Duration', value)

	@property
	def Baseline3DurationEstimated(self):
		return self.__getattr__('Baseline3DurationEstimated')
	@Baseline3DurationEstimated.setter
	def Baseline3DurationEstimated(self, value):
		self.__setattr__('Baseline3DurationEstimated', value)

	@property
	def Baseline3DurationText(self):
		return self.__getattr__('Baseline3DurationText')
	@Baseline3DurationText.setter
	def Baseline3DurationText(self, value):
		self.__setattr__('Baseline3DurationText', value)

	@property
	def Baseline3Finish(self):
		return self.__getattr__('Baseline3Finish')
	@Baseline3Finish.setter
	def Baseline3Finish(self, value):
		self.__setattr__('Baseline3Finish', value)

	@property
	def Baseline3FinishText(self):
		return self.__getattr__('Baseline3FinishText')
	@Baseline3FinishText.setter
	def Baseline3FinishText(self, value):
		self.__setattr__('Baseline3FinishText', value)

	@property
	def Baseline3FixedCost(self):
		return self.__getattr__('Baseline3FixedCost')
	@Baseline3FixedCost.setter
	def Baseline3FixedCost(self, value):
		self.__setattr__('Baseline3FixedCost', value)

	@property
	def Baseline3FixedCostAccrual(self):
		return self.__getattr__('Baseline3FixedCostAccrual')
	@Baseline3FixedCostAccrual.setter
	def Baseline3FixedCostAccrual(self, value):
		self.__setattr__('Baseline3FixedCostAccrual', value)

	@property
	def Baseline3Start(self):
		return self.__getattr__('Baseline3Start')
	@Baseline3Start.setter
	def Baseline3Start(self, value):
		self.__setattr__('Baseline3Start', value)

	@property
	def Baseline3StartText(self):
		return self.__getattr__('Baseline3StartText')
	@Baseline3StartText.setter
	def Baseline3StartText(self, value):
		self.__setattr__('Baseline3StartText', value)

	@property
	def Baseline3Work(self):
		return self.__getattr__('Baseline3Work')
	@Baseline3Work.setter
	def Baseline3Work(self, value):
		self.__setattr__('Baseline3Work', value)

	@property
	def Baseline4BudgetCost(self):
		return self.__getattr__('Baseline4BudgetCost')
	@Baseline4BudgetCost.setter
	def Baseline4BudgetCost(self, value):
		self.__setattr__('Baseline4BudgetCost', value)

	@property
	def Baseline4BudgetWork(self):
		return self.__getattr__('Baseline4BudgetWork')
	@Baseline4BudgetWork.setter
	def Baseline4BudgetWork(self, value):
		self.__setattr__('Baseline4BudgetWork', value)

	@property
	def Baseline4Cost(self):
		return self.__getattr__('Baseline4Cost')
	@Baseline4Cost.setter
	def Baseline4Cost(self, value):
		self.__setattr__('Baseline4Cost', value)

	@property
	def Baseline4DeliverableFinish(self):
		return self.__getattr__('Baseline4DeliverableFinish')
	@Baseline4DeliverableFinish.setter
	def Baseline4DeliverableFinish(self, value):
		self.__setattr__('Baseline4DeliverableFinish', value)

	@property
	def Baseline4DeliverableStart(self):
		return self.__getattr__('Baseline4DeliverableStart')
	@Baseline4DeliverableStart.setter
	def Baseline4DeliverableStart(self, value):
		self.__setattr__('Baseline4DeliverableStart', value)

	@property
	def Baseline4Duration(self):
		return self.__getattr__('Baseline4Duration')
	@Baseline4Duration.setter
	def Baseline4Duration(self, value):
		self.__setattr__('Baseline4Duration', value)

	@property
	def Baseline4DurationEstimated(self):
		return self.__getattr__('Baseline4DurationEstimated')
	@Baseline4DurationEstimated.setter
	def Baseline4DurationEstimated(self, value):
		self.__setattr__('Baseline4DurationEstimated', value)

	@property
	def Baseline4DurationText(self):
		return self.__getattr__('Baseline4DurationText')
	@Baseline4DurationText.setter
	def Baseline4DurationText(self, value):
		self.__setattr__('Baseline4DurationText', value)

	@property
	def Baseline4Finish(self):
		return self.__getattr__('Baseline4Finish')
	@Baseline4Finish.setter
	def Baseline4Finish(self, value):
		self.__setattr__('Baseline4Finish', value)

	@property
	def Baseline4FinishText(self):
		return self.__getattr__('Baseline4FinishText')
	@Baseline4FinishText.setter
	def Baseline4FinishText(self, value):
		self.__setattr__('Baseline4FinishText', value)

	@property
	def Baseline4FixedCost(self):
		return self.__getattr__('Baseline4FixedCost')
	@Baseline4FixedCost.setter
	def Baseline4FixedCost(self, value):
		self.__setattr__('Baseline4FixedCost', value)

	@property
	def Baseline4FixedCostAccrual(self):
		return self.__getattr__('Baseline4FixedCostAccrual')
	@Baseline4FixedCostAccrual.setter
	def Baseline4FixedCostAccrual(self, value):
		self.__setattr__('Baseline4FixedCostAccrual', value)

	@property
	def Baseline4Start(self):
		return self.__getattr__('Baseline4Start')
	@Baseline4Start.setter
	def Baseline4Start(self, value):
		self.__setattr__('Baseline4Start', value)

	@property
	def Baseline4StartText(self):
		return self.__getattr__('Baseline4StartText')
	@Baseline4StartText.setter
	def Baseline4StartText(self, value):
		self.__setattr__('Baseline4StartText', value)

	@property
	def Baseline4Work(self):
		return self.__getattr__('Baseline4Work')
	@Baseline4Work.setter
	def Baseline4Work(self, value):
		self.__setattr__('Baseline4Work', value)

	@property
	def Baseline5BudgetCost(self):
		return self.__getattr__('Baseline5BudgetCost')
	@Baseline5BudgetCost.setter
	def Baseline5BudgetCost(self, value):
		self.__setattr__('Baseline5BudgetCost', value)

	@property
	def Baseline5BudgetWork(self):
		return self.__getattr__('Baseline5BudgetWork')
	@Baseline5BudgetWork.setter
	def Baseline5BudgetWork(self, value):
		self.__setattr__('Baseline5BudgetWork', value)

	@property
	def Baseline5Cost(self):
		return self.__getattr__('Baseline5Cost')
	@Baseline5Cost.setter
	def Baseline5Cost(self, value):
		self.__setattr__('Baseline5Cost', value)

	@property
	def Baseline5DeliverableFinish(self):
		return self.__getattr__('Baseline5DeliverableFinish')
	@Baseline5DeliverableFinish.setter
	def Baseline5DeliverableFinish(self, value):
		self.__setattr__('Baseline5DeliverableFinish', value)

	@property
	def Baseline5DeliverableStart(self):
		return self.__getattr__('Baseline5DeliverableStart')
	@Baseline5DeliverableStart.setter
	def Baseline5DeliverableStart(self, value):
		self.__setattr__('Baseline5DeliverableStart', value)

	@property
	def Baseline5Duration(self):
		return self.__getattr__('Baseline5Duration')
	@Baseline5Duration.setter
	def Baseline5Duration(self, value):
		self.__setattr__('Baseline5Duration', value)

	@property
	def Baseline5DurationEstimated(self):
		return self.__getattr__('Baseline5DurationEstimated')
	@Baseline5DurationEstimated.setter
	def Baseline5DurationEstimated(self, value):
		self.__setattr__('Baseline5DurationEstimated', value)

	@property
	def Baseline5DurationText(self):
		return self.__getattr__('Baseline5DurationText')
	@Baseline5DurationText.setter
	def Baseline5DurationText(self, value):
		self.__setattr__('Baseline5DurationText', value)

	@property
	def Baseline5Finish(self):
		return self.__getattr__('Baseline5Finish')
	@Baseline5Finish.setter
	def Baseline5Finish(self, value):
		self.__setattr__('Baseline5Finish', value)

	@property
	def Baseline5FinishText(self):
		return self.__getattr__('Baseline5FinishText')
	@Baseline5FinishText.setter
	def Baseline5FinishText(self, value):
		self.__setattr__('Baseline5FinishText', value)

	@property
	def Baseline5FixedCost(self):
		return self.__getattr__('Baseline5FixedCost')
	@Baseline5FixedCost.setter
	def Baseline5FixedCost(self, value):
		self.__setattr__('Baseline5FixedCost', value)

	@property
	def Baseline5FixedCostAccrual(self):
		return self.__getattr__('Baseline5FixedCostAccrual')
	@Baseline5FixedCostAccrual.setter
	def Baseline5FixedCostAccrual(self, value):
		self.__setattr__('Baseline5FixedCostAccrual', value)

	@property
	def Baseline5Start(self):
		return self.__getattr__('Baseline5Start')
	@Baseline5Start.setter
	def Baseline5Start(self, value):
		self.__setattr__('Baseline5Start', value)

	@property
	def Baseline5StartText(self):
		return self.__getattr__('Baseline5StartText')
	@Baseline5StartText.setter
	def Baseline5StartText(self, value):
		self.__setattr__('Baseline5StartText', value)

	@property
	def Baseline5Work(self):
		return self.__getattr__('Baseline5Work')
	@Baseline5Work.setter
	def Baseline5Work(self, value):
		self.__setattr__('Baseline5Work', value)

	@property
	def Baseline6BudgetCost(self):
		return self.__getattr__('Baseline6BudgetCost')
	@Baseline6BudgetCost.setter
	def Baseline6BudgetCost(self, value):
		self.__setattr__('Baseline6BudgetCost', value)

	@property
	def Baseline6BudgetWork(self):
		return self.__getattr__('Baseline6BudgetWork')
	@Baseline6BudgetWork.setter
	def Baseline6BudgetWork(self, value):
		self.__setattr__('Baseline6BudgetWork', value)

	@property
	def Baseline6Cost(self):
		return self.__getattr__('Baseline6Cost')
	@Baseline6Cost.setter
	def Baseline6Cost(self, value):
		self.__setattr__('Baseline6Cost', value)

	@property
	def Baseline6DeliverableFinish(self):
		return self.__getattr__('Baseline6DeliverableFinish')
	@Baseline6DeliverableFinish.setter
	def Baseline6DeliverableFinish(self, value):
		self.__setattr__('Baseline6DeliverableFinish', value)

	@property
	def Baseline6DeliverableStart(self):
		return self.__getattr__('Baseline6DeliverableStart')
	@Baseline6DeliverableStart.setter
	def Baseline6DeliverableStart(self, value):
		self.__setattr__('Baseline6DeliverableStart', value)

	@property
	def Baseline6Duration(self):
		return self.__getattr__('Baseline6Duration')
	@Baseline6Duration.setter
	def Baseline6Duration(self, value):
		self.__setattr__('Baseline6Duration', value)

	@property
	def Baseline6DurationEstimated(self):
		return self.__getattr__('Baseline6DurationEstimated')
	@Baseline6DurationEstimated.setter
	def Baseline6DurationEstimated(self, value):
		self.__setattr__('Baseline6DurationEstimated', value)

	@property
	def Baseline6DurationText(self):
		return self.__getattr__('Baseline6DurationText')
	@Baseline6DurationText.setter
	def Baseline6DurationText(self, value):
		self.__setattr__('Baseline6DurationText', value)

	@property
	def Baseline6Finish(self):
		return self.__getattr__('Baseline6Finish')
	@Baseline6Finish.setter
	def Baseline6Finish(self, value):
		self.__setattr__('Baseline6Finish', value)

	@property
	def Baseline6FinishText(self):
		return self.__getattr__('Baseline6FinishText')
	@Baseline6FinishText.setter
	def Baseline6FinishText(self, value):
		self.__setattr__('Baseline6FinishText', value)

	@property
	def Baseline6FixedCost(self):
		return self.__getattr__('Baseline6FixedCost')
	@Baseline6FixedCost.setter
	def Baseline6FixedCost(self, value):
		self.__setattr__('Baseline6FixedCost', value)

	@property
	def Baseline6FixedCostAccrual(self):
		return self.__getattr__('Baseline6FixedCostAccrual')
	@Baseline6FixedCostAccrual.setter
	def Baseline6FixedCostAccrual(self, value):
		self.__setattr__('Baseline6FixedCostAccrual', value)

	@property
	def Baseline6Start(self):
		return self.__getattr__('Baseline6Start')
	@Baseline6Start.setter
	def Baseline6Start(self, value):
		self.__setattr__('Baseline6Start', value)

	@property
	def Baseline6StartText(self):
		return self.__getattr__('Baseline6StartText')
	@Baseline6StartText.setter
	def Baseline6StartText(self, value):
		self.__setattr__('Baseline6StartText', value)

	@property
	def Baseline6Work(self):
		return self.__getattr__('Baseline6Work')
	@Baseline6Work.setter
	def Baseline6Work(self, value):
		self.__setattr__('Baseline6Work', value)

	@property
	def Baseline7BudgetCost(self):
		return self.__getattr__('Baseline7BudgetCost')
	@Baseline7BudgetCost.setter
	def Baseline7BudgetCost(self, value):
		self.__setattr__('Baseline7BudgetCost', value)

	@property
	def Baseline7BudgetWork(self):
		return self.__getattr__('Baseline7BudgetWork')
	@Baseline7BudgetWork.setter
	def Baseline7BudgetWork(self, value):
		self.__setattr__('Baseline7BudgetWork', value)

	@property
	def Baseline7Cost(self):
		return self.__getattr__('Baseline7Cost')
	@Baseline7Cost.setter
	def Baseline7Cost(self, value):
		self.__setattr__('Baseline7Cost', value)

	@property
	def Baseline7DeliverableFinish(self):
		return self.__getattr__('Baseline7DeliverableFinish')
	@Baseline7DeliverableFinish.setter
	def Baseline7DeliverableFinish(self, value):
		self.__setattr__('Baseline7DeliverableFinish', value)

	@property
	def Baseline7DeliverableStart(self):
		return self.__getattr__('Baseline7DeliverableStart')
	@Baseline7DeliverableStart.setter
	def Baseline7DeliverableStart(self, value):
		self.__setattr__('Baseline7DeliverableStart', value)

	@property
	def Baseline7Duration(self):
		return self.__getattr__('Baseline7Duration')
	@Baseline7Duration.setter
	def Baseline7Duration(self, value):
		self.__setattr__('Baseline7Duration', value)

	@property
	def Baseline7DurationEstimated(self):
		return self.__getattr__('Baseline7DurationEstimated')
	@Baseline7DurationEstimated.setter
	def Baseline7DurationEstimated(self, value):
		self.__setattr__('Baseline7DurationEstimated', value)

	@property
	def Baseline7DurationText(self):
		return self.__getattr__('Baseline7DurationText')
	@Baseline7DurationText.setter
	def Baseline7DurationText(self, value):
		self.__setattr__('Baseline7DurationText', value)

	@property
	def Baseline7Finish(self):
		return self.__getattr__('Baseline7Finish')
	@Baseline7Finish.setter
	def Baseline7Finish(self, value):
		self.__setattr__('Baseline7Finish', value)

	@property
	def Baseline7FinishText(self):
		return self.__getattr__('Baseline7FinishText')
	@Baseline7FinishText.setter
	def Baseline7FinishText(self, value):
		self.__setattr__('Baseline7FinishText', value)

	@property
	def Baseline7FixedCost(self):
		return self.__getattr__('Baseline7FixedCost')
	@Baseline7FixedCost.setter
	def Baseline7FixedCost(self, value):
		self.__setattr__('Baseline7FixedCost', value)

	@property
	def Baseline7FixedCostAccrual(self):
		return self.__getattr__('Baseline7FixedCostAccrual')
	@Baseline7FixedCostAccrual.setter
	def Baseline7FixedCostAccrual(self, value):
		self.__setattr__('Baseline7FixedCostAccrual', value)

	@property
	def Baseline7Start(self):
		return self.__getattr__('Baseline7Start')
	@Baseline7Start.setter
	def Baseline7Start(self, value):
		self.__setattr__('Baseline7Start', value)

	@property
	def Baseline7StartText(self):
		return self.__getattr__('Baseline7StartText')
	@Baseline7StartText.setter
	def Baseline7StartText(self, value):
		self.__setattr__('Baseline7StartText', value)

	@property
	def Baseline7Work(self):
		return self.__getattr__('Baseline7Work')
	@Baseline7Work.setter
	def Baseline7Work(self, value):
		self.__setattr__('Baseline7Work', value)

	@property
	def Baseline8BudgetCost(self):
		return self.__getattr__('Baseline8BudgetCost')
	@Baseline8BudgetCost.setter
	def Baseline8BudgetCost(self, value):
		self.__setattr__('Baseline8BudgetCost', value)

	@property
	def Baseline8BudgetWork(self):
		return self.__getattr__('Baseline8BudgetWork')
	@Baseline8BudgetWork.setter
	def Baseline8BudgetWork(self, value):
		self.__setattr__('Baseline8BudgetWork', value)

	@property
	def Baseline8Cost(self):
		return self.__getattr__('Baseline8Cost')
	@Baseline8Cost.setter
	def Baseline8Cost(self, value):
		self.__setattr__('Baseline8Cost', value)

	@property
	def Baseline8DeliverableFinish(self):
		return self.__getattr__('Baseline8DeliverableFinish')
	@Baseline8DeliverableFinish.setter
	def Baseline8DeliverableFinish(self, value):
		self.__setattr__('Baseline8DeliverableFinish', value)

	@property
	def Baseline8DeliverableStart(self):
		return self.__getattr__('Baseline8DeliverableStart')
	@Baseline8DeliverableStart.setter
	def Baseline8DeliverableStart(self, value):
		self.__setattr__('Baseline8DeliverableStart', value)

	@property
	def Baseline8Duration(self):
		return self.__getattr__('Baseline8Duration')
	@Baseline8Duration.setter
	def Baseline8Duration(self, value):
		self.__setattr__('Baseline8Duration', value)

	@property
	def Baseline8DurationEstimated(self):
		return self.__getattr__('Baseline8DurationEstimated')
	@Baseline8DurationEstimated.setter
	def Baseline8DurationEstimated(self, value):
		self.__setattr__('Baseline8DurationEstimated', value)

	@property
	def Baseline8DurationText(self):
		return self.__getattr__('Baseline8DurationText')
	@Baseline8DurationText.setter
	def Baseline8DurationText(self, value):
		self.__setattr__('Baseline8DurationText', value)

	@property
	def Baseline8Finish(self):
		return self.__getattr__('Baseline8Finish')
	@Baseline8Finish.setter
	def Baseline8Finish(self, value):
		self.__setattr__('Baseline8Finish', value)

	@property
	def Baseline8FinishText(self):
		return self.__getattr__('Baseline8FinishText')
	@Baseline8FinishText.setter
	def Baseline8FinishText(self, value):
		self.__setattr__('Baseline8FinishText', value)

	@property
	def Baseline8FixedCost(self):
		return self.__getattr__('Baseline8FixedCost')
	@Baseline8FixedCost.setter
	def Baseline8FixedCost(self, value):
		self.__setattr__('Baseline8FixedCost', value)

	@property
	def Baseline8FixedCostAccrual(self):
		return self.__getattr__('Baseline8FixedCostAccrual')
	@Baseline8FixedCostAccrual.setter
	def Baseline8FixedCostAccrual(self, value):
		self.__setattr__('Baseline8FixedCostAccrual', value)

	@property
	def Baseline8Start(self):
		return self.__getattr__('Baseline8Start')
	@Baseline8Start.setter
	def Baseline8Start(self, value):
		self.__setattr__('Baseline8Start', value)

	@property
	def Baseline8StartText(self):
		return self.__getattr__('Baseline8StartText')
	@Baseline8StartText.setter
	def Baseline8StartText(self, value):
		self.__setattr__('Baseline8StartText', value)

	@property
	def Baseline8Work(self):
		return self.__getattr__('Baseline8Work')
	@Baseline8Work.setter
	def Baseline8Work(self, value):
		self.__setattr__('Baseline8Work', value)

	@property
	def Baseline9BudgetCost(self):
		return self.__getattr__('Baseline9BudgetCost')
	@Baseline9BudgetCost.setter
	def Baseline9BudgetCost(self, value):
		self.__setattr__('Baseline9BudgetCost', value)

	@property
	def Baseline9BudgetWork(self):
		return self.__getattr__('Baseline9BudgetWork')
	@Baseline9BudgetWork.setter
	def Baseline9BudgetWork(self, value):
		self.__setattr__('Baseline9BudgetWork', value)

	@property
	def Baseline9Cost(self):
		return self.__getattr__('Baseline9Cost')
	@Baseline9Cost.setter
	def Baseline9Cost(self, value):
		self.__setattr__('Baseline9Cost', value)

	@property
	def Baseline9DeliverableFinish(self):
		return self.__getattr__('Baseline9DeliverableFinish')
	@Baseline9DeliverableFinish.setter
	def Baseline9DeliverableFinish(self, value):
		self.__setattr__('Baseline9DeliverableFinish', value)

	@property
	def Baseline9DeliverableStart(self):
		return self.__getattr__('Baseline9DeliverableStart')
	@Baseline9DeliverableStart.setter
	def Baseline9DeliverableStart(self, value):
		self.__setattr__('Baseline9DeliverableStart', value)

	@property
	def Baseline9Duration(self):
		return self.__getattr__('Baseline9Duration')
	@Baseline9Duration.setter
	def Baseline9Duration(self, value):
		self.__setattr__('Baseline9Duration', value)

	@property
	def Baseline9DurationEstimated(self):
		return self.__getattr__('Baseline9DurationEstimated')
	@Baseline9DurationEstimated.setter
	def Baseline9DurationEstimated(self, value):
		self.__setattr__('Baseline9DurationEstimated', value)

	@property
	def Baseline9DurationText(self):
		return self.__getattr__('Baseline9DurationText')
	@Baseline9DurationText.setter
	def Baseline9DurationText(self, value):
		self.__setattr__('Baseline9DurationText', value)

	@property
	def Baseline9Finish(self):
		return self.__getattr__('Baseline9Finish')
	@Baseline9Finish.setter
	def Baseline9Finish(self, value):
		self.__setattr__('Baseline9Finish', value)

	@property
	def Baseline9FinishText(self):
		return self.__getattr__('Baseline9FinishText')
	@Baseline9FinishText.setter
	def Baseline9FinishText(self, value):
		self.__setattr__('Baseline9FinishText', value)

	@property
	def Baseline9FixedCost(self):
		return self.__getattr__('Baseline9FixedCost')
	@Baseline9FixedCost.setter
	def Baseline9FixedCost(self, value):
		self.__setattr__('Baseline9FixedCost', value)

	@property
	def Baseline9FixedCostAccrual(self):
		return self.__getattr__('Baseline9FixedCostAccrual')
	@Baseline9FixedCostAccrual.setter
	def Baseline9FixedCostAccrual(self, value):
		self.__setattr__('Baseline9FixedCostAccrual', value)

	@property
	def Baseline9Start(self):
		return self.__getattr__('Baseline9Start')
	@Baseline9Start.setter
	def Baseline9Start(self, value):
		self.__setattr__('Baseline9Start', value)

	@property
	def Baseline9StartText(self):
		return self.__getattr__('Baseline9StartText')
	@Baseline9StartText.setter
	def Baseline9StartText(self, value):
		self.__setattr__('Baseline9StartText', value)

	@property
	def Baseline9Work(self):
		return self.__getattr__('Baseline9Work')
	@Baseline9Work.setter
	def Baseline9Work(self, value):
		self.__setattr__('Baseline9Work', value)

	@property
	def BaselineBudgetCost(self):
		return self.__getattr__('BaselineBudgetCost')
	@BaselineBudgetCost.setter
	def BaselineBudgetCost(self, value):
		self.__setattr__('BaselineBudgetCost', value)

	@property
	def BaselineBudgetWork(self):
		return self.__getattr__('BaselineBudgetWork')
	@BaselineBudgetWork.setter
	def BaselineBudgetWork(self, value):
		self.__setattr__('BaselineBudgetWork', value)

	@property
	def BaselineCost(self):
		return self.__getattr__('BaselineCost')
	@BaselineCost.setter
	def BaselineCost(self, value):
		self.__setattr__('BaselineCost', value)

	@property
	def BaselineDeliverableFinish(self):
		return self.__getattr__('BaselineDeliverableFinish')
	@BaselineDeliverableFinish.setter
	def BaselineDeliverableFinish(self, value):
		self.__setattr__('BaselineDeliverableFinish', value)

	@property
	def BaselineDeliverableStart(self):
		return self.__getattr__('BaselineDeliverableStart')
	@BaselineDeliverableStart.setter
	def BaselineDeliverableStart(self, value):
		self.__setattr__('BaselineDeliverableStart', value)

	@property
	def BaselineDuration(self):
		return self.__getattr__('BaselineDuration')
	@BaselineDuration.setter
	def BaselineDuration(self, value):
		self.__setattr__('BaselineDuration', value)

	@property
	def BaselineDurationEstimated(self):
		return self.__getattr__('BaselineDurationEstimated')
	@BaselineDurationEstimated.setter
	def BaselineDurationEstimated(self, value):
		self.__setattr__('BaselineDurationEstimated', value)

	@property
	def BaselineDurationText(self):
		return self.__getattr__('BaselineDurationText')
	@BaselineDurationText.setter
	def BaselineDurationText(self, value):
		self.__setattr__('BaselineDurationText', value)

	@property
	def BaselineFinish(self):
		return self.__getattr__('BaselineFinish')
	@BaselineFinish.setter
	def BaselineFinish(self, value):
		self.__setattr__('BaselineFinish', value)

	@property
	def BaselineFinishText(self):
		return self.__getattr__('BaselineFinishText')
	@BaselineFinishText.setter
	def BaselineFinishText(self, value):
		self.__setattr__('BaselineFinishText', value)

	@property
	def BaselineFixedCost(self):
		return self.__getattr__('BaselineFixedCost')
	@BaselineFixedCost.setter
	def BaselineFixedCost(self, value):
		self.__setattr__('BaselineFixedCost', value)

	@property
	def BaselineFixedCostAccrual(self):
		return self.__getattr__('BaselineFixedCostAccrual')
	@BaselineFixedCostAccrual.setter
	def BaselineFixedCostAccrual(self, value):
		self.__setattr__('BaselineFixedCostAccrual', value)

	@property
	def BaselineStart(self):
		return self.__getattr__('BaselineStart')
	@BaselineStart.setter
	def BaselineStart(self, value):
		self.__setattr__('BaselineStart', value)

	@property
	def BaselineStartText(self):
		return self.__getattr__('BaselineStartText')
	@BaselineStartText.setter
	def BaselineStartText(self, value):
		self.__setattr__('BaselineStartText', value)

	@property
	def BaselineWork(self):
		return self.__getattr__('BaselineWork')
	@BaselineWork.setter
	def BaselineWork(self, value):
		self.__setattr__('BaselineWork', value)

	@property
	def BudgetCost(self):
		return self.__getattr__('BudgetCost')
	@BudgetCost.setter
	def BudgetCost(self, value):
		self.__setattr__('BudgetCost', value)

	@property
	def BudgetWork(self):
		return self.__getattr__('BudgetWork')
	@BudgetWork.setter
	def BudgetWork(self, value):
		self.__setattr__('BudgetWork', value)

	@property
	def CPI(self):
		return self.__getattr__('CPI')
	@CPI.setter
	def CPI(self, value):
		self.__setattr__('CPI', value)

	@property
	def CV(self):
		return self.__getattr__('CV')
	@CV.setter
	def CV(self, value):
		self.__setattr__('CV', value)

	@property
	def CVPercent(self):
		return self.__getattr__('CVPercent')
	@CVPercent.setter
	def CVPercent(self, value):
		self.__setattr__('CVPercent', value)

	@property
	def Calendar(self):
		return self.__getattr__('Calendar')
	@Calendar.setter
	def Calendar(self, value):
		self.__setattr__('Calendar', value)

	@property
	def CalendarGuid(self):
		return self.__getattr__('CalendarGuid')
	@CalendarGuid.setter
	def CalendarGuid(self, value):
		self.__setattr__('CalendarGuid', value)

	@property
	def CalendarObject(self):
		return self.__getattr__('CalendarObject')
	@CalendarObject.setter
	def CalendarObject(self, value):
		self.__setattr__('CalendarObject', value)

	@property
	def Confirmed(self):
		return self.__getattr__('Confirmed')
	@Confirmed.setter
	def Confirmed(self, value):
		self.__setattr__('Confirmed', value)

	@property
	def ConstraintDate(self):
		return self.__getattr__('ConstraintDate')
	@ConstraintDate.setter
	def ConstraintDate(self, value):
		self.__setattr__('ConstraintDate', value)

	@property
	def ConstraintType(self):
		return self.__getattr__('ConstraintType')
	@ConstraintType.setter
	def ConstraintType(self, value):
		self.__setattr__('ConstraintType', value)

	@property
	def Contact(self):
		return self.__getattr__('Contact')
	@Contact.setter
	def Contact(self, value):
		self.__setattr__('Contact', value)

	@property
	def Cost(self):
		return self.__getattr__('Cost')
	@Cost.setter
	def Cost(self, value):
		self.__setattr__('Cost', value)

	@property
	def Cost1(self):
		return self.__getattr__('Cost1')
	@Cost1.setter
	def Cost1(self, value):
		self.__setattr__('Cost1', value)

	@property
	def Cost10(self):
		return self.__getattr__('Cost10')
	@Cost10.setter
	def Cost10(self, value):
		self.__setattr__('Cost10', value)

	@property
	def Cost2(self):
		return self.__getattr__('Cost2')
	@Cost2.setter
	def Cost2(self, value):
		self.__setattr__('Cost2', value)

	@property
	def Cost3(self):
		return self.__getattr__('Cost3')
	@Cost3.setter
	def Cost3(self, value):
		self.__setattr__('Cost3', value)

	@property
	def Cost4(self):
		return self.__getattr__('Cost4')
	@Cost4.setter
	def Cost4(self, value):
		self.__setattr__('Cost4', value)

	@property
	def Cost5(self):
		return self.__getattr__('Cost5')
	@Cost5.setter
	def Cost5(self, value):
		self.__setattr__('Cost5', value)

	@property
	def Cost6(self):
		return self.__getattr__('Cost6')
	@Cost6.setter
	def Cost6(self, value):
		self.__setattr__('Cost6', value)

	@property
	def Cost7(self):
		return self.__getattr__('Cost7')
	@Cost7.setter
	def Cost7(self, value):
		self.__setattr__('Cost7', value)

	@property
	def Cost8(self):
		return self.__getattr__('Cost8')
	@Cost8.setter
	def Cost8(self, value):
		self.__setattr__('Cost8', value)

	@property
	def Cost9(self):
		return self.__getattr__('Cost9')
	@Cost9.setter
	def Cost9(self, value):
		self.__setattr__('Cost9', value)

	@property
	def CostVariance(self):
		return self.__getattr__('CostVariance')
	@CostVariance.setter
	def CostVariance(self, value):
		self.__setattr__('CostVariance', value)

	@property
	def Created(self):
		return self.__getattr__('Created')
	@Created.setter
	def Created(self, value):
		self.__setattr__('Created', value)

	@property
	def Critical(self):
		return self.__getattr__('Critical')
	@Critical.setter
	def Critical(self, value):
		self.__setattr__('Critical', value)

	@property
	def Date1(self):
		return self.__getattr__('Date1')
	@Date1.setter
	def Date1(self, value):
		self.__setattr__('Date1', value)

	@property
	def Date10(self):
		return self.__getattr__('Date10')
	@Date10.setter
	def Date10(self, value):
		self.__setattr__('Date10', value)

	@property
	def Date2(self):
		return self.__getattr__('Date2')
	@Date2.setter
	def Date2(self, value):
		self.__setattr__('Date2', value)

	@property
	def Date3(self):
		return self.__getattr__('Date3')
	@Date3.setter
	def Date3(self, value):
		self.__setattr__('Date3', value)

	@property
	def Date4(self):
		return self.__getattr__('Date4')
	@Date4.setter
	def Date4(self, value):
		self.__setattr__('Date4', value)

	@property
	def Date5(self):
		return self.__getattr__('Date5')
	@Date5.setter
	def Date5(self, value):
		self.__setattr__('Date5', value)

	@property
	def Date6(self):
		return self.__getattr__('Date6')
	@Date6.setter
	def Date6(self, value):
		self.__setattr__('Date6', value)

	@property
	def Date7(self):
		return self.__getattr__('Date7')
	@Date7.setter
	def Date7(self, value):
		self.__setattr__('Date7', value)

	@property
	def Date8(self):
		return self.__getattr__('Date8')
	@Date8.setter
	def Date8(self, value):
		self.__setattr__('Date8', value)

	@property
	def Date9(self):
		return self.__getattr__('Date9')
	@Date9.setter
	def Date9(self, value):
		self.__setattr__('Date9', value)

	@property
	def Deadline(self):
		return self.__getattr__('Deadline')
	@Deadline.setter
	def Deadline(self, value):
		self.__setattr__('Deadline', value)

	@property
	def DeliverableFinish(self):
		return self.__getattr__('DeliverableFinish')
	@DeliverableFinish.setter
	def DeliverableFinish(self, value):
		self.__setattr__('DeliverableFinish', value)

	@property
	def DeliverableGuid(self):
		return self.__getattr__('DeliverableGuid')
	@DeliverableGuid.setter
	def DeliverableGuid(self, value):
		self.__setattr__('DeliverableGuid', value)

	@property
	def DeliverableName(self):
		return self.__getattr__('DeliverableName')
	@DeliverableName.setter
	def DeliverableName(self, value):
		self.__setattr__('DeliverableName', value)

	@property
	def DeliverableStart(self):
		return self.__getattr__('DeliverableStart')
	@DeliverableStart.setter
	def DeliverableStart(self, value):
		self.__setattr__('DeliverableStart', value)

	@property
	def DeliverableType(self):
		return self.__getattr__('DeliverableType')
	@DeliverableType.setter
	def DeliverableType(self, value):
		self.__setattr__('DeliverableType', value)

	@property
	def Duration(self):
		return self.__getattr__('Duration')
	@Duration.setter
	def Duration(self, value):
		self.__setattr__('Duration', value)

	@property
	def Duration1(self):
		return self.__getattr__('Duration1')
	@Duration1.setter
	def Duration1(self, value):
		self.__setattr__('Duration1', value)

	@property
	def Duration10(self):
		return self.__getattr__('Duration10')
	@Duration10.setter
	def Duration10(self, value):
		self.__setattr__('Duration10', value)

	@property
	def Duration10Estimated(self):
		return self.__getattr__('Duration10Estimated')
	@Duration10Estimated.setter
	def Duration10Estimated(self, value):
		self.__setattr__('Duration10Estimated', value)

	@property
	def Duration1Estimated(self):
		return self.__getattr__('Duration1Estimated')
	@Duration1Estimated.setter
	def Duration1Estimated(self, value):
		self.__setattr__('Duration1Estimated', value)

	@property
	def Duration2(self):
		return self.__getattr__('Duration2')
	@Duration2.setter
	def Duration2(self, value):
		self.__setattr__('Duration2', value)

	@property
	def Duration2Estimated(self):
		return self.__getattr__('Duration2Estimated')
	@Duration2Estimated.setter
	def Duration2Estimated(self, value):
		self.__setattr__('Duration2Estimated', value)

	@property
	def Duration3(self):
		return self.__getattr__('Duration3')
	@Duration3.setter
	def Duration3(self, value):
		self.__setattr__('Duration3', value)

	@property
	def Duration3Estimated(self):
		return self.__getattr__('Duration3Estimated')
	@Duration3Estimated.setter
	def Duration3Estimated(self, value):
		self.__setattr__('Duration3Estimated', value)

	@property
	def Duration4(self):
		return self.__getattr__('Duration4')
	@Duration4.setter
	def Duration4(self, value):
		self.__setattr__('Duration4', value)

	@property
	def Duration4Estimated(self):
		return self.__getattr__('Duration4Estimated')
	@Duration4Estimated.setter
	def Duration4Estimated(self, value):
		self.__setattr__('Duration4Estimated', value)

	@property
	def Duration5(self):
		return self.__getattr__('Duration5')
	@Duration5.setter
	def Duration5(self, value):
		self.__setattr__('Duration5', value)

	@property
	def Duration5Estimated(self):
		return self.__getattr__('Duration5Estimated')
	@Duration5Estimated.setter
	def Duration5Estimated(self, value):
		self.__setattr__('Duration5Estimated', value)

	@property
	def Duration6(self):
		return self.__getattr__('Duration6')
	@Duration6.setter
	def Duration6(self, value):
		self.__setattr__('Duration6', value)

	@property
	def Duration6Estimated(self):
		return self.__getattr__('Duration6Estimated')
	@Duration6Estimated.setter
	def Duration6Estimated(self, value):
		self.__setattr__('Duration6Estimated', value)

	@property
	def Duration7(self):
		return self.__getattr__('Duration7')
	@Duration7.setter
	def Duration7(self, value):
		self.__setattr__('Duration7', value)

	@property
	def Duration7Estimated(self):
		return self.__getattr__('Duration7Estimated')
	@Duration7Estimated.setter
	def Duration7Estimated(self, value):
		self.__setattr__('Duration7Estimated', value)

	@property
	def Duration8(self):
		return self.__getattr__('Duration8')
	@Duration8.setter
	def Duration8(self, value):
		self.__setattr__('Duration8', value)

	@property
	def Duration8Estimated(self):
		return self.__getattr__('Duration8Estimated')
	@Duration8Estimated.setter
	def Duration8Estimated(self, value):
		self.__setattr__('Duration8Estimated', value)

	@property
	def Duration9(self):
		return self.__getattr__('Duration9')
	@Duration9.setter
	def Duration9(self, value):
		self.__setattr__('Duration9', value)

	@property
	def Duration9Estimated(self):
		return self.__getattr__('Duration9Estimated')
	@Duration9Estimated.setter
	def Duration9Estimated(self, value):
		self.__setattr__('Duration9Estimated', value)

	@property
	def DurationText(self):
		return self.__getattr__('DurationText')
	@DurationText.setter
	def DurationText(self, value):
		self.__setattr__('DurationText', value)

	@property
	def DurationVariance(self):
		return self.__getattr__('DurationVariance')
	@DurationVariance.setter
	def DurationVariance(self, value):
		self.__setattr__('DurationVariance', value)

	@property
	def EAC(self):
		return self.__getattr__('EAC')
	@EAC.setter
	def EAC(self, value):
		self.__setattr__('EAC', value)

	@property
	def EarlyFinish(self):
		return self.__getattr__('EarlyFinish')
	@EarlyFinish.setter
	def EarlyFinish(self, value):
		self.__setattr__('EarlyFinish', value)

	@property
	def EarlyStart(self):
		return self.__getattr__('EarlyStart')
	@EarlyStart.setter
	def EarlyStart(self, value):
		self.__setattr__('EarlyStart', value)

	@property
	def EarnedValueMethod(self):
		return self.__getattr__('EarnedValueMethod')
	@EarnedValueMethod.setter
	def EarnedValueMethod(self, value):
		self.__setattr__('EarnedValueMethod', value)

	@property
	def EffortDriven(self):
		return self.__getattr__('EffortDriven')
	@EffortDriven.setter
	def EffortDriven(self, value):
		self.__setattr__('EffortDriven', value)

	@property
	def ErrorMessage(self):
		return self.__getattr__('ErrorMessage')
	@ErrorMessage.setter
	def ErrorMessage(self, value):
		self.__setattr__('ErrorMessage', value)

	@property
	def Estimated(self):
		return self.__getattr__('Estimated')
	@Estimated.setter
	def Estimated(self, value):
		self.__setattr__('Estimated', value)

	@property
	def ExternalTask(self):
		return self.__getattr__('ExternalTask')
	@ExternalTask.setter
	def ExternalTask(self, value):
		self.__setattr__('ExternalTask', value)

	@property
	def Finish(self):
		return self.__getattr__('Finish')
	@Finish.setter
	def Finish(self, value):
		self.__setattr__('Finish', value)

	@property
	def Finish1(self):
		return self.__getattr__('Finish1')
	@Finish1.setter
	def Finish1(self, value):
		self.__setattr__('Finish1', value)

	@property
	def Finish10(self):
		return self.__getattr__('Finish10')
	@Finish10.setter
	def Finish10(self, value):
		self.__setattr__('Finish10', value)

	@property
	def Finish2(self):
		return self.__getattr__('Finish2')
	@Finish2.setter
	def Finish2(self, value):
		self.__setattr__('Finish2', value)

	@property
	def Finish3(self):
		return self.__getattr__('Finish3')
	@Finish3.setter
	def Finish3(self, value):
		self.__setattr__('Finish3', value)

	@property
	def Finish4(self):
		return self.__getattr__('Finish4')
	@Finish4.setter
	def Finish4(self, value):
		self.__setattr__('Finish4', value)

	@property
	def Finish5(self):
		return self.__getattr__('Finish5')
	@Finish5.setter
	def Finish5(self, value):
		self.__setattr__('Finish5', value)

	@property
	def Finish6(self):
		return self.__getattr__('Finish6')
	@Finish6.setter
	def Finish6(self, value):
		self.__setattr__('Finish6', value)

	@property
	def Finish7(self):
		return self.__getattr__('Finish7')
	@Finish7.setter
	def Finish7(self, value):
		self.__setattr__('Finish7', value)

	@property
	def Finish8(self):
		return self.__getattr__('Finish8')
	@Finish8.setter
	def Finish8(self, value):
		self.__setattr__('Finish8', value)

	@property
	def Finish9(self):
		return self.__getattr__('Finish9')
	@Finish9.setter
	def Finish9(self, value):
		self.__setattr__('Finish9', value)

	@property
	def FinishSlack(self):
		return self.__getattr__('FinishSlack')
	@FinishSlack.setter
	def FinishSlack(self, value):
		self.__setattr__('FinishSlack', value)

	@property
	def FinishText(self):
		return self.__getattr__('FinishText')
	@FinishText.setter
	def FinishText(self, value):
		self.__setattr__('FinishText', value)

	@property
	def FinishVariance(self):
		return self.__getattr__('FinishVariance')
	@FinishVariance.setter
	def FinishVariance(self, value):
		self.__setattr__('FinishVariance', value)

	@property
	def FixedCost(self):
		return self.__getattr__('FixedCost')
	@FixedCost.setter
	def FixedCost(self, value):
		self.__setattr__('FixedCost', value)

	@property
	def FixedCostAccrual(self):
		return self.__getattr__('FixedCostAccrual')
	@FixedCostAccrual.setter
	def FixedCostAccrual(self, value):
		self.__setattr__('FixedCostAccrual', value)

	@property
	def FixedDuration(self):
		return self.__getattr__('FixedDuration')
	@FixedDuration.setter
	def FixedDuration(self, value):
		self.__setattr__('FixedDuration', value)

	@property
	def Flag1(self):
		return self.__getattr__('Flag1')
	@Flag1.setter
	def Flag1(self, value):
		self.__setattr__('Flag1', value)

	@property
	def Flag10(self):
		return self.__getattr__('Flag10')
	@Flag10.setter
	def Flag10(self, value):
		self.__setattr__('Flag10', value)

	@property
	def Flag11(self):
		return self.__getattr__('Flag11')
	@Flag11.setter
	def Flag11(self, value):
		self.__setattr__('Flag11', value)

	@property
	def Flag12(self):
		return self.__getattr__('Flag12')
	@Flag12.setter
	def Flag12(self, value):
		self.__setattr__('Flag12', value)

	@property
	def Flag13(self):
		return self.__getattr__('Flag13')
	@Flag13.setter
	def Flag13(self, value):
		self.__setattr__('Flag13', value)

	@property
	def Flag14(self):
		return self.__getattr__('Flag14')
	@Flag14.setter
	def Flag14(self, value):
		self.__setattr__('Flag14', value)

	@property
	def Flag15(self):
		return self.__getattr__('Flag15')
	@Flag15.setter
	def Flag15(self, value):
		self.__setattr__('Flag15', value)

	@property
	def Flag16(self):
		return self.__getattr__('Flag16')
	@Flag16.setter
	def Flag16(self, value):
		self.__setattr__('Flag16', value)

	@property
	def Flag17(self):
		return self.__getattr__('Flag17')
	@Flag17.setter
	def Flag17(self, value):
		self.__setattr__('Flag17', value)

	@property
	def Flag18(self):
		return self.__getattr__('Flag18')
	@Flag18.setter
	def Flag18(self, value):
		self.__setattr__('Flag18', value)

	@property
	def Flag19(self):
		return self.__getattr__('Flag19')
	@Flag19.setter
	def Flag19(self, value):
		self.__setattr__('Flag19', value)

	@property
	def Flag2(self):
		return self.__getattr__('Flag2')
	@Flag2.setter
	def Flag2(self, value):
		self.__setattr__('Flag2', value)

	@property
	def Flag20(self):
		return self.__getattr__('Flag20')
	@Flag20.setter
	def Flag20(self, value):
		self.__setattr__('Flag20', value)

	@property
	def Flag3(self):
		return self.__getattr__('Flag3')
	@Flag3.setter
	def Flag3(self, value):
		self.__setattr__('Flag3', value)

	@property
	def Flag4(self):
		return self.__getattr__('Flag4')
	@Flag4.setter
	def Flag4(self, value):
		self.__setattr__('Flag4', value)

	@property
	def Flag5(self):
		return self.__getattr__('Flag5')
	@Flag5.setter
	def Flag5(self, value):
		self.__setattr__('Flag5', value)

	@property
	def Flag6(self):
		return self.__getattr__('Flag6')
	@Flag6.setter
	def Flag6(self, value):
		self.__setattr__('Flag6', value)

	@property
	def Flag7(self):
		return self.__getattr__('Flag7')
	@Flag7.setter
	def Flag7(self, value):
		self.__setattr__('Flag7', value)

	@property
	def Flag8(self):
		return self.__getattr__('Flag8')
	@Flag8.setter
	def Flag8(self, value):
		self.__setattr__('Flag8', value)

	@property
	def Flag9(self):
		return self.__getattr__('Flag9')
	@Flag9.setter
	def Flag9(self, value):
		self.__setattr__('Flag9', value)

	@property
	def FreeSlack(self):
		return self.__getattr__('FreeSlack')
	@FreeSlack.setter
	def FreeSlack(self, value):
		self.__setattr__('FreeSlack', value)

	@property
	def GroupBySummary(self):
		return self.__getattr__('GroupBySummary')
	@GroupBySummary.setter
	def GroupBySummary(self, value):
		self.__setattr__('GroupBySummary', value)

	@property
	def Guid(self):
		return self.__getattr__('Guid')
	@Guid.setter
	def Guid(self, value):
		self.__setattr__('Guid', value)

	@property
	def HideBar(self):
		return self.__getattr__('HideBar')
	@HideBar.setter
	def HideBar(self, value):
		self.__setattr__('HideBar', value)

	@property
	def Hyperlink(self):
		return self.__getattr__('Hyperlink')
	@Hyperlink.setter
	def Hyperlink(self, value):
		self.__setattr__('Hyperlink', value)

	@property
	def HyperlinkAddress(self):
		return self.__getattr__('HyperlinkAddress')
	@HyperlinkAddress.setter
	def HyperlinkAddress(self, value):
		self.__setattr__('HyperlinkAddress', value)

	@property
	def HyperlinkHREF(self):
		return self.__getattr__('HyperlinkHREF')
	@HyperlinkHREF.setter
	def HyperlinkHREF(self, value):
		self.__setattr__('HyperlinkHREF', value)

	@property
	def HyperlinkScreenTip(self):
		return self.__getattr__('HyperlinkScreenTip')
	@HyperlinkScreenTip.setter
	def HyperlinkScreenTip(self, value):
		self.__setattr__('HyperlinkScreenTip', value)

	@property
	def HyperlinkSubAddress(self):
		return self.__getattr__('HyperlinkSubAddress')
	@HyperlinkSubAddress.setter
	def HyperlinkSubAddress(self, value):
		self.__setattr__('HyperlinkSubAddress', value)

	@property
	def ID(self):
		return self.__getattr__('ID')
	@ID.setter
	def ID(self, value):
		self.__setattr__('ID', value)

	@property
	def IgnoreResourceCalendar(self):
		return self.__getattr__('IgnoreResourceCalendar')
	@IgnoreResourceCalendar.setter
	def IgnoreResourceCalendar(self, value):
		self.__setattr__('IgnoreResourceCalendar', value)

	@property
	def IgnoreWarnings(self):
		return self.__getattr__('IgnoreWarnings')
	@IgnoreWarnings.setter
	def IgnoreWarnings(self, value):
		self.__setattr__('IgnoreWarnings', value)

	@property
	def Index(self):
		return self.__getattr__('Index')
	@Index.setter
	def Index(self, value):
		self.__setattr__('Index', value)

	@property
	def IsDurationValid(self):
		return self.__getattr__('IsDurationValid')
	@IsDurationValid.setter
	def IsDurationValid(self, value):
		self.__setattr__('IsDurationValid', value)

	@property
	def IsFinishValid(self):
		return self.__getattr__('IsFinishValid')
	@IsFinishValid.setter
	def IsFinishValid(self, value):
		self.__setattr__('IsFinishValid', value)

	@property
	def IsPublished(self):
		return self.__getattr__('IsPublished')
	@IsPublished.setter
	def IsPublished(self, value):
		self.__setattr__('IsPublished', value)

	@property
	def IsStartValid(self):
		return self.__getattr__('IsStartValid')
	@IsStartValid.setter
	def IsStartValid(self, value):
		self.__setattr__('IsStartValid', value)

	@property
	def LateFinish(self):
		return self.__getattr__('LateFinish')
	@LateFinish.setter
	def LateFinish(self, value):
		self.__setattr__('LateFinish', value)

	@property
	def LateStart(self):
		return self.__getattr__('LateStart')
	@LateStart.setter
	def LateStart(self, value):
		self.__setattr__('LateStart', value)

	@property
	def LevelIndividualAssignments(self):
		return self.__getattr__('LevelIndividualAssignments')
	@LevelIndividualAssignments.setter
	def LevelIndividualAssignments(self, value):
		self.__setattr__('LevelIndividualAssignments', value)

	@property
	def LevelingCanSplit(self):
		return self.__getattr__('LevelingCanSplit')
	@LevelingCanSplit.setter
	def LevelingCanSplit(self, value):
		self.__setattr__('LevelingCanSplit', value)

	@property
	def LevelingDelay(self):
		return self.__getattr__('LevelingDelay')
	@LevelingDelay.setter
	def LevelingDelay(self, value):
		self.__setattr__('LevelingDelay', value)

	@property
	def LinkedFields(self):
		return self.__getattr__('LinkedFields')
	@LinkedFields.setter
	def LinkedFields(self, value):
		self.__setattr__('LinkedFields', value)

	@property
	def Manual(self):
		return self.__getattr__('Manual')
	@Manual.setter
	def Manual(self, value):
		self.__setattr__('Manual', value)

	@property
	def Marked(self):
		return self.__getattr__('Marked')
	@Marked.setter
	def Marked(self, value):
		self.__setattr__('Marked', value)

	@property
	def Milestone(self):
		return self.__getattr__('Milestone')
	@Milestone.setter
	def Milestone(self, value):
		self.__setattr__('Milestone', value)

	@property
	def Name(self):
		return self.__getattr__('Name')
	@Name.setter
	def Name(self, value):
		self.__setattr__('Name', value)

	@property
	def Notes(self):
		return self.__getattr__('Notes')
	@Notes.setter
	def Notes(self, value):
		self.__setattr__('Notes', value)

	@property
	def Number1(self):
		return self.__getattr__('Number1')
	@Number1.setter
	def Number1(self, value):
		self.__setattr__('Number1', value)

	@property
	def Number10(self):
		return self.__getattr__('Number10')
	@Number10.setter
	def Number10(self, value):
		self.__setattr__('Number10', value)

	@property
	def Number11(self):
		return self.__getattr__('Number11')
	@Number11.setter
	def Number11(self, value):
		self.__setattr__('Number11', value)

	@property
	def Number12(self):
		return self.__getattr__('Number12')
	@Number12.setter
	def Number12(self, value):
		self.__setattr__('Number12', value)

	@property
	def Number13(self):
		return self.__getattr__('Number13')
	@Number13.setter
	def Number13(self, value):
		self.__setattr__('Number13', value)

	@property
	def Number14(self):
		return self.__getattr__('Number14')
	@Number14.setter
	def Number14(self, value):
		self.__setattr__('Number14', value)

	@property
	def Number15(self):
		return self.__getattr__('Number15')
	@Number15.setter
	def Number15(self, value):
		self.__setattr__('Number15', value)

	@property
	def Number16(self):
		return self.__getattr__('Number16')
	@Number16.setter
	def Number16(self, value):
		self.__setattr__('Number16', value)

	@property
	def Number17(self):
		return self.__getattr__('Number17')
	@Number17.setter
	def Number17(self, value):
		self.__setattr__('Number17', value)

	@property
	def Number18(self):
		return self.__getattr__('Number18')
	@Number18.setter
	def Number18(self, value):
		self.__setattr__('Number18', value)

	@property
	def Number19(self):
		return self.__getattr__('Number19')
	@Number19.setter
	def Number19(self, value):
		self.__setattr__('Number19', value)

	@property
	def Number2(self):
		return self.__getattr__('Number2')
	@Number2.setter
	def Number2(self, value):
		self.__setattr__('Number2', value)

	@property
	def Number20(self):
		return self.__getattr__('Number20')
	@Number20.setter
	def Number20(self, value):
		self.__setattr__('Number20', value)

	@property
	def Number3(self):
		return self.__getattr__('Number3')
	@Number3.setter
	def Number3(self, value):
		self.__setattr__('Number3', value)

	@property
	def Number4(self):
		return self.__getattr__('Number4')
	@Number4.setter
	def Number4(self, value):
		self.__setattr__('Number4', value)

	@property
	def Number5(self):
		return self.__getattr__('Number5')
	@Number5.setter
	def Number5(self, value):
		self.__setattr__('Number5', value)

	@property
	def Number6(self):
		return self.__getattr__('Number6')
	@Number6.setter
	def Number6(self, value):
		self.__setattr__('Number6', value)

	@property
	def Number7(self):
		return self.__getattr__('Number7')
	@Number7.setter
	def Number7(self, value):
		self.__setattr__('Number7', value)

	@property
	def Number8(self):
		return self.__getattr__('Number8')
	@Number8.setter
	def Number8(self, value):
		self.__setattr__('Number8', value)

	@property
	def Number9(self):
		return self.__getattr__('Number9')
	@Number9.setter
	def Number9(self, value):
		self.__setattr__('Number9', value)

	@property
	def Objects(self):
		return self.__getattr__('Objects')
	@Objects.setter
	def Objects(self, value):
		self.__setattr__('Objects', value)

	@property
	def OutlineChildren(self):
		return self.__getattr__('OutlineChildren')
	@OutlineChildren.setter
	def OutlineChildren(self, value):
		self.__setattr__('OutlineChildren', value)

	@property
	def OutlineCode1(self):
		return self.__getattr__('OutlineCode1')
	@OutlineCode1.setter
	def OutlineCode1(self, value):
		self.__setattr__('OutlineCode1', value)

	@property
	def OutlineCode10(self):
		return self.__getattr__('OutlineCode10')
	@OutlineCode10.setter
	def OutlineCode10(self, value):
		self.__setattr__('OutlineCode10', value)

	@property
	def OutlineCode2(self):
		return self.__getattr__('OutlineCode2')
	@OutlineCode2.setter
	def OutlineCode2(self, value):
		self.__setattr__('OutlineCode2', value)

	@property
	def OutlineCode3(self):
		return self.__getattr__('OutlineCode3')
	@OutlineCode3.setter
	def OutlineCode3(self, value):
		self.__setattr__('OutlineCode3', value)

	@property
	def OutlineCode4(self):
		return self.__getattr__('OutlineCode4')
	@OutlineCode4.setter
	def OutlineCode4(self, value):
		self.__setattr__('OutlineCode4', value)

	@property
	def OutlineCode5(self):
		return self.__getattr__('OutlineCode5')
	@OutlineCode5.setter
	def OutlineCode5(self, value):
		self.__setattr__('OutlineCode5', value)

	@property
	def OutlineCode6(self):
		return self.__getattr__('OutlineCode6')
	@OutlineCode6.setter
	def OutlineCode6(self, value):
		self.__setattr__('OutlineCode6', value)

	@property
	def OutlineCode7(self):
		return self.__getattr__('OutlineCode7')
	@OutlineCode7.setter
	def OutlineCode7(self, value):
		self.__setattr__('OutlineCode7', value)

	@property
	def OutlineCode8(self):
		return self.__getattr__('OutlineCode8')
	@OutlineCode8.setter
	def OutlineCode8(self, value):
		self.__setattr__('OutlineCode8', value)

	@property
	def OutlineCode9(self):
		return self.__getattr__('OutlineCode9')
	@OutlineCode9.setter
	def OutlineCode9(self, value):
		self.__setattr__('OutlineCode9', value)

	@property
	def OutlineLevel(self):
		return self.__getattr__('OutlineLevel')
	@OutlineLevel.setter
	def OutlineLevel(self, value):
		self.__setattr__('OutlineLevel', value)

	@property
	def OutlineNumber(self):
		return self.__getattr__('OutlineNumber')
	@OutlineNumber.setter
	def OutlineNumber(self, value):
		self.__setattr__('OutlineNumber', value)

	@property
	def OutlineParent(self):
		return self.__getattr__('OutlineParent')
	@OutlineParent.setter
	def OutlineParent(self, value):
		self.__setattr__('OutlineParent', value)

	@property
	def Overallocated(self):
		return self.__getattr__('Overallocated')
	@Overallocated.setter
	def Overallocated(self, value):
		self.__setattr__('Overallocated', value)

	@property
	def OvertimeCost(self):
		return self.__getattr__('OvertimeCost')
	@OvertimeCost.setter
	def OvertimeCost(self, value):
		self.__setattr__('OvertimeCost', value)

	@property
	def OvertimeWork(self):
		return self.__getattr__('OvertimeWork')
	@OvertimeWork.setter
	def OvertimeWork(self, value):
		self.__setattr__('OvertimeWork', value)

	@property
	def Parent(self):
		return self.__getattr__('Parent')
	@Parent.setter
	def Parent(self, value):
		self.__setattr__('Parent', value)

	@property
	def PathDrivenSuccessor(self):
		return self.__getattr__('PathDrivenSuccessor')
	@PathDrivenSuccessor.setter
	def PathDrivenSuccessor(self, value):
		self.__setattr__('PathDrivenSuccessor', value)

	@property
	def PathDrivingPredecessor(self):
		return self.__getattr__('PathDrivingPredecessor')
	@PathDrivingPredecessor.setter
	def PathDrivingPredecessor(self, value):
		self.__setattr__('PathDrivingPredecessor', value)

	@property
	def PathPredecessor(self):
		return self.__getattr__('PathPredecessor')
	@PathPredecessor.setter
	def PathPredecessor(self, value):
		self.__setattr__('PathPredecessor', value)

	@property
	def PathSuccessor(self):
		return self.__getattr__('PathSuccessor')
	@PathSuccessor.setter
	def PathSuccessor(self, value):
		self.__setattr__('PathSuccessor', value)

	@property
	def PercentComplete(self):
		return self.__getattr__('PercentComplete')
	@PercentComplete.setter
	def PercentComplete(self, value):
		self.__setattr__('PercentComplete', value)

	@property
	def PercentWorkComplete(self):
		return self.__getattr__('PercentWorkComplete')
	@PercentWorkComplete.setter
	def PercentWorkComplete(self, value):
		self.__setattr__('PercentWorkComplete', value)

	@property
	def PhysicalPercentComplete(self):
		return self.__getattr__('PhysicalPercentComplete')
	@PhysicalPercentComplete.setter
	def PhysicalPercentComplete(self, value):
		self.__setattr__('PhysicalPercentComplete', value)

	@property
	def Placeholder(self):
		return self.__getattr__('Placeholder')
	@Placeholder.setter
	def Placeholder(self, value):
		self.__setattr__('Placeholder', value)

	@property
	def PredecessorTasks(self):
		return self.__getattr__('PredecessorTasks')
	@PredecessorTasks.setter
	def PredecessorTasks(self, value):
		self.__setattr__('PredecessorTasks', value)

	@property
	def Predecessors(self):
		return self.__getattr__('Predecessors')
	@Predecessors.setter
	def Predecessors(self, value):
		self.__setattr__('Predecessors', value)

	@property
	def PreleveledFinish(self):
		return self.__getattr__('PreleveledFinish')
	@PreleveledFinish.setter
	def PreleveledFinish(self, value):
		self.__setattr__('PreleveledFinish', value)

	@property
	def PreleveledStart(self):
		return self.__getattr__('PreleveledStart')
	@PreleveledStart.setter
	def PreleveledStart(self, value):
		self.__setattr__('PreleveledStart', value)

	@property
	def Priority(self):
		return self.__getattr__('Priority')
	@Priority.setter
	def Priority(self, value):
		self.__setattr__('Priority', value)

	@property
	def Project(self):
		return self.__getattr__('Project')
	@Project.setter
	def Project(self, value):
		self.__setattr__('Project', value)

	@property
	def RecalcFlags(self):
		return self.__getattr__('RecalcFlags')
	@RecalcFlags.setter
	def RecalcFlags(self, value):
		self.__setattr__('RecalcFlags', value)

	@property
	def Recurring(self):
		return self.__getattr__('Recurring')
	@Recurring.setter
	def Recurring(self, value):
		self.__setattr__('Recurring', value)

	@property
	def RegularWork(self):
		return self.__getattr__('RegularWork')
	@RegularWork.setter
	def RegularWork(self, value):
		self.__setattr__('RegularWork', value)

	@property
	def RemainingCost(self):
		return self.__getattr__('RemainingCost')
	@RemainingCost.setter
	def RemainingCost(self, value):
		self.__setattr__('RemainingCost', value)

	@property
	def RemainingDuration(self):
		return self.__getattr__('RemainingDuration')
	@RemainingDuration.setter
	def RemainingDuration(self, value):
		self.__setattr__('RemainingDuration', value)

	@property
	def RemainingOvertimeCost(self):
		return self.__getattr__('RemainingOvertimeCost')
	@RemainingOvertimeCost.setter
	def RemainingOvertimeCost(self, value):
		self.__setattr__('RemainingOvertimeCost', value)

	@property
	def RemainingOvertimeWork(self):
		return self.__getattr__('RemainingOvertimeWork')
	@RemainingOvertimeWork.setter
	def RemainingOvertimeWork(self, value):
		self.__setattr__('RemainingOvertimeWork', value)

	@property
	def RemainingWork(self):
		return self.__getattr__('RemainingWork')
	@RemainingWork.setter
	def RemainingWork(self, value):
		self.__setattr__('RemainingWork', value)

	@property
	def ResourceGroup(self):
		return self.__getattr__('ResourceGroup')
	@ResourceGroup.setter
	def ResourceGroup(self, value):
		self.__setattr__('ResourceGroup', value)

	@property
	def ResourceInitials(self):
		return self.__getattr__('ResourceInitials')
	@ResourceInitials.setter
	def ResourceInitials(self, value):
		self.__setattr__('ResourceInitials', value)

	@property
	def ResourceNames(self):
		return self.__getattr__('ResourceNames')
	@ResourceNames.setter
	def ResourceNames(self, value):
		self.__setattr__('ResourceNames', value)

	@property
	def ResourcePhonetics(self):
		return self.__getattr__('ResourcePhonetics')
	@ResourcePhonetics.setter
	def ResourcePhonetics(self, value):
		self.__setattr__('ResourcePhonetics', value)

	@property
	def Resources(self):
		return self.__getattr__('Resources')
	@Resources.setter
	def Resources(self, value):
		self.__setattr__('Resources', value)

	@property
	def ResponsePending(self):
		return self.__getattr__('ResponsePending')
	@ResponsePending.setter
	def ResponsePending(self, value):
		self.__setattr__('ResponsePending', value)

	@property
	def Resume(self):
		return self.__getattr__('Resume')
	@Resume.setter
	def Resume(self, value):
		self.__setattr__('Resume', value)

	@property
	def ResumeNoEarlierThan(self):
		return self.__getattr__('ResumeNoEarlierThan')
	@ResumeNoEarlierThan.setter
	def ResumeNoEarlierThan(self, value):
		self.__setattr__('ResumeNoEarlierThan', value)

	@property
	def Rollup(self):
		return self.__getattr__('Rollup')
	@Rollup.setter
	def Rollup(self, value):
		self.__setattr__('Rollup', value)

	@property
	def SPI(self):
		return self.__getattr__('SPI')
	@SPI.setter
	def SPI(self, value):
		self.__setattr__('SPI', value)

	@property
	def SV(self):
		return self.__getattr__('SV')
	@SV.setter
	def SV(self, value):
		self.__setattr__('SV', value)

	@property
	def SVPercent(self):
		return self.__getattr__('SVPercent')
	@SVPercent.setter
	def SVPercent(self, value):
		self.__setattr__('SVPercent', value)

	@property
	def ScheduledDuration(self):
		return self.__getattr__('ScheduledDuration')
	@ScheduledDuration.setter
	def ScheduledDuration(self, value):
		self.__setattr__('ScheduledDuration', value)

	@property
	def ScheduledFinish(self):
		return self.__getattr__('ScheduledFinish')
	@ScheduledFinish.setter
	def ScheduledFinish(self, value):
		self.__setattr__('ScheduledFinish', value)

	@property
	def ScheduledStart(self):
		return self.__getattr__('ScheduledStart')
	@ScheduledStart.setter
	def ScheduledStart(self, value):
		self.__setattr__('ScheduledStart', value)

	@property
	def SplitParts(self):
		return self.__getattr__('SplitParts')
	@SplitParts.setter
	def SplitParts(self, value):
		self.__setattr__('SplitParts', value)

	@property
	def Start(self):
		return self.__getattr__('Start')
	@Start.setter
	def Start(self, value):
		self.__setattr__('Start', value)

	@property
	def Start1(self):
		return self.__getattr__('Start1')
	@Start1.setter
	def Start1(self, value):
		self.__setattr__('Start1', value)

	@property
	def Start10(self):
		return self.__getattr__('Start10')
	@Start10.setter
	def Start10(self, value):
		self.__setattr__('Start10', value)

	@property
	def Start2(self):
		return self.__getattr__('Start2')
	@Start2.setter
	def Start2(self, value):
		self.__setattr__('Start2', value)

	@property
	def Start3(self):
		return self.__getattr__('Start3')
	@Start3.setter
	def Start3(self, value):
		self.__setattr__('Start3', value)

	@property
	def Start4(self):
		return self.__getattr__('Start4')
	@Start4.setter
	def Start4(self, value):
		self.__setattr__('Start4', value)

	@property
	def Start5(self):
		return self.__getattr__('Start5')
	@Start5.setter
	def Start5(self, value):
		self.__setattr__('Start5', value)

	@property
	def Start6(self):
		return self.__getattr__('Start6')
	@Start6.setter
	def Start6(self, value):
		self.__setattr__('Start6', value)

	@property
	def Start7(self):
		return self.__getattr__('Start7')
	@Start7.setter
	def Start7(self, value):
		self.__setattr__('Start7', value)

	@property
	def Start8(self):
		return self.__getattr__('Start8')
	@Start8.setter
	def Start8(self, value):
		self.__setattr__('Start8', value)

	@property
	def Start9(self):
		return self.__getattr__('Start9')
	@Start9.setter
	def Start9(self, value):
		self.__setattr__('Start9', value)

	@property
	def StartDriver(self):
		return self.__getattr__('StartDriver')
	@StartDriver.setter
	def StartDriver(self, value):
		self.__setattr__('StartDriver', value)

	@property
	def StartSlack(self):
		return self.__getattr__('StartSlack')
	@StartSlack.setter
	def StartSlack(self, value):
		self.__setattr__('StartSlack', value)

	@property
	def StartText(self):
		return self.__getattr__('StartText')
	@StartText.setter
	def StartText(self, value):
		self.__setattr__('StartText', value)

	@property
	def StartVariance(self):
		return self.__getattr__('StartVariance')
	@StartVariance.setter
	def StartVariance(self, value):
		self.__setattr__('StartVariance', value)

	@property
	def Status(self):
		return self.__getattr__('Status')
	@Status.setter
	def Status(self, value):
		self.__setattr__('Status', value)

	@property
	def StatusManagerName(self):
		return self.__getattr__('StatusManagerName')
	@StatusManagerName.setter
	def StatusManagerName(self, value):
		self.__setattr__('StatusManagerName', value)

	@property
	def Stop(self):
		return self.__getattr__('Stop')
	@Stop.setter
	def Stop(self, value):
		self.__setattr__('Stop', value)

	@property
	def SubProjectReadOnly(self):
		return self.__getattr__('SubProjectReadOnly')
	@SubProjectReadOnly.setter
	def SubProjectReadOnly(self, value):
		self.__setattr__('SubProjectReadOnly', value)

	@property
	def Subproject(self):
		return self.__getattr__('Subproject')
	@Subproject.setter
	def Subproject(self, value):
		self.__setattr__('Subproject', value)

	@property
	def SuccessorTasks(self):
		return self.__getattr__('SuccessorTasks')
	@SuccessorTasks.setter
	def SuccessorTasks(self, value):
		self.__setattr__('SuccessorTasks', value)

	@property
	def Successors(self):
		return self.__getattr__('Successors')
	@Successors.setter
	def Successors(self, value):
		self.__setattr__('Successors', value)

	@property
	def Summary(self):
		return self.__getattr__('Summary')
	@Summary.setter
	def Summary(self, value):
		self.__setattr__('Summary', value)

	@property
	def TCPI(self):
		return self.__getattr__('TCPI')
	@TCPI.setter
	def TCPI(self, value):
		self.__setattr__('TCPI', value)

	@property
	def TaskDependencies(self):
		return self.__getattr__('TaskDependencies')
	@TaskDependencies.setter
	def TaskDependencies(self, value):
		self.__setattr__('TaskDependencies', value)

	@property
	def TeamStatusPending(self):
		return self.__getattr__('TeamStatusPending')
	@TeamStatusPending.setter
	def TeamStatusPending(self, value):
		self.__setattr__('TeamStatusPending', value)

	@property
	def Text1(self):
		return self.__getattr__('Text1')
	@Text1.setter
	def Text1(self, value):
		self.__setattr__('Text1', value)

	@property
	def Text10(self):
		return self.__getattr__('Text10')
	@Text10.setter
	def Text10(self, value):
		self.__setattr__('Text10', value)

	@property
	def Text11(self):
		return self.__getattr__('Text11')
	@Text11.setter
	def Text11(self, value):
		self.__setattr__('Text11', value)

	@property
	def Text12(self):
		return self.__getattr__('Text12')
	@Text12.setter
	def Text12(self, value):
		self.__setattr__('Text12', value)

	@property
	def Text13(self):
		return self.__getattr__('Text13')
	@Text13.setter
	def Text13(self, value):
		self.__setattr__('Text13', value)

	@property
	def Text14(self):
		return self.__getattr__('Text14')
	@Text14.setter
	def Text14(self, value):
		self.__setattr__('Text14', value)

	@property
	def Text15(self):
		return self.__getattr__('Text15')
	@Text15.setter
	def Text15(self, value):
		self.__setattr__('Text15', value)

	@property
	def Text16(self):
		return self.__getattr__('Text16')
	@Text16.setter
	def Text16(self, value):
		self.__setattr__('Text16', value)

	@property
	def Text17(self):
		return self.__getattr__('Text17')
	@Text17.setter
	def Text17(self, value):
		self.__setattr__('Text17', value)

	@property
	def Text18(self):
		return self.__getattr__('Text18')
	@Text18.setter
	def Text18(self, value):
		self.__setattr__('Text18', value)

	@property
	def Text19(self):
		return self.__getattr__('Text19')
	@Text19.setter
	def Text19(self, value):
		self.__setattr__('Text19', value)

	@property
	def Text2(self):
		return self.__getattr__('Text2')
	@Text2.setter
	def Text2(self, value):
		self.__setattr__('Text2', value)

	@property
	def Text20(self):
		return self.__getattr__('Text20')
	@Text20.setter
	def Text20(self, value):
		self.__setattr__('Text20', value)

	@property
	def Text21(self):
		return self.__getattr__('Text21')
	@Text21.setter
	def Text21(self, value):
		self.__setattr__('Text21', value)

	@property
	def Text22(self):
		return self.__getattr__('Text22')
	@Text22.setter
	def Text22(self, value):
		self.__setattr__('Text22', value)

	@property
	def Text23(self):
		return self.__getattr__('Text23')
	@Text23.setter
	def Text23(self, value):
		self.__setattr__('Text23', value)

	@property
	def Text24(self):
		return self.__getattr__('Text24')
	@Text24.setter
	def Text24(self, value):
		self.__setattr__('Text24', value)

	@property
	def Text25(self):
		return self.__getattr__('Text25')
	@Text25.setter
	def Text25(self, value):
		self.__setattr__('Text25', value)

	@property
	def Text26(self):
		return self.__getattr__('Text26')
	@Text26.setter
	def Text26(self, value):
		self.__setattr__('Text26', value)

	@property
	def Text27(self):
		return self.__getattr__('Text27')
	@Text27.setter
	def Text27(self, value):
		self.__setattr__('Text27', value)

	@property
	def Text28(self):
		return self.__getattr__('Text28')
	@Text28.setter
	def Text28(self, value):
		self.__setattr__('Text28', value)

	@property
	def Text29(self):
		return self.__getattr__('Text29')
	@Text29.setter
	def Text29(self, value):
		self.__setattr__('Text29', value)

	@property
	def Text3(self):
		return self.__getattr__('Text3')
	@Text3.setter
	def Text3(self, value):
		self.__setattr__('Text3', value)

	@property
	def Text30(self):
		return self.__getattr__('Text30')
	@Text30.setter
	def Text30(self, value):
		self.__setattr__('Text30', value)

	@property
	def Text4(self):
		return self.__getattr__('Text4')
	@Text4.setter
	def Text4(self, value):
		self.__setattr__('Text4', value)

	@property
	def Text5(self):
		return self.__getattr__('Text5')
	@Text5.setter
	def Text5(self, value):
		self.__setattr__('Text5', value)

	@property
	def Text6(self):
		return self.__getattr__('Text6')
	@Text6.setter
	def Text6(self, value):
		self.__setattr__('Text6', value)

	@property
	def Text7(self):
		return self.__getattr__('Text7')
	@Text7.setter
	def Text7(self, value):
		self.__setattr__('Text7', value)

	@property
	def Text8(self):
		return self.__getattr__('Text8')
	@Text8.setter
	def Text8(self, value):
		self.__setattr__('Text8', value)

	@property
	def Text9(self):
		return self.__getattr__('Text9')
	@Text9.setter
	def Text9(self, value):
		self.__setattr__('Text9', value)

	@property
	def TotalSlack(self):
		return self.__getattr__('TotalSlack')
	@TotalSlack.setter
	def TotalSlack(self, value):
		self.__setattr__('TotalSlack', value)

	@property
	def Type(self):
		return self.__getattr__('Type')
	@Type.setter
	def Type(self, value):
		self.__setattr__('Type', value)

	@property
	def UniqueID(self):
		return self.__getattr__('UniqueID')
	@UniqueID.setter
	def UniqueID(self, value):
		self.__setattr__('UniqueID', value)

	@property
	def UniqueIDPredecessors(self):
		return self.__getattr__('UniqueIDPredecessors')
	@UniqueIDPredecessors.setter
	def UniqueIDPredecessors(self, value):
		self.__setattr__('UniqueIDPredecessors', value)

	@property
	def UniqueIDSuccessors(self):
		return self.__getattr__('UniqueIDSuccessors')
	@UniqueIDSuccessors.setter
	def UniqueIDSuccessors(self, value):
		self.__setattr__('UniqueIDSuccessors', value)

	@property
	def UpdateNeeded(self):
		return self.__getattr__('UpdateNeeded')
	@UpdateNeeded.setter
	def UpdateNeeded(self, value):
		self.__setattr__('UpdateNeeded', value)

	@property
	def VAC(self):
		return self.__getattr__('VAC')
	@VAC.setter
	def VAC(self, value):
		self.__setattr__('VAC', value)

	@property
	def WBS(self):
		return self.__getattr__('WBS')
	@WBS.setter
	def WBS(self, value):
		self.__setattr__('WBS', value)

	@property
	def WBSPredecessors(self):
		return self.__getattr__('WBSPredecessors')
	@WBSPredecessors.setter
	def WBSPredecessors(self, value):
		self.__setattr__('WBSPredecessors', value)

	@property
	def WBSSuccessors(self):
		return self.__getattr__('WBSSuccessors')
	@WBSSuccessors.setter
	def WBSSuccessors(self, value):
		self.__setattr__('WBSSuccessors', value)

	@property
	def Warning(self):
		return self.__getattr__('Warning')
	@Warning.setter
	def Warning(self, value):
		self.__setattr__('Warning', value)

	@property
	def Work(self):
		return self.__getattr__('Work')
	@Work.setter
	def Work(self, value):
		self.__setattr__('Work', value)

	@property
	def WorkVariance(self):
		return self.__getattr__('WorkVariance')
	@WorkVariance.setter
	def WorkVariance(self, value):
		self.__setattr__('WorkVariance', value)



COLUMNS = ['ACWP',
           'Active',
           'ActualCost',
           'ActualDuration',
           'ActualFinish',
           'ActualOvertimeCost',
           'ActualOvertimeWork',
           'ActualOvertimeWorkProtected',
           'ActualStart',
           'ActualWork',
           'ActualWorkProtected',
           'Application',
           'Assignments',
           'BCWP',
           'BCWS',
           'Baseline10BudgetCost',
           'Baseline10BudgetWork',
           'Baseline10Cost',
           'Baseline10DeliverableFinish',
           'Baseline10DeliverableStart',
           'Baseline10Duration',
           'Baseline10DurationEstimated',
           'Baseline10DurationText',
           'Baseline10Finish',
           'Baseline10FinishText',
           'Baseline10FixedCost',
           'Baseline10FixedCostAccrual',
           'Baseline10Start',
           'Baseline10StartText',
           'Baseline10Work',
           'Baseline1BudgetCost',
           'Baseline1BudgetWork',
           'Baseline1Cost',
           'Baseline1DeliverableFinish',
           'Baseline1DeliverableStart',
           'Baseline1Duration',
           'Baseline1DurationEstimated',
           'Baseline1DurationText',
           'Baseline1Finish',
           'Baseline1FinishText',
           'Baseline1FixedCost',
           'Baseline1FixedCostAccrual',
           'Baseline1Start',
           'Baseline1StartText',
           'Baseline1Work',
           'Baseline2BudgetCost',
           'Baseline2BudgetWork',
           'Baseline2Cost',
           'Baseline2DeliverableFinish',
           'Baseline2DeliverableStart',
           'Baseline2Duration',
           'Baseline2DurationEstimated',
           'Baseline2DurationText',
           'Baseline2Finish',
           'Baseline2FinishText',
           'Baseline2FixedCost',
           'Baseline2FixedCostAccrual',
           'Baseline2Start',
           'Baseline2StartText',
           'Baseline2Work',
           'Baseline3BudgetCost',
           'Baseline3BudgetWork',
           'Baseline3Cost',
           'Baseline3DeliverableFinish',
           'Baseline3DeliverableStart',
           'Baseline3Duration',
           'Baseline3DurationEstimated',
           'Baseline3DurationText',
           'Baseline3Finish',
           'Baseline3FinishText',
           'Baseline3FixedCost',
           'Baseline3FixedCostAccrual',
           'Baseline3Start',
           'Baseline3StartText',
           'Baseline3Work',
           'Baseline4BudgetCost',
           'Baseline4BudgetWork',
           'Baseline4Cost',
           'Baseline4DeliverableFinish',
           'Baseline4DeliverableStart',
           'Baseline4Duration',
           'Baseline4DurationEstimated',
           'Baseline4DurationText',
           'Baseline4Finish',
           'Baseline4FinishText',
           'Baseline4FixedCost',
           'Baseline4FixedCostAccrual',
           'Baseline4Start',
           'Baseline4StartText',
           'Baseline4Work',
           'Baseline5BudgetCost',
           'Baseline5BudgetWork',
           'Baseline5Cost',
           'Baseline5DeliverableFinish',
           'Baseline5DeliverableStart',
           'Baseline5Duration',
           'Baseline5DurationEstimated',
           'Baseline5DurationText',
           'Baseline5Finish',
           'Baseline5FinishText',
           'Baseline5FixedCost',
           'Baseline5FixedCostAccrual',
           'Baseline5Start',
           'Baseline5StartText',
           'Baseline5Work',
           'Baseline6BudgetCost',
           'Baseline6BudgetWork',
           'Baseline6Cost',
           'Baseline6DeliverableFinish',
           'Baseline6DeliverableStart',
           'Baseline6Duration',
           'Baseline6DurationEstimated',
           'Baseline6DurationText',
           'Baseline6Finish',
           'Baseline6FinishText',
           'Baseline6FixedCost',
           'Baseline6FixedCostAccrual',
           'Baseline6Start',
           'Baseline6StartText',
           'Baseline6Work',
           'Baseline7BudgetCost',
           'Baseline7BudgetWork',
           'Baseline7Cost',
           'Baseline7DeliverableFinish',
           'Baseline7DeliverableStart',
           'Baseline7Duration',
           'Baseline7DurationEstimated',
           'Baseline7DurationText',
           'Baseline7Finish',
           'Baseline7FinishText',
           'Baseline7FixedCost',
           'Baseline7FixedCostAccrual',
           'Baseline7Start',
           'Baseline7StartText',
           'Baseline7Work',
           'Baseline8BudgetCost',
           'Baseline8BudgetWork',
           'Baseline8Cost',
           'Baseline8DeliverableFinish',
           'Baseline8DeliverableStart',
           'Baseline8Duration',
           'Baseline8DurationEstimated',
           'Baseline8DurationText',
           'Baseline8Finish',
           'Baseline8FinishText',
           'Baseline8FixedCost',
           'Baseline8FixedCostAccrual',
           'Baseline8Start',
           'Baseline8StartText',
           'Baseline8Work',
           'Baseline9BudgetCost',
           'Baseline9BudgetWork',
           'Baseline9Cost',
           'Baseline9DeliverableFinish',
           'Baseline9DeliverableStart',
           'Baseline9Duration',
           'Baseline9DurationEstimated',
           'Baseline9DurationText',
           'Baseline9Finish',
           'Baseline9FinishText',
           'Baseline9FixedCost',
           'Baseline9FixedCostAccrual',
           'Baseline9Start',
           'Baseline9StartText',
           'Baseline9Work',
           'BaselineBudgetCost',
           'BaselineBudgetWork',
           'BaselineCost',
           'BaselineDeliverableFinish',
           'BaselineDeliverableStart',
           'BaselineDuration',
           'BaselineDurationEstimated',
           'BaselineDurationText',
           'BaselineFinish',
           'BaselineFinishText',
           'BaselineFixedCost',
           'BaselineFixedCostAccrual',
           'BaselineStart',
           'BaselineStartText',
           'BaselineWork',
           'BudgetCost',
           'BudgetWork',
           'CPI',
           'CV',
           'CVPercent',
           'Calendar',
           'CalendarGuid',
           'CalendarObject',
           'Confirmed',
           'ConstraintDate',
           'ConstraintType',
           'Contact',
           'Cost',
           'Cost1',
           'Cost10',
           'Cost2',
           'Cost3',
           'Cost4',
           'Cost5',
           'Cost6',
           'Cost7',
           'Cost8',
           'Cost9',
           'CostVariance',
           'Created',
           'Critical',
           'Date1',
           'Date10',
           'Date2',
           'Date3',
           'Date4',
           'Date5',
           'Date6',
           'Date7',
           'Date8',
           'Date9',
           'Deadline',
           'DeliverableFinish',
           'DeliverableGuid',
           'DeliverableName',
           'DeliverableStart',
           'DeliverableType',
           'Duration',
           'Duration1',
           'Duration10',
           'Duration10Estimated',
           'Duration1Estimated',
           'Duration2',
           'Duration2Estimated',
           'Duration3',
           'Duration3Estimated',
           'Duration4',
           'Duration4Estimated',
           'Duration5',
           'Duration5Estimated',
           'Duration6',
           'Duration6Estimated',
           'Duration7',
           'Duration7Estimated',
           'Duration8',
           'Duration8Estimated',
           'Duration9',
           'Duration9Estimated',
           'DurationText',
           'DurationVariance',
           'EAC',
           'EarlyFinish',
           'EarlyStart',
           'EarnedValueMethod',
           'EffortDriven',
           'ErrorMessage',
           'Estimated',
           'ExternalTask',
           'Finish',
           'Finish1',
           'Finish10',
           'Finish2',
           'Finish3',
           'Finish4',
           'Finish5',
           'Finish6',
           'Finish7',
           'Finish8',
           'Finish9',
           'FinishSlack',
           'FinishText',
           'FinishVariance',
           'FixedCost',
           'FixedCostAccrual',
           'FixedDuration',
           'Flag1',
           'Flag10',
           'Flag11',
           'Flag12',
           'Flag13',
           'Flag14',
           'Flag15',
           'Flag16',
           'Flag17',
           'Flag18',
           'Flag19',
           'Flag2',
           'Flag20',
           'Flag3',
           'Flag4',
           'Flag5',
           'Flag6',
           'Flag7',
           'Flag8',
           'Flag9',
           'FreeSlack',
           'GroupBySummary',
           'Guid',
           'HideBar',
           'Hyperlink',
           'HyperlinkAddress',
           'HyperlinkHREF',
           'HyperlinkScreenTip',
           'HyperlinkSubAddress',
           'ID',
           'IgnoreResourceCalendar',
           'IgnoreWarnings',
           'Index',
           'IsDurationValid',
           'IsFinishValid',
           'IsPublished',
           'IsStartValid',
           'LateFinish',
           'LateStart',
           'LevelIndividualAssignments',
           'LevelingCanSplit',
           'LevelingDelay',
           'LinkedFields',
           'Manual',
           'Marked',
           'Milestone',
           'Name',
           'Notes',
           'Number1',
           'Number10',
           'Number11',
           'Number12',
           'Number13',
           'Number14',
           'Number15',
           'Number16',
           'Number17',
           'Number18',
           'Number19',
           'Number2',
           'Number20',
           'Number3',
           'Number4',
           'Number5',
           'Number6',
           'Number7',
           'Number8',
           'Number9',
           'Objects',
           'OutlineChildren',
           'OutlineCode1',
           'OutlineCode10',
           'OutlineCode2',
           'OutlineCode3',
           'OutlineCode4',
           'OutlineCode5',
           'OutlineCode6',
           'OutlineCode7',
           'OutlineCode8',
           'OutlineCode9',
           'OutlineLevel',
           'OutlineNumber',
           'OutlineParent',
           'Overallocated',
           'OvertimeCost',
           'OvertimeWork',
           'Parent',
           'PathDrivenSuccessor',
           'PathDrivingPredecessor',
           'PathPredecessor',
           'PathSuccessor',
           'PercentComplete',
           'PercentWorkComplete',
           'PhysicalPercentComplete',
           'Placeholder',
           'PredecessorTasks',
           'Predecessors',
           'PreleveledFinish',
           'PreleveledStart',
           'Priority',
           'Project',
           'RecalcFlags',
           'Recurring',
           'RegularWork',
           'RemainingCost',
           'RemainingDuration',
           'RemainingOvertimeCost',
           'RemainingOvertimeWork',
           'RemainingWork',
           'ResourceGroup',
           'ResourceInitials',
           'ResourceNames',
           'ResourcePhonetics',
           'Resources',
           'ResponsePending',
           'Resume',
           'ResumeNoEarlierThan',
           'Rollup',
           'SPI',
           'SV',
           'SVPercent',
           'ScheduledDuration',
           'ScheduledFinish',
           'ScheduledStart',
           'SplitParts',
           'Start',
           'Start1',
           'Start10',
           'Start2',
           'Start3',
           'Start4',
           'Start5',
           'Start6',
           'Start7',
           'Start8',
           'Start9',
           'StartDriver',
           'StartSlack',
           'StartText',
           'StartVariance',
           'Status',
           'StatusManagerName',
           'Stop',
           'SubProjectReadOnly',
           'Subproject',
           'SuccessorTasks',
           'Successors',
           'Summary',
           'TCPI',
           'TaskDependencies',
           'TeamStatusPending',
           'Text1',
           'Text10',
           'Text11',
           'Text12',
           'Text13',
           'Text14',
           'Text15',
           'Text16',
           'Text17',
           'Text18',
           'Text19',
           'Text2',
           'Text20',
           'Text21',
           'Text22',
           'Text23',
           'Text24',
           'Text25',
           'Text26',
           'Text27',
           'Text28',
           'Text29',
           'Text3',
           'Text30',
           'Text4',
           'Text5',
           'Text6',
           'Text7',
           'Text8',
           'Text9',
           'TotalSlack',
           'Type',
           'UniqueID',
           'UniqueIDPredecessors',
           'UniqueIDSuccessors',
           'UpdateNeeded',
           'VAC',
           'WBS',
           'WBSPredecessors',
           'WBSSuccessors',
           'Warning',
           'Work',
           'WorkVariance']

if __name__=='__main__':
		for col in COLUMNS:
			print """
	@property
	def {0}(self):
		return self['{0}']
	@{0}.setter
	def {0}(self, value):
		self['{0}'] = value""".format(col)

##		__setattr__(self.obj, '{0}', value)
##		attr = '_'+{0}.lower()
##		__setattr__(self, attr, value)
##		self._cache[attr] = value
##		.__getattr__('{0}')