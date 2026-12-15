"""Verify efficient pairs independently with integer programming using SciPy's HiGHS backend."""
import numpy as np
from scipy.optimize import milp,Bounds,LinearConstraint
from frontier import data,solve
import csv
from pathlib import Path
def run():
    tally=0
    for direct in (False,True):
        items,bank,names,masks=args=data(direct)
        for gate in [(),('Q31',)]:
            n,m=len(items),len(names)
            # Binary x_i selects question i. Binary y_j credits an incident topic.
            A=np.array([[int(bool(masks[q]&(1<<j))) for q in items] for j in range(m)])
            active=np.array([int(q in bank) for q in items])
            c=np.r_[np.zeros(n),-np.ones(m)]
            lo=np.r_[[int(q in gate) for q in items],np.zeros(m)]
            for budget in (8,9,10):
                feasible=set()
                for h in range(budget-len(gate)+1):
                    constraints=[LinearConstraint(np.c_[-A,np.eye(m)],-np.inf,0),
                                 LinearConstraint(np.r_[np.ones(n),np.zeros(m)],budget,budget),
                                 LinearConstraint(np.r_[active,np.zeros(m)],h,h)]
                    res=milp(c,integrality=np.ones(n+m),bounds=Bounds(lo,1),
                             constraints=constraints,options={'mip_rel_gap':0})
                    assert res.success and abs(res.fun-round(res.fun))<1e-6
                    tally+=1
                    feasible.add((-round(res.fun),h))
                best={p for p in feasible if all(q==p or p[0]>q[0] or p[1]>q[1] for q in feasible)}
                assert best==set(solve(*args,gate,budget))
    print(f'{tally} integer programmes verified 12 frontiers.')
if __name__=='__main__':run()
