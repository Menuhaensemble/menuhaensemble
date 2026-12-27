/* ───────────────────────────────────────────
   Ensemble Menuha 사이트 데이터 (기존 Google 사이트에서 옮겨 옴)
   - 내용 수정은 이 파일만 고치면 모든 페이지에 반영됩니다.
   ─────────────────────────────────────────── */

/* 연락처 · 링크 */
const SITE = {
  email: "menuha316@gmail.com",
  phoneUS: "+1-917-242-1038", phoneKR: "+82-10-2510-4054",
  youtube: "https://www.youtube.com/channel/UC-rWOedP9SH9u8vAkfe7fnw",
  instagram: "https://www.instagram.com/menuha_ensemble_official/",
  inviteKO: "https://forms.gle/Do57XjFkyp917d9Q7",
  inviteEN: "https://forms.gle/UZfBA3x6kgkgGJvi6",
  officeKR: { ko: "서울 서초구 반포대로4길 9 (2층)", en: "9, Banpodae-ro 4-gil, Seocho-gu, Seoul, 2nd Floor" },
  officeNY: { ko: "108 Warner Ave., Roslyn Heights, NY 11577", en: "108 Warner Ave., Roslyn Heights, NY 11577" },
};

/* 연주자 명단 (전체)
   [파트 그룹, 파트 약어, 한글 이름, 한글 학력, 영문 이름, 영문 학력, 프로필 id(있으면 상세 페이지로 연결)] */
const ROSTER = [
  ["keys","Pf.","이성찬","서울대 BM, MM, DMA","Seongchan Lee","Seoul National University","seongchan-lee"],
  ["keys","Pf.","양지혜","메네스","Ji-Hye Yang","Mannes School of Music","jihye-yang"],
  ["keys","Pf.","이재영","서울대, 모짜르테움","Jaeyoung Lee","Mozarteum University","jaeyoung-lee"],
  ["keys","Pf.","원요한","서울대","Yohan Won","Seoul National University","yohan-won"],
  ["keys","Pf.","김경찬","서울대","Kyung-chan Kim","Seoul National University"],
  ["keys","Pf./Vocal","김지인","동덕여대","Ji-in Kim","Dongduk Women’s University"],
  ["strings","Vn.","진찬희","줄리어드","Chanhee Jin","The Juilliard School","chanhee-jin"],
  ["strings","Vn.","진요셉","서울대, Mannes","Joseph Jin","Seoul National University","joseph-jin"],
  ["strings","Vn.","정혜인","한예종","Hyein Jeong","Korea National University of Arts"],
  ["strings","Vn.","이정은","이화여대","Jeongeun Lee","Ewha Womans University"],
  ["strings","Vn.","조혜서","한양대","Hyeseo Jo","Hanyang University"],
  ["strings","Vn.","안휘윤","이대대학원","Hwiyoon Ahn","Ewha Womans University – Graduate School"],
  ["strings","Vn.","권소원","줄리어드","Sowon Kwon","The Juilliard School"],
  ["strings","Vc.","진은애","줄리어드, 커티스","Eunae Jin","The Juilliard School, Curtis","eunae-jin"],
  ["strings","Vc.","김재은","보스턴음대","Jae-eun Kim","Boston University"],
  ["strings","Vc.","윤진현","경북대, 이대대학원","Jinhyun Yoon","Ewha Womans University – Graduate School","jinhyun-yoon"],
  ["strings","Vc.","이효비","서울대, 베를린","Hyobi Lee","Seoul National University"],
  ["winds","Fl.","김성찬","연대, 모짜르테움, 서울대 DMA","Seongchan Kim","Mozarteum University","seongchan-kim"],
  ["winds","Fl.","최원석","한예종","Wonseok Choi","Korea National University of Arts"],
  ["winds","Cl.","박가온","한예종","Gaon Park","Korea National University of Arts","gaon-park"],
  ["winds","Oboe","이수민","한예종, 슈투트가르트","Sumin Lee","State University of Music and Performing Arts Stuttgart"],
  ["winds","Perc.","김민지","이화여대","Min-ji Kim","Ewha Womans University"],
  ["voice","Ten.","박종현","서울대, 예일대","Jonghyun Park","Yale University","jonghyun-park"],
  ["voice","Sop.","한예린","서울대, Manhattan","Yerin Han","Seoul National University"],
  ["voice","Sop.","강현선","메네스","Hyunseon Kang","Mannes School of Music"],
  ["voice","Sop.","정주희","경희대","Juhui Jeong","Kyung Hee University","juhui-jeong"],
  ["voice","Sop.","송가은","서울대, Mannes","Gaeun Song","Seoul National University, Mannes","gaeun-song"],
  ["voice","Bar.","유선호","서울대, 인디에나","Sunho Yoo","Seoul National University"],
  ["korean","해금","김예인","한예종","Yeiin Kim","Korea National University of Arts"],
  ["korean","가야금","정유리","이화여대","Yuri Jeong","Ewha Womans University"],
  ["comp","Comp.","조지현","동덕여대 대학원 실용음악과","Jihyun Jo","Dongduk Women’s University – Graduate School of Applied Music"],
];
const GROUPS = {
  keys:   { ko: "건반", en: "Keyboard" },
  strings:{ ko: "현악", en: "Strings" },
  winds:  { ko: "관악 · 타악", en: "Winds & Percussion" },
  voice:  { ko: "성악", en: "Voice" },
  korean: { ko: "국악", en: "Korean Traditional" },
  comp:   { ko: "작곡", en: "Composition" },
};
const STAFF = [
  { role: { ko: "대표", en: "Director" }, ko: "진영민 목사", en: "Rev. Young-min Jin" },
  { role: { ko: "지도목사 (미국)", en: "Pastor (USA)" }, ko: "김사무엘 목사", en: "Pastor Samuel Kim" },
  { role: { ko: "기획", en: "Planning" }, ko: "Dong-young Kim", en: "Dong-young Kim" },
  { role: { ko: "매니저 · 대외협력", en: "Manager" }, ko: "Jiyoon Park", en: "Jiyoon Park" },
];

