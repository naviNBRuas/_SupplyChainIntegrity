import { generateKeyPairSync, sign, constants } from 'node:crypto';
import { verifyAttestation, verifySignature } from './verify';

describe('Verify SDK', () => {
  let publicKeyPEM: string;
  let privateKeyPEM: string;
  let validEnvelopeJSON: string;

  beforeAll(() => {
    // Generate Ed25519 keys
    const { publicKey, privateKey } = generateKeyPairSync('ed25519', {
      publicKeyEncoding: { type: 'spki', format: 'pem' },
      privateKeyEncoding: { type: 'pkcs8', format: 'pem' },
    });
    publicKeyPEM = publicKey;
    privateKeyPEM = privateKey;

    const payload = Buffer.from('hello world');
    // Sign
    const signature = sign(null, payload, privateKey);
    
    const envelope = {
      payload: payload.toString('base64'),
      signature: signature.toString('base64')
    };
    validEnvelopeJSON = JSON.stringify(envelope);
  });

  test('verifyAttestation returns true for valid signature', () => {
    const isValid = verifyAttestation(validEnvelopeJSON, publicKeyPEM);
    expect(isValid).toBe(true);
  });

  test('verifySignature returns true for valid signature', () => {
    const isValid = verifySignature(validEnvelopeJSON, publicKeyPEM);
    expect(isValid).toBe(true);
  });

  test('returns false for invalid signature', () => {
    const env = JSON.parse(validEnvelopeJSON);
    // Tamper with signature
    env.signature = Buffer.from('bad signature').toString('base64');
    const isValid = verifySignature(JSON.stringify(env), publicKeyPEM);
    expect(isValid).toBe(false);
  });

  test('throws error for invalid JSON', () => {
    expect(() => verifySignature('{ bad json', publicKeyPEM)).toThrow(/Failed to parse JSON/);
  });

  test('throws error for missing fields', () => {
    expect(() => verifySignature('{}', publicKeyPEM)).toThrow(/Envelope missing/);
  });
});
