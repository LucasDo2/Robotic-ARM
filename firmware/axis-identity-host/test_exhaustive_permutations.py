"""Independent permutation screen of host-only synthetic identity records; no actuator I/O."""
import itertools,unittest
from acceptance import compare
from test_acceptance import fixture

class Permutations(unittest.TestCase):
 def test_independent_identity_groups(self):
  src=fixture();identity=tuple(range(6))
  groups=(("step_gpio","dir_gpio","command"),("trunk","home","min","max"),
          ("link",),("compiled_id",),("node_site",),("motor_site",),
          ("home_site","min_site","max_site"),
          tuple(k for k in src[0] if k!="observed_site"))
  executed=0
  for fields in groups:
   for order in itertools.permutations(range(6)):
    rows=[r.copy() for r in src]
    for i,j in enumerate(order):
     for k in fields:rows[i][k]=src[j][k]
    result=compare(rows)
    self.assertEqual(not result,order==identity,(fields,order,result))
    executed+=1
  self.assertEqual(executed,5760)
if __name__=="__main__":unittest.main()

