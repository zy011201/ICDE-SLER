package sler.superopt.fragment;

public interface Limit extends Op {
  @Override
  default OpKind kind() {
    return OpKind.LIMIT;
  }
}