/* 연주자 프로필 (기존 사이트 원문 그대로. 원문이 영어인 분은 영어, 한국어인 분은 한국어)
   blocks: 문단은 문자열, 목록은 {h:"제목", list:[...]}
   pos: 사진이 잘릴 때 보여 줄 위치 (가로% 세로%, 기본 "50% 50%") */
const ARTISTS = {
  "jonghyun-park": { ko: "박종현", en: "Jonghyun Park", part: { ko: "테너", en: "Tenor" }, photo: "img/artists/jonghyun-park.jpg",
    quote: { text: "In what might have been the single most spine-tingly moment of the evening, tenor Jonghyun Park delivered a ravishingly beautiful, note-perfect performance of “Una furtiva lagrima” from Donizetti’s “Elixir of Love.” This is a standard aria, very often done, yet it’s rare to hear it sung with this degree of tonal purity, technical command and aching pathos.", by: "San Francisco Chronicle" },
    blocks: [
      "Korean tenor Jonghyun Park returns to the Met for his second year in the Lindemann Young Artist Development Program, where he will sing the First Prisoner and cover Jaquino in Fidelio and sing the Sergeant in Il Barbiere di Siviglia.",
      "Later in the 2024–25 season, he will sing the roles of the Shepherd and the Sailor in a concert production of Tristan und Isolde with The Philadelphia Orchestra, under the baton of Maestro Yannick Nézet-Séguin.",
      "He made his Met debut last season as the First Guard in the beloved holiday presentation of The Magic Flute then covered the role of Tybalt in Roméo et Juliette.",
      "Recent operatic engagements include Fenton in Falstaff at Opera San José, covering Fenton at Palm Beach Opera, covering Tamino in Die Zauberflöte as part of the Merola Opera Program’s Schwabacher Summer Concert Series, and Nemorino in L’Elisir d’Amore with Yale Opera.",
      "On the concert stage, he has performed as the tenor soloist in Mendelssohn’s Elijah with the New Choral Society, Handel’s Messiah with the Brandford Chamber Orchestra, and Mozart’s Requiem with the Waterbury Symphony.",
      "He was the recipient of the Fritz Wunderlich Award from the 2024 Opera Index Vocal Competition, second place winner of the New England District of the Met’s 2022 Laffont Competition, and third prize winner of the 2021 Premiere Opera Foundation International Vocal Competition, among others.",
      "He is an alumnus of the Merola Opera Program at San Francisco Opera and the Académie du Festival d’Aix-en-Provence and holds degrees in voice from Seoul National University and Yale University.",
    ] },
  "eunae-jin": { ko: "진은애", en: "Eunae Jin", part: { ko: "첼로", en: "Cello" }, photo: "img/artists/eunae-jin.jpg",
    blocks: [
      "Born in Seoul, South Korea, Eunae Jin began playing the cello at age 14. She completed Artist Diploma at Curtis Institute of Music with a full scholarship award under the guidance of Peter Wiley and Gary Hoffman. She is a graduate of the Ewha Womans University (Bachelor of Music ’15) and The Juilliard School (Master of Music ’21) under the tutelage of Il-Hwan Bae and Clara Minhye Kim.",
      "A wholehearted and expressive Cellist, Eunae Jin has appeared internationally as a soloist and chamber musician. She made her Seoul Art Center debut as recital for the Rising Artist in South Korea and also performed with Ewha Symphony Orchestra. She is a prize winner of numerous solo competitions.",
      "Furthermore, she also performed various ensembles and orchestras at Carnegie hall, Morse Hall, Alice Tully hall, Peter Jay sharp Theatre at Lincoln Center, and Kimmel center in New York City and Philadelphia as well as Europe and Asia. As an active chamber musician, she has given many performances with different ensembles, including 2021 music of change at Curtis music institute, which is dedicated to the performance of contemporary music. She was on the Europe tour as a member of Ewha chamber orchestra. She also participated in the chamber project of Berlin Radio Symphony Orchestra and collaborated with London Cello Orchestra as a member of Ewhacelli.",
    ] },
  "joseph-jin": { ko: "진요셉", en: "Joseph Jin", part: { ko: "바이올린", en: "Violin" }, photo: "img/artists/joseph-jin.jpg",
    blocks: [
      "New York City based Korean Violinist, Joseph Jin, has been cooperating with Roslyn Church Choir as a Music Director and Performer since 2022. He is doing his Master's degree in Mannes school of Music with Stefan Jackiw, and he graduated Seoul National University (Bachelor of Music ’19) under tutelage of Younguck Kim.",
      "He lead several orchestras as a concertmaster which were Ministry of National Defense Orchestra, Seoul National University Orchestra, and currently he is leading Mannes Orchestra. In addition, he performed various ensembles and orchestras at Alice Tully Hall, Tishman Auditorium, Scandinavia House, Carnegie Hall, Lincoln Center, Steinway Hall, Seoul Art Center Concert Hall and IBK Hall, Lotte Concert Hall, Sejong Chamber Hall, LG Art Center, Sapporo Concert Hall, and Suntory Hall in the states and Korea as well as Japan. He awarded from numerous solo competitions.",
    ] },
  "jihye-yang": { ko: "양지혜", en: "Jihye Yang", part: { ko: "피아노", en: "Piano" }, photo: "img/artists/jihye-yang.jpg",
    blocks: [
      "Jihye Yang is a South Korean pianist currently based in New York City. She earned her Master of Music degree in Classical Piano from The Mannes School of Music, where she studied with Pavlina Dokovska and Vladimir Valjarevic, and is currently pursuing a second Master of Music degree in Collaborative Piano under the guidance of Cristina Stanescu. She previously received her Bachelor of Music degree from Pusan National University, where she studied with Sora Oh.",
      "As a soloist, chamber musician, and collaborative pianist, Yang has performed at Carnegie Hall, Steinway Hall, Bohemian National Hall, House of the Redeemer, and Scandinavia House. Her performances have taken her throughout the United States and Asia, and she has appeared in numerous concerts presented by the Mannes Sounds Festival.",
      "A prize winner of numerous national piano competitions in South Korea, Yang was selected as a Piano Rising Star at the Busan Maru International Music Festival and has appeared in notable events including the Korea-China Exchange Concert, the Young Artist Chamber Concert of the Busan Philharmonic Youth Orchestra, the Candlelight Film Music Concert curated by the Seocho-gu Cultural Foundation, and the Pyongchang Peace Festival. She also presented her New Artist Debut Recital in South Korea upon the recommendation of the Korea Piano Society and has performed as a soloist with the Jinju Philharmonic Orchestra and the Korea Kyungnam Symphony Orchestra.",
    ] },
  "chanhee-jin": { ko: "진찬희", en: "Chanhee Jin", part: { ko: "바이올린", en: "Violin" }, photo: "img/artists/chanhee-jin.jpg",
    blocks: [
      "Chanhee Jin started learning the violin at the age of three and has demonstrated exceptional musical talent ever since.",
      "He has won multiple Grand Prizes in international competitions and currently serves as the concertmaster of the Juilliard Pre-College Symphony Orchestra, showcasing his leadership and artistry at a young age.",
      { h: "Education & Training", list: ["Juilliard Pre-College, New York (2022–2026)", "Martin Luther School, NY (10th grade)"] },
      { h: "Awards & Achievements", list: [
        "1st Prize, KCO (formerly Baroque) Music Competition",
        "Grand Prize, Yukyoung Foundation National Music Competition",
        "1st Prize, Music Education Newspaper Competition",
        "Gold Prize, Boys Hankook Ilbo Competition",
        "Silver Prize, Seongjeong National Music Competition",
        "Heart-Heart Foundation Scholarship Recipient (2018–2022)",
        "Seoul City Music Gifted Talent Selection (2019–2022)",
        "1st Place & Performance Prize, 2024 Music International Grand Prix (New York)",
        "Grand Prize, 2025 Camerata Artists International Competition (New Jersey)",
        "2025 Juilliard Pre-College Symphony Orchestra Concertmaster",
        "Juilliard Pre-College Full Scholarship Award (2022–2026)",
        "Accepted as a full scholarship recipient to the 2025 ENCORE Chamber Music Institute Summer",
        "Full Scholarship Recipient, 2025 YOLA National Festival (LA Philharmonic), Concertmaster",
        "1st Place Prize & Scholarship Award, 2025 VITAS International Music Competition (New York)",
        "Plays a 1701 Italian violin by G.B. Rogeri with the support of Sooyoung Art Trade",
        "Grand Prix Winner and Audience Favorite Winner at the 2025 Music International Grand Prix; performs with the Orchestra Philharmonic Guayaquil",
        "Juilliard Pre-College Violin Competition Winner (Dec 12, 2025)",
        "Recipient of Full Merit-Based Scholarship for Meadowmount School of Music Summer 2026",
        "Selected for the 2026 Verbier Festival Junior Orchestra (Concertmaster), Switzerland",
      ] },
      { h: "Major Performances", list: [
        "Piano & Violin Recital (2018, 2019 Elim Art Hall, Seoul)",
        "Seoul Music Gifted Concert (2020–21 Yeouido Yeongsan Art Hall)",
        "Juilliard Chamber Music Concert (2022 Rosemary Theater, New York)",
        "Interlochen Invitational Performance (2023 Kaufman Music Center, New York)",
        "Violin Recital (Nov 9, 2023, Merkin Hall, New York)",
        "Violin Recital (Dec 2, 2023, Paul Hall, New York)",
        "Invited Solo Performance at UN Headquarters (Nov 13, 2023, New York)",
        "Violin Recital (Nov 2, 2024, Paul Hall, Juilliard School, New York)",
        "Collaboration with the Orchestra of Camerata New Jersey (March 1, 2025, Kaufman Music Center, New York)",
        "Juilliard Chamber Music Concert (Dec 6, 2025, Morse Hall, New York)",
        "Violin Recital (Jan 10, 2026, Paul Hall, Juilliard School, New York)",
        "Soloist, Juilliard Pre-College Symphony, Peter Jay Sharp Theater, NY (February 28, 2026)",
        "Performed in Masao Kawasaki Studio Recital, Bruno Walter Orchestral Studio (April 11, 2026)",
        "Juilliard Pre-College Chamber Music (May 6, 2026, Alice Tully Hall, Lincoln Center)",
      ] },
    ] },
  "seongchan-lee": { ko: "이성찬", en: "Seongchan Lee", part: { ko: "피아노", en: "Piano" }, photo: "img/artists/seongchan-lee.jpg",
    blocks: [
      { h: "Profile", list: [
        "Changsin University Competition Grand Prize",
        "Music Journal Competition Award",
        "6th Yeoncheon DMZ International Music Festival Rising Star Performance",
        "12th Gyeongsangnam-do Music Festival Piano Collaboration Performance",
        "Jinju City Symphony Orchestra collaboration",
        "Piano Recital (March 19, 2025, Ansan Arts Center)",
        "BA, MM, Seoul National University",
        "D.M.A. (Doctor of Musical Arts), Seoul National University",
      ] },
    ] },
  "seongchan-kim": { ko: "김성찬", en: "Seongchan Kim", part: { ko: "플루트", en: "Flute" }, photo: "img/artists/seongchan-kim.jpg",
    blocks: [
      { h: "학력", list: [
        "서울예술고등학교 및 연세대학교 음악대학 졸업",
        "오스트리아 잘츠부르크 모차르테움 국립음대 석사 및 최고연주자과정 만점 졸업",
        "D.M.A. (Doctor of Musical Arts), Seoul National University",
      ] },
      { h: "수상", list: [
        "동아음악콩쿠르 1위", "이화·경향콩쿠르 1위", "해외파견콩쿠르 1위 및 목관부문 전체대상",
        "부산MBC콩쿠르 2위", "중앙음악콩쿠르 2위", "이탈리아 Treviso 국제콩쿠르 1위",
        "독일 쿨라우 국제콩쿠르 3위", "서울예고를 빛낸 음악인상 수상",
      ] },
      { h: "연주 활동", list: [
        "서울예고 정기연주회 협연, 젊은이의 음악제 연주, 국민일보 신인음악회 연주",
        "금호 영체임버 목관오중주 선발 및 연주, 한국플루트학회 정기연주회 협연",
        "NFA (San Diego, San Antonio, Brisbane, Tokyo, Osaka) 초청 연주회",
        "서울시립교향악단 객원단원, 수원시립교향악단 객원부수석, 인천시립교향악단 객원단원, 충북도립교향악단 객원수석",
        "예술의전당 국제음악제 페스티벌 오케스트라 단원",
        "독일 바이에른 Immling Festival Orchestra 수석 역임",
      ] },
    ] },
  "jinhyun-yoon": { ko: "윤진현", en: "Jinhyun Yoon", part: { ko: "첼로", en: "Cello" }, photo: "img/artists/jinhyun-yoon.jpg", pos: "50% 22%",
    blocks: [
      "첼리스트 윤진현은 경북대학교 예술대학을 장학 입학 및 졸업한 후, 이화여자대학교 음악대학 석사과정을 졸업하며 전문 연주자로서의 기반을 다졌다.",
      "일찍이 유니버셜 음악콩쿠르, 예음클래식 음악콩쿠르 등 다수의 콩쿠르에서 입상하며 실력을 인정받았으며, 글로빌 음악콩쿠르 실내악 부문 최우수상을 수상하는 등 독주뿐만 아니라 실내악 분야에서도 뛰어난 음악적 역량을 발휘했다.",
      "예술의전당에서의 연주를 비롯해 소울 첼로 앙상블 연주, 경산시립교향악단 협연 및 객원 연주, 통영국제음악제 참가 등 오케스트라와 실내악을 넘나들며 다채롭고 활발한 연주 활동을 이어오고 있다.",
      "강희윤, 장하얀을 사사한 그는 독창적인 음색과 깊이 있는 해석을 바탕으로 청중과 소통하고 있다.",
    ] },
  "juhui-jeong": { ko: "정주희", en: "Juhui Jeong", part: { ko: "소프라노", en: "Soprano" }, photo: "img/artists/juhui-jeong.jpg", pos: "50% 20%",
    blocks: [
      "사람을 듣고 삶을 노래하는 소프라노 정주희는 경희대학교 음악대학 성악과 및 동 대학원을 졸업하며 전문 연주자로서의 탄탄한 기반을 다졌다. 재학 시절 4년 연속 실기우수 장학금을 수혜하고, 한예음악콩쿠르 성악 부문 대상을 수상하며 뛰어난 음악적 역량을 인정받았다.",
      "서초유스오케스트라와의 협연을 비롯해 삼익아트홀 재능기부 연주, 강남문화재단 기획 연주 등 다채로운 무대에서 활약해 왔으며, 오페라 <마술피리>, <리골렛토>, <가면무도회> 등 다수의 작품에서 주역으로 출연하여 깊이 있는 해석과 섬세한 표현력으로 관객들과 소통해 왔다.",
      "연주 활동뿐만 아니라 지도자이자 지휘자로서도 넓은 음악적 스펙트럼을 보여주었다. 아리엘 소년소녀 합창단과 86정비대대 군인합창단을 지휘하며 이끈 합창 대회에서 모두 대상을 수상하며 탁월한 리더십과 음악적 깊이를 입증하였다.",
    ] },
  "gaeun-song": { ko: "송가은", en: "Gaeun Song", part: { ko: "소프라노", en: "Soprano" }, photo: "img/artists/gaeun-song.jpg", pos: "50% 30%",
    blocks: [
      "뉴욕에서 활동하는 콜로라투라 소프라노 송가은은 서울대학교를 최우등(Summa Cum Laude)으로 졸업하고, 현재 매네스 음대(Mannes School of Music) 석사 과정에 재학 중이다. Opera Index Competition 등 권위 있는 콩쿠르에서 입상하며 실력을 인정받았다.",
      "카이야 사리아호의 「La passion de Simone」 소프라노 커버, 풀랑크 「카르멜회 수녀들의 대화」의 콩스탕스 수녀 역으로 무대에 섰으며, 헨델 「알치나」의 모르가나 커버를 맡았다. CLA 여름 프로그램에서는 모차르트 「양치기 왕」의 엘리자, 「피가로의 결혼」의 수잔나를 노래했다. 2026년에는 코른골트 「Die stumme Serenade」 미국 초연에서 루이즈 역을 맡았다.",
      "서울대학교에서 제니퍼 라모어, 정호정을, 매네스 음대에서 아서 레비, 조슈아 그린을 사사하고 있다.",
    ] },
  "gaon-park": { ko: "박가온", en: "Gaon Park", part: { ko: "클라리넷", en: "Clarinet" }, photo: "img/artists/gaon-park.jpg",
    blocks: [
      "섬세하고 따뜻한 음색을 바탕으로 진정성 있는 연주를 추구하는 클라리네티스트 박가온은 예원학교와 서울예술고등학교, 한국예술종합학교를 졸업하며 음악적 토대를 다졌다.",
      "어린 시절부터 이용근을 사사하며 탄탄한 기본기와 연주의 방향성을 익혔고, 이후 한국예술종합학교에서 채재일, 정은원을 사사하며 음악에 대한 깊이 있는 이해와 해석의 폭을 넓혀왔다.",
      "음악춘추콩쿠르, 음악교육신문사콩쿠르, 음악저널콩쿠르 등 다수의 콩쿠르에서 1위를 수상하였으며, 서울아트콩쿠르 목관부문 전체대상, 김포필하모닉오케스트라콩쿠르 관악부문 전체대상, 리움챔버오케스트라콩쿠르 관악부문 전체대상을 수상하였다.",
      "2016년 금호영재독주회 연주자로 선정되어 독주회를 개최하였으며, 2025년 SAC International Music Festival Orchestra 단원으로 참여하였다. 이후 수원시립교향악단, 인천시립교향악단, 과천시립교향악단 등 다수의 오케스트라에서 객원 단원으로 연주하며 다양한 무대에서 꾸준히 활동을 이어오고 있다.",
      "작품이 지닌 흐름과 색채를 자연스럽게 풀어내는 연주를 지향하며, 음악 안에서 청중과 함께 호흡하는 순간을 무엇보다 소중히 여긴다.",
    ] },
  "jaeyoung-lee": { ko: "이재영", en: "Jaeyoung Lee", part: { ko: "피아노", en: "Piano" }, photo: "img/artists/jaeyoung-lee.jpg",
    blocks: [
      "제72회 프라하 봄 국제 음악 콩쿠르 준우승으로 국제 무대에 존재감을 알린 피아니스트 이재영은 성정음악콩쿠르 전체 대상과 수리음악콩쿠르 전체 대상을 비롯해 이화경향음악콩쿠르, 아시아 피아노 오픈 컴피티션, 음연콩쿠르, 리옹 국제 피아노 콩쿠르, 두바이 클래식 피아노 국제 콩쿠르, 비엔나 다뉴브 국제 피아노 콩쿠르 등 유수의 국내, 국제 콩쿠르에서 수상하였다.",
      "서울예술고등학교를 최우수로 졸업한 후 서울대학교 음악대학을 전체 수석 입학 및 4년 전액 장학생으로 졸업했다. 이후 오스트리아 잘츠부르크 모차르테움 국립음악원에서 석사(Master) 및 전문연주자과정(Postgraduate)을, 독일 에센 폴크방 국립음대에서 최고연주자과정(Konzertexamen) 학위를 취득했다.",
      "폴란드 신포니아 바르소비아, 프라하 국립 오케스트라, 아르메니아 국립 오케스트라, 수원시립교향악단, 경기필하모닉오케스트라, 강남심포니오케스트라, 프라임필하모닉오케스트라, 뉴코리아필하모닉오케스트라 등 국내외 저명 오케스트라와 꾸준히 협연 무대를 가졌다.",
      "또한 프라하 루돌피눔, 빈 무지크페라인 브람스홀, 불가리아 소피아 홀, 루마니아 아테네움, 독일 도르트문트 오케스터첸트룸(Orchesterzentrum)을 비롯해 예술의전당 콘서트홀, 롯데콘서트홀, 세종문화회관 대극장, 금호아트홀, 수원SK아트리움, 경기아트센터, 여수 예울마루 대극장 등 국내외 주요 무대에서 연주, 협연하였다.",
    ] },
  "yohan-won": { ko: "원요한", en: "Yohan Won", part: { ko: "피아노 · 작곡", en: "Piano · Composer" }, photo: "img/artists/yohan-won.jpg", pos: "24% 40%",
    blocks: [
      "작곡가/피아니스트 원요한은 넓은 음악 스펙트럼으로 독보적인 커리어를 쌓고 있는 음악가이다. 서울예고 피아노과와 서울대 기악과를 우등으로 졸업하고, 한국예술종합학교 오케스트라지휘과 대학원을 졸업한 그는 서울 청소년 실내악 콩쿠르(서울예고 실내악 콩쿠르)에서 대상, 큐슈바흐국제콩쿠르에서 1위를 수상했다. 서울대 재학시절 수차례 성적전액장학생으로 선발 되었고, 서울예고 교류음악회와 서울대 화요음악회의 연주자로 선정되었다.",
      "2015년 제주국제컨벤션센터에서 개최된 UN모의회의에서의 초청연주를 비롯하여 별다방도서관콘서트, YAMAHA CONCERT SALON 등 다양한 무대에서 연주하는 한편 뮤지컬 <알라딘>, <위키드(내한 투어, 라이센스)>, <물랑루즈!>, <라이언킹 : 인터네셔널 투어>, <디어에반핸슨>, <라스트파이브이어스>, <매디슨카운티의 다리>, <쓰릴미>, <구텐버그>, <젠틀맨스 가이드 : 사랑과 살인편>, <Let’s play! 앤서니 브라운>, <오시에 오시게>, <샤이닝> 등 다양한 작품에서 활약했다.",
      "뮤지컬 <그해여름>과 뮤지컬 <피요피요>에 작곡가로 참여하고, 화천비목콩쿨 작곡부문에 입상하기도 한 그는 현재 클래식 무대를 비롯한 뮤지컬, 콘서트 등 다양한 분야의 음악감독 및 작편곡가/연주자로 활약하고 있고, W필하모닉오케스트라와 EMO의 지휘자로 일하고 있으며, 최근 피아노 연주앨범 <섬의 기록> 발매를 통한 자작곡 연주 활동을 겸하고 있다.",
    ] },
};
/* 연주자 페이지에서 보여 줄 순서 */
const ARTIST_ORDER = ["jonghyun-park","eunae-jin","joseph-jin","jihye-yang","chanhee-jin","seongchan-lee","seongchan-kim","gaon-park","jaeyoung-lee","yohan-won","jinhyun-yoon","juhui-jeong","gaeun-song"];

