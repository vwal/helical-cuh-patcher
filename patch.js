export async function digest(bytes) {
  return Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', bytes)), n => n.toString(16).padStart(2,'0')).join('');
}
export async function buildImage(input, spec) {
  if (input.byteLength !== spec.inputSize || await digest(input) !== spec.inputHash)
    throw Error('This file does not match the required SDKC original. Check the module, version, and extracted file.');
  const output = new Uint8Array(spec.outputSize);
  output.set(new Uint8Array(input));
  let end = 0;
  for (const [start, encoded] of spec.runs) {
    const bytes = Uint8Array.from(atob(encoded), c => c.charCodeAt(0));
    if (!Number.isSafeInteger(start) || start < end || start + bytes.length > output.length)
      throw Error('The patch data failed its bounds check.');
    output.set(bytes, start);
    end = start + bytes.length;
  }
  if (await digest(output) !== spec.outputHash) throw Error('Output verification failed. Reload the page and try again.');
  return output.buffer;
}
