package sler.superopt.fragment;

import sler.superopt.fragment.pruning.*;
import sler.superopt.util.Hole;

import java.util.List;
import java.util.Set;

import static java.util.Collections.emptySet;
import static sler.common.utils.IterableSupport.linearFind;
import static sler.common.utils.ListSupport.map;
import static sler.superopt.fragment.Op.mk;
import static sler.superopt.fragment.OpKind.*;

public class FragmentSupport {
  private static final int DEFAULT_MAX_OPS = 6; //修改枚举算子的数量
  private static final List<Op> DEFAULT_OP_SET;
  private static final Set<Rule> BASIC_PRUNING_RULES;
  private static final Set<Rule> EXTENDED_PRUNING_RULES;

  static {
    DEFAULT_OP_SET =
        map(List.of(INNER_JOIN, LEFT_JOIN, SIMPLE_FILTER, PROJ, PROJ, IN_SUB_FILTER), Op::mk);
    // DEFAULT_OP_SET =
    //     map(List.of(INNER_JOIN, LEFT_JOIN, PROJ, IN_SUB_FILTER), Op::mk);
    ((Proj) linearFind(DEFAULT_OP_SET, it -> it.kind() == PROJ)).setDeduplicated(true);
    // TODO：检查这些规则过滤掉了哪些部分，可以通过枚举时控制变量来观察。
    BASIC_PRUNING_RULES =
        Set.of(new MalformedJoin(), new MalformedSubquery(), new NonLeftDeepJoin());
    EXTENDED_PRUNING_RULES =
        Set.of(
            new MalformedJoin(),
            new MalformedSubquery(),
            new NonLeftDeepJoin(),
            // There are some hard-coded optimization in Rewriter (TopDownOptimizer). Some rules
            // overlapped with those stuff. We preclude them here.
            new MeaninglessDedup(), // dedup in IN-subquery context
            // (since IN-sub enforce a set-semantic context)
            new TooManyJoin(), // more than 2 join (since we don't change join order)
            new ReorderedFilter(), // InSub before a Filter
            new TooManySimpleFilter(), // More than 2 simple filters
            new TooManySubqueryFilter(), // More than 2 subquery filters
            // (since filters in a chain can be freely reordered and combined)
            new TooManyProj() // More than 2 Proj (since they can be collapsed)
            );
  }

  public static List<Fragment> enumFragments() {
    final FragmentEnumerator enumerator = new FragmentEnumerator(DEFAULT_OP_SET, DEFAULT_MAX_OPS);
    enumerator.setPruningRules(EXTENDED_PRUNING_RULES);
    return enumerator.enumerate();
  }

  public static List<Fragment> enumFragments(int numOps, int pruneLevel) {
    final FragmentEnumerator enumerator = new FragmentEnumerator(DEFAULT_OP_SET, numOps);
    enumerator.setPruningRules(
        pruneLevel == 0
            ? emptySet()
            : pruneLevel == 1 ? BASIC_PRUNING_RULES : EXTENDED_PRUNING_RULES);
    return enumerator.enumerate();
  }

  public static int countOps(Op op) {
    if (op.kind() == INPUT) return 0;

    int count = 0;
    for (Op predecessor : op.predecessors()) {
      count += countOps(predecessor);
    }
    return count + 1;
  }

  public static int countInput(Op op) {
    if (op.kind() == INPUT) return 1;

    int count = 0;
    for (Op predecessor : op.predecessors()) {
      count += countOps(predecessor);
    }
    return count;
  }

  /** Fill holes with Input operator and call setFragment on each operator. */
  public static Fragment setupFragment(Fragment fragment) {
    for (Hole<Op> hole : FragmentUtils.gatherHoles(fragment)) hole.fill(mk(INPUT));
    fragment.acceptVisitor(OpVisitor.traverse(it -> it.setFragment(fragment)));
    return fragment;
  }
}
