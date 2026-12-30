#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ian-abp-allinone — 올인원 ABP(Adblock Plus 2.0) 필터 빌드 스크립트.

Copyright (c) 2026 김이안 (@ianwiki-dev, https://github.com/ianwiki-dev)
License: TSL v1 (TSL Public License Version 1.0) — https://tsl-v1.ianwiki.kr
Source code: https://github.com/ianwiki-dev/ian-abp-allinone

이 스크립트와 저장소의 운영 자료(워크플로·문서)에는 TSL v1이 적용됩니다(전문은 LICENSE).
이 스크립트가 생성하는 allinone-abp.txt와 그 안에 포함된 업스트림 필터는 제3자
구성요소로서 각 원저작자의 라이선스(GPL-3.0, GPL-3.0/CC BY-SA 3.0, CC BY 4.0,
CC0 1.0/MIT 등)만 적용되며, TSL v1은 적용되지 않습니다. (TSL v1 제3조 (b)~(d))

삼성 인터넷용 ABP(Adblock Plus 2.0 문법)에서 구독 URL 하나로 쓸 수 있도록
한국어 광고 · 글로벌 광고/배너 · 추적 차단 · 방해 요소 · 악성/피싱 도메인
업스트림 필터를 받아와 ABP 2.0 호환 단일 파일(allinone-abp.txt)로 병합한다.

- Python 3.10+ 표준 라이브러리만 사용 (외부 패키지 없음)
- 업스트림 파일의 `!#if` / `!#else` / `!#endif` 전처리 분기를 해석해서
  ABP에 해당하지 않는 제품별 분기(adguard_app_*, adguard_ext_*, ext_ublock 등)는 제외
- AdGuard/uBlock Origin 전용 확장 문법과 ABP 2.0 비호환 옵션은 정밀하게 제거
- 중복 제거 후 카테고리별로 정렬하여 결정적(deterministic) 출력 생성
- `--check-diff`: 실제 규칙 변경이 없으면 파일을 다시 쓰지 않음 (불필요한 커밋 방지)

사용법:
    python3 scripts/build_abp.py                 # 내려받아 빌드 후 allinone-abp.txt 갱신
    python3 scripts/build_abp.py --check-diff    # 규칙 변경이 있을 때만 파일 갱신
    python3 scripts/build_abp.py --offline       # 캐시(.cache/upstream)만으로 빌드
    python3 scripts/build_abp.py --stats-json    # 통계를 JSON으로도 출력
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parent.parent
OUTPUT_FILE = ROOT / "allinone-abp.txt"
ULTRA_OUTPUT_FILE = ROOT / "allinone-abp-ultra.txt"
CACHE_DIR = ROOT / ".cache" / "upstream"

REPO_URL = "https://github.com/ianwiki-dev/Ian-Advertising-Blocking"
RAW_URL = "https://raw.githubusercontent.com/ianwiki-dev/Ian-Advertising-Blocking/main/allinone-abp.txt"
JSDELIVR_URL = "https://cdn.jsdelivr.net/gh/ianwiki-dev/Ian-Advertising-Blocking@main/allinone-abp.txt"
ULTRA_RAW_URL = "https://raw.githubusercontent.com/ianwiki-dev/Ian-Advertising-Blocking/main/allinone-abp-ultra.txt"
ULTRA_JSDELIVR_URL = "https://cdn.jsdelivr.net/gh/ianwiki-dev/Ian-Advertising-Blocking@main/allinone-abp-ultra.txt"

KST = dt.timezone(dt.timedelta(hours=9))
USER_AGENT = "ian-abp-allinone-builder/1.0 (+https://github.com/ianwiki-dev/Ian-Advertising-Blocking)"

HEADER_END_MARKER = "! ===== ian-abp-allinone header end ====="

# 도메인 목록 형식 소스에서 `||domain^` 로 변환하지 않고 건너뛸 항목
# (Phishing Army 헤더에 "Harmless filtering test" 로 명시된 테스트 도메인)
DOMAIN_LIST_SKIP = {"amiprotected.it", "www.amiprotected.it"}

# ---------------------------------------------------------------------------
# 업스트림 소스 정의
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Source:
    key: str          # 캐시 파일 이름 / 통계 키
    name: str         # 표시 이름
    category: str     # CATEGORIES 의 key
    url: str
    license: str
    parser: str = "abp"   # "abp": ABP 규칙 그대로 검증 | "adguard": AdGuard 목록(전처리 분기 해석) | "domains": 도메인 한 줄 형식 → `||domain^`
    note: str = ""
    variant: str = "main"  # "main": 기본 allinone-abp.txt 포함 | "ultra": allinone-abp-ultra.txt 에만 추가


@dataclass(frozen=True)
class Category:
    key: str
    title: str
    upstream: str
    ultra_upstream: str = ""   # ultra 변형에서만 바뀌는 업스트림 표기


CATEGORIES: list[Category] = [
    Category("ko", "1/6 한국어 광고 (Korean Ads)", "YousList · List-KR · filterslists-KO"),
    Category("global", "2/6 글로벌 광고 + 배너 (Global Ads & Banners)", "EasyList · AdGuard Mobile Ads · AdGuard Base"),
    Category("tracking", "3/6 추적 · 채굴 차단 (Tracking & Cryptomining)", "EasyPrivacy · Peter Lowe's list · NoCoin"),
    Category(
        "annoyance",
        "4/6 방해 요소 (쿠키 · 앱 배너 · 팝업 · 기타)",
        "AdGuard Cookies · Mobile App · Popups · Other",
        ultra_upstream="AdGuard Cookies · Mobile App · Popups · Other · Social · Widgets",
    ),
    Category("anticv", "5/6 안티 애드블록 · 우회 광고 대응 (Anti-Adblock & Anti-Circumvention)", "Adblock Warning Removal List · ABP Filters (anti-cv)"),
    Category(
        "security",
        "6/6 악성 · 피싱 도메인 (Malware & Phishing)",
        "URLhaus Malicious URL Blocklist (AdGuard Home)",
        ultra_upstream="URLhaus (AdGuard Home) · HaGeZi TIF Mini · Phishing Army",
    ),
]

SOURCES: list[Source] = [
    # 1) 한국어 광고
    Source(
        key="youslist",
        name="YousList",
        category="ko",
        url="https://raw.githubusercontent.com/yous/YousList/master/youslist.txt",
        license="CC BY 4.0",
        parser="abp",
        note="한국어 사이트 광고 차단 필터 (ABP 호환)",
    ),
    Source(
        key="listkr-adguard",
        name="List-KR (AdGuard)",
        category="ko",
        url="https://cdn.jsdelivr.net/npm/@list-kr/filterslists@latest/dist/filterslist-AdGuard.txt",
        license="GPL-3.0",
        parser="adguard",
        note="한국어 광고·트래커·방해 요소·안티 애드블록 필터 (AdGuard 판본에서 ABP 호환 규칙만 추출)",
    ),
    # 2) 글로벌 광고 + 배너
    Source(
        key="easylist",
        name="EasyList",
        category="global",
        url="https://easylist.to/easylist/easylist.txt",
        license="GPL-3.0 / CC BY-SA 3.0 (이중 라이선스)",
        parser="abp",
        note="글로벌 광고 차단 표준 필터",
    ),
    Source(
        key="adguard-mobile",
        name="AdGuard Mobile Ads filter",
        category="global",
        url="https://raw.githubusercontent.com/AdguardTeam/FiltersRegistry/master/filters/filter_11_Mobile/filter.txt",
        license="GPL-3.0",
        parser="adguard",
        note="모바일 사이트 배너·광고 네트워크 차단 필터",
    ),
    # 3) 추적 차단
    Source(
        key="easyprivacy",
        name="EasyPrivacy",
        category="tracking",
        url="https://easylist.to/easylist/easyprivacy.txt",
        license="GPL-3.0 / CC BY-SA 3.0 (이중 라이선스)",
        parser="abp",
        note="추적 스크립트·애널리틱스·비콘 차단 필터",
    ),
    Source(
        key="yoyo",
        name="Peter Lowe's Ad and tracking server list",
        category="tracking",
        url="https://pgl.yoyo.org/adservers/serverlist.php?hostformat=adblockplus&showintro=0&mimetype=plaintext",
        license="공개 배포(페이지에서 목록 조합·재배포 허용 명시, 별도 SPDX 표기는 없음)",
        parser="abp",
        note="경량 광고·추적 서버 도메인 목록",
    ),
    # 4) 방해 요소
    Source(
        key="ag-cookies",
        name="AdGuard Cookies filter (Annoyances)",
        category="annoyance",
        url="https://raw.githubusercontent.com/AdguardTeam/FiltersRegistry/master/filters/filter_18_Annoyances_Cookies/filter.txt",
        license="GPL-3.0",
        parser="adguard",
        note="쿠키 동의 배너·알림 방해 요소 차단",
    ),
    Source(
        key="ag-mobileapp",
        name="AdGuard Mobile App filter (Annoyances)",
        category="annoyance",
        url="https://raw.githubusercontent.com/AdguardTeam/FiltersRegistry/master/filters/filter_20_Annoyances_MobileApp/filter.txt",
        license="GPL-3.0",
        parser="adguard",
        note="모바일 앱 설치 유도 배너·스마트 앱 배너 차단",
    ),
    # 5) 악성/피싱/스캠 도메인
    #    - 후보 조사(2026-12-30): hagezi tif.txt=869,985개(17MB), tif.medium=259,427개(5.4MB),
    #      tif.mini=130,303개(2.6MB), phishing.army=146,828개, urlhaus-filter-online.txt=387,195개(38MB).
    #    - 1~4 영역만으로도 이미 10만 개가 넘는 규칙이 쌓이므로, 모바일 ABP 부담을 줄이려
    #      URLhaus의 AdGuard Home(=ABP `||domain^` 문법) 판본인 22,206개(약 408KB)를 채택했다.
    Source(
        key="urlhaus-agh",
        name="URLhaus Malicious URL Blocklist (AdGuard Home)",
        category="security",
        url="https://malware-filter.gitlab.io/malware-filter/urlhaus-filter-agh.txt",
        license="CC0 1.0 / MIT",
        parser="abp",
        note="URLhaus(abuse.ch) 악성 URL 데이터베이스 기반 도메인 차단 목록",
    ),
    # ------------------------------------------------------------------
    # 확장 소스: 한국어 보강 · 글로벌 베이스 · 채굴 · 방해 요소 · 안티 애드블록
    # ------------------------------------------------------------------
    Source(
        key="filterslists-ko",
        name="filterslists-KO (AdGuard)",
        category="ko",
        url="https://cdn.jsdelivr.net/npm/@filteringdev/filterslists-ko@latest/dist/filterslist-AdGuard.txt",
        license="GPL-3.0",
        parser="adguard",
        note="한국어 광고·트래커·방해 요소 필터 (List-KR 계열 보강, 중복은 자동 제거)",
    ),
    Source(
        key="ag-base",
        name="AdGuard Base filter",
        category="global",
        url="https://raw.githubusercontent.com/AdguardTeam/FiltersRegistry/master/filters/filter_2_Base/filter.txt",
        license="GPL-3.0",
        parser="adguard",
        note="AdGuard 기본 광고 차단 필터 (EasyList와 중복 제거 후 새 규칙만 흡수)",
    ),
    Source(
        key="nocoin",
        name="NoCoin Filter List",
        category="tracking",
        url="https://raw.githubusercontent.com/hoshsadiq/adblock-nocoin-list/master/nocoin.txt",
        license="MIT",
        parser="abp",
        note="브라우저 암호화폐 채굴(코인마이너) 차단 목록",
    ),
    Source(
        key="ag-popups",
        name="AdGuard Popups filter (Annoyances)",
        category="annoyance",
        url="https://raw.githubusercontent.com/AdguardTeam/FiltersRegistry/master/filters/filter_19_Annoyances_Popups/filter.txt",
        license="GPL-3.0",
        parser="adguard",
        note="팝업·광고 재삽입·안티 애드블록 대응",
    ),
    Source(
        key="ag-social",
        name="AdGuard Social Media filter",
        category="annoyance",
        url="https://raw.githubusercontent.com/AdguardTeam/FiltersRegistry/master/filters/filter_4_Social/filter.txt",
        license="GPL-3.0",
        parser="adguard",
        variant="ultra",
        note="소셜 미디어 위젯·공유 버튼· 좋아요 버튼 차단 (초강력 ultra 전용: 소셜 로그인·임베드 오작동 및 용량 우려)",
    ),
    Source(
        key="ag-widgets",
        name="AdGuard Widgets filter (Annoyances)",
        category="annoyance",
        url="https://raw.githubusercontent.com/AdguardTeam/FiltersRegistry/master/filters/filter_22_Annoyances_Widgets/filter.txt",
        license="GPL-3.0",
        parser="adguard",
        variant="ultra",
        note="사이트 내장 위젯·추천 위젯 차단 (초강력 ultra 전용)",
    ),
    Source(
        key="ag-other",
        name="AdGuard Other Annoyances filter",
        category="annoyance",
        url="https://raw.githubusercontent.com/AdguardTeam/FiltersRegistry/master/filters/filter_21_Annoyances_Other/filter.txt",
        license="GPL-3.0",
        parser="adguard",
        note="기타 방해 요소(채팅 위젯·뉴스레터 유도 등) 차단",
    ),
    Source(
        key="antiadblock",
        name="Adblock Warning Removal List",
        category="anticv",
        url="https://easylist-downloads.adblockplus.org/antiadblockfilters.txt",
        license="GPL-3.0 / CC BY-SA 3.0 (이중 라이선스)",
        parser="abp",
        note="광고 차단 감지 경고창·안티 애드블록 메시지 제거 (ABP 2.0 호환)",
    ),
    Source(
        key="abp-anti-cv",
        name="ABP Filters (Anti-Circumvention)",
        category="anticv",
        url="https://easylist-downloads.adblockplus.org/abp-filters-anti-cv.txt",
        license="GPL-3.0",
        parser="abp",
        note="우회 광고 대응 필터 (ABP 3.x 스니펫 `#$#` 규칙은 ABP 2.0 비호환이라 제외)",
    ),
    # ------------------------------------------------------------------
    # ultra 전용 소스: 보안 극대화 (기본 allinone-abp.txt 에는 들어가지 않음)
    #   - main 합계가 이미 ~29만 규칙에 달해, 추가 보안 목록은 별도 파일로 분리한다.
    # ------------------------------------------------------------------
    Source(
        key="hagezi-tif-mini",
        name="HaGeZi Threat Intelligence Feeds — mini",
        category="security",
        url="https://raw.githubusercontent.com/hagezi/dns-blocklists/main/adblock/tif.mini.txt",
        license="GPL-3.0",
        parser="abp",
        variant="ultra",
        note="멀웨어·스캠·피싱 도메인 차단 (모바일 브라우저용 경량 버전)",
    ),
    Source(
        key="phishing-army",
        name="Phishing Army blocklist",
        category="security",
        url="https://phishing.army/download/phishing_army_blocklist.txt",
        license="개인·비상업 무료 (일부 URLAbuse 데이터 CC BY-NC 4.0)",
        parser="domains",
        variant="ultra",
        note="커뮤니티 피싱 도메인 목록 (도메인 → `||domain^` 변환)",
    ),
]

# ---------------------------------------------------------------------------
# ABP 2.0 정밀 정제 규칙
# ---------------------------------------------------------------------------

# AdGuard / uBlock Origin 전용 확장 문법 (문자열 포함 시 무조건 제외)
FORBIDDEN_SUBSTRINGS: tuple[str, ...] = (
    "#$#", "#@$#", "#%#", "#@%#",
    "#?#", "#@?#", "#$?#", "#$@?#",
    "##^", "#@#^",
    "##+js", "#@#+js",
    "##script:inject", "#@#script:inject",
    "$$", "$@$",          # AdGuard HTML filtering 규칙 ($$, $@$)
    "$?#", "$@?#",        # AdGuard CSS 주입 규칙
)

# 확장 CSS(uBO/AdGuard 전용) 선택자 — 셀렉터 어디에 있어도 ABP 2.0에서는 동작하지 않음
UNSUPPORTED_SELECTOR_SUBSTRINGS: tuple[str, ...] = (
    ":has-text(", ":xpath(", ":upward(", ":matches-css(", ":matches-css-before(",
    ":matches-css-after(", ":remove(", ":style(", ":watch-attr(", ":contains(",
    ":matches-attr(", ":min-text-length(", ":nth-ancestor(", ":others(", ":shadow(",
    ":remove-attr(", ":remove-class(", ":spath(", ":property(", ":if(", ":if-not(",
    ":contains-own(",
)

# ABP 2.0에서 안전하게 허용하는 옵션 이름
TYPE_OPTIONS = {
    "script", "image", "stylesheet", "object", "xmlhttprequest", "subdocument",
    "ping", "websocket", "webrtc", "font", "media", "other", "popup", "document",
}
EXCEPTION_ONLY_OPTIONS = {"elemhide", "generichide", "genericblock"}
OTHER_ALLOWED_OPTIONS = {"third-party", "match-case", "collapse", "domain", "sitekey"}
ALLOWED_OPTIONS = TYPE_OPTIONS | EXCEPTION_ONLY_OPTIONS | OTHER_ALLOWED_OPTIONS
VALUE_REQUIRED_OPTIONS = {"domain", "sitekey"}
NEGATABLE_OPTIONS = TYPE_OPTIONS | {"third-party"}

OPTION_ALIASES = {
    "3p": "third-party",
    "1p": "third-party",   # 부정형이므로 negate 처리
    "xhr": "xmlhttprequest",
    "css": "stylesheet",
    "doc": "document",
}

# 옵션 목록의 시작 모양: `name`, `name=`, `name,`
OPTION_TAIL_START_RE = re.compile(r"^~?[A-Za-z][A-Za-z0-9_-]*($|=|,)")
DOMAIN_VALUE_RE = re.compile(r"^~?[A-Za-z0-9_-]+(\.[A-Za-z0-9_-]+)*$")
SITEKEY_VALUE_RE = re.compile(r"^[A-Za-z0-9+/=]+$")
COSMETIC_DOMAIN_RE = re.compile(r"^~?[A-Za-z0-9_-]+(\.[A-Za-z0-9_-]+)*$")
COSMETIC_DOMAIN_WILDCARD_RE = re.compile(r"^~?([A-Za-z0-9_-]+\.)*\*$|^~?[A-Za-z0-9_-]+(\.[A-Za-z0-9_-]+)*\.\*$")

# 전처리 `!#if` 조건 평가 시 사용할 ABP(일반) 환경.
# - adguard=True: AdGuard 판본 목록의 최상위 `!#if adguard` 블록은 "AdGuard 일반 규칙"
#   이므로 ABP 호환 규칙을 추출하기 위해 이 블록을 살린다.
# - AdGuard 제품/확장 전용 플래그(adguard_app_*, adguard_ext_*, ext_ublock 등)는 모두 False.
PREPROCESSOR_ENV: dict[str, bool] = {"adguard": True}


def eval_condition(expr: str, env: dict[str, bool]) -> bool:
    """`!#if` 조건식(&&, ||, !, 괄호, 식별자)을 평가한다."""
    tokens = re.findall(r"&&|\|\||!|\(|\)|[A-Za-z_][A-Za-z0-9_]*", expr)
    pos = 0

    def peek() -> str | None:
        return tokens[pos] if pos < len(tokens) else None

    def take() -> str:
        nonlocal pos
        t = tokens[pos]
        pos += 1
        return t

    def parse_or() -> bool:
        val = parse_and()
        while peek() == "||":
            take()
            rhs = parse_and()
            val = val or rhs
        return val

    def parse_and() -> bool:
        val = parse_unary()
        while peek() == "&&":
            take()
            rhs = parse_unary()
            val = val and rhs
        return val

    def parse_unary() -> bool:
        t = peek()
        if t is None:
            raise ValueError(f"잘못된 조건식: {expr!r}")
        if t == "!":
            take()
            return not parse_unary()
        if t == "(":
            take()
            val = parse_or()
            if peek() != ")":
                raise ValueError(f"괄호 불일치: {expr!r}")
            take()
            return val
        if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", t):
            take()
            return bool(env.get(t, False))
        raise ValueError(f"잘못된 조건식 토큰 {t!r}: {expr!r}")

    result = parse_or()
    if pos != len(tokens):
        raise ValueError(f"조건식 뒤에 남는 토큰: {expr!r}")
    return result


def normalize_option(token: str) -> tuple[bool, str, str | None] | None:
    """옵션 토큰 → (negated, 이름, 값). 형식이 깨졌으면 None."""
    token = token.strip()
    if not token:
        return None
    neg = token.startswith("~")
    body = token[1:] if neg else token
    if "=" in body:
        name, value = body.split("=", 1)
    else:
        name, value = body, None
    name = name.strip().lower()
    if not re.fullmatch(r"[a-z][a-z0-9_-]*", name):
        return None
    if name in OPTION_ALIASES:
        mapped = OPTION_ALIASES[name]
        if name == "1p":
            # 1p = first-party = ~third-party
            neg = not neg
        name = mapped
    return neg, name, value


def validate_network_rule(line: str) -> tuple[str | None, str | None]:
    """네트워크 규칙(차단/예외)을 검증·정규화한다. (규칙, None) 또는 (None, 제외사유)."""
    is_exception = line.startswith("@@")
    body = line[2:] if is_exception else line

    # `$` 옵션 분리자 찾기 (오른쪽에서부터, 꼬리가 옵션 이름으로 시작할 때)
    #  - `/^https:\/\/...$/` 같은 정규식 끝 앵커(`$/`)는 꼬리가 `/` 로 시작하므로 분리자가 아님
    #  - `$replace=/a,/b/i` 처럼 값 안에 특수문자가 있어도 옵션 블록으로 인식해 검증 단계에서 제외되게 함
    options_text: str | None = None
    pattern = body
    idx = body.rfind("$")
    while idx != -1:
        tail = body[idx + 1:]
        if tail and OPTION_TAIL_START_RE.match(tail):
            options_text = tail
            pattern = body[:idx]
            break
        idx = body.rfind("$", 0, idx)

    if not pattern:
        return None, "invalid"
    if re.search(r"\s", pattern):
        return None, "invalid"

    norm_opts: list[str] = []
    if options_text is not None:
        for raw_tok in options_text.split(","):
            parsed = normalize_option(raw_tok)
            if parsed is None:
                return None, "unsupported_option"
            neg, name, value = parsed
            if name not in ALLOWED_OPTIONS:
                return None, f"unsupported_option:{name}"
            if neg and name not in NEGATABLE_OPTIONS:
                return None, f"unsupported_option:~{name}"
            if name in VALUE_REQUIRED_OPTIONS:
                if value is None or value == "":
                    return None, f"unsupported_option:{name}"
                if name == "domain":
                    entries = value.split("|")
                    if not all(DOMAIN_VALUE_RE.match(e) for e in entries):
                        # AdGuard 도메인 와일드카드(예: ~nintendo.*) 등 ABP 미지원
                        return None, "unsupported_option:domain-wildcard"
                elif name == "sitekey" and not SITEKEY_VALUE_RE.match(value):
                    return None, "unsupported_option:sitekey"
            elif value is not None:
                return None, f"unsupported_option:{name}"
            if name in EXCEPTION_ONLY_OPTIONS and not is_exception:
                return None, f"invalid_option_usage:{name}"
            tok = ("~" if neg else "") + name
            if value is not None:
                tok += "=" + value
            norm_opts.append(tok)

    out = ("@@" if is_exception else "") + pattern
    if norm_opts:
        out += "$" + ",".join(norm_opts)
    return out, None


def validate_cosmetic_rule(line: str) -> tuple[str | None, str | None]:
    """요소 숨김 규칙(`##`, `#@#`)을 검증한다."""
    # 구분자 위치 찾기 (`#@#` 우선, `##`)
    idx_exc = line.find("#@#")
    idx_gen = line.find("##")
    if idx_exc != -1 and (idx_gen == -1 or idx_exc < idx_gen):
        idx, sep_len = idx_exc, 3
    elif idx_gen != -1:
        idx, sep_len = idx_gen, 2
    else:
        return None, "invalid"

    domain_part = line[:idx]
    selector = line[idx + sep_len:].strip()

    if not selector:
        return None, "invalid_cosmetic"
    if re.search(r"\s", domain_part):
        return None, "invalid_cosmetic"

    if domain_part:
        for entry in domain_part.split(","):
            entry = entry.strip()
            if not entry:
                return None, "invalid_cosmetic"
            if "*" in entry:
                # AdGuard 도메인 와일드카드(yandex.*)는 ABP 도메인 제한과 호환되지 않음
                return None, "cosmetic_domain_wildcard"
            if not COSMETIC_DOMAIN_RE.match(entry):
                return None, "invalid_cosmetic"

    # 확장 CSS 전용 선택자는 제외
    if selector.startswith(":has("):
        return None, "extended_selector"
    for marker in UNSUPPORTED_SELECTOR_SUBSTRINGS:
        if marker in selector:
            return None, "extended_selector"

    return line, None


def validate_rule(line: str) -> tuple[str | None, str | None]:
    """규칙 한 줄을 ABP 2.0 호환 여부로 검증한다."""
    for sub in FORBIDDEN_SUBSTRINGS:
        if sub in line:
            return None, "extended_syntax"
    if "#" in line and ("##" in line or "#@#" in line):
        return validate_cosmetic_rule(line)
    if "#" in line:
        # `#`가 있지만 요소 숨김 구분자가 없으면 (예: #?#, #$# 등) 이미 위에서 걸러졌거나 댓글
        return None, "invalid"
    return validate_network_rule(line)


# ---------------------------------------------------------------------------
# 다운로드 / 전처리 / 병합
# ---------------------------------------------------------------------------

def download(url: str, dest: Path, offline: bool, retries: int = 3) -> str:
    """URL 내용을 UTF-8 문자열로 반환한다. 성공 시 dest에 캐시한다."""
    if offline:
        if not dest.exists():
            raise RuntimeError(f"--offline: 캐시 파일이 없습니다: {dest}")
        return dest.read_text(encoding="utf-8", errors="replace")

    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/plain,*/*;q=0.8",
            "Accept-Encoding": "identity",
        },
    )
    last_err: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            with urllib.request.urlopen(req, timeout=90) as resp:
                status = getattr(resp, "status", 200)
                if status != 200:
                    raise RuntimeError(f"HTTP {status}")
                raw = resp.read()
            text = raw.decode("utf-8-sig", errors="replace")
            if not text.strip():
                raise RuntimeError("빈 응답")
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(text, encoding="utf-8")
            return text
        except (urllib.error.URLError, TimeoutError, RuntimeError, OSError) as exc:
            last_err = exc
            if attempt < retries:
                time.sleep(2 * attempt)
    raise RuntimeError(f"다운로드 실패: {url} ({last_err})")


@dataclass
class SourceStats:
    key: str
    name: str
    category: str
    license: str
    url: str
    lines_total: int = 0
    skipped_inactive_branch: int = 0
    comments: int = 0
    rules_considered: int = 0
    accepted: int = 0
    duplicates: int = 0
    rejected: dict[str, int] = field(default_factory=dict)

    @property
    def rejected_total(self) -> int:
        return sum(self.rejected.values())


DOMAIN_RE = re.compile(
    r"(?=.{4,253}$)(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+[a-z0-9](?:[a-z0-9-]*[a-z0-9])?"
)


def process_source(text: str, parser: str, stats: SourceStats) -> list[str]:
    """업스트림 텍스트를 전처리·검증하여 살아남은 규칙 목록을 반환한다."""
    lines = text.splitlines()
    stats.lines_total = len(lines)

    # 전처리 스택: (parent_active, cond_result, in_else, active)
    stack: list[dict[str, bool]] = []
    out: list[str] = []

    if parser == "domains":
        # 도메인 한 줄 형식 → ABP `||domain^` 로 변환
        for raw in lines:
            stripped = raw.strip()
            if not stripped:
                continue
            if stripped.startswith("!") or stripped.startswith("#") or stripped.startswith("["):
                stats.comments += 1
                continue
            stats.rules_considered += 1
            domain = stripped.lower()
            if domain in DOMAIN_LIST_SKIP:
                stats.rejected["harmless_test_domain"] = stats.rejected.get("harmless_test_domain", 0) + 1
                continue
            if ".." in domain or not DOMAIN_RE.fullmatch(domain):
                stats.rejected["invalid_domain"] = stats.rejected.get("invalid_domain", 0) + 1
                continue
            out.append(f"||{domain}^")
        return out

    for raw in lines:
        stripped = raw.strip()
        if stripped.startswith("!#"):
            directive = stripped[2:].strip()
            if directive.startswith("if ") or directive == "if":
                cond_expr = directive[2:].strip()
                cond = eval_condition(cond_expr, PREPROCESSOR_ENV)
                parent = stack[-1]["active"] if stack else True
                stack.append({
                    "parent": parent,
                    "cond": cond,
                    "in_else": False,
                    "active": parent and cond,
                })
            elif directive.startswith("else"):
                if not stack:
                    raise ValueError("!#else without !#if")
                fr = stack[-1]
                fr["in_else"] = True
                fr["active"] = fr["parent"] and not fr["cond"]
            elif directive.startswith("endif"):
                if not stack:
                    raise ValueError("!#endif without !#if")
                stack.pop()
            # 그 외 !#safari_cb_affinity 등 AdGuard 전용 지시자·`!#` 주석 줄은 버림
            continue

        active = stack[-1]["active"] if stack else True
        if not stripped:
            continue
        if stripped.startswith("!") or stripped.startswith("["):
            if active:
                stats.comments += 1
            continue
        if stripped.startswith("#") and not stripped.startswith("##"):
            # `#` 로 시작하는 주석(도메인 목록 형식 등). `##selector` 는 일반 요소 숨김 규칙이므로 제외하지 않는다.
            if active:
                stats.comments += 1
            continue
        if not active:
            stats.skipped_inactive_branch += 1
            continue

        stats.rules_considered += 1
        rule, reason = validate_rule(stripped)
        if rule is None:
            reason_key = reason or "invalid"
            # 옵션 사유는 대표 이름으로 묶되, 어떤 옵션인지도 기록
            stats.rejected[reason_key] = stats.rejected.get(reason_key, 0) + 1
            continue
        out.append(rule)

    if stack:
        raise ValueError("닫히지 않은 !#if 블록이 있습니다")
    return out


def kind_rank(rule: str) -> int:
    """출력 정렬용 규칙 분류 순서."""
    if rule.startswith("@@"):
        return 1
    if "#@#" in rule and ("##" not in rule or rule.find("#@#") < rule.find("##")):
        return 3
    if "##" in rule:
        return 2
    return 0


# ---------------------------------------------------------------------------
# 헤더 / 본문 조립
# ---------------------------------------------------------------------------

def build_header(now: dt.datetime, total_rules: int, variant: str = "main") -> str:
    version = now.strftime("%Y%m%d.%H%M")
    last_modified = now.strftime("%d %b %Y %H:%M %z")
    if variant == "ultra":
        title = "! Title: ian-abp-allinone-ultra — 올인원 ABP 초강력(소셜·위젯 + 보안 극대화) 필터"
        desc = "! Description: 삼성 브라우저용 ABP(Adblock Plus 2.0) 호환 올인원 + AdGuard Social·Widgets + HaGeZi TIF Mini + Phishing Army 초강력판 (자동 갱신)"
        sub_raw, sub_mirror = ULTRA_RAW_URL, ULTRA_JSDELIVR_URL
        source_lines = [
            "! 구성: [기본 allinone-abp.txt 전체] + 소셜·위젯(AdGuard Social·Widgets)",
            "!       + 악성/피싱 보강(HaGeZi TIF Mini · Phishing Army)",
            "!       라이선스: AdGuard Social/Widgets·HaGeZi TIF Mini = GPL-3.0, Phishing Army = 개인·비상업 무료(일부 CC BY-NC 4.0)",
            "!       ※ 초강력 선택판: 기본판보다 규칙·용량이 크고 일부 사이트 오작동 가능성이 높습니다.",
        ]
    else:
        title = "! Title: ian-abp-allinone — 올인원 ABP 광고·추적·악성도메인 차단 필터"
        desc = "! Description: 삼성 브라우저용 ABP(Adblock Plus 2.0) 호환 한국어·영어·배너·추적·악성 도메인 올인원 필터 (자동 갱신)"
        sub_raw, sub_mirror = RAW_URL, JSDELIVR_URL
        source_lines = [
            "! 구성: 한국어 광고(YousList·List-KR·filterslists-KO) + 글로벌 광고/배너(EasyList·AdGuard Mobile·Base)",
            "!       + 추적·채굴(EasyPrivacy·Peter Lowe·NoCoin) + 방해 요소(AdGuard Cookies·Mobile App·Popups·Other)",
            "!       + 안티 애드블록/우회 대응(Adblock Warning Removal List·ABP Filters anti-cv)",
            "!       + 악성/피싱(URLhaus AdGuard Home)",
        ]
    return "\n".join([
        "[Adblock Plus 2.0]",
        title,
        desc,
        f"! Version: {version}",
        "! Expires: 1 days",
        f"! Homepage: {REPO_URL}",
        f"! Last modified: {last_modified}",
        "! License: GPL-3.0 (third-party upstream filters); build tooling under TSL v1 (https://tsl-v1.ianwiki.kr)",
        "! Copyright (c) 2026 김이안 (@ianwiki-dev) — https://github.com/ianwiki-dev/Ian-Advertising-Blocking",
        "! 이 파일과 포함된 업스트림 필터에는 TSL v1 이 적용되지 않으며,",
        "! 각 원저작자의 라이선스만 적용됩니다. 빌드 도구(scripts/build_abp.py)는 TSL v1 입니다.",
        "! ---------------------------------------------------------------------",
        "! 이 파일은 자동 생성됩니다. 직접 수정하지 마세요.",
        "! 생성기: scripts/build_abp.py · GitHub Actions가 매일 04:00 (KST) 갱신 시도",
        f"! 구독 URL: {sub_raw}",
        f"! 미러 URL: {sub_mirror}",
        f"! 규칙 수: {total_rules}",
        *source_lines,
        "! 업스트림 라이선스: GPL-3.0 (List-KR·filterslists-KO·AdGuard Filters·ABP anti-cv·HaGeZi·EasyList/EasyPrivacy 이중),",
        "!       CC BY 4.0 (YousList), MIT (NoCoin), CC0 1.0/MIT (URLhaus filter), Peter Lowe 목록(공개 배포)",
        "! 주의: 비공식 병합본입니다. 개별 사이트 오작동은 각 업스트림 저장소가 아닌 이 저장소 이슈로 알려주세요.",
        HEADER_END_MARKER,
    ])


def build_body(rules_by_category: dict[str, list[str]], variant: str = "main") -> str:
    parts: list[str] = []
    for cat in CATEGORIES:
        rules = rules_by_category.get(cat.key, [])
        upstream = (cat.ultra_upstream or cat.upstream) if variant == "ultra" else cat.upstream
        parts.append("")
        parts.append("! " + "=" * 72)
        parts.append(f"! [{cat.title}] — {upstream} ({len(rules)} rules)")
        parts.append("! " + "=" * 72)
        parts.extend(rules)
    return "\n".join(parts) + "\n"


def normalize_for_compare(content: str) -> str:
    """타임스탬프·규칙 수 등 매 빌드마다 바뀌는 헤더 줄을 제외하고 비교용으로 정규화."""
    content = re.sub(r"^! (Version|Last modified|규칙 수):.*$", "", content, flags=re.M)
    content = re.sub(r"\((\d+) rules\)$", "(N rules)", content, flags=re.M)
    return content


# ---------------------------------------------------------------------------
# 자체 검증
# ---------------------------------------------------------------------------

SELF_CHECK_FORBIDDEN: tuple[str, ...] = (
    "#$#", "#@$#", "#%#", "#@%#", "#?#", "#@?#", "#$?#", "#$@?#",
    "##^", "#@#^", "##+js", "#@#+js", "##script:inject", "##:has(", "#@#:has(",
    "$removeparam", "$badfilter", "$redirect", "$replace", "$csp", "$denyallow",
    "$app=", "$important", "$cookie", "$header=", "$method=", "$removeheader",
    "$rewrite", "$referrerpolicy", "$network", "$content", "$jsinject", "$extension",
    "$stealth", "$urltransform", "$urlskip", "$uritransform", "$jsonprune", "$hls",
    "$ctag=", "$dnstype=", "$dnsrewrite=", "$client=", "$all", "$empty", "$mp4",
    "$noop", "$to=", "$strict1p", "$strict3p", "$from=", "$ehide", "$ghide",
    "$shide", "$specifichide", "$permissions", "$addheader", "$removeheader",
    "!#if", "!#else", "!#endif", "$$", "$@$",
    ":has-text(", ":xpath(", ":upward(", ":matches-css(", ":style(", ":watch-attr(",
    ":matches-attr(", ":min-text-length(", ":nth-ancestor(", ":spath(",
)


def self_check(content: str) -> list[str]:
    problems: list[str] = []
    lines = content.splitlines()
    if not lines or lines[0] != "[Adblock Plus 2.0]":
        problems.append("첫 줄이 [Adblock Plus 2.0] 이 아닙니다")
    body_start = 0
    for i, ln in enumerate(lines):
        if ln == HEADER_END_MARKER:
            body_start = i + 1
            break
    else:
        problems.append("헤더 종료 마커가 없습니다")

    for no, ln in enumerate(lines[body_start:], start=body_start + 1):
        if not ln.strip():
            continue
        if ln.startswith("!"):
            for tok in ("!#if", "!#else", "!#endif"):
                if tok in ln:
                    problems.append(f"{no}: {tok} 잔존: {ln[:120]}")
            continue
        for tok in SELF_CHECK_FORBIDDEN:
            if tok in ln:
                problems.append(f"{no}: 금지 문법 {tok!r} 잔존: {ln[:160]}")
                break
        else:
            rule, reason = validate_rule(ln)
            if rule is None:
                problems.append(f"{no}: 재검증 실패({reason}): {ln[:160]}")
            elif rule != ln:
                problems.append(f"{no}: 정규화 불일치: {ln[:120]}")
    return problems


# ---------------------------------------------------------------------------
# 변형(variant) 빌드
# ---------------------------------------------------------------------------

VARIANTS = ("main", "ultra")


def build_variant(variant: str, out_path: Path, now: dt.datetime, args, texts: dict[str, str]) -> dict:
    """한 변형(main 또는 ultra)을 빌드하고 통계 dict를 반환한다. 자체검증 실패 시 예외."""
    sources = [s for s in SOURCES if variant == "ultra" or s.variant == "main"]
    stats_list: list[SourceStats] = []
    seen: set[str] = set()
    dupe_total = 0
    rules_by_category: dict[str, list[str]] = {c.key: [] for c in CATEGORIES}

    for src in sources:
        # 같은 소스는 main/ultra 양쪽에서 캐시를 공유한다
        st = SourceStats(key=src.key, name=src.name, category=src.category,
                         license=src.license, url=src.url)
        text = texts[src.key]
        rules = process_source(text, src.parser, st)
        for rule in rules:
            if rule in seen:
                st.duplicates += 1
                dupe_total += 1
                continue
            seen.add(rule)
            st.accepted += 1
            rules_by_category[src.category].append(rule)
        stats_list.append(st)

    # 카테고리별 정렬 (결정적 출력)
    for cat in CATEGORIES:
        rules_by_category[cat.key] = sorted(
            rules_by_category[cat.key], key=lambda r: (kind_rank(r), r)
        )

    total_rules = sum(len(v) for v in rules_by_category.values())
    header = build_header(now, total_rules, variant)
    body = build_body(rules_by_category, variant)
    content = header + "\n" + body

    problems = self_check(content)
    if problems:
        raise RuntimeError(f"[{variant}] self-check 실패 {len(problems)}건: " + "; ".join(problems[:5]))

    changed = True
    if args.check_diff and out_path.exists():
        old = out_path.read_text(encoding="utf-8", errors="replace")
        if normalize_for_compare(old) == normalize_for_compare(content):
            changed = False

    size_bytes = len(content.encode("utf-8"))
    if changed:
        out_path.write_text(content, encoding="utf-8")
        print(f"[{variant}] [write] {out_path} ({size_bytes:,} bytes, {total_rules:,} rules)")
    else:
        print(f"[{variant}] [skip] 규칙 변경 없음 — {out_path} 유지 (기존 파일 그대로)")

    print()
    print("=" * 96)
    print(f"[{variant}] ian-abp-allinone build summary — {now.strftime('%Y-%m-%d %H:%M:%S %Z')}")
    print("=" * 96)
    print(f"{'source':<44}{'rules':>8}{'dupes':>9}{'excluded':>10}{'skipped':>9}")
    print("-" * 98)
    for st in stats_list:
        print(f"{st.name[:43]:<44}{st.accepted:>8,}{st.duplicates:>9,}{st.rejected_total:>10,}{st.skipped_inactive_branch:>9,}")
    print("-" * 98)
    print(f"{'TOTAL':<44}{total_rules:>8,}{dupe_total:>9,}{sum(s.rejected_total for s in stats_list):>10,}"
          f"{sum(s.skipped_inactive_branch for s in stats_list):>9,}")
    print(f"\n[{variant}] 파일 크기: {size_bytes:,} bytes ({size_bytes / 1024 / 1024:.2f} MiB), "
          f"총 {total_rules:,} rules, 바이트 SHA-256: {hashlib.sha256(content.encode()).hexdigest()[:16]}")
    print(f"[{variant}] 자체 검증: 금지 문법 잔존 0건, 전체 규칙 재검증 통과")

    return {
        "variant": variant,
        "output": str(out_path),
        "total_rules": total_rules,
        "size_bytes": size_bytes,
        "sha256": hashlib.sha256(content.encode()).hexdigest(),
        "changed": changed,
        "categories": {c.key: len(rules_by_category[c.key]) for c in CATEGORIES},
        "dupe_total": dupe_total,
        "rejected_total": sum(s.rejected_total for s in stats_list),
        "skipped_total": sum(s.skipped_inactive_branch for s in stats_list),
        "sources": [
            {
                "key": s.key, "name": s.name, "category": s.category,
                "license": s.license, "url": s.url,
                "lines_total": s.lines_total,
                "rules_considered": s.rules_considered,
                "accepted": s.accepted, "duplicates": s.duplicates,
                "skipped_inactive_branch": s.skipped_inactive_branch,
                "rejected": s.rejected, "rejected_total": s.rejected_total,
            }
            for s in stats_list
        ],
    }


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

def main(argv: Iterable[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="ian-abp-allinone ABP 필터 빌드 스크립트")
    ap.add_argument("--check-diff", action="store_true",
                    help="실제 규칙 변경이 있을 때만 출력 파일을 갱신")
    ap.add_argument("--offline", action="store_true",
                    help="네트워크 요청 없이 .cache/upstream 캐시만 사용")
    ap.add_argument("--stats-json", action="store_true",
                    help="통계를 JSON 형식으로 표준출력 끝에 출력")
    ap.add_argument("--output", default=str(OUTPUT_FILE), help="메인 출력 파일 경로")
    ap.add_argument("--ultra-output", default=str(ULTRA_OUTPUT_FILE), help="ultra 출력 파일 경로")
    ap.add_argument("--only", choices=("main", "ultra"), default=None,
                    help="한 변형만 빌드 (기본: main + ultra 둘 다)")
    args = ap.parse_args(list(argv) if argv is not None else None)

    now = dt.datetime.now(KST)
    paths = {"main": Path(args.output), "ultra": Path(args.ultra_output)}
    variants = (args.only,) if args.only else VARIANTS

    # 같은 소스가 두 변형에서 두 번 내려받아지지 않도록, 미리 한 번만 다운로드해 메모리/캐시에 둔다
    texts: dict[str, str] = {}
    try:
        for src in SOURCES:
            cache_path = CACHE_DIR / f"{src.key}.txt"
            if not args.offline:
                print(f"[fetch] {src.name} ...", flush=True)
            texts[src.key] = download(src.url, cache_path, offline=args.offline)
    except Exception as exc:  # noqa: BLE001
        print(f"[error] {exc}", file=sys.stderr)
        return 2

    results = {}
    try:
        for v in variants:
            results[v] = build_variant(v, paths[v], now, args, texts)
    except Exception as exc:  # noqa: BLE001
        print(f"[error] {exc}", file=sys.stderr)
        return 2

    if args.stats_json:
        print("\n[stats-json]")
        print(json.dumps({"generated_at": now.isoformat(), "variants": results},
                         ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
