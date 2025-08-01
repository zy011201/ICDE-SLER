package sler.superopt.runner;

import me.tongfei.progressbar.ProgressBar;
import sler.common.utils.Args;
import sler.common.utils.IOSupport;
import sler.sql.ast.SqlNode;
import sler.sql.plan.PlanContext;
import sler.sql.plan.PlanKind;
import sler.sql.plan.PlanSupport;
import sler.sql.schema.Schema;
import sler.stmt.Statement;
import sler.superopt.optimizer.OptimizationStep;
import sler.superopt.optimizer.Optimizer;
import sler.superopt.optimizer.OptimizerSupport;
import sler.superopt.substitution.Substitution;
import sler.superopt.substitution.SubstitutionBank;
import sler.superopt.substitution.SubstitutionSupport;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.*;

import static sler.common.utils.Commons.countOccurrences;
import static sler.common.utils.Commons.joining;
import static sler.common.utils.IterableSupport.all;
import static sler.sql.plan.PlanSupport.*;
import static sler.sql.support.action.NormalizationSupport.normalizeAst;
import static sler.superopt.optimizer.OptimizerSupport.*;
import static sler.superopt.runner.RunnerSupport.parseIntArg;

public class RewriteQuery implements Runner {
  private Path out, err;
  private Path rulesOut, statsOut; // 新增 statsOut 用于统计结果文件
  private String targetApp;
  private int stmtId;
  private boolean single, excludeNonEssential;
  private int verbosity;
  private SubstitutionBank rules;
  private Map<Integer, Substitution> ruleRecord;
  private Map<Integer, Integer> ruleUsageCount; // 新增：统计每条规则的应用次数
  private int totalRewrittenSqls; // 新增：统计优化后的 SQL 数量
  private int totalOriginalSqls; // 新增：统计原始 SQL 数量
  private long startTime; // 新增：记录开始时间

  @Override
  public void prepare(String[] argStrings) throws IOException {
    final Args args = Args.parse(argStrings, 1);

    final String target = args.getOptional("T", "target", String.class, null);
    if (target != null) {
      final int index = target.indexOf('-');
      if (index < 0) {
        targetApp = target;
        stmtId = -1;
      } else {
        targetApp = target.substring(0, index);
        stmtId = parseIntArg(target.substring(index + 1), "stmtId");
      }
    }

    single = args.getOptional("1", "single", boolean.class, false);
    if (single && (target == null)) {
      throw new IllegalArgumentException("-single/-1 must be specified with -T/-target");
    }

    verbosity = args.getOptional("v", "verbose", int.class, 0);
    if (single && stmtId > 0) verbosity = Integer.MAX_VALUE;

    excludeNonEssential = args.getOptional("E", boolean.class, false);

    final Path dataDir = RunnerSupport.dataDir();
    final String ruleFileName = args.getOptional("R", "rules", String.class, "rules/tarin/rules_end.txt");

    final Path ruleFilePath = dataDir.resolve(ruleFileName);
    IOSupport.checkFileExists(ruleFilePath);
    rules = SubstitutionSupport.loadBank(ruleFilePath);
    ruleRecord = new HashMap<>();
    ruleUsageCount = new HashMap<>(); // 初始化规则使用次数
    totalRewrittenSqls = 0; // 初始化优化 SQL 计数
    totalOriginalSqls = 0; // 初始化原始 SQL 计数

    if (single) return;

    final String subDirName = LocalDateTime.now().format(DateTimeFormatter.ofPattern("MMddHHmmss"));
    final String dirName = args.getOptional("D", "dir", String.class, "rewrite");
    final Path dir = dataDir.resolve(dirName).resolve("run" + subDirName);

    if (!Files.exists(dir)) Files.createDirectories(dir);

    out = dir.resolve("1_query.tsv");
    err = dir.resolve("1_err.txt");
    rulesOut = dir.resolve("1_rules.tsv");
    statsOut = dir.resolve("1_stats.txt"); // 新增统计文件路径

    if (ruleFileName.contains("spes")) Files.createFile(dir.resolve("use_spes"));
    if (ruleFileName.contains("merged")) Files.createFile(dir.resolve("use_merged"));
  }

