# SOURCE_REGISTRY

| Source | Covers | Authority | Access | Method | Status |
|---|---|---|---|---|---|
| github.com/mykeels/nigerian-laws | LFN 2004 text + some annual volumes to 2017 | Secondary reproduction | Open | git clone | Ingested (seed) |
| PLAC compendium lawsofnigeria.placng.org | LFN 2004, searchable | Secondary (PLAC) | Open | HTML | Linked; scrape planned |
| PLAC Acts placng.org/i/acts | Post-2002 Acts as PDFs | Copies of official texts | Open | PDF + OCR in Actions | Fetcher built (T002) |
| NigeriaLII nigerialii.org | Judgments (1,432 SC), some legislation, gazettes | Free-access LII | Open | HTML | Planned (T016) |
| LawPavilion Supreme Court portal | SC judgments 1961–date, summaries | Commercial, free portal | Open (summaries) | HTML | Planned (T016) |
| Federal Ministry of Justice / LFN 2025 | Revised LFN | Official | Not yet published | – | Watching (B007) |
| National Assembly / PLAC bills track | Bills | Official / secondary | Open | HTML | Planned (bills tracker) |
| UNEP LEAP (mirror of FAOLEX) leap.unep.org/en/countries/ng/national-legislation | Federal and state laws, regulations (environment, land, agriculture, health and more) with PDFs | FAO database of official texts | Open | HTML listing + PDF | Built (T025) |
| WIPO Lex | 43 Nigerian IP laws | WIPO | Open | HTML | Planned (T025b) |
| NATLEX (ILO) | Labour, social security, constitutional texts with amendment links | ILO | Open | HTML | Planned (T025b) |
| World Bank API FP.CPI.TOTL | Nigeria CPI | Official statistics | Open | JSON | Fetcher built (T021) |
| LawNigeria lawnigeria.com | Federal + state laws, rules | Secondary | Copying restricted | Link-out only | Reference |
| State gazettes / Houses of Assembly | State laws | Official | Mostly offline | Per-state research | Planned (T019) |
| LawPavilion, Judy, NWLR, Legalpedia | Reported cases | Commercial | Paid | – | B004 |

## Added 2026-12-09
| Source | Use | Access |
|---|---|---|
| National Repository of Nigeria (nigeriareposit.nln.gov.ng) | Gazetted Acts (DSpace 7 REST) | Open |
| Nigeria Governors' Forum repository (ngfrepository.org.ng) | Acts and state laws (OAI-PMH) | Open |
| Regulators and public copies (cbn.gov.ng, home.sec.gov.ng, pre.cac.gov.ng, gazettengr.com and others) | Priority Acts, `data/priority_acts.json` | Open |
| Google News RSS, Bing News RSS, GDELT, publishers' WordPress search feeds | News headlines and links only | Open |
| CBN, SEC, NDPC, NCC, PenCom, NAICOM, NRS/FIRS, FCCPC, NITDA official websites | Circulars, regulations, guidelines, notices (`fetch_regulators.py`) | Open; crawled politely with an honest user agent |
