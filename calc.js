export const add = (a, b) => a + b;

export const modulo = (a, b) => {
  if (b === 0) throw new RangeError("modulo: divisor must not be 0");
  return a % b;
};
