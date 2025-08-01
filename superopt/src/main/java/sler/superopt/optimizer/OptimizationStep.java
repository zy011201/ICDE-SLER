package sler.superopt.optimizer;

import sler.sql.plan.PlanContext;
import sler.superopt.substitution.Substitution;

public record OptimizationStep(PlanContext source,
                               PlanContext target,
                               Substitution rule,
                               int extra) {
  public int ruleId() {
    return rule == null ? -extra : rule.id();
  }
}
