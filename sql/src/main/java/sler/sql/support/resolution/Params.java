package sler.sql.support.resolution;

import sler.sql.ast.AdditionalInfo;
import sler.sql.ast.SqlNode;

import java.util.function.Consumer;
import java.util.function.Predicate;

public interface Params extends AdditionalInfo<Params> {
  AdditionalInfo.Key<Params> PARAMS = ParamsImpl::new;

  int numParams();

  ParamDesc paramOf(SqlNode node);

  void forEach(Consumer<ParamDesc> consumer);

  boolean forEach(Predicate<ParamDesc> consumer);

  JoinGraph joinGraph();
}
