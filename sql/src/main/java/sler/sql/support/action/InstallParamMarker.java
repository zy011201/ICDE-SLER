package sler.sql.support.action;

import sler.sql.ast.SqlContext;
import sler.sql.ast.SqlNode;
import sler.sql.support.resolution.ParamDesc;
import sler.sql.support.resolution.Params;
import sler.sql.ast.ExprFields;
import sler.sql.ast.ExprKind;

import static sler.sql.support.resolution.Params.PARAMS;

class InstallParamMarker {
  public static void normalize(SqlNode root) {
    final Params params = root.context().getAdditionalInfo(PARAMS);
    params.forEach(InstallParamMarker::installParamMarker);
  }

  private static void installParamMarker(ParamDesc param) {
    final SqlContext context = param.node().context();
    final SqlNode paramMarker = SqlNode.mk(context, ExprKind.Param);
    paramMarker.$(ExprFields.Param_Number, param.index());
    context.displaceNode(param.node().nodeId(), paramMarker.nodeId());
  }
}
