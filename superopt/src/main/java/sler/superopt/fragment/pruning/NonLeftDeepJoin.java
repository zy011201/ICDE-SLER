package sler.superopt.fragment.pruning;

import sler.superopt.fragment.InnerJoin;
import sler.superopt.fragment.LeftJoin;
import sler.superopt.fragment.Op;

/** Rule that matches non-left-deep Join tree. */
public class NonLeftDeepJoin extends BaseMatchingRule {
  @Override
  public boolean enterInnerJoin(InnerJoin op) {
    final Op right = op.predecessors()[1];
    if (right != null && right.kind().isJoin()) {
      matched = true;
      return false;
    }
    return true;
  }

  @Override
  public boolean enterLeftJoin(LeftJoin op) {
    final Op right = op.predecessors()[1];
    if (right != null && right.kind().isJoin()) {
      matched = true;
      return false;
    }
    return true;
  }
}
