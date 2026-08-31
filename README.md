# verhoeff-validation

The Verhoeff check digit algorithm, implemented explicitly, with an
Aadhaar (UIDAI) validation layer and a PySpark quarantine example.

Companion code for the blog post
[The Verhoeff algorithm: validating Aadhaar numbers at the ingestion edge](https://singhprashant.in/writing/verhoeff-algorithm-aadhaar-validation).

## What's here

| File | Purpose |
| --- | --- |
| `verhoeff.py` | The core algorithm: the three D5 tables, `validate`, `generate_check_digit` |
| `aadhaar.py` | Aadhaar structural rules on top: length, first digit, checksum, masking, reason codes |
| `spark_example.py` | The quarantine pattern as a PySpark job |
| `test_verhoeff.py` | Exhaustive sweeps: every single-digit error and every adjacent transposition is caught |
| `test_aadhaar.py` | Aadhaar layer tests, all on synthetic numbers |

## Run the tests

```bash
python -m pytest -q
```

No dependencies beyond `pytest` (and `pyspark` only if you run the
Spark example).

## Notes

- Structural validity is **not** proof a number was issued by UIDAI —
  `999999999999` passes every structural check. This is a data-quality
  gate, not KYC verification.
- No real Aadhaar numbers appear anywhere in this repository; test
  vectors are generated synthetically.
- Aadhaar numbers are sensitive PII. The code is written so the raw
  value never reaches a log line or a quarantine table — only the
  masked form (`XXXX XXXX 1234`) does.
