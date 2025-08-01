package sler.superopt.runner;

import sler.common.utils.Args;
import sler.common.utils.IOSupport;
import sler.sql.ast.SqlNode;
import sler.superopt.substitution.Substitution;
import sler.superopt.substitution.SubstitutionBank;
import sler.superopt.uexpr.UExprSupport;
import sler.superopt.uexpr.UExprTranslationResult;
import sler.superopt.logic.LogicSupport;

import static sler.sql.plan.PlanSupport.translateAsAst;
import static sler.superopt.substitution.SubstitutionSupport.*;

import java.io.PrintWriter;
import java.nio.file.Path;

import me.tongfei.progressbar.ProgressBar;

public class VerifyRules implements Runner {
  private SubstitutionBank bank;
  private SubstitutionBank eqbank;
  private Path outFile;

  @Override
  public void prepare(String[] argStrings) throws Exception {
    final Args args = Args.parse(argStrings, 1);
    final String rules = args.getOptional("R", "rules", String.class, "temp/output.txt");
    final String outFileName = args.getOptional("o", "output", String.class, "temp/output.txt");
    outFile = RunnerSupport.dataDir().resolve(outFileName);
    bank = loadBank(RunnerSupport.dataDir().resolve(rules));
    eqbank = SubstitutionBank.mk();
  }

  @Override
  public void run() throws Exception {
    try (final ProgressBar pb = new ProgressBar("Verify", bank.size())){
      for (Substitution rule : bank.rules()) {
        pb.step();
        try{
          if(runBuiltin(rule)==LogicSupport.EQ)
            eqbank.add(rule);
        }
        catch(Exception e){
          // System.out.println("Rule-" + rule.id()+": ERROR");
        }
      }
    }
    try (final PrintWriter out = IOSupport.newPrintWriter(outFile)) {
      for (Substitution rule : eqbank.rules()) out.println(rule);
    }
  }

  private static int runBuiltin(Substitution rule) {
    final UExprTranslationResult uExprs = UExprSupport.translateToUExpr(rule);
    // System.out.println("3. U-Expression");
    // System.out.println("  [[q0]](" + uExprs.sourceOutVar() + ") := " + uExprs.sourceExpr());
    // System.out.println("  [[q1]](" + uExprs.targetOutVar() + ") := " + uExprs.targetExpr());
    // System.out.println();

    // System.out.println("4. First-Order Formulas (Z3 Script)");
    // LogicSupport.setDumpFormulas(true);
    final int result = LogicSupport.proveEq(uExprs);
    // System.out.println();
    return result;
    // System.out.println("Rule-" + rule.id() + ": " + LogicSupport.stringifyResult(result));
  }

  private static void runSpes(Substitution rule) {
    final int result = LogicSupport.proveEqBySpes(rule);
    System.out.println();
    System.out.println("Rule-" + rule.id() + ": " + LogicSupport.stringifyResult(result));
  }
}
