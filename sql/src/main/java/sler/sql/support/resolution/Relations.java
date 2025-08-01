package sler.sql.support.resolution;

import sler.sql.ast.AdditionalInfo;
import sler.sql.ast.SqlNode;

public interface Relations extends AdditionalInfo<Relations> {
  AdditionalInfo.Key<Relations> RELATION = RelationsImpl::new;

  Relation enclosingRelationOf(SqlNode node);
}
