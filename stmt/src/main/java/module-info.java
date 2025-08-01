module sler.stmt {
  requires sler.common;
  requires sler.sql;
  requires sqlite.jdbc;
  requires java.sql;
  requires com.google.common;
  requires org.apache.commons.lang3;

  exports sler.stmt;
  exports sler.stmt.support;
}
