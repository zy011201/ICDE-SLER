package sler.superopt.substitution;

import me.tongfei.progressbar.ProgressBar;
import sler.common.utils.ListSupport;
import sler.common.utils.SetSupport;
import sler.superopt.constraint.Constraints;
import sler.superopt.optimizer.Optimizer;
import sler.sql.plan.*;
import sler.superopt.fragment.*;

import java.io.IOException;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;

import org.apache.commons.lang.ObjectUtils.Null;

import static com.google.common.collect.Lists.newArrayList;
import static sler.common.utils.IterableSupport.zip;
import static sler.sql.plan.PlanSupport.stringifyTree;
import static sler.superopt.optimizer.OptimizerSupport.*;

public class NormalizeRuleBank {
  private static SubstitutionBank bank = null;

  private NormalizeRuleBank() {}

  public static Boolean isNormalizedRule(Substitution rule){
    if(bank == null){
      try {
        // 导入标准化规则库
        bank = SubstitutionSupport.loadBank(Path.of("/root/sler/sler_data/rules/normalize/6t6n.txt"));
      } catch (IOException e) {
        System.out.println(e);
      }
    }

    // 构建实际查询与数据库场景
    final var pair = rule.isExtended() ? SubstitutionSupport.translateAsPlan2(rule) : SubstitutionSupport.translateAsPlan(rule);
    final PlanContext left = pair.getLeft(), right = pair.getRight();
    if (left == null || right == null) return false;
    if (PlanSupport.isLiteralEq(left, right)) return false;

    // 使用标准化规则库优化源查询与目标查询
    final Set<String> left_optimized = optimizeAsString(left, bank, completePlan(left));
    final Set<String> right_optimized = optimizeAsString(right, bank, completePlan(right));

    return left_optimized.isEmpty() && right_optimized.isEmpty();
  }

  private static Set<String> optimizeAsString(
      PlanContext plan, SubstitutionBank rules, boolean isCappedByProj) {
    final Optimizer optimizer = Optimizer.mk(rules);
    //    optimizer.setTracing(true);
    final Set<PlanContext> optimized;
    if (!isCappedByProj) {
      optimized = optimizer.optimize(plan);
    } else {
      optimized = optimizer.optimizePartial(plan, plan.childOf(plan.root(), 0));
    }
    //    for (PlanContext opt : optimized) OptimizerSupport.dumpTrace(optimizer, opt);
    return SetSupport.map(optimized, it -> stringifyTree(it, it.root(), true));
  }

  private static boolean completePlan(PlanContext plan) {
    final int oldRoot = plan.root();
    final PlanKind oldRootKind = plan.kindOf(oldRoot);
    if (oldRootKind != PlanKind.Join && !oldRootKind.isFilter()) return false;

    final ValuesRegistry valuesReg = plan.valuesReg();
    final Values inValues = valuesReg.valuesOf(oldRoot);
    final List<String> names = ListSupport.map(inValues, Value::name);
    final List<Expression> exprs = ListSupport.map(inValues, PlanSupport::mkColRefExpr);
    zip(exprs, inValues, (e, v) -> valuesReg.bindValueRefs(e, newArrayList(v)));

    final ProjNode proj = ProjNode.mk(false, names, exprs);
    final int projNode = plan.bindNode(proj);
    plan.setChild(projNode, 0, oldRoot);
    plan.setRoot(projNode);
    return true;
  }

  // private static PlanContext mkProbingPlan(Substitution rule) {
  //   final var pair = rule.isExtended() ? SubstitutionSupport.translateAsPlan2(rule) : SubstitutionSupport.translateAsPlan(rule);
  //   final PlanContext left = pair.getLeft(), right = pair.getRight();
  //   if (left == null || right == null) return null;
  //   if (PlanSupport.isLiteralEq(left, right)) return null;
  //   return left;
  // }

  // private static List<Join> collectJoins(Fragment fragment) {
  //   final CollectJoin collectJoin = new CollectJoin();
  //   fragment.acceptVisitor(collectJoin);
  //   return collectJoin.joins;
  // }

  // private static class CollectJoin implements OpVisitor {
  //   private final List<Join> joins = new ArrayList<>();

  //   @Override
  //   public void leaveLeftJoin(LeftJoin op) {
  //     joins.add(op);
  //   }

  //   @Override
  //   public void leaveInnerJoin(InnerJoin op) {
  //     joins.add(op);
  //   }
  // }

  // private static class CheckFlipJoin {
  //   private final Substitution rule;
  //   private boolean containsFlip;

  //   private CheckFlipJoin(Substitution rule) {
  //     this.rule = rule;
  //     this.containsFlip = false;
  //   }

  //   private boolean check() {
  //     final List<Join> joins0 = collectJoins(rule._0());
  //     final List<Join> joins1 = collectJoins(rule._1());
  //     if (joins0.isEmpty() || joins1.isEmpty()) return false;
  //     for (Join join0 : joins0) {
  //       for (Join join1 : joins1) {
  //         if (isEqOpTree(join0, join1) && containsFlip) return true;
  //       }
  //     }
  //     return false;
  //   }

  //   private boolean isEqOpTree(Op op0, Op op1) {
  //     if ((!op0.kind().isJoin() || !op1.kind().isJoin()) && op0.kind() != op1.kind()) return false;

