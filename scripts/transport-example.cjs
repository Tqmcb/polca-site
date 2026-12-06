/* Calculate the numbers for the static HTML with the browser's calculator. */
const { transportResults, formatTransportResults } = require('../js/narzedzia.js');

const inputs = process.argv.slice(2).map(Number);
const values = transportResults(...inputs);
if (inputs.length !== 4 || !inputs.every(n => Number.isFinite(n) && n >= 0) ||
    !values.every(n => n === null || Number.isFinite(n))) {
    throw new Error('Invalid inputs for the transport example');
}
process.stdout.write(JSON.stringify(formatTransportResults(values)));
