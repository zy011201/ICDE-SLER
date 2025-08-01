package sler.sql.support.resolution;

import sler.sql.ast.SqlNode;
import sler.sql.ast.SqlKind;
import sler.sql.ast.TableSourceKind;

import java.util.List;

public interface Relation {
  SqlNode rootNode(); // invariant: isRelationBoundary(rootNode())

  String qualification();

  List<Relation> inputs();

  List<Attribute> attributes();

  Attribute resolveAttribute(String qualification, String name);

  static boolean isRelationRoot(SqlNode node) {
    return SqlKind.Query.isInstance(node) || TableSourceKind.SimpleSource.isInstance(node);
  }
}