  @Override
  public void run() throws Exception {
    startTime = System.nanoTime(); // 记录开始时间
    if (rules.isExtended()) addOptimizerTweaks(TWEAK_ENABLE_EXTENSIONS);
    addOptimizerTweaks(TWEAK_SORT_FILTERS_BEFORE_OUTPUT);

    if (single && stmtId > 0) {
      totalOriginalSqls = 1; // 单查询模式，原始 SQL 计为 1
      optimizeOne(Statement.findOne(targetApp, stmtId));
    } else {
      List<Statement> toRun = collectToRun();
      totalOriginalSqls = toRun.size(); // 批量模式，原始 SQL 数量为语句列表大小
      optimizeAll(toRun);
    }
    storeRules();
    storeStats(); // 新增：保存统计结果
  }

  private List<Statement> collectToRun() {
    final List<Statement> toRun = new ArrayList<>();
    boolean appLatch = targetApp == null;
    boolean stmtLatch = stmtId <= 0;

    for (Statement stmt : Statement.findAll()) {
      if (!appLatch) appLatch = stmt.appName().equals(targetApp);
      if (appLatch && !stmtLatch) stmtLatch = stmt.stmtId() >= stmtId;
      if (!appLatch || !stmtLatch) continue;
      if (single && !stmt.appName().equals(targetApp)) break;
      toRun.add(stmt);
    }

    return toRun;
  }

  private void optimizeAll(List<Statement> stmts) {
    try (final ProgressBar pb = new ProgressBar("Optimization", stmts.size())) {
      for (Statement stmt : stmts) {
        optimizeOne(stmt);
        pb.step();
      }
    }
  }

  private void optimizeOne(Statement stmt) {
    if (verbosity >= 3) {
        System.out.println("begin optimize " + stmt);
        if (verbosity >= 4) System.out.println(stmt.ast().toString(false));
    }

    PlanContext plan = null;
    try {
        plan = parsePlan(stmt);
        if (plan == null) return;

        if (isSimple(plan)) {
            if (verbosity >= 3) System.out.println("skip simple query " + stmt);
            return;
        }

        final Optimizer optimizer = Optimizer.mk(rules);
        optimizer.setTimeout(5000);
        optimizer.setTracing(true);

        final Set<PlanContext> optimized = optimizer.optimize(plan);
        if (optimized.isEmpty()) return;

        final List<String> optimizedSql = new ArrayList<>();
        final List<String> traces = new ArrayList<>();
        final Set<Substitution> rules = new HashSet<>();
        // 新增：记录已使用的规则集合，用于去重
        final Set<Set<Integer>> usedRuleSets = new HashSet<>();

        for (PlanContext opt : optimized) {
            final List<OptimizationStep> steps = optimizer.traceOf(opt);
            if (steps.isEmpty()) continue;
            if (excludeNonEssential && all(steps, step -> step.rule() == null)) continue;

            // 获取当前计划使用的规则 ID 集合
            final Set<Integer> ruleIds = steps.stream()
                    .map(OptimizationStep::ruleId)
                    .collect(Collectors.toSet());
            // 检查是否已经存在相同的规则集合
            if (!usedRuleSets.add(ruleIds)) {
                if (verbosity >= 3) {
                    System.out.println("skip plan with duplicate rule set: " + ruleIds);
                }
                continue;
            }

            final SqlNode sqlNode = translateAsAst(opt, opt.root(), false);
            if (sqlNode == null) {
                if (verbosity >= 1)
                    System.err.println(
                        "fail to translate optimized plan of "
                            + stmt
                            + " to SQL due to "
                            + PlanSupport.getLastError());
                if (verbosity >= 2) System.err.println(stringifyTree(opt, opt.root(), false, false));
                continue;
            }

            if (single) {
                System.out.println("===== Rewritings =====");
                System.out.println(sqlNode.toString(false));
                OptimizerSupport.dumpTrace(optimizer, opt);
            }

            optimizedSql.add(sqlNode.toString());

            final String trace = joining(",", steps, it -> String.valueOf(it.ruleId()));
            traces.add(trace);
            steps.forEach(optStep -> {
                rules.add(optStep.rule());
                ruleUsageCount.merge(optStep.ruleId(), 1, Integer::sum);
            });

            totalRewrittenSqls++;
        }

        if (single) return;

        IOSupport.appendTo(
            out,
            writer -> {
                for (int i = 0, bound = optimizedSql.size(); i < bound; i++)
                    writer.printf(
                        "%s\t%d\t%d\t%s\t%s\n",
                        stmt.appName(), stmt.stmtId(), i, optimizedSql.get(i), traces.get(i));
            });

        for (Substitution rule : rules) {
            if (rule != null && !ruleRecord.containsKey(rule.id())) {
                ruleRecord.put(rule.id(), rule);
            }
        }

    } catch (Throwable ex) {
        if (verbosity >= 1) System.err.println("fail to optimize stmt " + stmt);
        if (verbosity >= 2) {
            System.err.println(stmt.ast().toString(false));
            if (plan != null) System.err.println(stringifyTree(plan, plan.root(), false, false));
            ex.printStackTrace();
        }
        if (single) return;

        IOSupport.appendTo(
            err,
            writer -> {
                writer.print(" >");
                writer.println(stmt);
                ex.printStackTrace(writer);
            });
    }
}
  private PlanContext parsePlan(Statement stmt) {
    final Schema schema = stmt.app().schema("base", true);
    try {
      final SqlNode ast = stmt.ast();

      if (ast == null) {
        if (verbosity >= 1) System.err.println("fail to parse sql " + stmt);
        return null;
      }

      if (!PlanSupport.isSupported(ast)) {
        if (verbosity >= 1)
          System.err.println("fail to parse plan " + stmt + " due to unsupported SQL feature");
        return null;
      }

      ast.context().setSchema(schema);
      final PlanContext plan = assemblePlan(ast, schema);

      if (plan == null) {
        if (verbosity >= 1)
          System.err.println(
              "fail to parse plan " + stmt + " due to " + PlanSupport.getLastError());
      }

      return plan;

    } catch (Throwable ex) {
      if (verbosity >= 1) {
        System.err.println("fail to parse sql/plan " + stmt + " due to exception");
        ex.printStackTrace();
      }
      return null;
    }
  }

