package sler.stmt.support;

import sler.stmt.CalciteStmtProfile;
import sler.stmt.StmtProfile;
import sler.stmt.dao.CalciteStatementDao;
import sler.stmt.dao.OptStatementDao;

public interface UpdateProfile {
  static void cleanCalcite() {
    CalciteStatementDao.instance().cleanProfileData();
  }

  static void updateCalciteProfile(CalciteStmtProfile stmtProfile) {
    CalciteStatementDao.instance().updateProfile(stmtProfile);
  }

  static void updateProfile(StmtProfile stmtProfile, OptimizerType type) {
    OptStatementDao.instance(type).updateStmtProfile(stmtProfile);
  }
}
