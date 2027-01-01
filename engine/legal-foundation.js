'use strict';
const cities = new Set(['copperas-cove','gatesville','killeen']);
function effectiveOn(record, date) {
  const valid = s => typeof s === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(s) && !Number.isNaN(Date.parse(s)) && new Date(s).toISOString().slice(0,10) === s;
  if (!valid(date) || !valid(record.effectiveDate) || (record.repealDate != null && (!valid(record.repealDate) || record.repealDate <= record.effectiveDate))) return 'unknown';
  return record.effectiveDate <= date && (!record.repealDate || date < record.repealDate) ? 'effective' : 'not-effective';
}
function municipalRecords(records, city) {
  if (!cities.has(city)) throw new Error('Unsupported municipality');
  return records.filter(r => r.municipality === city);
}
function researchCandidate(municipal, superior, date) {
  if (!cities.has(municipal.municipality) || !['federal','texas'].includes(superior.jurisdiction)) throw new Error('Invalid jurisdiction');
  const applicability = effectiveOn(superior,date);
  return {municipality:municipal.municipality, municipalCitation:municipal.citation, superiorCitation:superior.citation, applicability, status:'insufficient-evidence', advice:'Do not disregard existing legal obligations. Verify applicability, exceptions, precedent and enforcement authority before acting.'};
}
module.exports = {effectiveOn,municipalRecords,researchCandidate};
