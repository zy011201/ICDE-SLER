package sler.stmt.support;

import sler.stmt.dao.IssueDao;

import java.util.List;

public interface Issue {
  String app();

  int stmtId();

  static List<Issue> findAll() {
    return IssueDao.instance().findAll();
  }
}
