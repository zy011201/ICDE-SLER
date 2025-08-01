package sler.sql.support.resolution;

import sler.sql.ast.SqlNode;
import sler.sql.schema.Column;

class ColumnAttribute extends AttributeBase {
  private final Column column;

  ColumnAttribute(Relation owner, Column column) {
    super(owner, column.name());
    this.column = column;
  }

  @Override
  public SqlNode expr() {
    return null;
  }

  @Override
  public Column column() {
    return column;
  }
}
