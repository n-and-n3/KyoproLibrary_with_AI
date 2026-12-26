import sys
from atcoder.dsu import DSU
from atcoder.fenwicktree import FenwickTree
from acl_cpp.dsu import dsu as CppDSU
from acl_cpp.convolution import convolution998244353

n = int(input())
values = list(map(int, input().split()))
assert len(values) == n
for cls in (DSU, CppDSU):
    dsu = cls(n)
    dsu.merge(0, n - 1)
    assert dsu.same(0, n - 1)
tree = FenwickTree(n)
for i, value in enumerate(values):
    tree.add(i, value)
assert tree.sum(0, n) == sum(values)
assert list(convolution998244353([1, 2], [3, 4])) == [3, 10, 8]
assert len(str(10**5000)) == 5001
print(sys.implementation.name, 'ACL OK', tree.sum(0, n))
