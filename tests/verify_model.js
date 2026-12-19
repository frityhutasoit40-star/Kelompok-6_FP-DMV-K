const fs = require('fs');
const path = require('path');
const vm = require('vm');
const assert = require('assert');
const root = path.join(__dirname, '..', 'dashboard');
const M = JSON.parse(fs.readFileSync(path.join(root, 'model.json'), 'utf8'));
const script = fs.readFileSync(path.join(root, 'portal.js'), 'utf8');
const engine = script.slice(script.indexOf('const sig='), script.indexOf('function percentile'));
const context = {M, console, Math};
vm.createContext(context);
vm.runInContext(engine, context);
for (const sample of M.examples) {
  context.sample = sample;
  const probability = vm.runInContext('modelProbability(M, sample.values)', context);
  assert(Math.abs(probability - sample.prob) < 1e-12);
}
console.log('PASS: all three saved model examples match expected calibrated probabilities.');
