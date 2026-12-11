const decimalFormat = new Intl.NumberFormat('es-CO', {
  maximumSignificantDigits: 10,
  useGrouping: false,
});

const shortDecimalFormat = new Intl.NumberFormat('es-CO', {
  maximumSignificantDigits: 6,
  useGrouping: false,
});

const scientificFormat = new Intl.NumberFormat('es-CO', {
  notation: 'scientific',
  maximumSignificantDigits: 7,
});

export function formatNumber(value, { compact = false } = {}) {
  if (value === null || value === undefined || !Number.isFinite(value)) {
    return '—';
  }
  const normalized = Object.is(value, -0) || value === 0 ? 0 : value;
  const magnitude = Math.abs(normalized);
  if ((magnitude > 0 && magnitude < 1e-4) || magnitude >= 1e8) {
    return scientificFormat.format(normalized);
  }
  return (compact ? shortDecimalFormat : decimalFormat).format(normalized);
}

export function formatPercent(value) {
  if (value === null || value === undefined || !Number.isFinite(value)) {
    return 'No aplica';
  }
  return `${formatNumber(value, { compact: true })} %`;
}

export function formatFamilyExpression(formula, coefficients) {
  return 'f(x) = ' + formula.replace(/( \+ )?\b([abcd])\b/g, (_, plus, key) => {
    const value = coefficients[`coefficient_${key}`];
    if (!Number.isFinite(value)) return `${plus ?? ''}${key}`;
    if (plus) return value < 0 ? ` − ${formatNumber(-value, { compact: true })}` : ` + ${formatNumber(value, { compact: true })}`;
    return value < 0 ? `(${formatNumber(value, { compact: true })})` : formatNumber(value, { compact: true });
  });
}
