# Arno (`com.Z4ki.Arno`) — Challenge Writeup

## 1. Result

| Item | Value |
| --- | --- |
| Target | `com.Z4ki.Arno` |
| APK version | `1.0` (`versionCode 1`) |
| Platform | Android / ARM64 |
| App technology | Unity IL2CPP |
| Primary finding | AES key, IV and encrypted flag hardcoded in `global-metadata.dat` |
| Flag | `HTB{REDACTED}` |

The flag is intentionally redacted in this document. The solver can print the
actual decrypted value locally with `python3 solve.py --reveal`.

---

## 2. Scope and rules of engagement

The only target in scope was the Android package `com.Z4ki.Arno`.

Work performed:

- Pulled the installed base APK from the connected device and compared its
  SHA-256 with the supplied `Arno.apk`.
- Decoded the APK with `apktool`.
- Recovered Unity IL2CPP metadata with `Il2CppDumper`.
- Identified the challenge class `FlagControl` and its crypto material.
- Decrypted the flag and documented reproducible steps.

No other packages, accounts, or device data were accessed. No destructive action
was taken.

### APK verification

The installed APK was byte-for-byte identical to the analyzed APK:

```text
0163f14a0831070d4574a5afcb3cf09ab762163865d33e7f74a721223af52561
```

The analyzed APK is therefore the same build installed on the device.

---

## 3. Tooling

- `adb` — device access and APK verification
- `apktool 2.7.0` — APK decoding (decoded tree can be regenerated into `Arno/`)
- `Il2CppDumper 6.7.46` — Unity IL2CPP metadata recovery
- `readelf`, `rabin2`/`r2` — ARM64 ELF inspection
- Python 3 + `cryptography` — AES decryption

---

## 4. APK reconnaissance

### 4.1 Manifest

`Arno/AndroidManifest.xml` shows a standard Unity player application:

- Package: `com.Z4ki.Arno`
- Launcher activity: `com.unity3d.player.UnityPlayerGameActivity`
- `android:exported="true"` (normal for the Unity launcher activity)
- `android.permission.INTERNET`
- Only the `arm64-v8a` native library set is packaged

No dangerous custom permissions or additional exported components were present.

### 4.2 Native / Unity files

```text
Arno/assets/bin/Data/data.unity3d                         6,071,703 bytes
Arno/assets/bin/Data/Managed/Metadata/global-metadata.dat 7,307,304 bytes
Arno/lib/arm64-v8a/libil2cpp.so                         54,269,072 bytes
Arno/lib/arm64-v8a/libunity.so                           18,655,304 bytes
```

The presence of `libil2cpp.so` and `global-metadata.dat` identifies a Unity
IL2CPP build. C# method names and string literals survive in the metadata, which
makes the challenge logic directly recoverable.

If the decoded `Arno/` tree is not present, both files can be read directly from
`Arno.apk`. The solver does this automatically by opening the APK as a ZIP
archive when the decoded metadata path is missing.

The asset bundle also contains the UI labels `Arno Dorian once said:`,
`QuoteButton`, and `Flag`, confirming the challenge uses a quote-display UI.

---

## 5. Locating the challenge logic

Run Il2CppDumper against the native library and metadata:

```bash
mkdir -p /tmp/opencode/il2cpp/out
cd /tmp/opencode/il2cpp
dotnet Il2CppDumper.dll \
  /home/redkite/HTB/blockchain_labs/htb_block/arno/Arno/lib/arm64-v8a/libil2cpp.so \
  /home/redkite/HTB/blockchain_labs/htb_block/arno/Arno/assets/bin/Data/Managed/Metadata/global-metadata.dat \
  out
```

In headless mode the tool may print a final `Console.Read` exception after it has
already written the output. The generated `out/dump.cs` is complete.

Search the dump for the custom class:

```bash
grep -n "class FlagControl" /tmp/opencode/il2cpp/out/dump.cs
```