  private void storeRules() {
    ArrayList<Integer> rules = new ArrayList<>(ruleRecord.keySet());
    Collections.sort(rules);
    for (Integer ruleId : rules) {
      IOSupport.appendTo(
          rulesOut,
          writer -> {
            writer.printf(
                "%d\t%s\n",
                ruleId, ruleRecord.get(ruleId));
          }
      );
    }
  }

  private void storeStats() {
    long endTime = System.nanoTime();
    double totalTimeSeconds = (endTime - startTime) / 1_000_000_000.0; // 转换为秒

    IOSupport.appendTo(
        statsOut,
        writer -> {
          writer.println("Optimization Statistics:");
          writer.printf("Total Original SQLs: %d\n", totalOriginalSqls);
          writer.printf("Total Rewritten SQLs: %d\n", totalRewrittenSqls);
          writer.printf("Total Unique Rules Applied: %d\n", ruleRecord.size());
          writer.println("Rule Usage Counts:");
          for (Map.Entry<Integer, Integer> entry : ruleUsageCount.entrySet()) {
            writer.printf("Rule %d: %d times\n", entry.getKey(), entry.getValue());
          }
          writer.printf("Total Running Time: %.3f seconds\n", totalTimeSeconds);
        }
    );
  }

  private static boolean isTooComplex(String sql) {
    return countOccurrences(sql.toLowerCase(Locale.ROOT), "join") >= 10;
  }

  private static boolean isSimple(PlanContext plan) {
    int node = plan.root();
    if (plan.kindOf(node) == PlanKind.Limit) node = plan.childOf(node, 0);
    if (plan.kindOf(node) == PlanKind.Sort) node = plan.childOf(node, 0);
    if (plan.kindOf(node) != PlanKind.Proj || PlanSupport.isDedup(plan, node)) return false;
    node = plan.childOf(node, 0);

    while (plan.kindOf(node) == PlanKind.Filter) node = plan.childOf(node, 0);
    return plan.kindOf(node) == PlanKind.Input;
  }
}
