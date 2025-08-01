package sler.stmt.dao;

import sler.stmt.dao.internal.DbTimingDao;
import sler.stmt.support.Timing;

import java.util.List;

public interface TimingDao {
  List<Timing> findByStmt(String appName, int stmtId);

  void save(Timing timing);

  void beginBatch();

  void endBatch();

  static TimingDao instance() {
    return DbTimingDao.instance();
  }
}
