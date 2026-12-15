# Scharf → золото самас: cleared-ветка, дедупликация и сверка (H8602 / W3.3, Z67)

_Created: 15-12-2026 · Last updated: 15-12-2026_

_Д-р М.Ю. Гасунс · Dr. Mārcis Gasūns_

Предшествующий blocked-отчёт: [`reports/SCHARF_RIGHTS_AND_DEDUP_2026-12-05.md`](https://github.com/gasyoun/SamasaChakram/blob/main/reports/SCHARF_RIGHTS_AND_DEDUP_2026-12-05.md).

## 0. Вердикт (W3.3 / Z67)

| Вопрос | Статус 15-12-2026 |
|---|---|
| Издание | `scharf-ramopakhyana-2003-compounds` (`Scharf-Ramopakhyana-2003_compounds.pdf`, 1 637 447 B, 23 стр. PDF: стр. 1 пустая, стр. 2–23 = печатные стр. 38–59) |
| Доступ | `available` (проверено повторно 15-12-2026 через `yadisk:` rclone; PDF читан только во временной директории, в git не коммитится) |
| Правовой вердикт | **`granted`** — решение МГ 15-12-2026 (`W3.3` / `Z67`, `FINDINGS §255`): разрешена производная выгрузка из фрагмента (печатные стр. 38–59) с атрибуцией; отзывается при возражении правообладателя |
| Итог | [`samasacakra/top1000/data/scharf_gold.tsv`](https://github.com/gasyoun/SamasaChakram/blob/main/samasacakra/top1000/data/scharf_gold.tsv) — **32 строки** (`28` с привязкой к стихам *Rāmopākhyāna* + `4` сравнительных примера *Mahābhāṣya* / Панини из §IID3e), `0` полных глав в git |
| Канарейка | Повторная генерация `python samasacakra/top1000/scharf.py --emit-cleared` даёт байт-идентичный файл (`sha256: 68a00f367df61a52e511e9d7bb994e759de672289b13ee951a92c8c995aaabbb`) |

## 1. Проверка против PDF и детерминированность

- Команда `python samasacakra/top1000/scharf.py --verify-pdf --pdf <scratch>/Scharf-Ramopakhyana-2003_compounds.pdf`: **32/32** записи подтверждены на указанных страницах PDF (стр. 12–22 = печатные стр. 48–58).
- Распределение по грубым классам (`coarse_of`): `tatpurusa=18`, `karmadharaya=7` (включая `samāhāra-dvigu` и `dvigu`), `bahuvrihi=4`, `dvandva=3`; уровень уверенности: `high=25`, `medium=7` (там, где в прозе Ша́рфа явно обсуждаются альтернативные разборы).

## 2. Дедупликация против трёх базисов

Нормализованный ключ `form_key` (NFKD без диакритики, нижний регистр, `[a-z]`) + edition-specific `source_id` (`scharf-ramopakhyana-2003-compounds#p<PDF-стр>.<пункт>`):

| Базис | Объём | Пересечение по `id` | Пересечение по `form_key` | Разрешение |
|---|---|---|---|---|
| Gita morphology gold (`kosha/data/gita/gita_morphology_gold.tsv`) | 815 композитных токенов (1 293 ключа) | **0** | **0** | Чисто |
| Sangram P4 / H989 (`SanskritGrammar/sangram/articles/tatpurusha/data/`) | 120 композитов (`validation_sample` + `annotations_full`) | **0** | **0** | Чисто |
| Leonov/Kostina (`CommentaryStrategies/data/leonov_own_notes.json`) | 1 058 нот (*Sundarakāṇḍa*) | **0** | 3 подстрочных совпадения основы (`trikuta`, `dharmajna`, `prapya`) | Разные тексты (*Sundarakāṇḍa* vs *Rāmopākhyāna* MBh III) и разные edition-`source_id`; строки сохранены раздельно по контракту H8602 |

## 3. Точечная ручная сверка (20 строк, `seed=20261205`)

Сформировано `scharf.spot_check_sample(rows, n=20, seed=20261205)` и сверено с текстом PDF (20/20 подтверждены):

| # | `id` | `form` | `type_fine` | `vigraha` | `page_or_section` | `provenance` | `confidence` |
|---:|---|---|---|---|---|---|---|
| 1 | `scharf-ramopakhyana-2003-compounds#p17.1` | purohita | `gati-tatpuruṣa` | — | p.53 (PDF p.17) §IID3evd | Ramopakhyana 261.7 (puras+√dhā, Pa. 1.4.67) \| Scharf 2003 excerpt p.53 | `high` |
| 2 | `scharf-ramopakhyana-2003-compounds#p14.4` | dharmajña | `upapada-tatpuruṣa` | dharmaṃ jānāti | p.50 (PDF p.14) §IID3evb | Ramopakhyana 257.5 (Pa. 3.2.3, 2.2.19) \| Scharf 2003 excerpt p.50 | `high` |
| 3 | `scharf-ramopakhyana-2003-compounds#p14.2` | muni-gaṇa | `ṣaṣṭhī-tatpuruṣa` | munīnāṃ gaṇaḥ | p.50 (PDF p.14) §IID3eva | Ramopakhyana 257.2 \| Scharf 2003 excerpt p.50 | `high` |
| 4 | `scharf-ramopakhyana-2003-compounds#p13.1` | caturdaśa | `samāhāra-dvandva` | catvāraḥ ca daśa ca, teṣāṃ samāhāraḥ | p.49 (PDF p.13) §IID3eii | Ramopakhyana 261.42 (in caturdaśa-sahasra) \| Scharf 2003 excerpt p.49 | `high` |
| 5 | `scharf-ramopakhyana-2003-compounds#p21.3` | caturdaśasahasrāṇi | `karmadhāraya` | — | p.57 (PDF p.21) §IID3evii.b | Ramopakhyana 261.42 (plural rules out dvigu, Pa. 2.4.1) \| Scharf 2003 excerpt p.57 | `high` |
| 6 | `scharf-ramopakhyana-2003-compounds#p21.2` | koṭiśatasahasra | `ṣaṣṭhī-tatpuruṣa` | — | p.57 (PDF p.21) §IID3evii.b | Ramopakhyana 267.8 (Kaiyata smaller-first principle) \| Scharf 2003 excerpt p.57 | `medium` |
| 7 | `scharf-ramopakhyana-2003-compounds#p19.1` | dūṣaṇānuja | `upapada-tatpuruṣa` | dūṣaṇam anujāyate | p.55 (PDF p.19) §IID3evii.a | Ramopakhyana 270.29 (Pa. 3.2.100; alt. ṣaṣṭhī-tp noted) \| Scharf 2003 excerpt p.55 | `medium` |
| 8 | `scharf-ramopakhyana-2003-compounds#p20.2` | amitrakarṣaṇa | `ṣaṣṭhī-tatpuruṣa` | amitrasya karṣaṇaḥ | p.56 (PDF p.20) §IID3evii.a | Ramopakhyana 259.31 (Pa. 2.2.8; alt. upapada noted) \| Scharf 2003 excerpt p.56 | `medium` |
| 9 | `scharf-ramopakhyana-2003-compounds#p18.2` | rāmādi | `bahuvrīhi` | rāmaḥ ādiḥ yeṣāṃ te | p.54 (PDF p.18) §IID3evi | Ramopakhyana 261.1 \| Scharf 2003 excerpt p.54 | `high` |
| 10 | `scharf-ramopakhyana-2003-compounds#p15.1` | anṛta | `nañ-tatpuruṣa` | na ṛtaḥ | p.51 (PDF p.15) §IID3evc | Ramopakhyana 257.5 (Pa. 2.2.6) \| Scharf 2003 excerpt p.51 | `high` |
| 11 | `scharf-ramopakhyana-2003-compounds#p15.2` | prāpya | `gati-tatpuruṣa` | pra+āp-ya | p.51 (PDF p.15) §IID3evd | Ramopakhyana 257.1 (Pa. 1.4.60, 2.2.18; glossary enters pra+āp) \| Scharf 2003 excerpt p.51 | `medium` |
| 12 | `scharf-ramopakhyana-2003-compounds#p20.1` | rāvaṇānuga | `ṣaṣṭhī-tatpuruṣa` | rāvaṇasya anugaḥ | p.56 (PDF p.20) §IID3evii.a | Ramopakhyana 269.1 (Pa. 2.2.8; alt. upapada noted) \| Scharf 2003 excerpt p.56 | `medium` |
| 13 | `scharf-ramopakhyana-2003-compounds#p14.1` | trikūṭa | `samāhāra-dvigu` | trayaḥ kūṭāḥ samāhṛtāḥ | p.50 (PDF p.14) §IID3eiv | Ramopakhyana 261.53 \| Scharf 2003 excerpt p.50 | `high` |
| 14 | `scharf-ramopakhyana-2003-compounds#p20.3` | ekādaśa | `samāhāra-dvandva` | — | p.56 (PDF p.20) §IID3evii.b | PMBh 1.434.26-435.3 (Pa. 2.2.29, 6.2.35) \| Scharf 2003 excerpt p.56 | `high` |
| 15 | `scharf-ramopakhyana-2003-compounds#p21.1` | śatasahasra | `dvigu` | — | p.57 (PDF p.21) §IID3evii.b | Ramopakhyana 267.8 (in koṭiśatasahasra; Kaiyata ṣaṣṭhī-tp noted) \| Scharf 2003 excerpt p.57 | `medium` |
| 16 | `scharf-ramopakhyana-2003-compounds#p13.4` | brahmarṣi | `karmadhāraya` | brahmā ca asau ṛṣiḥ ca | p.49 (PDF p.13) §IID3eiii | Ramopakhyana 260.1 \| Scharf 2003 excerpt p.49 | `high` |
| 17 | `scharf-ramopakhyana-2003-compounds#p14.3` | duḥkha-mūrchita | `tṛtīyā-tatpuruṣa` | duḥkhena mūrchitaḥ | p.50 (PDF p.14) §IID3eva | Ramopakhyana 257.2 \| Scharf 2003 excerpt p.50 | `high` |
| 18 | `scharf-ramopakhyana-2003-compounds#p13.2` | maharṣi | `karmadhāraya` | mahān ṛṣiḥ | p.49 (PDF p.13) §IID3eiii | Ramopakhyana 257.3 \| Scharf 2003 excerpt p.49 | `high` |
| 19 | `scharf-ramopakhyana-2003-compounds#p17.3` | kapilīkṛ | `gati-tatpuruṣa` | — | p.53 (PDF p.17) §IID3evd | Ramopakhyana 268.28 \| Scharf 2003 excerpt p.53 | `high` |
| 20 | `scharf-ramopakhyana-2003-compounds#p17.2` | jarjarīkṛ | `gati-tatpuruṣa` | — | p.53 (PDF p.17) §IID3evd | Ramopakhyana 263.4 \| Scharf 2003 excerpt p.53 | `high` |

## 4. Проверки

- `python samasacakra/top1000/check_scharf_receipt.py --selftest` → `6/6 cases as expected` (проверяет как blocked-, так и granted-ветку и все 4 негативных контроля).
- `python samasacakra/top1000/check_scharf_receipt.py` → `OK: receipt granted, 32 rows in samasacakra\top1000\data\scharf_gold.tsv, dated report present`.
- `python -m pytest samasacakra/top1000/tests/test_scharf.py -q` → green.
