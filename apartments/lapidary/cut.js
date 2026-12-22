// All distances in units of the image half-width. y increases down the page.
function shoreline(t) {
  return .404 + .046*Math.cos(2*t+.99) + .021*Math.sin(3*t-.1) + .008*Math.cos(4*t-1.3)
}
if (typeof module !== 'undefined') module.exports = shoreline
