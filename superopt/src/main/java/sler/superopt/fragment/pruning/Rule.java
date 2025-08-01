package sler.superopt.fragment.pruning;

import sler.superopt.fragment.Fragment;

public interface Rule {
  boolean match(Fragment g);
}