/* 2026 사역 일정 (기존 사이트 원문). [날짜, 요일, 영문 이름, 지역 kr|us, 종료일(없으면 ""), 자세히 링크(없으면 ""), 한글 이름(한국 사역: 크게 표시, 영문은 작게)] */
const SCHEDULE = [
  ["2026-05-06","Wed","Unification Prayer Meeting & Concert","kr","","","통일기도회 및 음악회"],
  ["2026-05-11","Mon","Heungwang Church, Seoul","kr","","","서울 흥왕교회"],
  ["2026-05-15","Fri","Praise Presbyterian Church, New Jersey","us"],
  ["2026-05-18","Mon","Good Neighbor Church, Incheon","kr","","","인천 좋은이웃교회"],
  ["2026-06-01","Mon","ECA Missionary Retreat Invitation Concert, New Seongnam Church","kr","","","ECA 선교사 수련회 초청 음악회 · 새성남교회"],
  ["2026-06-06","Sat","Donghae Mureung Health Forest Concert (2-Day / 1-Night Trip)","kr","2026-06-07","","동해 무릉건강숲 음악회 (1박 2일)"],
  ["2026-06-20","Sat","Yanggu Central Church","kr","","","양구중앙교회"],
  ["2026-06-21","Sun","Sarang Church of Albany, New York","us"],
  ["2026-06-23","Tue","Unification Mission Seminar Concert, Donghae Mureung Health Center","kr","","","통일선교 세미나 음악회 · 동해 무릉건강센터"],
  ["2026-06-24","Wed","Seoul Jeil Church","kr","","","서울제일교회"],
  ["2026-06-28","Sun","Gaonbit Church, Siheung","kr","2026-06-29","","시흥 가온빛교회"],
  ["2026-07-13","Mon","Saemmul Mission Church, Seoul","kr","","","서울 샘물선교교회"],
  ["2026-07-20","Mon","Joochanyang Church, Seoul","kr","","","서울 주찬양교회"],
  ["2026-08-03","Mon","Dongbu First Church, Seoul","kr","","","서울 동부제일교회"],
  ["2026-08-09","Sun","Grace Church (Eunhye Church)","kr","","","은혜교회"],
  ["2026-08-23","Sun","Hwaryeong Jeil Church","kr","","","화령제일교회"],
  ["2026-10-04","Sun","Saemmul Mission Church, Seoul","kr","","","서울 샘물선교교회"],
  ["2026-10-09","Fri","Tongil Observatory Church","kr","","","통일전망대교회"],
  ["2026-10-17","Sat","Hwajeon Church, Taebaek (2-Day / 1-Night Trip)","kr","2026-10-18","","태백 화전교회 (1박 2일)"],
  ["2026-10-25","Sun","Heungwang Church, Guro, Seoul","kr","","","서울 구로 흥왕교회"],
  ["2026-11-01","Sun","Hanaro Church, Seoul","kr","","","서울 하나로교회"],
  ["2026-11-08","Sun","Dongmyung Holiness Church, Daejeon","kr","","","대전 동명성결교회"],
  ["2026-11-15","Sun","Jeil Hanju Church, Seoul","kr","","","서울 제일한주교회"],
  ["2026-12-06","Sun","New Gate Church of New York","us"],
  ["2026-12-12","Sat","Choongshin Church of New York","us"],
  ["2026-12-13","Sun","Healing Concert, Seoul Seongil Church","kr","","","메누하 초청 힐링음악회 (서울성일교회)"],
  ["2026-12-17","Thu","2026 Jubilee Unification Concert, SaRang Church Art Chapel","kr","","","2026 쥬빌리 통일 콘서트 (사랑의교회 사랑아트채플)"],
  ["2026-12-20","Sun","Roslyn Church of New York — 5th Roslyn Christmas Concert","us","","christmas2026/"],
  ["2026-12-25","Fri","Christmas Concert, Ttareuneun Church, Yongin","kr","","","메누하 초청 크리스마스 콘서트 (용인 따르는교회)"],
  ["2027-01-10","Sun","Unification Concert, Incheon Hanara Grace Church","kr","","","메누하 초청 통일음악회 (인천한나라은혜교회)"],
];

