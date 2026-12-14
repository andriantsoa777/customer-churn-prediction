// Random Forest (scikit-learn) exporté en JSON, exécuté dans le navigateur.
function encode(model, c) {
  const v = [];
  for (const n of model.prep.num) v.push((Number(c[n.col]) - n.mean) / n.scale);
  for (const k of model.prep.cat) for (const cat of k.cats) v.push(String(c[k.col]) === cat ? 1 : 0);
  return v.map(Math.fround); // scikit-learn passe en float32 avant les arbres
}
function predictChurn(model, customer) {
  const x = encode(model, customer);
  let s = 0;
  for (const [f, th, l, r, p] of model.trees) {
    let i = 0;
    while (l[i] !== -1) i = x[f[i]] <= th[i] ? l[i] : r[i];
    s += p[i];
  }
  return s / model.trees.length;
}
if (typeof module !== "undefined") module.exports = { predictChurn };