Recovered definition:

```csharp
public class FlagControl : MonoBehaviour // TypeDefIndex: 8092
{
    // Fields
    public GameObject textField; // 0x20
    public List<string> quotes;  // 0x28

    // Methods
    public void PopulateQuotes() { }
    public void ShowQuote() { }
    private void Start() { }
    public byte[] GetKey() { }
    public byte[] GetIV() { }
    public byte[] GetFlag() { }
    public string DecryptFlag(byte[] key, byte[] iv, byte[] encryptedData) { }
}
```

### 5.1 Method addresses

| Method | RVA | Behaviour |
| --- | --- | --- |
| `PopulateQuotes` | `0x16D135C` | Adds the eight quote strings to `quotes` |
| `ShowQuote` | `0x16D1740` | Picks a random quote and sets the UI text |
| `Start` | `0x16D1834` | Tail-calls `PopulateQuotes()` |
| `GetKey` | `0x16D1838` | Copies a 32-byte static array (AES key) |
| `GetIV` | `0x16D18A8` | Copies a 16-byte static array (AES IV) |
| `GetFlag` | `0x16D1918` | Copies a 48-byte static array (ciphertext) |
| `DecryptFlag` | `0x16D1988` | AES decryption using the supplied key/IV/data |

The `GetKey`/`GetIV`/`GetFlag` disassembly is unambiguous about the sizes:

```text
GetKey:  mov w1, 0x20   ; 32-byte array
GetIV:   mov w1, 0x10   ; 16-byte array
GetFlag: mov w1, 0x30   ; 48-byte array
```

### 5.2 The quote list

`PopulateQuotes()` loads eight string literals and adds them to `List<string>
quotes`. `ShowQuote()` then uses `UnityEngine.Random.Range(0, quotes.Count)` and
writes the selected quote to the UI `Text` component.

The eight quotes are:

1. `All that we do, all that we are, begins and ends with ourselves.`
2. `A single spark of truth can burn down entire kingdoms.`
3. `You can parry a man's sword, but never his words.`
4. `There are no grand conspiracies, no puppet masters. Just a tangled web of competing interests.`
5. `What is a revolution but a spark that ignites change?`
6. `No cause is lost if there is but one fool left to fight for it.`
7. `To live a lie or die with the truth?`
8. `In a world without gold, we might have been heroes.`

This is the "make Arno say the magic words" UI flavour. The quote selection does
not gate or derive the flag: all crypto material is already embedded in the APK.

> Note: `quotereversed$` in `data.unity3d` is a font glyph name (it appears next
> to glyph names such as `scoredbl`, `minute`, `second`, `exclamdbl`), not a
> challenge hint or a validation path.

---

## 6. Recovering the crypto material

The compiler-generated `<PrivateImplementationDetails>` class contains the
static array initialisers used by `GetKey`, `GetIV`, and `GetFlag`. Il2CppDumper
annotates each field with its backing offset inside `global-metadata.dat`:

```csharp
internal static readonly <PrivateImplementationDetails>.__StaticArrayInitTypeSize=16 ... /*Metadata offset 0x3EBA48*/;
internal static readonly <PrivateImplementationDetails>.__StaticArrayInitTypeSize=48 ... /*Metadata offset 0x3EBA78*/;
internal static readonly <PrivateImplementationDetails>.__StaticArrayInitTypeSize=32 ... /*Metadata offset 0x3EBAB0*/;
```

The 38-byte and 17-byte blobs at `0x3EBA20`/`0x3EBA60` are the source path and
script metadata (`Assets\Scripts\FlagControl.cs`), not secrets.

### 6.1 Extracted blobs

Save the raw metadata (or extract it from the APK if the decoded tree is absent):

```bash
META=Arno/assets/bin/Data/Managed/Metadata/global-metadata.dat
[ -f "$META" ] || {
  META=/tmp/opencode/global-metadata.dat
  unzip -p Arno.apk assets/bin/Data/Managed/Metadata/global-metadata.dat > "$META"
}
```

