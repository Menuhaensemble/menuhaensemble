# MENUHA 영상 표준 디자인 — "시네마틱 레거시"

대표 지시(2026-12-07): **이 디자인을 항상 저장해 놓고 참고해서 영상 제작할 것.**
기준작: 2026.12.6 뉴게이트교회 성탄 음악회 · 시안B 60초 트레일러 (인스타 업로드본 v2)
참고: 제5회 뉴욕대한민국음악제 시네마틱 티저

예시 화면: `reference/frame_caption.jpg`, `reference/frame_ending.jpg`, `reference/cover_example.jpg`
인스타 안전영역 검수 예: `reference/instagram_safezone_check.jpg`

## 1. 화면 구조 (1080×1920, 9:16)
| 영역 | y 범위 | 내용 |
|---|---|---|
| 상단 검은 띠 | 0–330 | 2줄 라벨 (아래) |
| 영상 | 330–1440 (높이 1110) | 원본 중앙에서 40px 위로 맞춰 자름 |
| 하단 검은 띠 | 1440–1920 | 한/영 자막 |

- **상단 라벨** (인스타 상단 UI 아래로 내림)
  - y=258 `MENUHA ENSEMBLE` — Cormorant Garamond 500, 34px, 자간 10, (226,220,208)
  - y=300 `DEC 6, 2026 · 장소` — Cormorant Garamond 500, 25px, 자간 4, 골드 (200,170,112)
- **하단 자막**
  - y=1505 한글 — Noto Serif KR Light 40px, 아이보리 (242,237,227), 자간 3~6
  - y=1568 영어 — Cormorant Garamond Italic 36px, 골드 (196,164,106)
  - **최대 폭 690px** (넘으면 글자 크기 자동 축소) → 오른쪽 좋아요/공유 버튼 피함
  - 페이드 인/아웃 0.9초
- **엔딩 카드**: 검은 반투명(235) 위에 `Merry Christmas`(Cormorant Italic 120, 골드) → 감사 한 줄 → 골드 짧은 선 → 연주자 크레딧(역할 골드 대문자 / 이름 아이보리) → MENUHA ENSEMBLE

## 2. 인스타 안전영역 (실제 폰 화면 기준, 반드시 검수)
폰은 9:16보다 길어서 인스타가 영상을 약 5% 키우고 좌우를 잘라냄.
- 상단 약 230px: 시계·"Reels" 헤더 → 글자 금지
- 하단 약 400px(y>1600): 계정명·캡션 → 글자 금지
- 오른쪽 x>850, y 1100–1760: 버튼 → 글자 금지
- 렌더 후 `reference/instagram_safezone_check.jpg` 같은 시뮬레이션으로 확인하고 보낼 것

## 3. 색감 (따뜻하게, 파랑·보라 제거)
- 일반 조명: `colortemperature=4300:mix=0.8` + colorbalance로 청색 −0.08, 녹색 +0.05, 채도 0.85
- 파란 무대 조명: `colortemperature=3300~3600:mix=1`, 청색 −0.16~−0.20, 채도 0.78~0.8, 감마 1.10
- **피부가 초록빛이면 gm(중간톤 녹색)을 0 이하로** (O mio 교훈)
- 공통: 대비 1.07, RGB 커브(청색 하이라이트 0.92), 비네팅 PI/4.5, 블룸(블러 스크린 20%, **반드시 RGB(gbrp)에서 합성** — YUV에서 하면 분홍색으로 틀어짐), 필름 그레인 5
- 정확한 값: `tools/cinelib.py`의 M / A / B / BO / COMMON

## 4. 편집 문법
- 전환: 디졸브(fade) 0.6~1.2초, 곡·장면이 바뀔 때는 블랙 페이드 1.2~1.8초로 숨 고르기
- 오디오: 장면 사이 acrossfade(qsin), 최종 −14 LUFS / TP −1.5
- 트레일러형(60초): 한 곡의 오디오를 깔고 다른 연주자 장면은 0.75배 슬로모션 몽타주 → 클라이맥스는 실제 싱크 영상(와이드/클로즈 교차) → 박수 + 크레딧 엔딩
- 자막은 이야기 흐름 4~6개만. 연주가 감정을 끌고 가는 구간은 자막 비우기
- **금지**: "소름 주의" 같은 억지 스티커/과장 문구 (대표 피드백 12/7)

## 5. 제작 도구
- `tools/cinelib.py` — 공통 레이아웃·자막·색보정·블룸·엔딩 (여기 값을 바꾸면 전 영상 반영)
- `tools/cine_trailer.py` — 60초 트레일러 예시 (샷 목록 SH, 자막 CAPS만 바꾸면 재사용)
- `tools/cine3.py` — 사용자 컷 전체 버전 예시 (구간 재배열 + 전환)
- `fonts/` — Cormorant Garamond, Noto Serif KR (OFL)
- 실행: `python3 -I tools/cine_trailer.py 0.5`(미리보기) → 승인 후 `1`(1080)
- 4K 원본은 구간별로 먼저 잘라 중간 파일을 만든 뒤 합칠 것 (한 번에 처리하면 메모리 부족)
- 업로드용: `-crf 22 -maxrate 6M` (약 30MB/60초)

