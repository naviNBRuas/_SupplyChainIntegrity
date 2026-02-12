import { createPublicKey, verify } from 'node:crypto';
import { Buffer } from 'node:buffer';

interface Envelope {
  payload: string;   // Base64 encoded
  signature: string; // Base64 encoded
}

/**
 * Verify a build attestation signature.
 * @param attestationJSON - JSON string of the attestation envelope
 * @param publicKeyPEM - PEM-encoded public key
 * @returns true if valid
 */
export function verifyAttestation(attestationJSON: string, publicKeyPEM: string): boolean {
  return verifyEnvelope(attestationJSON, publicKeyPEM);
}

/**
 * Verify a detached signature envelope.
 * @param envelopeJSON - JSON string of signature envelope
 * @param publicKeyPEM - PEM-encoded public key
 * @returns true if valid
 */
export function verifySignature(envelopeJSON: string, publicKeyPEM: string): boolean {
  return verifyEnvelope(envelopeJSON, publicKeyPEM);
}

function verifyEnvelope(jsonStr: string, publicKeyPEM: string): boolean {
  let envelope: Envelope;
  try {
    envelope = JSON.parse(jsonStr);
  } catch (e) {
    throw new Error('Failed to parse JSON envelope');
  }

  if (!envelope.payload || !envelope.signature) {
    throw new Error('Envelope missing payload or signature');
  }

  let publicKey;
  try {
    publicKey = createPublicKey(publicKeyPEM);
    if (publicKey.asymmetricKeyType !== 'ed25519') {
        // We strictly enforce ed25519 for this SDK as per requirements
        // Note: createPublicKey might succeed for RSA/others, but verify will fail or behave differently.
        // Explicit check ensures alignment with Go SDK.
        throw new Error('Key must be Ed25519');
    }
  } catch (e: any) {
    throw new Error(`Invalid public key: ${e.message}`);
  }

  const payloadBytes = Buffer.from(envelope.payload, 'base64');
  const signatureBytes = Buffer.from(envelope.signature, 'base64');

  try {
    // For Ed25519, algorithm is null as it's implied by the key.
    return verify(null, payloadBytes, publicKey, signatureBytes);
  } catch (e: any) {
    // verify throws if inputs are malformed in some node versions, or just returns false.
    // We catch to be safe.
    console.error('Verification error:', e);
    return false;
  }
}
