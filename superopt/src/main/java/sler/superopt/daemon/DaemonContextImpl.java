package sler.superopt.daemon;

import com.google.common.collect.Iterables;
import sler.common.utils.SetSupport;
import sler.sql.SqlSupport;
import sler.sql.ast.SqlNode;
import sler.sql.plan.PlanContext;
import sler.sql.plan.PlanSupport;
import sler.sql.schema.Schema;
import sler.stmt.App;
import sler.stmt.Statement;
import sler.superopt.optimizer.Optimizer;
import sler.superopt.profiler.ConnectionProvider;
import sler.superopt.profiler.DataSourceFactory;
import sler.superopt.substitution.SubstitutionBank;
import sler.superopt.substitution.SubstitutionSupport;

import java.io.IOException;
import java.net.Inet4Address;
import java.net.InetAddress;
import java.nio.file.Paths;
import java.util.HashMap;
import java.util.Map;
import java.util.Properties;
import java.util.Set;
import java.util.concurrent.ArrayBlockingQueue;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.ThreadPoolExecutor;
import java.util.concurrent.TimeUnit;

import static sler.sql.plan.PlanSupport.translateAsAst;

public class DaemonContextImpl implements DaemonContext {
  private final SubstitutionBank bank;
  private final Map<String, App> appMap;
  private final Map<String, Registration> regs;

  private final Server server;
  private final ExecutorService executor;

  private boolean stopped;

  private DaemonContextImpl(SubstitutionBank bank, Server server, ExecutorService executor) {
    this.bank = bank;
    this.executor = executor;
    this.appMap = new HashMap<>();
    this.regs = new HashMap<>();
    this.server = server;
  }

  public static DaemonContext make(Properties config) throws IOException {
    // TODO: read custom context from property

    final String bankPath = config.getProperty("bank_path", "sler_data/filtered_bank");
    final SubstitutionBank bank = SubstitutionSupport.loadBank(Paths.get(bankPath));

    final int port = Integer.parseInt(config.getProperty("port", "9876"));
    final String inetAddrStr = config.getProperty("bind_address", "localhost");
    final InetAddress inetAddr = Inet4Address.getByName(inetAddrStr);
    final UDPServer server = new UDPServer(inetAddr, port, new ArrayBlockingQueue<>(1024));

    final String maxWorkersStr = config.getProperty("max_workers");
    final int maxWorkers =
        maxWorkersStr == null
            ? Runtime.getRuntime().availableProcessors()
            : Integer.parseInt(maxWorkersStr);
    final ThreadPoolExecutor executor =
        new ThreadPoolExecutor(1, maxWorkers, 60, TimeUnit.SECONDS, new ArrayBlockingQueue<>(1024));

    return new DaemonContextImpl(bank, server, executor);
  }

  @Override
  public App appOf(String contextName) {
    return appMap.computeIfAbsent(contextName, App::of);
  }

  @Override
  public Registration registrationOf(String contextName) {
    final App app = appOf(contextName);
    return regs.computeIfAbsent(contextName, ignored -> makeRegistration(app));
  }

  @Override
  public SqlNode optimize(Statement stmt) {
    final Schema schema = stmt.app().schema("base");
    final SqlNode ast = SqlSupport.parseSql(schema.dbType(), stmt.rawSql());
    final PlanContext plan = PlanSupport.assemblePlan(ast, schema);
    final Optimizer optimizer = Optimizer.mk(bank);
    final Set<PlanContext> optimized = optimizer.optimize(plan);
    final Set<SqlNode> sqls = SetSupport.map(optimized, it -> translateAsAst(it, it.root(), false));
    return Iterables.get(sqls, 0); // TODO
  }

  private static Registration makeRegistration(App app) {
    final String dbType = app.dbType();
    final ConnectionProvider connPool =
        DataSourceFactory.instance().mk(app.dbProps())::getConnection;
    return Registration.make(dbType, connPool);
  }

  @Override
  public void run() {
    Runtime.getRuntime().addShutdownHook(new Thread(this::stop));

    new Thread(server::run).start();
    while (!stopped) {
      try {
        final byte[] packet = server.poll();
        executor.execute(() -> new PacketHandler(this).handle(packet));

      } catch (InterruptedException ex) {
        break;
      }
    }
  }

  @Override
  public void stop() {
    server.stop();
    stopped = true;
    executor.shutdown();
  }
}
