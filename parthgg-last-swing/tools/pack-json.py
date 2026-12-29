# Last step after the other tools: wraps ppl/*.bin as ppl/*.json, because some hosts do not serve .bin to visitors
import base64, glob, json, os
for f in sorted(glob.glob('ppl/*.bin')):
    json.dump([{'d': base64.b64encode(open(f, 'rb').read()).decode()}], open(f[:-4] + '.json', 'w')); os.remove(f)
