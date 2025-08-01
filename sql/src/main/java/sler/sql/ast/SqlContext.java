package sler.sql.ast;

import sler.common.tree.LabeledTreeContext;
import sler.sql.schema.Schema;

public interface SqlContext extends LabeledTreeContext<SqlKind> {
  Schema schema();

  String dbType();

  void setSchema(Schema schema);

  void setDbType(String dbType);

  void displaceNode(int oldNode, int newNode);

  <T extends AdditionalInfo<T>> T getAdditionalInfo(AdditionalInfo.Key<T> key);

  void removeAdditionalInfo(AdditionalInfo.Key<?> key);

  void clearAdditionalInfo();

  static SqlContext mk(int expectedNumNodes) {
    return new SqlContextImpl(expectedNumNodes, null);
  }
}
