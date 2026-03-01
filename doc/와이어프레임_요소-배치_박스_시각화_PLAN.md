╭──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╮
│ Plan to implement                                                                                                    │
│                                                                                                                      │
│ 와이어프레임 요소 배치 박스 시각화 플랜                                                                              │
│                                                                                                                      │
│ 컨텍스트                                                                                                             │
│                                                                                                                      │
│ 문제                                                                                                                 │
│                                                                                                                      │
│ 현재 와이어프레임 뷰는 슬라이드당 title + contentSummary 텍스트만 카드 형식으로 표시.                                │
│ 사용자가 요구: "박스, 박스, 쳐서 제 위치에 플레이싱" — 각 텍스트 블럭의 구조·위계·역할을                             │
│ 시각적 와이어프레임 박스(keyword chip, title, body, diagram, highlight, caption)로 표현해야 함.                      │
│                                                                                                                      │
│ 현재 구조 파악                                                                                                       │
│                                                                                                                      │
│ - LayoutCard.tsx: PptThumb/ProposalThumb → PptContent/ProposalContent 컴포넌트로 스케일된 레이아웃 렌더링            │
│   - props: layoutType, title, body (contentSummary) 만 받음                                                          │
│ - WireframeClient.tsx: SlideData.contentTop.heading + .body 를 LayoutCard에 전달                                     │
│ - wireframe-phase.ts: AI JSON 출력 → {slideNumber, layoutType, impact8Phase, contentType, title, contentSummary,     │
│ winThemeKey}                                                                                                         │
│ - slides.elements 컬럼: DB에 jsonb 타입으로 존재하지만 현재 한 번도 입력하지 않음                                    │
│                                                                                                                      │
│ ---                                                                                                                  │
│ 구현 계획                                                                                                            │
│                                                                                                                      │
│ 신규 요소 타입 정의                                                                                                  │
│                                                                                                                      │
│ // src/types/wireframe.ts (신규)                                                                                     │
│ export type WireframeElementType = 'keyword' | 'text' | 'diagram'                                                    │
│ export type WireframeElementRole = 'label' | 'title' | 'body' | 'data' | 'highlight' | 'caption'                     │
│                                                                                                                      │
│ export interface WireframeElement {                                                                                  │
│   type:    WireframeElementType                                                                                      │
│   role:    WireframeElementRole                                                                                      │
│   content: string | string[]   // string[] = keyword chip 배열, string = 나머지                                      │
│ }                                                                                                                    │
│                                                                                                                      │
│ AI 출력 JSON 확장                                                                                                    │
│                                                                                                                      │
│ 각 Phase 프롬프트 응답 형식에 elements 필드 추가:                                                                    │
│                                                                                                                      │
│ {                                                                                                                    │
│   "slideNumber": 3,                                                                                                  │
│   "layoutType": "two-column",                                                                                        │
│   "impact8Phase": "action",                                                                                          │
│   "contentType": "implementation",                                                                                   │
│   "title": "IoT 센서 200개로 0.3초 내 이상감지 구현",                                                                │
│   "contentSummary": "[C] ...\n[E] ...\n[I] ...",                                                                     │
│   "winThemeKey": null,                                                                                               │
│   "elements": [                                                                                                      │
│     {"type":"keyword","role":"label","content":["IoT","실시간감지","AI영상분석"]},                                   │
│     {"type":"text","role":"title","content":"IoT 센서 200개로 0.3초 내 이상감지 구현"},                              │
│     {"type":"text","role":"body","content":"[C] 현장 0.3초 내 이상감지\n[E] 센서 200개+AI카메라 기존 15분→3.5분      │
│ 응답\n[I] 산업재해 대응비용 ₩8.5억 절감"},                                                                           │
│     {"type":"diagram","role":"data","content":"감지→알림→대응 3단계 플로우"},                                        │
│     {"type":"text","role":"highlight","content":"응답시간 75% 단축"},                                                │
│     {"type":"text","role":"caption","content":"출처: 산업안전보건공단 2023"}                                         │
│   ]                                                                                                                  │
│ }                                                                                                                    │
│                                                                                                                      │
│ 규칙 (프롬프트에 추가):                                                                                              │
│ - elements는 배열, 순서 = 슬라이드 내 위→아래 배치 순서                                                              │
│ - keyword/label 는 최대 4개 키워드 (생략 가능)                                                                       │
│ - diagram/data 는 다이어그램/차트가 있을 때만 (생략 가능)                                                            │
│ - text/highlight 는 핵심 수치/문구 1줄 강조 (생략 가능)                                                              │
│ - text/caption 는 출처/각주가 있을 때만 (생략 가능)                                                                  │
│ - text/title 과 text/body 는 항상 포함 (필수)                                                                        │
│                                                                                                                      │
│ ---                                                                                                                  │
│ 수정 파일 목록                                                                                                       │
│                                                                                                                      │
│ Step 1: src/types/wireframe.ts — 신규 생성                                                                           │
│                                                                                                                      │
│ - WireframeElement 인터페이스 정의 (위 참조)                                                                         │
│                                                                                                                      │
│ Step 2: src/lib/ai/prompts/wireframe-phase.ts                                                                        │
│                                                                                                                      │
│ - 상수 ELEMENTS_INSTRUCTION 추가 (element 규칙 설명)                                                                 │
│ - 16개 Phase 프롬프트 응답 형식에 "elements": [...] 필드 추가                                                        │
│ - 구체적 수정: 각 Phase의 마지막 응답 형식 예시 JSON에 elements 포함                                                 │
│                                                                                                                      │
│ // 추가할 상수                                                                                                       │
│ export const ELEMENTS_INSTRUCTION = `                                                                                │
│ ## elements 필드 규칙 (슬라이드 요소 배치)                                                                           │
│ 각 슬라이드의 "elements" 배열에 텍스트 요소를 위→아래 배치 순으로 나열하세요.                                        │
│                                                                                                                      │
│ 필수 요소:                                                                                                           │
│   {"type":"text","role":"title","content":"슬라이드 제목 (title 필드와 동일)"}                                       │
│   {"type":"text","role":"body","content":"[C] 주장\\n[E] 근거\\n[I] 효과"}                                           │
│                                                                                                                      │
│ 선택 요소 (해당할 때만):                                                                                             │
│   {"type":"keyword","role":"label","content":["키워드1","키워드2","키워드3"]}  ← 키워드 최대 4개                     │
│   {"type":"diagram","role":"data","content":"다이어그램/차트 설명 1줄"}                                              │
│   {"type":"text","role":"highlight","content":"핵심 수치·문구 1줄"}                                                  │
│   {"type":"text","role":"caption","content":"출처·각주"}                                                             │
│ `                                                                                                                    │
│                                                                                                                      │
│ Step 3: src/app/api/ai/wireframe/route.ts                                                                            │
│                                                                                                                      │
│ - SlideRow 타입에 elements?: WireframeElement[] 추가                                                                 │
│ - DB insert 구문에 elements: row.elements ?? null 추가                                                               │
│                                                                                                                      │
│ 현재 코드 (route.ts 약 100번대 라인 DB insert):                                                                      │
│ // 현재: elements 필드 없음                                                                                          │
│ await db.insert(slides).values(allSlides.map(row => ({                                                               │
│   ...                                                                                                                │
│   contentTop: { heading: row.title, body: row.contentSummary },                                                      │
│   ...                                                                                                                │
│ })))                                                                                                                 │
│                                                                                                                      │
│ // 수정 후:                                                                                                          │
│ await db.insert(slides).values(allSlides.map(row => ({                                                               │
│   ...                                                                                                                │
│   contentTop: { heading: row.title, body: row.contentSummary },                                                      │
│   elements: row.elements ?? null,                                                                                    │
│   ...                                                                                                                │
│ })))                                                                                                                 │
│                                                                                                                      │
│ Step 4: src/components/wireframe/LayoutCard.tsx — 핵심 수정                                                          │
│                                                                                                                      │
│ 추가할 컴포넌트 ElementsWireframeView:                                                                               │
│ ┌──────────────────────────────────┐                                                                                 │
│ │ [keyword] [keyword] [keyword]    │  ← keyword chip row (선택)                                                      │
│ ├╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌┤                                                                                   │
│ │ ┌ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ┐  │                                                                                   │
│ │   Title Box (bold, dashed)       │  ← text/title: 2px dashed #1A1C2A                                               │
│ │ └ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ┘  │                                                                                   │
│ │ ╔═══════════════════════════════╗ │                                                                                │
│ │ ║ Body 텍스트 영역 (flex:1)     ║ │  ← text/body: 1px dashed #D6E4F0                                               │
│ │ ║ [C] 주장...                  ║ │                                                                                 │
│ │ ║ [E] 근거...                  ║ │                                                                                 │
│ │ ╚═══════════════════════════════╝ │                                                                                │
│ │ ▨▨▨▨▨▨ 다이어그램 ▨▨▨▨▨▨▨▨▨▨▨  │  ← diagram: 사선 해치 배경 + 이탤릭                                               │
│ │ ┣━━ 핵심 수치 강조 문구          │  ← highlight: 왼쪽 4px 파란 선 + 배경                                           │
│ │ ─────────────────────────────── │                                                                                  │
│ │ 출처: ...                       │  ← caption: 9px 회색, dashed border-top                                          │
│ └──────────────────────────────────┘                                                                                 │
│                                                                                                                      │
│ 스타일 상세:                                                                                                         │
│                                                                                                                      │
│ ┌────────────────┬─────────────────────────────────────────────────────┬─────────────────────┬────────────────────┐  │
│ │      요소      │                        배경                         │       테두리        │       텍스트       │  │
│ ├────────────────┼─────────────────────────────────────────────────────┼─────────────────────┼────────────────────┤  │
│ │ keyword/label  │ #EFF6FF                                             │ 1px solid #BFDBFE   │ #1D4ED8, 9px,      │  │
│ │                │                                                     │                     │ rounded-full       │  │
│ ├────────────────┼─────────────────────────────────────────────────────┼─────────────────────┼────────────────────┤  │
│ │ text/title     │ 없음                                                │ 2px dashed #1A1C2A  │ bold, 10px         │  │
│ ├────────────────┼─────────────────────────────────────────────────────┼─────────────────────┼────────────────────┤  │
│ │ text/body      │ #FAFBFF                                             │ 1px dashed #D6E4F0  │ 9px, #4B5563,      │  │
│ │                │                                                     │                     │ flex:1             │  │
│ ├────────────────┼─────────────────────────────────────────────────────┼─────────────────────┼────────────────────┤  │
│ │ diagram/data   │ repeating-linear-gradient(45deg, #EEF3FA 0px,       │ 1px dashed #93C5FD  │ 이탤릭, #6B7280    │  │
│ │                │ #EEF3FA 3px, #fff 3px, #fff 8px)                    │                     │                    │  │
│ ├────────────────┼─────────────────────────────────────────────────────┼─────────────────────┼────────────────────┤  │
│ │ text/highlight │ #FFFBEB                                             │ left: 3px solid     │ bold, #92400E      │  │
│ │                │                                                     │ #1A58FF             │                    │  │
│ ├────────────────┼─────────────────────────────────────────────────────┼─────────────────────┼────────────────────┤  │
│ │ text/caption   │ 없음                                                │ border-top: 1px     │ 8px, #9CA3AF       │  │
│ │                │                                                     │ dashed #E5E7EB      │                    │  │
│ └────────────────┴─────────────────────────────────────────────────────┴─────────────────────┴────────────────────┘  │
│                                                                                                                      │
│ LayoutCard 수정:                                                                                                     │
│ // 현재: elements prop 없음, PptThumb/ProposalThumb만 렌더링                                                         │
│ // 수정: elements 있으면 ElementsWireframeView, 없으면 기존 Thumb 유지 (폴백)                                        │
│                                                                                                                      │
│ interface LayoutCardProps {                                                                                          │
│   ...                                                                                                                │
│   elements?: WireframeElement[] | null  // 신규                                                                      │
│ }                                                                                                                    │
│                                                                                                                      │
│ // 렌더링:                                                                                                           │
│ {elements && elements.length > 0                                                                                     │
│   ? <ElementsWireframeView elements={elements} outputTarget={outputTarget} />                                        │
│   : isProposal                                                                                                       │
│     ? <ProposalThumb layoutType={layoutType} title={title} body={contentSummary} />                                  │
│     : <PptThumb layoutType={layoutType} title={title} body={contentSummary} />                                       │
│ }                                                                                                                    │
│                                                                                                                      │
│ Step 5: src/app/(app)/projects/[id]/wireframe/WireframeClient.tsx                                                    │
│                                                                                                                      │
│ - SlideData 인터페이스에 elements?: unknown 추가                                                                     │
│ - page.tsx에서 slides.elements를 SlideData에 포함하도록 수정                                                         │
│ - LayoutCard에 elements={slide.elements as WireframeElement[]} 전달                                                  │
│                                                                                                                      │
│ ---                                                                                                                  │
│ 핵심 파일 경로                                                                                                       │
│                                                                                                                      │
│ ┌───────────────────────────────────────────────────────────┬─────────────┬───────────────────────────────────────┐  │
│ │                           파일                            │  변경 유형  │               주요 내용               │  │
│ ├───────────────────────────────────────────────────────────┼─────────────┼───────────────────────────────────────┤  │
│ │ src/types/wireframe.ts                                    │ 신규        │ WireframeElement 타입                 │  │
│ ├───────────────────────────────────────────────────────────┼─────────────┼───────────────────────────────────────┤  │
│ │ src/lib/ai/prompts/wireframe-phase.ts                     │ 수정        │ ELEMENTS_INSTRUCTION + 16개 응답 형식 │  │
│ ├───────────────────────────────────────────────────────────┼─────────────┼───────────────────────────────────────┤  │
│ │ src/app/api/ai/wireframe/route.ts                         │ 소규모 수정 │ SlideRow + DB insert에 elements 추가  │  │
│ ├───────────────────────────────────────────────────────────┼─────────────┼───────────────────────────────────────┤  │
│ │ src/components/wireframe/LayoutCard.tsx                   │ 주요 수정   │ ElementsWireframeView 컴포넌트 신규   │  │
│ ├───────────────────────────────────────────────────────────┼─────────────┼───────────────────────────────────────┤  │
│ │ src/app/(app)/projects/[id]/wireframe/WireframeClient.tsx │ 소규모 수정 │ SlideData + elements prop 전달        │  │
│ ├───────────────────────────────────────────────────────────┼─────────────┼───────────────────────────────────────┤  │
│ │ src/app/(app)/projects/[id]/wireframe/page.tsx            │ 소규모 수정 │ DB 조회에 elements 포함               │  │
│ └───────────────────────────────────────────────────────────┴─────────────┴───────────────────────────────────────┘  │
│                                                                                                                      │
│ ---                                                                                                                  │
│ 폴백 전략                                                                                                            │
│                                                                                                                      │
│ - elements가 null이거나 비어있으면 기존 PptThumb/ProposalThumb 렌더링 유지                                           │
│ - 기존 슬라이드(elements가 없는 것)는 영향 없음                                                                      │
│ - 새로 와이어프레임을 생성한 슬라이드부터 elements 시각화 적용                                                       │
│                                                                                                                      │
│ ---                                                                                                                  │
│ 검증 방법                                                                                                            │
│                                                                                                                      │
│ 1. MOCK_AI=true 상태에서 재생성: 목 슬라이드는 elements가 없어서 기존 PptThumb 표시 확인                             │
│ 2. MOCK_AI=false 실제 생성: elements 배열이 DB에 저장되는지 확인 (Drizzle Studio 또는 psql)                          │
│ 3. 와이어프레임 페이지 진입: 생성된 슬라이드 카드가 요소 박스로 표시되는지 확인                                      │
│   - keyword chips 상단에 pill 형태                                                                                   │
│   - title 박스 dashed border                                                                                         │
│   - body 영역 flex:1                                                                                                 │
│   - diagram 있으면 해치 배경                                                                                         │
│   - highlight 왼쪽 파란 선                                                                                           │
│ 4. elements 없는 기존 슬라이드: PptThumb 폴백 정상 작동 확인                                                         │
╰──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