**AES-256 key — 32 bytes at `0x3EBAB0`:**

```text
cfdc 33cc bee6 dc77 5ba1 46b9 5d0f ea6c
bcc3 ee3e 5e76 531d 2cd7 9c14 0758 f08d
```

**AES IV — 16 bytes at `0x3EBA48`:**

```text
bbf5 a8d7 066f d51b 43d9 59c0 4436 5cdf
```

**Encrypted flag — 48 bytes at `0x3EBA78`:**

```text
13eb f395 3a9b 8c13 c6e5 471f 7eea a017
4b6c 1fac 4180 2002 da16 eb32 fa88 f63c
5701 85a8 bc21 8d9e f3ac 03e2 18d3 0c55
```

They can be reproduced directly:

```bash
xxd -s 0x3EBAB0 -l 32 "$META"
xxd -s 0x3EBA48 -l 16 "$META"
xxd -s 0x3EBA78 -l 48 "$META"
```

### 6.2 Cipher mode and padding

`DecryptFlag()` uses the .NET `Aes` implementation, which defaults to **CBC**
mode with **PKCS#7** padding. The blob lengths also match that scheme: 48 bytes
of ciphertext is a multiple of the 16-byte AES block size.

---

## 7. Decryption

### 7.1 Automated solver

`solve.py` extracts the three blobs from the metadata file and decrypts them.
By default the output is redacted:

```bash
python3 solve.py
```

```text
[*] metadata : Arno.apk!assets/bin/Data/Managed/Metadata/global-metadata.dat
[*] key       : cfdc33ccbee6dc775ba146b95d0fea6cbcc3ee3e5e76531d2cd79c140758f08d
[*] iv        : bbf5a8d7066fd51b43d959c044365cdf
[*] ciphertext: 13ebf3953a9b8c13c6e5471f7eeaa0174b6c1fac41802002da16eb32fa88f63c570185a8bc218d9ef3ac03e218d30c55
[*] padding   : 11 x 0x0b
[+] flag      : HTB{REDACTED}
```

To print the real decrypted value locally:

```bash
python3 solve.py --reveal
```

### 7.2 Manual decryption

```python
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

key = bytes.fromhex(
    "cfdc33ccbee6dc775ba146b95d0fea6c"
    "bcc3ee3e5e76531d2cd79c140758f08d"
)
iv = bytes.fromhex("bbf5a8d7066fd51b43d959c044365cdf")
ct = bytes.fromhex(
    "13ebf3953a9b8c13c6e5471f7eeaa017"
    "4b6c1fac41802002da16eb32fa88f63c"
    "570185a8bc218d9ef3ac03e218d30c55"
)

d = Cipher(algorithms.AES(key), modes.CBC(iv)).decryptor()
pt = d.update(ct) + d.finalize()
print(pt[:-pt[-1]].decode())
```

The decrypted plaintext is 37 bytes. The remaining 11 bytes are the PKCS#7
padding value `0x0b`, which matches the reported padding. The plaintext is
redacted here as `HTB{REDACTED}`.

---

## 8. Vulnerability analysis

### 8.1 Hardcoded AES key and IV (primary issue)

- **CWE-321 / CWE-798:** hard-coded cryptographic key material
- **CWE-329:** static IV
- **CWE-312:** cleartext-in-client / recoverable protected data

Because the APK contains both the key and the IV alongside the ciphertext, the
encryption provides no confidentiality against anyone who can obtain the APK.
No root, runtime instrumentation, or device interaction is required: the flag is
recoverable with a text editor, `xxd`, and a standard AES implementation.

The same weakness applies to the quote/UI logic: everything that controls the
challenge is client-side. An attacker can read the quote list, call or reimplement
`DecryptFlag`, or patch the UI.

