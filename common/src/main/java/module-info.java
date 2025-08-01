module sler.common {
  exports sler.common.utils;
  exports sler.common.tree;
  exports sler.common.field;
  exports sler.common.datasource;
  exports sler.common.io;
  exports sler.common.datasource.db;

  requires com.google.common;
  requires org.apache.commons.lang3;
  requires annotations;
  requires trove4j;
  requires com.zaxxer.hikari;
  requires java.sql;
}
