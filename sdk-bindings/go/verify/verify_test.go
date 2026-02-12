package verify

import (
	"crypto/ed25519"
	"crypto/rand"
	"crypto/x509"
	"encoding/base64"
	"encoding/json"
	"encoding/pem"
	"testing"
)

func TestVerify(t *testing.T) {
	// 1. Generate Key Pair
	pub, priv, err := ed25519.GenerateKey(rand.Reader)
	if err != nil {
		t.Fatalf("Failed to generate keys: %v", err)
	}

	// 2. Encode Public Key to PEM
	pubBytes, err := x509.MarshalPKIXPublicKey(pub)
	if err != nil {
		t.Fatalf("Failed to marshal public key: %v", err)
	}
	pemBlock := &pem.Block{
		Type:  "PUBLIC KEY",
		Bytes: pubBytes,
	}
	pemStr := string(pem.EncodeToMemory(pemBlock))

	// 3. Create Payload and Signature
	payload := []byte("hello world")
	signature := ed25519.Sign(priv, payload)

	payloadB64 := base64.StdEncoding.EncodeToString(payload)
	sigB64 := base64.StdEncoding.EncodeToString(signature)

	validEnvelope := Envelope{
		Payload:   payloadB64,
		Signature: sigB64,
	}
	validJSON, _ := json.Marshal(validEnvelope)

	// Test Cases
	tests := []struct {
		name        string
		json        string
		pem         string
		shouldValid bool
		shouldErr   bool
	}{
		{
			name:        "Valid Signature",
			json:        string(validJSON),
			pem:         pemStr,
			shouldValid: true,
			shouldErr:   false,
		},
		{
			name:        "Invalid JSON",
			json:        "{ invalid json",
			pem:         pemStr,
			shouldValid: false,
			shouldErr:   true,
		},
		{
			name: "Invalid Signature",
			json: func() string {
				env := validEnvelope
				env.Signature = base64.StdEncoding.EncodeToString([]byte("bad signature with wrong length")) // invalid length
				j, _ := json.Marshal(env)
				return string(j)
			}(),
			pem:         pemStr,
			shouldValid: false,
			shouldErr:   true, // decode error or length error
		},
		{
			name: "Wrong Public Key",
			json: string(validJSON),
			pem: func() string {
				otherPub, _, _ := ed25519.GenerateKey(rand.Reader)
				b, _ := x509.MarshalPKIXPublicKey(otherPub)
				return string(pem.EncodeToMemory(&pem.Block{Type: "PUBLIC KEY", Bytes: b}))
			}(),
			shouldValid: false,
			shouldErr:   false, // Valid format, just returns false for verification failure
		},
	}

	for _, tc := range tests {
		t.Run(tc.name, func(t *testing.T) {
			valid, err := Attestation(tc.json, tc.pem)
			if tc.shouldErr && err == nil {
				t.Errorf("Expected error but got nil")
			}
			if !tc.shouldErr && err != nil {
				t.Errorf("Unexpected error: %v", err)
			}
			if valid != tc.shouldValid {
				t.Errorf("Expected valid=%v, got %v", tc.shouldValid, valid)
			}

			// Same for Signature function
			valid, err = Signature(tc.json, tc.pem)
			if tc.shouldErr && err == nil {
				t.Errorf("Signature: Expected error but got nil")
			}
			if !tc.shouldErr && err != nil {
				t.Errorf("Signature: Unexpected error: %v", err)
			}
			if valid != tc.shouldValid {
				t.Errorf("Signature: Expected valid=%v, got %v", tc.shouldValid, valid)
			}
		})
	}
}