  //     switch (op0.kind()) {
  //       case PROJ:
  //         return isEqProj((Proj) op0, (Proj) op1);
  //       case LEFT_JOIN:
  //       case INNER_JOIN:
  //         if (isEqJoin((Join) op0, (Join) op1)) return true;
  //         else if (isFlippedJoin((Join) op0, (Join) op1)) {
  //           containsFlip = true;
  //           return true;
  //         } else return false;
  //       case SIMPLE_FILTER:
  //         return isEqFilter((SimpleFilter) op0, (SimpleFilter) op1);
  //       case IN_SUB_FILTER:
  //         return isEqInSub((InSubFilter) op0, (InSubFilter) op1);
  //       case INPUT:
  //         return isEqInput((Input) op0, (Input) op1);
  //       case SET_OP:
  //         return isEqSetOp((Union) op0, (Union) op1);
  //       case AGG:
  //         return isEqAgg((Agg) op0, (Agg) op1);
  //       default:
  //         throw new IllegalArgumentException("unsupported op: " + op0);
  //     }
  //   }

  //   private boolean isEqProj(Proj proj0, Proj proj1) {
  //     final Constraints constraints = rule.constraints();
  //     if (!constraints.isEq(proj0.attrs(), constraints.instantiationOf(proj1.attrs())))
  //       return false;
  //     return isEqOpTree(proj0.predecessors()[0], proj1.predecessors()[0]);
  //   }

  //   private boolean isEqJoin(Join join0, Join join1) {
  //     final Constraints constraints = rule.constraints();
  //     if (!constraints.isEq(join0.lhsAttrs(), constraints.instantiationOf(join1.lhsAttrs()))
  //         || !constraints.isEq(join0.rhsAttrs(), constraints.instantiationOf(join1.rhsAttrs())))
  //       return false;
  //     return isEqOpTree(join0.predecessors()[0], join1.predecessors()[0])
  //         && isEqOpTree(join0.predecessors()[1], join1.predecessors()[1]);
  //   }

  //   private boolean isFlippedJoin(Join join0, Join join1) {
  //     final Constraints constraints = rule.constraints();
  //     final Symbol lhs0 = join0.lhsAttrs(), rhs0 = join0.rhsAttrs();
  //     final Symbol lhs1 = constraints.instantiationOf(join1.lhsAttrs());
  //     final Symbol rhs1 = constraints.instantiationOf(join1.rhsAttrs());
  //     if (!constraints.isEq(lhs0, rhs1) || !constraints.isEq(rhs0, lhs1)) return false;
  //     return isEqOpTree(join0.predecessors()[0], join1.predecessors()[1])
  //         && isEqOpTree(join0.predecessors()[1], join1.predecessors()[0]);
  //   }

  //   private boolean isEqFilter(SimpleFilter filter0, SimpleFilter filter1) {
  //     final Constraints constraints = rule.constraints();
  //     if (!constraints.isEq(filter0.predicate(), constraints.instantiationOf(filter1.predicate()))
  //         || !constraints.isEq(filter0.attrs(), constraints.instantiationOf(filter1.attrs())))
  //       return false;
  //     return isEqOpTree(filter0.predecessors()[0], filter1.predecessors()[0]);
  //   }

  //   private boolean isEqInSub(InSubFilter filter0, InSubFilter filter1) {
  //     final Constraints constraints = rule.constraints();
  //     if (!constraints.isEq(filter0.attrs(), constraints.instantiationOf(filter1.attrs())))
  //       return false;
  //     return isEqOpTree(filter0.predecessors()[0], filter1.predecessors()[0])
  //         && isEqOpTree(filter0.predecessors()[1], filter1.predecessors()[1]);
  //   }

  //   private boolean isEqInput(Input input0, Input input1) {
  //     final Constraints constraints = rule.constraints();
  //     return constraints.isEq(input0.table(), constraints.instantiationOf(input1.table()));
  //   }

  //   private boolean isEqSetOp(Union setOp0, Union setOp1) {
  //     return isEqOpTree(setOp0.predecessors()[0], setOp1.predecessors()[0])
  //         && isEqOpTree(setOp0.predecessors()[1], setOp1.predecessors()[1]);
  //   }

  //   private boolean isEqAgg(Agg agg0, Agg agg1) {
  //     final Constraints C = rule.constraints();
  //     if (!C.isEq(agg0.aggregateAttrs(), C.instantiationOf(agg1.aggregateAttrs()))) return false;
  //     if (!C.isEq(agg0.groupByAttrs(), C.instantiationOf(agg1.groupByAttrs()))) return false;
  //     if (!C.isEq(agg0.aggFunc(), C.instantiationOf(agg1.aggFunc()))) return false;
  //     if (!C.isEq(agg0.havingPred(), C.instantiationOf(agg1.havingPred()))) return false;
  //     return isEqOpTree(agg0.predecessors()[0], agg1.predecessors()[0]);
  //   }
  // }

  public static void main(String[] args) throws IOException {
    final Substitution rule =
        Substitution.parse(
            "Proj<a4 s1>(LeftJoin<a2 a3>(Proj*<a1 s0>(InSubFilter<a0>(Input<t0>,Input<t1>)),Input<t2>))|Proj*<a9 s3>(InnerJoin<a7 a8>(Proj<a6 s2>(InSubFilter<a5>(Input<t3>,Input<t4>)),Input<t5>))|TableEq(t0,t2);AttrsEq(a0,a2);AttrsEq(a0,a3);AttrsEq(a0,a4);AttrsEq(a2,a3);AttrsEq(a2,a4);AttrsEq(a3,a4);AttrsSub(a0,t0);AttrsSub(a1,t0);AttrsSub(a2,s0);AttrsSub(a3,t2);AttrsSub(a4,t2);Unique(t0,a0);Unique(t2,a3);Unique(t2,a4);TableEq(t3,t0);TableEq(t4,t1);TableEq(t5,t2);AttrsEq(a5,a2);AttrsEq(a6,a1);AttrsEq(a7,a2);AttrsEq(a8,a3);AttrsEq(a9,a3);SchemaEq(s2,s0);SchemaEq(s3,s1)");
    System.out.println(NormalizeRuleBank.isNormalizedRule(rule));
  }
}
