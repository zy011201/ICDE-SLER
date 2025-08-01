package sler.stmt;

import sler.stmt.internal.CalCiteStmtProfileImpl;

public interface CalciteStmtProfile {
  String appName();

  int stmtId();

  Float p50ImproveCalcite();

  Float p90ImproveCalcite();

  Float p99ImproveCalcite();

  Float p50Improvesler();

  Float p90Improvesler();

  Float p99Improvesler();

  static CalciteStmtProfile mk(
      String appName,
      int stmtId,
      Long p50Base,
      Long p90Base,
      Long p99Base,
      Long p50OptCalcite,
      Long p90OptCalcite,
      Long p99OptCalcite,
      Long p50Optsler,
      Long p90Optsler,
      Long p99Optsler) {
    return new CalCiteStmtProfileImpl(
        appName,
        stmtId,
        p50Base,
        p90Base,
        p99Base,
        p50OptCalcite,
        p90OptCalcite,
        p99OptCalcite,
        p50Optsler,
        p90Optsler,
        p99Optsler);
  }
}
