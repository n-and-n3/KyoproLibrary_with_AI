from python import atcoder.dsu as dsu_module
from python import acl_cpp.dsu as cpp_dsu_module
from python import acl_cpp.convolution as convolution_module

n = int(input())
values = list(map(int, input().split()))
dsu = dsu_module.DSU(n)
dsu.merge(0, n - 1)
assert bool(dsu.same(0, n - 1))
cpp_dsu = cpp_dsu_module.dsu(n)
cpp_dsu.merge(0, n - 1)
assert bool(cpp_dsu.same(0, n - 1))
result = convolution_module.convolution998244353([1, 2], [3, 4])
assert int(result[1]) == 10
print('codon ACL OK', sum(values))
