# Where the raw files come from

Statistics Iceland's PxWeb database, retrieved 23 December 2026 with `python3 scripts/build.py --archive`. Each file is the unedited json-stat2 answer to a POST request to `https://px.hagstofa.is/pxen/api/v1/en/Ibuar/<table>`; the selection sent with each is in `TABLES` in `scripts/build.py`.

| File | Table | sha256 |
|---|---|---|
| `key-figures.json` | `mannfjoldi/1_yfirlit/yfirlit_mannfjolda/MAN00000.px` | `4eff5b3e8a85c273f9b97cd9bb0925a3339a86a799749ea45f09e4967bf012b4` |
| `births.json` | `Faeddirdanir/faeddir/faedingar/MAN05203.px` | `9d0bcee63770511a49dc846ae94f4de1c6c6b640822815fbe1a31c55369af2b9` |
| `fertility.json` | `Faeddirdanir/faeddir/faedingar/MAN05202.px` | `1ff80ef299ba4bfcb6624f57f887e94eb76e448a257cdfb0267db77008d575b0` |
| `deaths.json` | `Faeddirdanir/danir/danir/MAN05210.px` | `565733b8ecb77cba9fc6ab38d4ba2dfedc97637d889e07f6f29d77b4c9d9fcb8` |
| `migration.json` | `buferlaflutningar/buferlaflmillilanda/MAN01400.px` | `4318889d3aa5af9ff155b0faddb95c25211f02274eccd6a72ea3661427a927cf` |
| `quarterly-population.json` | `mannfjoldi/1_yfirlit/arsfjordungstolur/MAN10001.px` | `1e4dd97f8ef7f4a1b1e3e10dc3374eed9ec67e6c66352831c57265cc3305a059` |
| `quarterly-events.json` | `mannfjoldi/1_yfirlit/arsfjordungstolur/MAN10002.px` | `a15acc5f802867ed44f4d533b35dcfc4e2495539cc3e17435abd0f332d31e4e2` |
| `foreign-citizens.json` | `mannfjoldi/3_bakgrunnur/Rikisfang/MAN04001.px` | `70b3e5d00b16e62a44097b091d153a4de6da9959943d0cb0d52863b5638a905e` |
| `origin.json` | `mannfjoldi/3_bakgrunnur/Uppruni/MAN43000.px` | `0d43802940a10ad779c7f14f6b5f6d6d637913ae7f0ae503a06b8366aab74c71` |
| `census.json` | `manntal/1_yfirlit/CEN9901.px` | `f7858981efc41255c53c822677f6ad62d4564f0a3f62b4df872da2db6b340982` |

**Terms** (https://statice.is/publications/open-data-access/, read 23 December 2026): "All published content on the Statistics Iceland website may be reused, copied, and shared in any format or medium for any purpose as long as Statistics Iceland is credited as the author in accordance with the Creative Commons Attribution 4.0 International (CC BY 4.0) license." And: "If statistics from Statistics Iceland are altered in any way, the institution should not be credited as the source for the changes made to the data."

**robots.txt**: none on px.hagstofa.is or statice.is (404); hagstofa.is asks for a 10 second crawl delay and does not bar these pages. No consent notice.

## Notes for the next person

- The key-figures table has a 1734 row with only a growth rate (-0.46%) and no population. It is left out.
- The key-figures table fills natural increase and net migration a year late, so for the latest year they come from the births, deaths and migration tables. In a few other years the two sources differ by 1 or 2 people; the key-figures value is kept.
- Break at 2011: working paper of 21 March 2024 (in Icelandic), https://hagstofas3bucket.hagstofa.is/hagstofan/media/public/2024/fadec11c-1b6e-4a66-92e8-73ec22e1f0c6.pdf. It puts the old figures 6,611 too high in 2011 and 15,245 too high on 1 January 2024.
- Births abroad counted from 2009: note in Statistics Iceland's "Births 2009" release, no longer online on 23 December 2026 and seen only as quoted by a search engine.
- Deaths and births in 1784 and 1785 (5,429 and 5,649 deaths; 1,104 and 602 births): table 1 of Wieners and Hálfdanarson (2024), from Hagskinna. Births minus deaths match our natural increase for both years.
