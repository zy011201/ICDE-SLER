package sler.superopt.fragment.pruning;

import sler.superopt.fragment.InnerJoin;
import sler.superopt.fragment.Join;
import sler.superopt.fragment.LeftJoin;

public class TooManyJoin extends BaseMatchingRule {
  @Override
  public boolean enterInnerJoin(InnerJoin op) {
    matched = checkOverwhelming(op);
    return !matched;
  }

  @Override
  public boolean enterLeftJoin(LeftJoin op) {
    matched = checkOverwhelming(op);
    return !matched;
  }

  private static boolean checkOverwhelming(Join op) {
    return op.successor() != null && op.successor().kind().isJoin();
  }
}
