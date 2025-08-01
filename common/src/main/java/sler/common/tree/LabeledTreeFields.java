package sler.common.tree;

import sler.common.field.Fields;

public interface LabeledTreeFields<Kind> extends Fields {
  Kind kind();

  int parent();
}
