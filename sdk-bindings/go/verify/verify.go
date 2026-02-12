package verify

import (
	"crypto/ed25519"
	"crypto/x509"
	"encoding/base64"
	"encoding/json"
	"encoding/pem"
	"errors"
	"fmt"
)

// Envelope represents a simple signed message structure.
type Envelope struct {
	Payload   string `json:"payload"`   // Base64 encoded data
	Signature string `json:"signature"` // Base64 encoded signature
}

// Attestation verifies a build attestation JSON against a public key PEM.
// It expects the attestationJSON to be a JSON envelope containing "payload" and "signature" fields, both base64 encoded.
func Attestation(attestationJSON string, publicKeyPEM string) (bool, error) {
	return verifyEnvelope(attestationJSON, publicKeyPEM)
}

// Signature verifies a detached signature envelope.
// It expects the envelopeJSON to be a JSON envelope containing "payload" and "signature" fields, both base64 encoded.
func Signature(envelopeJSON string, publicKeyPEM string) (bool, error) {
	return verifyEnvelope(envelopeJSON, publicKeyPEM)
}

// verifyEnvelope contains the shared logic for parsing and verifying the envelope.
func verifyEnvelope(jsonStr string, publicKeyPEM string) (bool, error) {
	// 1. Parse Public Key
	pubKey, err := parsePublicKey(publicKeyPEM)
	if err != nil {
		return false, fmt.Errorf("failed to parse public key: %w", err)
	}

	// 2. Parse Envelope JSON
	var env Envelope
	if err := json.Unmarshal([]byte(jsonStr), &env); err != nil {
		return false, fmt.Errorf("failed to parse JSON envelope: %w", err)
	}

	if env.Payload == "" || env.Signature == "" {
		return false, errors.New("envelope missing payload or signature")
	}

	// 3. Decode Base64 fields
	// We support both standard and URL-safe base64, with or without padding for flexibility.
	payloadBytes, err := decodeBase64(env.Payload)
	if err != nil {
		return false, fmt.Errorf("failed to decode payload: %w", err)
	}

	sigBytes, err := decodeBase64(env.Signature)
	if err != nil {
		return false, fmt.Errorf("failed to decode signature: %w", err)
	}

	// 4. Verify Signature
	// ed25519.Verify returns true if signature is valid.
	if len(sigBytes) != ed25519.SignatureSize {
		return false, errors.New("invalid signature length")
	}

	valid := ed25519.Verify(pubKey, payloadBytes, sigBytes)
	return valid, nil
}

func parsePublicKey(pemStr string) (ed25519.PublicKey, error) {
	block, _ := pem.Decode([]byte(pemStr))
	if block == nil {
		return nil, errors.New("failed to parse PEM block containing the public key")
	}

	// Try parsing as generic PKIX public key
	pub, err := x509.ParsePKIXPublicKey(block.Bytes)
	if err != nil {
		return nil, err
	}

	edPubKey, ok := pub.(ed25519.PublicKey)
	if !ok {
		return nil, errors.New("public key is not of type ed25519")
	}

	return edPubKey, nil
}

func decodeBase64(s string) ([]byte, error) {
	// Try standard encoding first
	b, err := base64.StdEncoding.DecodeString(s)
	if err == nil {
		return b, nil
	}
	// Try URL-safe encoding
	return base64.URLEncoding.DecodeString(s)
}
