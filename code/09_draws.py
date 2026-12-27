"""Stream training-draw matrices for independent R scoring. No forecasts exported."""
from shared import *
check(P/'forecasts.json')
for key in models:
    with (P/(key+'.bin')).open('wb') as out:
        for i in range(4):
            with np.load(F/f'{key}_{i}.npz') as fit:
                fit['out'][:,-100:].astype('<f8').tofile(out)
print('Exported',len(models),'draw matrices in FIPS order.')