/* 영상 (YouTube 영상 ID) */
const VIDEOS = ["_7MAnz1qug0","jTmlsZ1ny3g","WHvU96SVR7Y","XRIlKeS2PFw","NxqfeM42ZC4","8Iw2q0fDM4k","5qZ70qw25LM"];  // 2026 MENUHA INTRO · 소개 · 주와 같이 길가는 것 · 올바니 사랑의교회 · 2026 열린음악회 · 파파게노 · 헨델 메시아

/* 후원 방법. 값을 채우면 버튼이 바로 켜집니다 (비어 있으면 '준비 중'으로 보임)
   한국
   - toss:     토스 송금 링크          예) "https://toss.me/menuha"
   - kakaopay: 카카오페이 송금 링크     예) "https://qr.kakaopay.com/xxxxxxxx"
   - bank:     "은행 계좌번호 예금주"  → '계좌 복사' 버튼
   미국
   - card:   Apple Pay · Google Pay · 카드 결제 링크 (Donorbox / Stripe / PayPal 후원 페이지)
   - venmo:  Venmo 아이디 (@ 빼고)    예) "Menuha-Ensemble" → venmo.com/u/아이디 로 앱이 열림
   - zelle:  Zelle 에 등록된 이메일 또는 전화번호 → '복사' 버튼
   - paypal: PayPal.me 링크           예) "https://paypal.me/menuha" */
const GIVE = {
  kr: { toss: "", kakaopay: "", bank: "" },
  us: { card: "", venmo: "", zelle: "", paypal: "" },
};
