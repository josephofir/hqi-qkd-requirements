"""Run the aggregate tests, adding graph and solver checks with the full option."""
import sys, subprocess
from pathlib import Path
base=Path(__file__).resolve().parent
tests=['decision/plan.py','evidence/verify.py','evidence/check_feedback.py','evidence/check_wording.py','macsec/replay.py','macsec/key_management.py','decision/frontier.py','decision/scope.py','ontology/sensitivity.py','decision/structure.py','decision/case_replay.py','figures/check.py','clauses/check.py','maintenance/check.py','decision/size_check.py','decision/paired.py','decision/annotation_effects.py','decision/role_coverage.py','provenance/compare.py','macsec/source_alignment.py']
if '--full' in sys.argv:
    tests+=['decision/verify_plans.py','ontology/audit.py','ontology/shape_checks.py','decision/check_milp.py','decision/macsec_choice.py','ontology/check_sensitivity.py']
if not __debug__:
    raise RuntimeError('Enable Python assertions for these checks.')
for script in tests:
    t=base/script
    result=subprocess.run([sys.executable,'-B',t.name],cwd=t.parent,capture_output=True,text=True)
    if result.returncode:
        print(result.stdout, result.stderr)
        raise SystemExit('Review '+script)
    print('PASS',script)
print(len(tests),'test scripts completed.')

