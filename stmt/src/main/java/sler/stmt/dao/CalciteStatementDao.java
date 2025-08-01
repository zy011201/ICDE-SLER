package sler.stmt.dao;

import sler.stmt.CalciteStmtProfile;
import sler.stmt.Statement;
import sler.stmt.dao.internal.CalciteDbStatementDao;

import java.util.List;

public interface CalciteStatementDao {
  Statement findOne(String appName, int stmtId);

  Statement findOneCalciteVersion(String appName, int stmtId);

  List<Statement> findByApp(String appName);

  List<Statement> findAll();

  void cleanProfileData();

  void updateProfile(CalciteStmtProfile stmtProfile);

  static CalciteStatementDao instance() {
    return CalciteDbStatementDao.instance();
  }
}
