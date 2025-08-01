module sler.sql {
  exports sler.sql;
  exports sler.sql.util;
  exports sler.sql.support.action;
  exports sler.sql.support.locator;
  exports sler.sql.support.resolution;
  exports sler.sql.schema;
  exports sler.sql.plan;
  exports sler.sql.ast;
  exports sler.sql.ast.constants;

  requires sler.common;
  requires org.antlr.antlr4.runtime;
  requires org.apache.commons.lang3;
  requires com.google.common;
  requires trove4j;
}
