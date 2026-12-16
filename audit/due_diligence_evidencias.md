# Relatório de Pré-Auditoria / Due Diligence

- **Data/Hora:** 2026-12-14 15:35:13
- **Base Auditada:** `C:\projetos python\THIERRY_TECHNOLOGY_CORE\THIERRY_TECH_CORE_2026`
- **Python / OS:** Python 3.11.9 | Windows 10
- **Git:** branch `main` | commit `68965dd` | dirty: `True`
- **Pontuação Objetiva:** 100/100
- **Laudo:** APROVADO COM EXCELENCIA (PRE-AUDITORIA TIER-1 / REQUER AVALISTAS)

## 1. Evidência Executada (Testes e Scripts)
- `testar_seguranca.py` (teste): **PASSOU** em 0.08s (exit `0`)
- `testar_integracao_memoria.py` (teste): **PASSOU** em 0.13s (exit `0`)
- `testar_memoria.py` (teste): **PASSOU** em 0.07s (exit `0`)
- `testar_sanitizer.py` (teste): **PASSOU** em 1.11s (exit `0`)
- `testar_motor.py` (teste): **PASSOU** em 0.21s (exit `0`)
- `testar_payload.py` (teste): **PASSOU** em 2.93s (exit `0`)
- `aplicar_cache_gerar_pdf.py` (pdf): **PASSOU** em 0.1s (exit `0`)
- `auditar_pdfs_bilinguis.py` (pdf): **PASSOU** em 1.88s (exit `0`)
- `auditar_pdfs_condicao.py` (pdf): **PASSOU** em 0.33s (exit `0`)
- `auditor_i18n_pdf.py` (pdf): **PASSOU** em 15.25s (exit `0` | stdin/flag automático)

## 2. Varredura Estática / Heurística e Hashes SHA-256
- **Algoritmos detectados:** AES, ECDSA/ECC, Fernet, HMAC, PBKDF2, RSA, SHA-256, SHA-512, bcrypt
- **Modos detectados:** CTR
- **Possíveis segredos no código:** 0
- `core\storage\BR\memoria_segura.bin` (cripto): `ce3589d843311984ac4378291f7eee21d999f9857998d744429e04d87177c9e7`
- `core\storage\BR\sessao.key` (cripto): `6a0feb0d7eb35fcbee9d299641b8852847bddb55d26ffc686c18b7bad5b55a90`
- `audit\dossier_executivo_global.md` (governanca): `fd508e7307d6af897ed66c0d727336fe6acec58ad907a608ab0948237bd47c0a`
- `audit\security_policy.md` (governanca): `0aaa13c1c0dbee1f6edc1db2946a9eab40a6541f94811134ea833ea68fd4eb48`
- `dossie_modelagem_computacional_e_juridico.pdf` (pdf): `a0b87f35ab9f869e6747db3dd82661d2e55e02b0b4e9cddd398159582e33ab06`
- `docs\RAIO_X_DIMENSIONAL_TTC_GLOBAL_20261209_082035.pdf` (pdf): `39fc3f8f875ff6bfa8cb60fefce27d31dd21e29d312c92ac76e04e34bf1e2cc6`
- `docs\RAIO_X_DIMENSIONAL_TTC_GLOBAL_20261209_082139.pdf` (pdf): `3d453b0e0d9ff3702799ae8387485a3d53d017623633fb58281d610a63173711`
- `docs\RAIO_X_DIMENSIONAL_TTC_GLOBAL_20261209_083009.pdf` (pdf): `b1b0f75a4ea98e8dfb37a9aa545a183875663d6794d7a323bd6b2716726bacfd`
- `docs\RAIO_X_DIMENSIONAL_TTC_GLOBAL_20261209_083420.pdf` (pdf): `cd47b55c265639d4f05f40035144967f1a456a0c41996661df04b0ec496b28f9`
- `docs\RAIO_X_DIMENSIONAL_TTC_GLOBAL_20261209_084811.pdf` (pdf): `a2e033c8edf30fbd719214994dd45ae258fc58b84b7f91d0676f0e5817b5b165`
