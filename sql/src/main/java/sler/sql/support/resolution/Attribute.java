package sler.sql.support.resolution;

import sler.sql.ast.SqlNode;
import sler.sql.schema.Column;

public interface Attribute {
  String name();

  Relation owner();

  SqlNode expr();

  Column column();
}
