package sler.stmt.internal;

import sler.stmt.CalciteStmtProfile;

public class CalCiteStmtProfileImpl implements CalciteStmtProfile {

  private final String appName;
  private final int stmtId;

  private final Long p50BaseLatency;
  private final Long p90BaseLatency;
  private final Long p99BaseLatency;

  private final Long p50OptLatencyCalcite;
  private final Long p90OptLatencyCalcite;
  private final Long p99OptLatencyCalcite;

  private final Long p50OptLatencysler;
  private final Long p90OptLatencysler;
  private final Long p99OptLatencysler;

  public CalCiteStmtProfileImpl(
      String appName,
      int stmtId,
      Long p50BaseLatency,
      Long p90BaseLatency,
      Long p99BaseLatency,
      Long p50OptLatencyCalcite,
      Long p90OptLatencyCalcite,
      Long p99OptLatencyCalcite,
      Long p50OptLatencysler,
      Long p90OptLatencysler,
      Long p99OptLatencysler) {
    this.appName = appName;
    this.stmtId = stmtId;
    this.p50BaseLatency = p50BaseLatency;
    this.p90BaseLatency = p90BaseLatency;
    this.p99BaseLatency = p99BaseLatency;
    this.p50OptLatencyCalcite = p50OptLatencyCalcite;
    this.p90OptLatencyCalcite = p90OptLatencyCalcite;
    this.p99OptLatencyCalcite = p99OptLatencyCalcite;
    this.p50OptLatencysler = p50OptLatencysler;
    this.p90OptLatencysler = p90OptLatencysler;
    this.p99OptLatencysler = p99OptLatencysler;
  }

  @Override
  public String appName() {
    return appName;
  }

  @Override
  public int stmtId() {
    return stmtId;
  }

  @Override
  public Float p50ImproveCalcite() {
    if (p50OptLatencyCalcite == null) return null;
    return (float) (1.0 - ((float) p50OptLatencyCalcite) / ((float) p50BaseLatency));
  }

  @Override
  public Float p90ImproveCalcite() {
    if (p90OptLatencyCalcite == null) return null;
    return (float) (1.0 - ((float) p90OptLatencyCalcite) / ((float) p90BaseLatency));
  }

  @Override
  public Float p99ImproveCalcite() {
    if (p99OptLatencyCalcite == null) return null;
    return (float) (1.0 - ((float) p99OptLatencyCalcite) / ((float) p99BaseLatency));
  }

  @Override
  public Float p50Improvesler() {
    if (p50OptLatencysler == null) return null;
    return (float) (1.0 - ((float) p50OptLatencysler) / ((float) p50BaseLatency));
  }

  @Override
  public Float p90Improvesler() {
    if (p90OptLatencysler == null) return null;
    return (float) (1.0 - ((float) p90OptLatencysler) / ((float) p90BaseLatency));
  }

  @Override
  public Float p99Improvesler() {
    if (p99OptLatencysler == null) return null;
    return (float) (1.0 - ((float) p99OptLatencysler) / ((float) p99BaseLatency));
  }

}