### 8.2 Exported Unity activity (low)

`UnityPlayerGameActivity` is exported. This is expected for the launcher activity
and no sensitive custom intent handling was identified. It is a hardening
observation, not the path used here.

### 8.3 Manifest permissions (informational)

Only `android.permission.INTERNET` is requested. The challenge does not require
a network call to recover the flag.

---

## 9. End-to-end reproduction

From `/home/redkite/HTB/blockchain_labs/htb_block/arno`:

```bash
# 1. Confirm scope / get the installed APK
adb shell pm path com.Z4ki.Arno
adb pull /data/app/.../base.apk /tmp/opencode/device/base.apk
sha256sum Arno.apk /tmp/opencode/device/base.apk

# 2. Decode the APK if a fresh decoded tree is needed
apktool d -f Arno.apk -o /tmp/opencode/arno-decoded

# 3. Dump IL2CPP metadata
cd /tmp/opencode/il2cpp
dotnet Il2CppDumper.dll \
  /home/redkite/HTB/blockchain_labs/htb_block/arno/Arno/lib/arm64-v8a/libil2cpp.so \
  /home/redkite/HTB/blockchain_labs/htb_block/arno/Arno/assets/bin/Data/Managed/Metadata/global-metadata.dat \
  out

# 4. Inspect the challenge class
grep -n "class FlagControl" -A 35 out/dump.cs

# 5. Extract the three blobs
META=/home/redkite/HTB/blockchain_labs/htb_block/arno/Arno/assets/bin/Data/Managed/Metadata/global-metadata.dat
if [ ! -f "$META" ]; then
  META=/tmp/opencode/global-metadata.dat
  unzip -p /home/redkite/HTB/blockchain_labs/htb_block/arno/Arno.apk \
    assets/bin/Data/Managed/Metadata/global-metadata.dat > "$META"
fi
xxd -s 0x3EBAB0 -l 32 "$META"   # key
xxd -s 0x3EBA48 -l 16 "$META"   # IV
xxd -s 0x3EBA78 -l 48 "$META"   # ciphertext

# 6. Decrypt (redacted by default)
cd /home/redkite/HTB/blockchain_labs/htb_block/arno
python3 solve.py

# 7. Local-only verification of the real value
python3 solve.py --reveal
```

Expected final line with default redaction:

```text
[+] flag      : HTB{REDACTED}
```

---

## 10. Remediation recommendations

For a real application, not a CTF lab:

1. **Never ship secrets in the APK.** Treat all client-side code and data as
   attacker-readable.
2. Perform flag/secret validation on a trusted server. The client should receive
   only the response it is authorized to see.
3. If data must be protected at rest on the device, use a per-install key stored
   in the Android Keystore rather than a static key in the APK.
4. Never reuse a static IV with CBC. Use a random IV per message and authenticate
   ciphertext (e.g. AES-GCM).
5. Do not rely on obfuscation, string encryption, or Unity asset hiding for
   authorization. These only raise the reverse-engineering cost.
6. Rotate any key that has shipped in a public build.

---

## 11. Artifacts

| File | Purpose |
| --- | --- |
| `WRITEUP.md` | This report |
| `SECURITY-REVIEW.md` | Condensed findings and remediation summary |
| `solve.py` | Reproducible metadata extraction and AES decryption, redacted by default |

The `evidence/` directory contains sanitized placeholders and is intentionally
not required to reproduce the analysis.

---

## 12. Conclusion

The challenge uses Unity IL2CPP and a simple quote-display UI as cover. The flag
is not protected by the quote logic at all: a 32-byte AES key, a 16-byte IV, and
a 48-byte ciphertext are all embedded in `global-metadata.dat` and copied by
`FlagControl.GetKey()`, `GetIV()`, and `GetFlag()`. Decrypting the blob with
AES-256-CBC/PKCS#7 yields the challenge flag, redacted here as:

**`HTB{REDACTED}`**
