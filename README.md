# ig-media (메누하 인스타그램 이미지 전용 브랜치)

웹사이트(main)와 분리된 브랜치. 인스타 게시용 이미지의 공개 URL을 만들기 위해 쓴다.
공개 URL: https://raw.githubusercontent.com/Menuhaensemble/menuhaensemble/<커밋SHA>/<경로>

- approved/<게시ID>/ : 요셉 님이 채팅에서 승인한 게시 이미지 (바꾸지 않는다)
- drafts/<주차>/     : 주간 클라우드 작업이 만든 초안 이미지
- template/build.py  : 2026-12 1주차 이미지 생성기 (HTML → 헤드리스 크롬 → JPEG). 디자인 틀 참고용
- template/src/      : 생성기가 쓰는 사진·포스터
