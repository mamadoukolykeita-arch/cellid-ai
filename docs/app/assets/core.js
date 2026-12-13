/* Cœur scientifique CELL-ID AI — portage fidèle de cellid/analysis.py.
 * Fréquences publiques norSTR 2023 (Europe, Norvège) et Zeye et al. 2024 (Burkina
 * Faso, référence Afrique de l'Ouest pour le Mali) ; profils synthétiques.
 */
(function (global) {
  "use strict";

  const THETA = 0.01;
  const MIN_FREQ = 0.002;
  const MIN_LOCI = 8;
  const MUTATION_RATE = 0.002;

  const LOCI = [
    ["D3S1358", 3, 12, 19], ["vWA", 12, 11, 21], ["FGA", 4, 17, 30], ["D8S1179", 8, 8, 19],
    ["D21S11", 21, 24, 38], ["D18S51", 18, 9, 26], ["D5S818", 5, 7, 16], ["D13S317", 13, 8, 15],
    ["D7S820", 7, 6, 14], ["CSF1PO", 5, 6, 15], ["TPOX", 2, 6, 13], ["TH01", 11, 5, 11],
    ["D16S539", 16, 5, 15], ["D2S1338", 2, 15, 28], ["D19S433", 19, 9, 17], ["D12S391", 12, 14, 27],
    ["D1S1656", 1, 9, 18], ["D2S441", 2, 9, 16], ["D10S1248", 10, 8, 18], ["D22S1045", 22, 8, 19],
  ];
  const NAMES = LOCI.map((l) => l[0]);

  const VERDICT_FR = {
    strong: "Concordance forte : origine commune compatible",
    probable: "Concordance probable, pouvoir discriminant limité",
    one_divergence: "Concordance avec une divergence : mutation ou erreur technique possible",
    kinship: "Lien de parenté possible",
    exclusion: "Exclusion : profils non concordants",
    mixed: "Échantillon mixte : contamination probable",
    insufficient: "Données insuffisantes pour conclure",
  };

  const STATUS_FR = {
    match: "Concordant",
    partial: "Compatible",
    mismatch: "Divergent",
    mixture: "Mixte",
    nodata: "Sans donnée",
  };

  const CLASSES_FR = {
    same: "Même personne",
    degraded: "Même personne (ADN dégradé)",
    mutation: "Même personne (mutation)",
    different: "Personnes différentes",
    parent_child: "Parent-enfant",
    contaminated: "Échantillon contaminé",
  };

  const VERDICT_COLORS = {
    strong: "success",
    probable: "info",
    one_divergence: "warning",
    kinship: "primary",
    exclusion: "danger",
    mixed: "warning",
    insufficient: "secondary",
  };

  function parse(t) {
    t = (t || "").trim();
    if (!t) return null;
    const tokens = t.split(/[\/,;\s]+/).filter(Boolean);
    const nums = [];
    for (const tok of tokens) {
      if (/^\d+(\.\d)?$/.test(tok)) nums.push(parseFloat(tok));
    }
    if (!nums.length) return null;
    const part = nums.length === 1 && tokens.some((x) => x === "-" || x === "?");
    const al = nums.length === 1 && !part ? [nums[0], nums[0]] : nums.slice();
    return { al, part, set: Array.from(new Set(nums)).sort((a, b) => a - b) };
  }

  function ms(x, y) {
    const t = y.slice();
    let k = 0;
    for (const v of x) {
      const i = t.indexOf(v);
      if (i >= 0) {
        t.splice(i, 1);
        k += 1;
      }
    }
    return k;
  }

  function sub(x, y) {
    return x.set.every((v) => y.set.includes(v));
  }

  function rHom(p, th = THETA) {
    return ((2 * th + (1 - th) * p) * (3 * th + (1 - th) * p)) / ((1 + th) * (1 + 2 * th));
  }

  function rHet(p, q, th = THETA) {
    return (2 * (th + (1 - th) * p) * (th + (1 - th) * q)) / ((1 + th) * (1 + 2 * th));
  }

  function freq(freqs, locus, a) {
    return freqs[locus] && freqs[locus][a] !== undefined ? freqs[locus][a] : MIN_FREQ;
  }

  function pGenotype(b, freqs, loc) {
    if (b.set.length === 1) {
      const p = freq(freqs, loc, b.set[0]);
      return p * p;
    }
    const p = freq(freqs, loc, b.set[0]);
    const q = freq(freqs, loc, b.set[1]);
    return 2 * p * q;
  }

  function mismatchLog10LR(a, b, freqs, loc) {
    const shared = ms(a.al, b.al);
    const k = Math.max(1, 2 - shared);
    const pB = Math.max(pGenotype(b, freqs, loc), 1e-12);
    return Math.log10(Math.pow(MUTATION_RATE, k) / pB);
  }

  function partialMismatchLog10LR(pt, freqs, loc) {
    const p = freq(freqs, loc, pt.set[0]);
    return Math.log10(MUTATION_RATE / Math.max(p, 1e-12));
  }

  function compare(A, B, freqs, baseline, theta = THETA, exclude = null) {
    const rows = [];
    const skip = exclude ? new Set(exclude) : null;
    let lr = 0, n = 0, mm = 0, mx = 0, pa = 0, nd = 0, ibsN = 0, ibsSum = 0;
    let kin = true;
    for (let i = 0; i < NAMES.length; i += 1) {
      const loc = NAMES[i];
      if (skip && skip.has(loc)) continue;
      const a = parse(A[i]);
      const b = parse(B[i]);
      let st = "nodata";
      let c = 0;
      let sh = null;
      if (!freqs[loc]) {
        // Locus absent de la table de population : exclu du calcul, jamais imputé.
        nd += 1;
        rows.push({ locus: loc, A: A[i], B: B[i], status: st, log10_lr: c });
        continue;
      }
      if (a === null || b === null) {
        nd += 1;
      } else {
        n += 1;
        if (a.set.length > 2 || b.set.length > 2) {
          if (sub(a, b) || sub(b, a)) {
            st = "mixture";
            sh = 1;
            mx += 1;
          } else {
            st = "mismatch";
            sh = 0;
            mm += 1;
            c = Math.log10(MUTATION_RATE);
          }
        } else if (!a.part && !b.part) {
          sh = ms(a.al, b.al);
          ibsSum += sh;
          ibsN += 1;
          if (a.set.length === b.set.length && a.set.every((v, k) => v === b.set[k])) {
            st = "match";
            if (a.set.length === 1) {
              c = -Math.log10(rHom(freq(freqs, loc, a.set[0]), theta));
            } else {
              c = -Math.log10(rHet(freq(freqs, loc, a.set[0]), freq(freqs, loc, a.set[1]), theta));
            }
          } else {
            st = "mismatch";
            mm += 1;
            c = mismatchLog10LR(a, b, freqs, loc);
          }
        } else {
          const both = a.part && b.part;
          const pt = a.part ? a : b;
          const fu = a.part ? b : a;
          const ok = both ? a.set[0] === b.set[0] : sub(pt, fu);
          if (ok) {
            st = "partial";
            sh = 1;
            pa += 1;
            const p = freq(freqs, loc, pt.set[0]);
            c = -Math.log10(1 - Math.pow(1 - p, 2));
          } else {
            st = "mismatch";
            sh = 0;
            mm += 1;
            c = partialMismatchLog10LR(pt, freqs, loc);
          }
        }
        if (sh !== null && sh < 1) kin = false;
      }
      lr += c;
      rows.push({ locus: loc, A: A[i], B: B[i], status: st, log10_lr: c });
    }
    const dr = pa / Math.max(1, n);
    const meanIbs = ibsN ? ibsSum / ibsN : null;
    const m0 = baseline.mean_ibs;
    const sd0 = baseline.sd_ibs;
    const z = meanIbs !== null ? (meanIbs - m0) / sd0 : null;
    let post = null;
    if (mm === 0 && n > 0) {
      const x = Math.pow(10, Math.min(lr, 300));
      post = (100 * x) / (x + 1);
    }
    let code;
    if (n < MIN_LOCI) code = "insufficient";
    else if (mx >= 0.3 * n) code = "mixed";
    else if (mm === 0 && lr >= 9) code = "strong";
    else if (mm === 0) code = "probable";
    else if (mm === 1 && lr >= 8) code = "one_divergence";
    else if (mm >= 2 && kin) code = "kinship";
    else code = "exclusion";
    return {
      rows, n, mismatch: mm, mixture: mx, partial: pa, nodata: nd,
      dropout_rate: dr, log10_lr: lr, posterior_pct: post,
      mean_ibs: meanIbs, z, kin_all: kin, verdict: code,
    };
  }

  /* Balayage θ : montre comment le verdict résiste au choix de sous-structure. */
  function sweepTheta(A, B, freqs, baseline, thetas) {
    return (thetas || [0, 0.01, 0.02, 0.03, 0.05]).map((t) => {
      const r = compare(A, B, freqs, baseline, t);
      return { theta: t, log10_lr: r.log10_lr, verdict: r.verdict, posterior_pct: r.posterior_pct };
    });
  }

  /* Jackknife : recalcule le LR sans chaque locus, pour repérer une dépendance fragile. */
  function leaveOneOut(A, B, freqs, baseline, theta = THETA) {
    return NAMES.filter((loc) => freqs[loc]).map((loc) => {
      const r = compare(A, B, freqs, baseline, theta, [loc]);
      return { locus: loc, log10_lr: r.log10_lr, verdict: r.verdict };
    });
  }

  function quality(genotypes) {
    let read = 0;
    for (const loc of NAMES) {
      if (parse(genotypes[loc]) !== null) read += 1;
    }
    return Math.round((1000 * read) / NAMES.length) / 10;
  }

  function vector(res) {
    const n = Math.max(1, res.n);
    const share = res.rows.filter((r) => ["match", "partial", "mixture"].includes(r.status)).length;
    return [
      res.n, res.mismatch, res.partial, res.mixture, res.nodata,
      res.mismatch / n, res.partial / n, res.mixture / n,
      res.log10_lr, res.log10_lr / n,
      res.mean_ibs === null ? 0 : res.mean_ibs,
      res.z === null ? 0 : res.z,
      share / n,
    ];
  }

  function predict(res, model) {
    if (!model || !model.trees || !model.trees.length) return null;
    const x = vector(res);
    const sums = new Array(model.classes.length).fill(0);
    for (const tree of model.trees) {
      let node = 0;
      while (tree.l[node] !== -1) {
        node = x[tree.f[node]] <= tree.t[node] ? tree.l[node] : tree.r[node];
      }
      for (let k = 0; k < sums.length; k += 1) sums[k] += tree.v[node][k] || 0;
    }
    let best = 0;
    for (let k = 1; k < sums.length; k += 1) if (sums[k] > sums[best]) best = k;
    const total = sums.reduce((a, b) => a + b, 0) || 1;
    return { code: model.classes[best], label: CLASSES_FR[model.classes[best]] || model.classes[best], confidence: (100 * sums[best]) / total };
  }

  function ruleClass(res) {
    const v = res.verdict;
    if (v === "mixed") return "contaminated";
    if (v === "kinship") return "parent_child";
    if (v === "exclusion") return "different";
    if (v === "one_divergence") return "mutation";
    if (v === "insufficient" || res.dropout_rate > 0.2) return "degraded";
    return "same";
  }

  function anomalies(res) {
    const out = [];
    if (res.dropout_rate > 0.2) {
      out.push({
        gravite: "attention",
        message: `Taux d'allèles manquants élevé (${(res.dropout_rate * 100).toFixed(1)} % des loci) : dégradation probable de l'ADN.`,
      });
    }
    if (res.mixture > 0) {
      out.push({
        gravite: res.mixture >= 0.3 * Math.max(1, res.n) ? "critique" : "attention",
        message: `${res.mixture} locus/loci présentent plus de deux allèles : mélange ou contamination.`,
      });
    }
    if (res.mismatch > 0) {
      out.push({
        gravite: res.mismatch >= 2 ? "critique" : "attention",
        message: `${res.mismatch} locus/loci divergents par rapport à une origine commune.`,
      });
    }
    if (res.verdict === "kinship") {
      out.push({ gravite: "info", message: "Profil compatible avec un lien de parenté du premier degré (parent-enfant)." });
    }
    if (res.verdict === "insufficient") {
      out.push({ gravite: "critique", message: `Seulement ${res.n} locus exploitable(s) : conclusion impossible.` });
    }
    return out;
  }

  function prepareFreqs(population) {
    const out = {};
    for (const loc of NAMES) {
      const dist = population[loc];
      if (!dist) continue;
      const num = {};
      for (const [allele, f] of Object.entries(dist)) num[Number(allele)] = f;
      out[loc] = num;
    }
    return out;
  }

  function randomProfile(freqs) {
    const out = {};
    for (const loc of NAMES) {
      if (!freqs[loc]) { out[loc] = "-"; continue; }
      const alleles = Object.keys(freqs[loc]).map(Number).sort((a, b) => a - b);
      if (!alleles.length) { out[loc] = "-"; continue; }
      const weights = alleles.map((a) => freqs[loc][a]);
      const total = weights.reduce((a, b) => a + b, 0);
      const pick = () => {
        let r = Math.random() * total;
        for (let i = 0; i < alleles.length; i += 1) {
          r -= weights[i];
          if (r <= 0) return alleles[i];
        }
        return alleles[alleles.length - 1];
      };
      const a = pick(), b = pick();
      out[loc] = `${a}/${b}`;
    }
    return out;
  }

  global.CellID = {
    LOCI, NAMES, VERDICT_FR, STATUS_FR, CLASSES_FR, VERDICT_COLORS,
    parse, compare, sweepTheta, leaveOneOut, quality, vector, predict, ruleClass, anomalies,
    prepareFreqs, randomProfile, ms, rHom, rHet,
  };
})(typeof window !== "undefined" ? window : globalThis);
