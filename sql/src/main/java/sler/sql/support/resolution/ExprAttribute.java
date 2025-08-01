package sler.sql.support.resolution;

import sler.sql.ast.SqlNode;
import sler.sql.schema.Column;

class ExprAttribute extends AttributeBase {
  private final SqlNode expr;

  ExprAttribute(Relation owner, String name, SqlNode expr) {
    super(owner, name);
    this.expr = expr;
  }

  @Override
  public SqlNode expr() {
    return expr;
  }

  @Override
  public Column column() {
    return null;
  }
}
