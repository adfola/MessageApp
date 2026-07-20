/**
 * Utility functions for End-to-End Encryption using the Web Cryptography API (ECDH + AES-GCM).
 */

function arrayBufferToBase64(buffer: ArrayBuffer): string {
  const bytes = new Uint8Array(buffer)
  let binary = ''
  for (let i = 0; i < bytes.byteLength; i++) {
    binary += String.fromCharCode(bytes[i])
  }
  return window.btoa(binary)
}

function base64ToArrayBuffer(base64: string): ArrayBuffer {
  const binaryString = window.atob(base64)
  const len = binaryString.length
  const bytes = new Uint8Array(len)
  for (let i = 0; i < len; i++) {
    bytes[i] = binaryString.charCodeAt(i)
  }
  return bytes.buffer
}

export async function generateE2EKeys(): Promise<{ publicKeyJwk: string; privateKeyJwk: string }> {
  const keyPair = await window.crypto.subtle.generateKey(
    {
      name: 'ECDH',
      namedCurve: 'P-256',
    },
    true,
    ['deriveKey', 'deriveBits']
  )

  const publicKeyJwk = await window.crypto.subtle.exportKey('jwk', keyPair.publicKey)
  const privateKeyJwk = await window.crypto.subtle.exportKey('jwk', keyPair.privateKey)

  return {
    publicKeyJwk: JSON.stringify(publicKeyJwk),
    privateKeyJwk: JSON.stringify(privateKeyJwk),
  }
}

export async function deriveSharedKey(
  privateKeyJwkStr: string,
  publicKeyJwkStr: string
): Promise<CryptoKey> {
  const privateKeyJwk = JSON.parse(privateKeyJwkStr)
  const publicKeyJwk = JSON.parse(publicKeyJwkStr)

  const privateKey = await window.crypto.subtle.importKey(
    'jwk',
    privateKeyJwk,
    {
      name: 'ECDH',
      namedCurve: 'P-256',
    },
    true,
    ['deriveKey', 'deriveBits']
  )

  const publicKey = await window.crypto.subtle.importKey(
    'jwk',
    publicKeyJwk,
    {
      name: 'ECDH',
      namedCurve: 'P-256',
    },
    true,
    []
  )

  return window.crypto.subtle.deriveKey(
    {
      name: 'ECDH',
      public: publicKey,
    },
    privateKey,
    {
      name: 'AES-GCM',
      length: 256,
    },
    true,
    ['encrypt', 'decrypt']
  )
}

export async function encryptMessage(text: string, sharedKey: CryptoKey): Promise<string> {
  const iv = window.crypto.getRandomValues(new Uint8Array(12))
  const encoded = new TextEncoder().encode(text)

  const ciphertext = await window.crypto.subtle.encrypt(
    {
      name: 'AES-GCM',
      iv: iv,
    },
    sharedKey,
    encoded
  )

  const ivBase64 = arrayBufferToBase64(iv.buffer)
  const ciphertextBase64 = arrayBufferToBase64(ciphertext)

  return `e2ee:${ivBase64}:${ciphertextBase64}`
}

export async function decryptMessage(encryptedPayload: string, sharedKey: CryptoKey): Promise<string> {
  if (!encryptedPayload.startsWith('e2ee:')) {
    return encryptedPayload
  }

  const parts = encryptedPayload.split(':')
  if (parts.length !== 3) {
    throw new Error('Invalid E2EE payload format')
  }

  const iv = new Uint8Array(base64ToArrayBuffer(parts[1]))
  const ciphertext = base64ToArrayBuffer(parts[2])

  const decrypted = await window.crypto.subtle.decrypt(
    {
      name: 'AES-GCM',
      iv: iv,
    },
    sharedKey,
    ciphertext
  )

  return new TextDecoder().decode(decrypted)
}
