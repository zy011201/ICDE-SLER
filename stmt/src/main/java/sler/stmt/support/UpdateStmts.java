package sler.stmt.support;

import sler.stmt.Statement;
import sler.stmt.dao.CalciteOptStatementDao;
import sler.stmt.dao.OptStatementDao;

public interface UpdateStmts {
  static void cleanOptStmts(OptimizerType type) {
    OptStatementDao.instance(type).cleanOptStmts();
  }

  static void updateOptStmts(Statement stmt, OptimizerType type) {
    OptStatementDao.instance(type).updateOptStmts(stmt);
  }

  static void cleanCalciteOptStmts() {
    CalciteOptStatementDao.instance().cleanOptStmts();
  }
  static void updateCalciteOptStmts(Statement stmt) {
    CalciteOptStatementDao.instance().updateOptStmts(stmt);
  }
}
