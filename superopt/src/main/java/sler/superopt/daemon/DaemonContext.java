package sler.superopt.daemon;

import sler.sql.ast.SqlNode;
import sler.stmt.App;
import sler.stmt.Statement;

import java.lang.System.Logger;

public interface DaemonContext {
  Logger LOG = System.getLogger("sler");

  App appOf(String contextName);

  Registration registrationOf(String contextName);

  SqlNode optimize(Statement stmt);

  void run();

  void stop();
}
