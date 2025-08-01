package sler.superopt.daemon;

import org.apache.commons.lang3.NotImplementedException;
import sler.sql.ast.SqlNode;
import sler.stmt.Statement;
import sler.superopt.profiler.ConnectionProvider;

import static sler.common.datasource.DbSupport.MySQL;
import static sler.common.datasource.DbSupport.PostgreSQL;

public interface Registration {
  void register(Statement stmt, SqlNode optimized);

  boolean contains(Statement stmt);

  static Registration make(String dbType, ConnectionProvider connPool) {
    switch (dbType) {
      case MySQL:
        return new MySQLRegistration(connPool);
      case PostgreSQL:
        throw new NotImplementedException();
      default:
        throw new IllegalArgumentException();
    }
  }
}
