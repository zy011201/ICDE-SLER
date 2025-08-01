module sler.spes {
  exports sler.spes.AlgeNode;
  exports sler.spes.AlgeNodeParser;
  exports sler.spes.AlgeRule;
  exports sler.spes.RexNodeHelper;
  exports sler.spes.SymbolicRexNode;
  exports sler.spes.Z3Helper;

  requires com.google.common;
  requires org.apache.commons.lang3;
  requires commons.math3;
  requires annotations;
  requires trove4j;
  requires z3;
  requires calcite.core;
}