## 6. 진행 순서 (대표 요청)
기획 → 미리보기(저해상도) → 자체 검수(프레임 시트 + 안전영역 시뮬레이션) → 보여주기 → 승인 → 1080 렌더 → 업로드

## 7. 브랜드 로고 — **새 로고 = 인스타 로고 (쉼표 + Menuha)** (대표 확인 2026-12-07)
- 심볼: 쉼표 마크 (웹사이트 `layout.js`의 `#mark`와 같은 모양), 색 dawn **#8F7350** (어두운 배경에선 #CBB594)
- 워드마크: `Menuha` — Instrument Serif (웹사이트 serif와 동일), 색 ink 네이비 **#18193A** (어두운 배경에선 아이보리)
- 브랜드 색 (style.css): paper #F8F7F4 · paper-2 #EFEDE8 · ink #18193A · ink-2 #2A2C5A · dawn #8F7350 · dawn-2 #CBB594 · mute #6A6A80
- 고해상도 재현: `tools/brand.py`의 `comma()` / `wordmark()`
- 유튜브 배너: `reference/youtube_banner_E_newlogo.jpg`(아이보리, 추천), `reference/youtube_banner_F_newlogo.jpg`(네이비) — 만드는 코드 `tools/ytbanner_newlogo.py`
- 유튜브 배너 규격 2560×1440, 모바일에 보이는 영역은 가운데 1546×423 → 글자·로고는 반드시 이 안에
- (구) 틸 박스 로고 ENSEMBLE MENUHA #057273는 예전 로고 — 새 작업에는 쓰지 않음 (`tools/ytbanner.py`, `reference/youtube_banner_C/D.jpg`는 기록용)

## 8. 유튜브 썸네일 (1280×720) — 새 로고 스타일
- 배경: 영상 속 장면(가장 좋은 프레임) + 따뜻한 색보정, 왼쪽→오른쪽 네이비(#18193A) 그라데이션
- 왼쪽 위: 쉼표 마크(#CBB594) + `Menuha`(Instrument Serif, 아이보리)
- 장소 라벨: `NEW YORK` / `KOREA` / `ENSEMBLE MENUHA` — 골드 #CBB594, 자간 넓게, 아래 짧은 골드 선
- 제목: 한글은 Noto Serif KR 600, 영어는 Instrument Serif — 아이보리, 1~2줄, 크게
- 부제: 연주자/작곡가 — Instrument Serif Italic, 골드
- 통일감 = 같은 틀·색·글꼴 / 특색 = 각 영상의 실제 장면과 제목
- 코드: `tools/youtube_thumbs.py` (목록 V에 영상 id·프레임 번호·제목·부제·장소만 추가), 예시: `reference/youtube_thumbnails_sheet.jpg`

## 9. 유튜브 썸네일 — 확정 (2026-12-07, C2 에디토리얼)
대표 확정: "이 느낌으로 가자". 생성기 `tools/youtube_thumbs_v3.py C2` (+ `skyline.py`, `subject.py`, `models/yunet.onnx`).
- 공연 사진을 화면 전체에 깔고, 주 연주자 얼굴을 가운데(x 640, y 235)에 둔다. YuNet으로 얼굴을 찾고, 잘못 잡으면 `FOCUS`에 손으로 위치를 적는다. 최대 2.4배까지 확대.
- 색감 Y2: 노란기를 빼고 밝고 깨끗하게(6200K, 채도 1.14, 그레인 약하게).
- 큰 영문 제목은 Anton 굵은 대문자(크림 #FBF7EE), 최대 2줄. 그 아래 한글 곡명은 Noto Serif KR 600, 연주자 이름은 작은 산세리프.
- 왼쪽 위 도시 태그: 미국은 주황 #E4572E 'NEW YORK', 한국은 블루 'SEOUL', 미정은 네이비 'NEW YORK · SEOUL'. 오른쪽 위에는 크림 쉼표 로고.
- 오른쪽 아래 라인 드로잉: 뉴욕(자유의 여신상·브루클린 브리지·엠파이어 스테이트), 서울(성문·남산타워·한옥). 별과 전구는 주황.
- 유튜브 재생시간 표시가 오른쪽 아래를 덮으므로 그림은 그 위(base y 646)에 둔다. 검수할 때 재생시간 표시를 얹어 보고 확인한다.
- 원본에 가사 자막이 박혀 있으면 확대해서 화면 밖으로 밀어낸다(예: 10번).
- 고르지 않은 것: 네이비+골드+명조('올드'), 굵은 고딕+알약 라벨('없어 보임'), A 포스터 분할형과 AB2 융합형(사진과 정보가 따로 노는 느낌).
