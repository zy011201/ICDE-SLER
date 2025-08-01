package sler.superopt.optimizer;

import sler.common.utils.BaseCongruence;
import sler.common.utils.BaseCongruentClass;
import sler.sql.plan.PlanContext;
import sler.sql.plan.PlanKind;

import static sler.sql.plan.PlanSupport.stringifyNode;

class Memo extends BaseCongruence<String, SubPlan> {
  boolean isRegistered(SubPlan node) {
    return classes.containsKey(extractKey(node));
  }

  boolean isRegistered(PlanContext plan, int nodeId) {
    return classes.containsKey(extractKey(new SubPlan(plan, nodeId)));
  }

  @Override
  protected String extractKey(SubPlan subPlan) {
    if (subPlan.rootKind() != PlanKind.Input) return subPlan.toString();
    else return stringifyNode(subPlan.plan(), subPlan.nodeId());
  }

  @Override
  protected BaseCongruentClass<SubPlan> mkCongruentClass() {
    return new OptGroup(this);
  }
}
