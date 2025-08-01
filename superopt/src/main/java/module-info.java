module sler.superopt {
  exports sler.superopt;
  exports sler.superopt.logic;
  exports sler.superopt.optimizer;
  exports sler.superopt.profiler;
  exports sler.superopt.substitution;
  exports sler.superopt.uexpr;

  requires com.google.common;
  requires org.apache.commons.lang3;
  requires java.logging;
  requires sler.common;
  requires sler.sql;
  requires sler.stmt;
  requires sler.spes;
  requires java.sql;
  requires org.postgresql.jdbc;
  requires com.zaxxer.hikari;
  requires progressbar;
  requires trove4j;
  requires z3;
  requires com.microsoft.sqlserver.jdbc;
  requires calcite.core;
  requires mysql.connector.java;
}
