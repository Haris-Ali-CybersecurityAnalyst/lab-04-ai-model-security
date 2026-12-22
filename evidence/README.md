# Evidence

Each row links a recorded result to the file that proves it. **Pending** means that the result was recorded in the lab, but the file has not been sanitised and added here yet.

| Result | File to add | Status |
|---|---|---|
| 98.27% clean accuracy | `01-training-log.txt` | Pending |
| FGSM and PGD results | `02-robustness-report.json` | Pending |
| 2,400 changed labels found | `03-poisoning-report.json` | Pending |
| 8/8 integrity tests | `04-integrity-tests.txt` | Pending |
| Reference run of the published code (not the lab) | `reference-run.json` | Available |

## Before a file is added

1. Remove subscription, tenant, object and workspace IDs, public IP addresses, email addresses, user names, tokens and keys. Cover them with a solid box. Blur can be reversed.
2. Check the browser address bar, the tabs and the account menu in every screenshot.
3. Remove image metadata: `exiftool -all= image.png`.
4. Give the date and the tool version in the file or beside it.
