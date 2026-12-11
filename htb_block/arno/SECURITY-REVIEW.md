# Security Review — `com.Z4ki.Arno`

> Full challenge walkthrough and reproduction steps are in
> [WRITEUP.md](WRITEUP.md). The recovered flag is redacted in all text
> artifacts.

## Scope

Static and supporting device verification of the Unity IL2CPP Android APK
`com.Z4ki.Arno` (version 1.0). The installed APK was verified to match the
supplied `Arno.apk`.

## Findings

| # | Severity | File | Vulnerability | Status |
|---|----------|------|---------------|--------|
| 1 | HIGH | Unity IL2CPP metadata | Hardcoded AES-256 key, static IV, and encrypted challenge data are embedded in the client. `FlagControl.GetKey/GetIV/GetFlag` expose the material. | Confirmed |
| 2 | LOW | `Arno/AndroidManifest.xml` | Unity launcher activity is exported (`android:exported="true"`). Expected for launcher use; no sensitive intent sink found. | Hardening note |

### 1. Hardcoded cryptographic material

The custom `FlagControl` MonoBehaviour (TypeDefIndex 8092) contains:

```csharp
public byte[] GetKey();
public byte[] GetIV();
public byte[] GetFlag();
public string DecryptFlag(byte[] key, byte[] iv, byte[] encryptedData);
```

The three byte arrays are compiler-generated static blobs stored in
`global-metadata.dat`. Because the key and IV ship with the ciphertext, the
encryption provides no confidentiality against anyone who can obtain the APK.

The recovered flag is intentionally redacted in this document as:

```text
HTB{REDACTED}
```

The earlier note about `quotereversed$` was a false lead: it is a font glyph
name in the Unity asset bundle, not a validation routine.

**Recommendation:** Do not ship secrets or authorization material in the client.
Validate on a trusted server. If local encryption is unavoidable, use a
per-install key in the Android Keystore, a random IV per message, and an
authenticated mode such as AES-GCM.

### 2. Exported Unity activity

`UnityPlayerGameActivity` is exported for launcher compatibility. No sensitive
custom intent handling was identified.

**Recommendation:** Keep the activity exported only if required; validate any
external intent data if custom handling is added.

## Reproduce

```bash
cd /home/redkite/HTB/blockchain_labs/htb_block/arno
python3 solve.py            # prints HTB{REDACTED} by default
python3 solve.py --reveal   # local-only: prints the real decrypted value
```

See `WRITEUP.md` for the full methodology.
