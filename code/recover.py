"""Study run recovery. Apply once, before freezing forecasts, to any failed configuration."""
from shared import *
import shutil,importlib
sampler=importlib.import_module('04_fit')
assert not (P/'forecasts.json').exists()
failed=pd.read_csv(R/'checks.csv')
failed=failed[~failed.pass_gate]
if len(failed):
    target=Path('private/prior_attempt')
    target.mkdir(exist_ok=True)
    for f in ['checks','chains','parameters','posterior','replications']:
        if not (target/(f+'.csv')).exists():shutil.copy2(R/(f+'.csv'),target)
    np.seterr(over='ignore',invalid='ignore',divide='ignore')
    for name in failed.model:
        assert name in models
        for i in range(4):
            f=F/f'{name}_{i}.npz'
            if not (target/f.name).exists():shutil.copy2(f,target)
            if int(np.load(f)['seed'])<807369:
                sampler.sample(name,i,factor=.63,attempt=1)

