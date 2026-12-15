// Integer cents. Two exhaustive, disjoint teams. No discounts or rounding.
export function bounds({iris, reed, premium, standardRate, premiumRate, total, limit, observed = null}) {
  const input = [iris, reed, premium, standardRate, premiumRate, total, limit];
  if (observed !== null) input.push(observed);
  if (!input.every(x => Number.isSafeInteger(x) && x >= 0 && x <= 1e7))
    throw new Error('Expected whole units or cents in [0, 10000000]');
  const extra = premiumRate - standardRate;
  if (extra <= 0 || standardRate * (iris + reed) + extra * premium !== total)
    throw new Error('Rates or invoice conflict');
  let low = Math.max(0, premium - reed), high = Math.min(iris, premium);
  if (low > high || observed !== null && (observed < low || observed > high))
    throw new Error('Impossible allocation');
  if (observed !== null) low = high = observed;
  function witness(count) {
    const charge = iris * standardRate + count * extra;
    return {irisPremium: count, reedPremium: premium - count, irisCents: charge,
      reedCents: total - charge, review: charge > limit};
  }
  const min = witness(low), max = witness(high);
  const decision = min.review ? 'REVIEW' : max.review ? 'HOLD' : 'CLEAR';
  return {decision, allocations: high - low + 1, min, max};
}
