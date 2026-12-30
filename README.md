# Ian-Advertising-Blocking — 삼성 브라우저용 올인원 ABP 필터

삼성 인터넷의 **ABP(Adblock Plus 2.0 문법)** 에서 **구독 URL 하나만 등록하면** 끝나는 올인원 광고·추적·악성도메인 차단 필터입니다.

한국어 광고(YousList · List-KR · filterslists-KO), 글로벌 광고·배너(EasyList · AdGuard Mobile Ads · AdGuard Base),
추적·채굴(EasyPrivacy · Peter Lowe · NoCoin), 방해 요소(AdGuard Cookies · Mobile App · Popups · Other),
안티 애드블록·우회 대응(Adblock Warning Removal List · ABP Filters anti-cv), 악성·피싱 도메인(URLhaus)을 모두 모아
**ABP 2.0에서 안전하게 동작하는 규칙만** 정밀하게 추려 매일 자동 갱신합니다.

| 파일 | 용도 | 규칙 수 | 크기 | 권장 |
|---|---|---:|---:|---|
| **`allinone-abp.txt`** | **기본 · 권장 올인원** | **281,446** | **9.51 MiB** (9,975,749 bytes) | ✅ 삼성 브라우저 ABP에 이 주소 하나 |
| `allinone-abp-ultra.txt` | 초강력 선택판 — 기본판 전체 + AdGuard Social·Widgets + HaGeZi TIF Mini + Phishing Army | 517,175 | 15.18 MiB (15,920,203 bytes) | ⚠️ 더 강력하지만 무겁고 오작동 가능성↑ |

- **형식**: `[Adblock Plus 2.0]`, `! Expires: 1 days`
- **라이선스**: 저장소 자체 코드·운영 자료는 **TSL v1** (<https://tsl-v1.ianwiki.kr>), 병합 필터 `allinone-abp*.txt`·업스트림은 각 원저작자 라이선스만 적용 (**TSL v1 미적용**) — [8절](#8-주의사항-및-라이선스) 참고
- **마지막 빌드**: 2026-12-30 22:26 (KST, `Version: 20261230.2226`)

---

## 1. 구독 URL (삼성 브라우저 ABP에 넣는 주소)

### 기본 — GitHub Raw (권장)

```
https://raw.githubusercontent.com/ianwiki-dev/Ian-Advertising-Blocking/main/allinone-abp.txt
```

### 미러 — jsDelivr CDN (GitHub Raw가 느리거나 막힐 때)

```
https://cdn.jsdelivr.net/gh/ianwiki-dev/Ian-Advertising-Blocking@main/allinone-abp.txt
```

### 초강력 선택판 (모든 기본 규칙 + 소셜·위젯 + 보안 2종) — 선택 사항

```
https://raw.githubusercontent.com/ianwiki-dev/Ian-Advertising-Blocking/main/allinone-abp-ultra.txt
```
미러: `https://cdn.jsdelivr.net/gh/ianwiki-dev/Ian-Advertising-Blocking@main/allinone-abp-ultra.txt`

> 같은 파일끼리만 서로 같은 내용입니다. **기본판과 ultra 를 동시에 등록하지 마세요.** 기본은 항상 `allinone-abp.txt` 하나입니다.

---

## 2. 삼성 브라우저 ABP 적용 가이드

1. 홈 화면/앱 서랍에서 **Adblock Plus for Samsung Internet** 앱을 엽니다. (삼성 인터넷 설정 → 광고 차단에서도 확장으로 연결)
2. 우측 상단 **⋮ → 다른 필터 목록 추가(Add other filter list)** 를 선택합니다.
3. **필터 목록 URL**에 위 기본 구독 URL을 붙여넣고, **제목**은 `올인원 ABP 필터` 처럼 알아보기 쉽게 적습니다.
4. 추가한 뒤 **추가 차단 옵션(More blocking options)** 화면에서 방금 만든 목록이 **켜져 있는지** 확인합니다.
5. 필터 목록 화면에서 항목을 눌러 한 번 **새로고침/업데이트**해 주면 바로 적용됩니다.

### 중복·충돌 방지 팁 (중요)

- **이미 직접 넣어 둔 개별 필터는 모두 삭제하세요.** (List-KR, AdGuard 계열, easyprivacy.txt, antiadblock 등)
  이 파일이 이미 같은 내용을 포함하고 있어, 함께 켜 두면 같은 규칙을 두 번 검사해 느려지고 예외 처리도 꼬일 수 있습니다.
  → 남길 것은 **이 올인원 주소 하나**와 (원한다면) ABP 기본 제공 목록뿐입니다.
- **“추가 추적 차단(Block additional tracking)” 은 OFF** 를 권장합니다.
  EasyPrivacy와 List-KR·AdGuard 필터가 추적 차단을 이미 포함하고 있고, ABP의 추가 차단 목록은 은행 같은 사이트를 깨뜨리기 쉽습니다.
- **“일부 비침입적 광고 허용(Allow some non-intrusive advertising)” 은 OFF** 를 권장합니다.
  켜 두면 허용 광고가 다시 보입니다.
- **ultra 는 기본판을 대체할 때만**: ultra 를 쓰려면 기본판 항목을 끄거나 삭제한 뒤 ultra URL 하나만 등록하세요.
  ultra 는 소셜 위젯 차단(소셜 로그인·임베드가 깨질 수 있음)과 대형 보안 목록 2종이 더해져 15 MiB·약 51.7만 규칙으로 무겁습니다.
- **자동 갱신 주기**: 이 파일은 `! Expires: 1 days` 이므로 ABP가 하루 한 번 새 버전을 확인합니다.
  저장소의 파일 자체는 **매일 04:00 (KST)** GitHub Actions가 갱신합니다. 급할 때는 ABP 앱에서 해당 목록을 눌러 수동 업데이트하세요.
- **사이트가 깨질 때**: ABP 앱의 차단 해제(허용 목록, allowlist)에 그 사이트를 추가하거나, 일시 정지 기능을 쓰세요.
  이 저장소는 **비공식 병합본**이므로 개별 사이트 오작동을 **원본 프로젝트(YousList, List-KR, EasyList, AdGuard 등)에 신고하지 마시고** 이 저장소의 [Issues](https://github.com/ianwiki-dev/Ian-Advertising-Blocking/issues)에 알려 주세요.

---

## 3. 포함된 업스트림 소스

### 기본판 `allinone-abp.txt` (16개 소스)

| # | 영역 | 소스 | 라이선스 | 출처 |
|---|------|------|----------|------|
| 1 | 🇰🇷 한국어 광고 | **YousList** | CC BY 4.0 | <https://github.com/yous/YousList> |
| 2 | 🇰🇷 한국어 광고 | **List-KR (AdGuard 판본)** | GPL-3.0 | <https://github.com/List-KR/List-KR> · <https://cdn.jsdelivr.net/npm/@list-kr/filterslists@latest/dist/filterslist-AdGuard.txt> |
| 3 | 🇰🇷 한국어 광고 | **filterslists-KO (AdGuard 판본)** | GPL-3.0 | <https://github.com/FilteringDev/filterslists-KO> · <https://cdn.jsdelivr.net/npm/@filteringdev/filterslists-ko@latest/dist/filterslist-AdGuard.txt> |
| 4 | 🌐 글로벌 광고·배너 | **EasyList** | GPL-3.0 / CC BY-SA 3.0 (이중) | <https://easylist.to/> |
| 5 | 🌐 글로벌 광고·배너 | **AdGuard Mobile Ads filter** | GPL-3.0 | <https://github.com/AdguardTeam/FiltersRegistry> (`filter_11_Mobile`) |
| 6 | 🌐 글로벌 광고·배너 | **AdGuard Base filter** | GPL-3.0 | <https://github.com/AdguardTeam/FiltersRegistry> (`filter_2_Base`) |
| 7 | 🕵️ 추적 차단 | **EasyPrivacy** | GPL-3.0 / CC BY-SA 3.0 (이중) | <https://easylist.to/> |
| 8 | 🕵️ 추적 차단 | **Peter Lowe's Ad and tracking server list** | 공개 배포 (목록 조합·재배포 허용 명시, 별도 SPDX 표기 없음) | <https://pgl.yoyo.org/adservers/> |
| 9 | ⛏️ 채굴 차단 | **NoCoin Filter List** | MIT | <https://github.com/hoshsadiq/adblock-nocoin-list> |
| 10 | 🧹 방해 요소 | **AdGuard Cookies filter (Annoyances)** | GPL-3.0 | <https://github.com/AdguardTeam/FiltersRegistry> (`filter_18_Annoyances_Cookies`) |
| 11 | 🧹 방해 요소 | **AdGuard Mobile App filter (Annoyances)** | GPL-3.0 | <https://github.com/AdguardTeam/FiltersRegistry> (`filter_20_Annoyances_MobileApp`) |
| 12 | 🧹 방해 요소 | **AdGuard Popups filter (Annoyances)** | GPL-3.0 | <https://github.com/AdguardTeam/FiltersRegistry> (`filter_19_Annoyances_Popups`) |
| 13 | 🧹 방해 요소 | **AdGuard Other Annoyances filter** | GPL-3.0 | <https://github.com/AdguardTeam/FiltersRegistry> (`filter_21_Annoyances_Other`) |
| 14 | 🚫 안티 애드블록 | **Adblock Warning Removal List** | GPL-3.0 / CC BY-SA 3.0 (이중) | <https://github.com/easylist/antiadblockfilters> |
| 15 | 🚫 우회 광고 대응 | **ABP Filters (Anti-Circumvention)** | GPL-3.0 | <https://gitlab.com/eyeo/anti-cv/abp-filters-anti-cv> |
| 16 | 🛡️ 악성·피싱 도메인 | **URLhaus Malicious URL Blocklist (AdGuard Home)** | CC0 1.0 / MIT | <https://gitlab.com/malware-filter/urlhaus-filter> · <https://urlhaus.abuse.ch/> |

### ultra 전용 추가 소스 (4개 — `allinone-abp-ultra.txt` 에만 포함)

| # | 영역 | 소스 | 라이선스 | 출처 |
|---|------|------|----------|------|
| 17 | 🧹 소셜 위젯 | **AdGuard Social Media filter** (`filter_4_Social`) | GPL-3.0 | <https://github.com/AdguardTeam/FiltersRegistry> |
| 18 | 🧹 위젯 | **AdGuard Widgets filter (Annoyances)** (`filter_22_Annoyances_Widgets`) | GPL-3.0 | <https://github.com/AdguardTeam/FiltersRegistry> |
| 19 | 🛡️ 악성·피싱 | **HaGeZi Threat Intelligence Feeds — mini** (`tif.mini.txt`) | GPL-3.0 | <https://github.com/hagezi/dns-blocklists> |
| 20 | 🛡️ 피싱 | **Phishing Army blocklist** | 개인·비상업 무료 (일부 URLAbuse 데이터 CC BY-NC 4.0) | <https://phishing.army/> |

### 소스 선택 이유 (2026-12-30 실측)

- **악성·피싱 — URLhaus AGH 채택 (기본판)**: 후보의 실제 규칙 수를 먼저 조사했습니다 —
  hagezi `tif.txt` 869,985 / `tif.medium.txt` 259,427 / phishing.army 146,828 / hagezi `tif.mini.txt` 130,303 /
  urlhaus-filter-online.txt 387,195 / **urlhaus-filter-agh.txt 22,206 (408 KB, ABP `||domain^` 그대로)**.
  기본판은 16개 소스만으로 이미 28만 규칙에 달해, **가장 가볍고 문법 변환도 필요 없는 URLhaus AdGuard Home 판본**을 기본 보안 소스로 넣었습니다.
- **HaGeZi TIF Mini + Phishing Army 는 ultra 로 분리 (기본판에 넣지 않음)**:
  기본판에 둘 다 넣으면 약 50만 규칙·15 MiB 로 커져 "약 22~30만 규칙 · 10 MB 미만"의 쾌적한 기준을 넘습니다.
  → 보안을 최대로 올리고 싶을 때만 `allinone-abp-ultra.txt` 를 고르세요 (ultra 총 517,175 규칙 · 15.18 MiB).
  - Phishing Army 의 `amiprotected.it` · `www.amiprotected.it` 2개는 목록 헤더에 "Harmless filtering test"(필터 동작 확인용, 실제 피싱 아님)로 명시되어 있어 변환에서 제외했습니다.
- **AdGuard Social Media · Widgets 는 ultra 로 분리**: 소셜 위젯 차단은 소셜 로그인·임베드가 깨질 수 있고, 두 목록 합계가 17,787 규칙(약 0.86 MiB)이라
  기본판 용량(10 MB 미만)을 지키기 위해 ultra 에만 넣었습니다. (기본판에는 Popups · Other Annoyances · Cookies · Mobile App 이 들어갑니다.)
- **ABP Filters (Anti-Circumvention)**: 이 목록은 `[Adblock Plus 3.1]` 규격의 스니펫(`example.com#$#abort-on-property-read ...`) 규칙을 포함합니다.
  ABP 2.0 파서가 못 읽는 `#$#` 확장 문법(2,315개)은 제외하고, ABP 2.0에서 동작하는 도메인 차단·요소 숨김 규칙 3,139개만 반영했습니다.
- **filterslists-KO**: List-KR 과 상당수 겹쳐 2,716개가 중복 제거되고, 중복이 아닌 한국어 보강 규칙 553개만 반영됐습니다.

---

## 4. 빌드 결과 (2026-12-30 22:26 KST)

### 기본판 `allinone-abp.txt` — 소스별 반영 결과

| 소스 | 영역 | 원본 규칙 | **반영** | 중복 제거 | 비호환·제외 | `!#if` 비활성 스킵 |
|---|---|---:|---:|---:|---:|---:|
| YousList | 🇰🇷 한국어 | 7,791 | **7,789** | 0 | 2 | 0 |
| List-KR (AdGuard) | 🇰🇷 한국어 | 3,826 | **3,142** | 58 | 626 | 333 |
| filterslists-KO (AdGuard) | 🇰🇷 한국어 | 3,976 | **553** | 2,716 | 707 | 406 |
| EasyList | 🌐 글로벌 | 87,146 | **86,450** | 60 | 636 | 0 |
| AdGuard Mobile Ads | 🌐 글로벌 | 8,908 | **6,929** | 93 | 1,886 | 36 |
| AdGuard Base | 🌐 글로벌 | 150,389 | **47,428** | 87,487 | 15,474 | 4,005 |
| EasyPrivacy | 🕵️ 추적 | 57,307 | **57,167** | 46 | 94 | 0 |
| Peter Lowe's list | 🕵️ 추적 | 3,572 | **2,425** | 1,147 | 0 | 0 |
| NoCoin | ⛏️ 채굴 | 316 | **214** | 96 | 6 | 0 |
| AdGuard Cookies | 🧹 방해 요소 | 22,862 | **16,078** | 14 | 6,770 | 82 |
| AdGuard Mobile App | 🧹 방해 요소 | 4,428 | **3,410** | 24 | 994 | 1,393 |
| AdGuard Popups | 🧹 방해 요소 | 23,278 | **17,370** | 122 | 5,786 | 426 |
| AdGuard Other Annoyances | 🧹 방해 요소 | 8,794 | **6,258** | 57 | 2,479 | 17 |
| Adblock Warning Removal List | 🚫 안티 애드블록 | 2,975 | **888** | 2,084 | 3 | 0 |
| ABP Filters (anti-cv) | 🚫 우회 대응 | 6,730 | **3,139** | 1,104 | 2,487 | 0 |
| URLhaus (AGH) | 🛡️ 악성·피싱 | 22,206 | **22,206** | 0 | 0 | 0 |
| **합계** | | **414,504** | **281,446** | **95,108** | **37,950** | **6,698** |

> 원본 파일의 전체 줄 수 합계는 455,447줄이지만 주석·메타데이터·`[Adblock Plus 2.0]` 헤더·빈 줄을 뺀
> "규칙 후보" 줄 수를 `원본 규칙`으로 집계했습니다.

### 기본판 — 카테고리별 · 형식별 규칙 수

| 카테고리 | 규칙 수 |
|---|---:|
| 1/6 한국어 광고 (YousList · List-KR · filterslists-KO) | 11,484 |
| 2/6 글로벌 광고 + 배너 (EasyList · AdGuard Mobile · AdGuard Base) | 140,807 |
| 3/6 추적 · 채굴 차단 (EasyPrivacy · Peter Lowe · NoCoin) | 59,806 |
| 4/6 방해 요소 (AdGuard Cookies · Mobile App · Popups · Other) | 43,116 |
| 5/6 안티 애드블록 · 우회 광고 대응 (Adblock Warning Removal List · ABP Filters anti-cv) | 4,027 |
| 6/6 악성 · 피싱 도메인 (URLhaus AdGuard Home) | 22,206 |
| **합계** | **281,446** |

| 규칙 종류 | 개수 |
|---|---:|
| 네트워크 차단 규칙 | 174,186 |
| `@@` 예외(허용) 규칙 | 8,705 |
| 일반 요소 숨김 (`##selector`) | 16,260 |
| 사이트별 요소 숨김 (`domain##selector`) | 79,081 |
| 요소 숨김 예외 (`#@#`) | 3,214 |

### 기본판 — 제외된 규칙 37,950개 상세

| 사유 | 개수 | 설명 |
|---|---:|---|
| 확장 문법 (`extended_syntax`) | 30,539 | AdGuard/uBO 전용·ABP 3.x 스니펫 `#$#`, `#@$#`, `#%#`, `#?#`, `#$?#`, `$$`, `$@$`, `##+js`, `##^` 등 |
| ABP 2.0 비호환 `$` 옵션 | 5,228 | `$stealth` 1,904 · `$redirect` 919 · `$app=` 662 · `$replace` 444 · `$all` 270 · domain 와일드카드 263 · `$important` 129 · `$csp` 105 · `$badfilter` 96 · `$network` 70 · `$rewrite` 67 · `$jsinject` 58 · `$redirect-rule` 31 · `$extension` 30 · `$removeparam` 26 · `$cookie` 26 · `$jsonprune` 25 · `$header` 18 · `$content` 17 · `$denyallow` 15 · `$referrerpolicy` 15 · `$permissions` 10 · `$hls` 5 · `$addheader` 5 · `$method` 4 · `$removeheader` 4 · `$urlblock` 4 · `$urltransform` 3 · `$xmlprune` 2 등 |
| 요소 숨김 도메인 와일드카드 | 2,021 | `yandex.*##...` 처럼 ABP 도메인 제한과 호환되지 않는 AdGuard식 도메인 |
| 형식 오류 (`invalid`, `invalid_cosmetic`) | 151 | 빈 패턴 전용 옵션 규칙, 빈 선택자 등 |
| 확장 CSS 선택자 (`extended_selector`) | 11 | `:xpath(`, `:contains(` 등 |

그 밖에 `!#if` 조건 분기에서 ABP에 해당하지 않는 블록의 규칙 **6,698개**를 건너뛰었고,
앞선 소스·같은 배치에서 이미 나온 중복 **95,108개**를 제거했습니다.

### 초강력판 `allinone-abp-ultra.txt` — 기본판 + 추가 4개 소스

| 추가 소스 | 원본 규칙 | **반영** | 중복 제거 | 비호환·제외 | `!#if` 스킵 |
|---|---:|---:|---:|---:|---:|
| AdGuard Social Media | 16,865 | **14,936** | 301 | 1,628 | 21 |
| AdGuard Widgets | 2,787 | **2,551** | 25 | 211 | 1 |
| HaGeZi TIF Mini | 130,303 | **125,715** | 4,588 | 0 | 0 |
| Phishing Army (도메인 → `||domain^`) | 146,828 | **92,556** | 54,270 | 2 (테스트 도메인) | 0 |

- **ultra 합계**: **517,175 규칙 / 15,920,203 bytes (15.18 MiB)**
- ultra 카테고리: 한국어 11,484 · 글로벌 140,807 · 추적·채굴 59,806 · 방해 요소 60,575 · 안티 애드블록 4,026 · 악성·피싱 240,477
- ultra 제외: 확장 문법 32,231 · 비호환 옵션 5,241 · 도메인 와일드카드 2,153 · 형식 오류 153 · 확장 선택자 11 · 테스트 도메인 2 = 39,791 / 중복 제거 154,321 / `!#if` 스킵 6,720

---

## 5. ABP 2.0 정밀 정제 — 무엇을 어떻게 걸러내나

빌드 스크립트 `scripts/build_abp.py`는 모든 규칙을 아래 순서로 검사합니다.

1. **전처리 분기(`!#if` / `!#else` / `!#endif`) 해석**
   - AdGuard 계열 목록의 `!#if adguard` 같은 최상위 “일반 규칙” 블록은 살리고,
   - `adguard_app_ios`, `adguard_app_android`, `adguard_ext_safari`, `adguard_ext_android_cb`, `ext_ublock` 등
     AdGuard 제품·uBO 전용 플래그가 걸린 블록은 ABP 환경에서 거짓으로 평가해 건너뜁니다.
   - `!#safari_cb_affinity` 같은 AdGuard 전용 지시자 줄은 출력하지 않습니다.
2. **AdGuard/uBO 전용 확장 문법 완전 제거**
   `#$#`, `#@$#`, `#%#`, `#@%#`, `#?#`, `#@?#`, `#$?#`, `#$@?#`, `##^`, `#@#^`, `##+js`, `#@#+js`,
   `##script:inject`, `##:has(`, `##:xpath(`, `##:upward(`, `##:matches-css(`, `##:remove(`, `##:style(`,
   `##:watch-attr(`, `##:has-text(`, `$$`(AdGuard HTML 필터링), `$@$` 등이 들어간 줄은 제외합니다.
3. **`$` 옵션 화이트리스트 검증**
   - **허용**: `third-party`(`3p`), `~third-party`(`1p`), `script`, `image`, `stylesheet`(`css`), `object`,
     `xmlhttprequest`(`xhr`), `subdocument`, `ping`, `websocket`, `webrtc`, `font`, `media`, `other`,
     `popup`, `document`(`doc`), `elemhide`, `generichide`, `genericblock`, `domain=`, `match-case`,
     `collapse`, `sitekey=` (타입 옵션은 `~` 부정형 허용)
   - **제외**: `removeparam`, `replace`, `redirect`, `redirect-rule`, `csp`, `cookie`, `permissions`, `urlskip`,
     `uritransform`, `jsonprune`, `hls`, `app=`, `ctag=`, `dnstype=`, `dnsrewrite=`, `client=`, `denyallow=`,
     `all`, `badfilter`, `empty`, `mp4`, `noop`, `to=`, `header=`, `addheader`, `method=`, `strict1p`, `strict3p`, `from=`,
     `ehide`, `ghide`, `shide`, `specifichide`, `jsinject`, `extension`, `content`, `stealth`, `network`,
     `important`, `rewrite`, `referrerpolicy`, `urlblock`, `xmlprune` 등 화이트리스트 밖의 모든 옵션
   - `@@` 예외(허용) 규칙은 사이트 깨짐 방지를 위해 그대로 유지하되(옵션 검증 동일), `$badfilter` 는 반드시 제외합니다.
   - `3p`→`third-party`, `1p`→`~third-party`, `xhr`→`xmlhttprequest`, `css`→`stylesheet`,
     `doc`→`document` 로 표준 표기로 정규화합니다.
4. **요소 숨김 선택자 검사**
   - `:has-text(`, `:xpath(`, `:upward(`, `:matches-css(`, `:remove(`, `:style(`, `:watch-attr(`, `:contains(`,
     `:matches-attr(`, `:min-text-length(`, `:nth-ancestor(`, `:spath(` 등 확장 CSS 전용 선택자는 제외합니다.
   - 다만 `##div.x:has(> .ad)` 처럼 **표준 CSS `:has()`** 를 쓰는 규칙 5,840개(ultra 6,755개)는 최신 Chromium(삼성 인터넷)이
     그대로 해석할 수 있어 유지했습니다. (선택자가 `:has(` 로 시작하는 `##:has(` 형식은 확장 CSS로 보고 제외)
   - Adblock Plus 고유 확장 선택자 `:-abp-properties(...)`, `:-abp-has(...)`, `:-abp-contains(...)` 는 유지합니다.
5. **도메인 목록 형식 변환**: Phishing Army(울트라판) 같은 "한 줄에 도메인 하나" 목록은 `||domain^` 로 변환합니다.
6. **정규화 · 중복 제거 · 정렬**
   - 빈 줄·주석 제거, 전체 소스 통합 중복 제거, 카테고리별로 `차단 → 예외 → 요소 숨김 → 요소 숨김 예외` 순 정렬.

### 자체 검증 결과 (빌드 때마다 자동 실행)

생성된 `allinone-abp.txt` 와 `allinone-abp-ultra.txt` 전체를 다시 파싱해 금지 문법 잔존을 검사합니다. 이번 빌드 결과 **둘 다 0건**:

| 검사 패턴 | 잔존 | 검사 패턴 | 잔존 |
|---|---:|---|---:|
| `#$#`, `#@$#` | 0 | `$removeparam` | 0 |
| `#%#`, `#@%#` | 0 | `$badfilter` | 0 |
| `#?#`, `#@?#`, `#$?#` | 0 | `$redirect`, `$replace` | 0 |
| `##^`, `#@#^` | 0 | `$csp`, `$denyallow`, `$app=` | 0 |
| `##+js`, `#@#+js` | 0 | `$important`, `$cookie`, `$addheader` | 0 |
| `##script:inject` | 0 | `$$`, `$@$` | 0 |
| `##:has(`, `##:xpath(`, `##:upward(` | 0 | `!#if`, `!#else`, `!#endif` | 0 |
| `##:matches-css(`, `##:remove(`, `##:style(` | 0 | `:has-text(`, `:xpath(`, `:upward(` | 0 |

- 출력은 **결정적**입니다: 같은 업스트림 내용이면 규칙 본문이 항상 동일하며, `--check-diff` 재실행 시
  `[skip] 규칙 변경 없음` 으로 파일을 다시 쓰지 않음(불필요한 커밋 방지)을 확인했습니다.

---

## 6. 자동 갱신 (GitHub Actions)

- 워크플로: [`.github/workflows/update.yml`](.github/workflows/update.yml)
- **매일 04:00 KST** (`cron: '0 19 * * *'`, UTC 19:00) + 수동 실행 `workflow_dispatch`
- `permissions: contents: write` — 봇이 직접 커밋·푸시
- `python3 scripts/build_abp.py --check-diff --stats-json` 로 두 파일을 빌드한 뒤
  **`allinone-abp.txt` · `allinone-abp-ultra.txt` 에 실제 규칙 변화가 있을 때만** 커밋:
  - 타임스탬프(`! Version`, `! Last modified`)만 바뀌고 규칙 본문이 같으면 파일을 다시 쓰지 않아 커밋이 생기지 않습니다.
  - 규칙이 바뀌면 `chore: allinone-abp 필터 자동 갱신 (YYYY-MM-DD HH:MM KST)` 커밋이 올라갑니다.

> ⚠️ **워크플로 파일이 저장소에 아직 없다면** — Pickle GitHub 연결 앱에 `workflows` 권한이 없으면 GitHub가 워크플로 파일 푸시를 거부합니다.
> 그때는 GitHub 웹에서 **Add file → Create new file** 로 파일 이름 `.github/workflows/update.yml` 을 만들고 아래 내용을 그대로 붙여넣어 커밋하면 자동 갱신이 시작됩니다.
>
> ```yaml
> # Copyright (c) 2026 김이안 (@ianwiki-dev) — https://github.com/ianwiki-dev/Ian-Advertising-Blocking
> # License: TSL v1 (https://tsl-v1.ianwiki.kr) — 이 워크플로(운영 자료)에 적용.
> # 생성 산출물 allinone-abp.txt · allinone-abp-ultra.txt 와 업스트림 필터는 TSL v1 미적용(각 원저작자 라이선스).
> name: Update allinone-abp.txt
>
> on:
>   schedule:
>     # 매일 04:00 KST (UTC 19:00) — 한국 시간 새벽 4시
>     - cron: "0 19 * * *"
>   workflow_dispatch:
>
> permissions:
>   contents: write
>
> concurrency:
>   group: update-allinone-abp
>   cancel-in-progress: false
>
> jobs:
>   build:
>     runs-on: ubuntu-latest
>     timeout-minutes: 25
>     steps:
>       - name: Checkout
>         uses: actions/checkout@v4
>
>       - name: Set up Python
>         uses: actions/setup-python@v5
>         with:
>           python-version: "3.12"
>
>       - name: Build allinone-abp.txt (main + ultra)
>         run: python3 scripts/build_abp.py --check-diff --stats-json | tee build.log
>
>       - name: Commit and push if rules changed
>         run: |
>           if git diff --quiet -- allinone-abp.txt allinone-abp-ultra.txt; then
>             echo "규칙 변경 없음 — 커밋을 생략합니다."
>             exit 0
>           fi
>           git config user.name "github-actions[bot]"
>           git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
>           git add allinone-abp.txt allinone-abp-ultra.txt
>           git commit -m "chore: allinone-abp 필터 자동 갱신 ($(TZ=Asia/Seoul date '+%Y-%m-%d %H:%M KST'))"
>           git push
>
>       - name: Append build summary
>         if: always()
>         run: |
>           {
>             echo "### allinone-abp 필터 빌드 결과"
>             echo '```'
>             if [ -f build.log ]; then grep -v '^\[fetch\]' build.log | sed -n '1,90p'; fi
>             echo '```'
>           } >> "$GITHUB_STEP_SUMMARY"
> ```
> 위 전문은 빌드 스크립트와 함께 관리되는 `.github/workflows/update.yml` 파일과 **완전히 동일**합니다. 파일을 직접 올리는 경우에도 이 내용을 그대로 사용하세요.

---

## 7. 로컬에서 빌드하기

Python 3.10 이상 표준 라이브러리만 사용합니다 (설치할 패키지 없음).

```bash
python3 scripts/build_abp.py                 # 20개 업스트림을 새로 받아 기본판+ultra 빌드
python3 scripts/build_abp.py --check-diff    # 규칙 변경이 있을 때만 파일 갱신
python3 scripts/build_abp.py --offline       # .cache/upstream 캐시만으로 빌드
python3 scripts/build_abp.py --stats-json    # 소스별 통계를 JSON으로 출력
python3 scripts/build_abp.py --only main     # 기본판만 (또는 --only ultra)
```

- 실행하면 변형별 `소스별 반영 / 중복 제거 / 비호환 제외 / 전처리 스킵` 수와 파일 크기, 자체 검증 결과가 출력됩니다.
- 다운로드 성공 시 `.cache/upstream/<소스>.txt` 에 캐시됩니다 (`git` 추적 제외).
- 출력은 결정적(카테고리별 정렬 + 중복 제거)이라, 업스트림이 바뀌지 않으면 규칙 본문이 동일하게 유지됩니다.

---

## 8. 주의사항 및 라이선스

### 라이선스 (역할별로 분리 적용)

| 대상 | 라이선스 |
|---|---|
| 이 저장소의 자체 코드·운영 자료 (`scripts/build_abp.py`, `.github/workflows/update.yml`, `README.md` 등 문서) | **TSL v1 (TSL Public License Version 1.0)** — <https://tsl-v1.ianwiki.kr> · 전문 [LICENSE](LICENSE) |
| 병합 산출물 `allinone-abp.txt` · `allinone-abp-ultra.txt` 와 그 안에 포함된 업스트림 제3자 필터 | **TSL v1 미적용** — 각 원저작자 라이선스만 적용 (아래 참고) |

- **저장소 자체 코드·운영 자료**: TSL v1. 저작권 표시 `Copyright (c) 2026 김이안 (@ianwiki-dev)` · 전체 소스코드 저장소 <https://github.com/ianwiki-dev/Ian-Advertising-Blocking> · 공식 라이선스 주소 <https://tsl-v1.ianwiki.kr> · SPDX `LicenseRef-TSL-1.0`.
  (TSL v1 제2조: 저작권 표시·소스코드 링크·라이선스 표시 유지, 제3조: 파생 저작물도 동일 라이선스 유지)
- **`allinone-abp.txt` · `allinone-abp-ultra.txt` 및 업스트림 제3자 필터**: TSL v1은 적용되지 않습니다. 각 원저작자의 라이선스만 따릅니다 —
  GPL-3.0 (List-KR, filterslists-KO, AdGuard Filters, ABP Filters anti-cv, HaGeZi), GPL-3.0 / CC BY-SA 3.0 이중 (EasyList, EasyPrivacy, Adblock Warning Removal List),
  CC BY 4.0 (YousList), MIT (NoCoin), CC0 1.0 / MIT (URLhaus Malware Filter), Phishing Army(개인·비상업 무료, 일부 URLAbuse 데이터 CC BY-NC 4.0), Peter Lowe 목록(공개 배포).
  재배포 시 각 출처와 라이선스를 표기하세요.
  업스트림 GPL-3.0 전문은 [THIRD_PARTY_GPL3.txt](THIRD_PARTY_GPL3.txt) 에 수록했습니다.
  (TSL v1 제3조 (b)~(d): 제3자 구성요소에는 각자의 라이선스만 적용되며 TSL v1로 재라이선스하거나 TSL v1이 적용되는 것처럼 표시하지 않음)
- 생성 파일 헤더의 라이선스 줄은 `! License: GPL-3.0 (third-party upstream filters); build tooling under TSL v1 (https://tsl-v1.ianwiki.kr)` 로, 두 라이선스의 적용 범위를 구분해 표기합니다.
- **Phishing Army · CC BY-NC 4.0 주의**: ultra 판에 포함된 Phishing Army 목록은 "개인·비상업 무료"이며 일부 URLAbuse 데이터가 CC BY-NC 4.0 입니다. **상업적 사용을 위해서는 원 목록의 라이선스 조건을 직접 확인**하세요.

### 주의사항

- 이 저장소는 위 업스트림 목록을 **비공식으로 병합·변환한 것**이며, 각 업스트림 프로젝트와 제휴·보증 관계가 없습니다.
  개별 사이트 오작동·오차단은 업스트림 프로젝트에 문의하지 말고 이 저장소의 Issues로 알려 주세요.
- 빌드 규칙(예외 사이트 추가 등)은 합법적인 목적 외에는 사용하지 마세요. 일부 사이트는 광고 차단을 약관으로 금지할 수 있습니다.
- 규모가 커서(기본판 약 28.1만 규칙·9.5 MiB, ultra 약 51.7만 규칙·15.2 MiB) 저사양 기기에서는 첫 적용·갱신이 몇 초 걸릴 수 있습니다.
  기본은 **기본판 `allinone-abp.txt`** 를 권장하며, ultra 는 기기 성능이 충분하고 소셜 위젯·대형 보안 목록까지 원할 때만 사용하세요.
