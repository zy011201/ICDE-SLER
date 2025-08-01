package sler.superopt.fragment.pruning;

import sler.superopt.fragment.Fragment;
import sler.superopt.fragment.Op;
import sler.superopt.fragment.OpKind;
import sler.superopt.fragment.OpVisitor;

public abstract class BaseMatchingRule implements OpVisitor, Rule {
  protected boolean matched;

  public boolean match(Fragment g) {
    matched = false;

    g.acceptVisitor(this);
    return matched;
  }

  protected static boolean isInput(Op op) {
    return op == null || op.kind() == OpKind.INPUT;
  }
}
