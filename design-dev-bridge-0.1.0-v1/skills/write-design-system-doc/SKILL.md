---
name: write-design-system-doc
description: "Extract a project's design system from its implementation into a single normative DESIGN.md — the on-brand reference for AI-generated UI — and audit whether the implementation conforms to it. Reads real tokens (color, type, spacing, radius, shadow, motion, icons) and component specs, and writes them as machine-readable frontmatter + normative prose; keeps no copy of implementation HTML/CSS (references `source`) so drift stays detectable. Runs fully local (no third-party plugin/MCP/SaaS). Use whenever a user wants to document a design system, write out design tokens, generate or update a DESIGN.md, keep AI generation on-brand, or audit an implementation against its design rules. Trigger phrases: 'create a DESIGN.md', 'document our design system', 'extract the design tokens', 'audit whether the implementation follows the design rules'. 日本語トリガー: 「DESIGN.md を作って」「デザインシステムをドキュメント化して」「デザイントークンを書き出して」「AI生成をブランドに揃えたい」「実装がデザイン規約に従ってるか監査して」、またはデザインシステムの記述・参照ファイル化・準拠チェックの話題が出たとき。"
---

<!--
  This skill is a MODIFIED derivative of Google's DESIGN.md format and the
  "stitch-skills" project (extract-design-md skill):
  https://github.com/google-labs-code/stitch-skills
  Original licensed under the Apache License, Version 2.0.

  Changes by Hironobu Kimura: substantially rewritten and restructured in
  Japanese; kept a flat frontmatter but made the token schema vendor-neutral
  (no Material/Tailwind-style role vocabularies — the project's own token
  names) and added provenance (source / generatedAt) plus shadows, motion,
  breakpoints, and icons as first-class tokens; added an audit mode
  (`--audit`), the source-referencing (no HTML/CSS copy) drift-detection
  model, the Known Deviations ledger, and a local-only (no third-party
  MCP/SaaS) workflow — dropping Stitch's MCP push-back integration. Not
  affiliated with or endorsed by Google. "Google"/"Stitch" are trademarks of
  Google LLC, used only for factual attribution.
-->

# write-design-system-doc

プロジェクトの視覚的デザインシステムを 1 つの `DESIGN.md` に記述し、必要なら実装がそれに従っているかを監査する。下流の AI 生成（画面・コンポーネント）を「自分たちのブランド」に縛るための **normative（規範）な参照ファイル** を作るのが目的であって、デザインそのものを生成するスキルではない。

このファイルは下流の **執行（検査）側の入力** になることを前提に作る。だからフロントマターのトークンと散文の Named Rules（一文の監査テスト）は、人間にもツールにも読める形で書く。監査モードはその同じファイルを読んで実装と突き合わせる。

## このスキルの前提

**外部送信しうる第三者ツールに依存しない。** 稼働中の業務システムを対象にするため、コードやトークンを外部へ送る可能性のあるサードパーティのプラグイン・スキル・MCP・SaaS を呼ばず、Claude Code 標準のファイル読み取り・検索（grep / read）だけで完結させる。避けたいのは、経路の見えない外部連携を持つツールに依存することだけであって、**コードを Claude Code に読ませて処理させること自体は前提として問題ない**。ベンダー固有のスキーマにも合わせない（合わせた部分から陳腐化し、外部連携の口ができるから）。

## 設計思想

1. **単一ファイル・自分が normative。** 影・モーション・ブレークポイント・コンポーネントの規範を、外部ツール用のサイドカーや名前空間へ追い出さず `DESIGN.md` 本体にフラットに書く。ロール分類は任意、色フォーマット（OKLCH / hex）はプロジェクトが正と決めた形を canonical にする。スキーマの真実の源はこのファイル＝あなた自身。名前空間で「対応ツールの範囲／範囲外」を分けたりはしない。
2. **機械可読はフロントマターだけ。散文は人間用。** ツール（検査・同期）と監査モードはフロントマターのみを機械的に読む。散文は文脈付けと Named Rules を担う。散文の見出し表記やコメントに機械処理を依存させない（壊れやすい継ぎ目を作らない）。
3. **実装のコピーを固定しない。** コンポーネントの実 HTML/CSS を本文へ複製しない。複製は最も速く腐り、監査を「古い写しとの照合」にしてしまう。コンポーネントは実装ファイルへの `source` 参照に留め、規範（割り当て・状態）だけを書く。
4. **ベンダー中立に保つ。** トークンは `name / value`（＋必要なら `type`）の素直な形にし、特定ツールの制約（hex限定・プロパティ数の上限など）を規範として強制しない。将来どのツールへ変換するにも困らないが、どのツールにも縛られない。

## 守備範囲（このファイルに書くもの・書かないもの）

DESIGN.md は **実装から抽出できる規範** を書く場所。上流のブランド概念は別ドキュメントに分け、ここからは参照だけする。分ける軸は抽象度ではなく **変化速度と真実の源（source of truth）**：

- **DESIGN.md（ルート・可変・実装が真実）**：トークン（色・タイポ・余白・角丸・影・モーション・BP・アイコン）と UI 規範、監査対象。＋ それらを運用するのに要る **最小の意図** ── North Star（一句）・アンチリファレンス・Named Rules。これが無いと下流の AI が値の羅列だけ渡されて「なぜ」を失う。
- **上流ドキュメント（`docs/design-principles.md` / `BRAND.md` / `PRODUCT.md` など・不変・人間が真実・照合不能）**：ブランド哲学、ミッション、声のトーンの全論、ペルソナ、戦略ポジショニング。実装から抽出できず監査もできない散文。**生成の入力にはなるが監査では回収できない** ── 判定可能な形に落ちていない抽象語は write-only になりやすい。
- **テキスト規約（`docs/voice-tone.md` / `CONTENT.md` など・別ファイルだが監査可能）**：UXライティングの語彙・禁止語・ラベルのパターン。声の"全論"（上の照合不能側）とは分け、**判定可能な一文規約**で書く。テキストは実装に文字列で存在し grep できるので、色トークンと同型（定義 vs 実使用）で監査に乗る。DESIGN.md 本体には書かず別ファイルに置き、監査モードが DESIGN.md と一緒に読む。

**リンクは一方向 ── 下流（DESIGN.md）が上流を引用する。** DESIGN.md の Overview は上流の該当節を引いて「本人の言葉を視覚仕様まで通す」。逆向き（上流ドキュメントに px/hex を持たせる）はしない ── 二重管理でドリフトするから。値は DESIGN.md に一本化する。

**迷ったときの判定：** 「実装を読めば答えが出るか？」YES → DESIGN.md。「人に訊くしかない／年単位で変わらない」→ 上流。例外は North Star・アンチ参照・Named Rules だけで、これらは上流に原典を置きつつ DESIGN.md に最小限を引用する。

## いつ実行するか

- **生成/更新（scan）**：既存実装の視覚側がまだ `DESIGN.md` に文書化されていないとき。既存 DESIGN.md が陳腐化した（デザインがドリフトした）とき。大きなリデザイン前に現状を固定したいとき。
- **監査（audit）**：`DESIGN.md` が既にあり、実装がそれに従っているかを確かめたいとき。CI・レビュー前・引き継ぎ時。

既存の `DESIGN.md` があるのに生成/更新を求められたら **黙って上書きしない**。既存ファイルを見せて停止し、AskUserQuestion で「更新 / 上書き / マージ / それとも監査したいのか」を確認する。

## 二つのモード

- **スキャンモード（生成の既定）**：既存の実装からトークン・コンポーネント・（あれば）レンダリング結果を抽出し、規範として書き出す。
- **監査モード（`--audit`）**：既存の `DESIGN.md` と実装を突き合わせ、逸脱を **レポートする**（読み取り専用・書き換えない）。

まずスキャン（Step 1）で資産を探す。抽出できるトークンもコンポーネントも無ければ **DESIGN.md はまだ作らない** ── 実装から起こせる規範が無いのに種を捏造しても腐るだけ。その旨を伝えて停止し、実装が育ってから再実行するよう促す。`--audit` で監査。

---

## スキャンモード

### Step 1: デザイン資産を探す

優先順位順にコードベースを検索する。見つけた名前・値・**定義ファイルのパス**を記録する（パスは後で `source` に入れ、監査モードの照合先になる）。

1. **CSS カスタムプロパティ**：`--color-` `--font-` `--spacing-` `--radius-` `--shadow-` `--ease-` `--duration-` を CSS（`src/styles/`, `app/globals.css` 等）で grep。
2. **Tailwind config**：`tailwind.config.{js,ts,mjs}` の `theme.extend`（colors, fontFamily, spacing, borderRadius, boxShadow）。
3. **CSS-in-JS テーマ**：styled-components / emotion / vanilla-extract / stitches。`theme.ts` `tokens.ts` 等。
4. **デザイントークンファイル**：`tokens.json` / `design-tokens.json` / Style Dictionary 出力 / W3C DTCG 形式。
5. **コンポーネントライブラリ**：主要な button / card / input / nav / dialog。variant API と既定スタイル。**実装ファイルのパスを控える。**
6. **グローバルCSS**：ルート CSS のベースタイポと色割り当て。
7. **レンダリング結果（任意）**：ブラウザ自動化が使えるなら `localhost`/staging を読み、key 要素（body, h1, a, button, .card）の computed style をサンプリングする。トークンが取り逃すものを拾える。

### Step 2: 決定的に「測れる」ものを抽出する（＝AIの担当領域）

ここは値そのものと **その出現分布（どの値が・どこに・何箇所）** を機械的に測る層。ただし **現実のシステムは完璧ではない** ── トークン定義がある色でも一部は直書き、余白はスケールから外れた半端値が混じる、といった逸脱・例外が常態。だから **「測る」と「どれを規範（canonical）とするか決める」を分ける**。測るのは AI。規範の確定は「定義があれば定義値／無ければ支配値＋人間の確認」（Step 2c・Step 3）。

不完全性は2タイプあり、扱いが真逆になる。見分けてから進む:

- **タイプ①：規範は明確・実装が違反。** 例：`primary` は定義済みなのに `#3b5bda` の直書きが散在。→ canonical は **定義値**。直書きは規範に取り込まず、逸脱として Step 2c へ（現状追認で規範を汚さない）。
- **タイプ②：規範が未確立・実装がバラつく。** 例：余白が 16/17/18/20px で不統一、対応トークンも無い。→ **支配値（最頻・大多数）** を規範候補として提示し、外れ値は逸脱候補。**勝手に1つへ丸めて捏造しない** ── 一意に決まらなければ Step 3 でユーザーに canonical を確定させる。

各カテゴリで「定義を拾う → 実使用を grep して分布を測る → 一致は規範／外れは Step 2c」を回す:

- **Colors**：定義色（トークン）と実使用の **値ごとの出現分布** を突き合わせる。定義一致は規範、定義外の直書き（近似値含む）は Step 2c へ。ロール分類（Primary/Neutral 等）は **プロジェクトが実際に使っている語彙でのみ**。無理に外部ロール（Material 等）へ当てはめない。アクセントが1色なら1色。
- **Typography**：観測したサイズ・ウェイトをプロジェクトの階層名で。font-family スタックとスケール比。スケールから外れた一回性のサイズは規範に混ぜず Step 2c へ。
- **Elevation**：影の語彙を棚卸し。フラットでトーナル・レイヤリングならそう明記。
- **Components**：各コンポーネントの shape（radius）・色割り当て・hover/focus・内側 padding。**実装の HTML/CSS は本文へ複製しない**。`source` に実装ファイルのパスを書き、規範（割り当て・状態）だけを記述する。実装が規範と食い違う個体差は Step 2c へ。
- **Spacing / Layout / Motion / Breakpoints / Shadows**：フロントマターの対応キーへ（すべてトップレベル・フラット）。特に spacing/radius はタイプ②が起きやすい ── 支配的なスケールを起こし、外れ値は Step 2c へ。

### Step 2b: フロントマターを起こす

自動抽出から YAML フロントマターを下書きする（Step 4 で先頭に書く）。

- トップレベルにフラットに置く：`colors` / `typography` / `radius` / `spacing` / `shadows` / `motion` / `breakpoints` / `icons` / `components`。名前空間（`x:` 等）で分けない。
- トークン参照は `{path.to.token}`（例 `{colors.primary}`）。色の canonical は **プロジェクトが正と決めた形式** に統一（源を二重化しない）。
- **provenance を入れる**：`source`（Step 1 で控えた定義ファイル群のパス）、`generatedAt`（今日の日付）。監査モードがこの `source` を鮮度照合の基準にする。
- プロジェクトに無いものは書かない。空キーや捏造トークンはスキーマを汚す。

### Step 2c: 逸脱・例外を棚卸しする（規範に混ぜず、負債として分離）

Step 2 で仕分けた逸脱（タイプ①の直書き・タイプ②の外れ値）を、**規範（frontmatter＋散文）には入れず**、DESIGN.md 末尾の `## Known Deviations（規範外・要監査）` に集める。ここが監査モードの初期バックログになり、二重報告も防ぐ。

- 各逸脱に **規範の何に反するか・実際の値・箇所（`file:line` か概数）・出現数** を添える。出現が多いほど「システム化すべき負債」、少なければ「一回性のノイズ」。
- **ノイズは載せない。** 本当に1回限りの値まで拾うと負債表が溺れる。繰り返し現れる逸脱（例：同じ近似色が10箇所）を優先し、単発は省く。
- 是正の線引き（許容する意図的な例外か／直すべき違反か）は **人間の判断**（Step 3 で確認）。ここでは事実（分布）を並べるに留め、勝手に「これは許容」と決めない。

### Step 3: 質的な言語はユーザーが起点（＝人間の担当領域）

自動抽出できない、判断が要るものは **ユーザーが originate する**。Claude は確認役で、求められたときだけ下書き案を出す。先に勝手に2-3案へ枠を切らない（創造の枠付けを奪わないため）。AskUserQuestion で 1 回にまとめて尋ねる：

- **Creative North Star**：システム全体を表す名付きメタファー（例「The Editorial Sanctuary」）。
- **Overview のトーン**：ムードの形容、美学の哲学を2-3文、アンチリファレンス（何に**見えてはいけない**か）。
- **色のキャラクター**：記述的な命名（"blue-800" ではなく "Deep Muted Teal-Navy"）。
- **Elevation 哲学**：flat / layered / lifted。影があるなら役割は ambient か structural か。
- **コンポーネントの手触り**：一句で（"tactile and confident" 等）。
- **未確立トークンの canonical**（タイプ②があったとき）：支配値と分布を Claude が測って見せ、「これを規範にするか／別値か／今は保留か」を本人に確定させる。決めるのは本人、測るのは Claude。
- **逸脱の線引き**（Known Deviations があったとき）：各逸脱を「是正すべき違反／許容する意図的な例外」に仕分けてもらう。許容例外は理由付きで Known Deviations に残す。

`PRODUCT.md` 等の戦略文書があるなら、その一節を引いて本人の言葉が下流まで通るようにする。

### Step 4: DESIGN.md を書く

フロントマター（Step 2b）→ 本文の順。本文に機械処理用のマーカーは入れない（パースはフロントマターだけが担う）。本文は人間と検査側の Named Rules のために書く。

````markdown
---
name: [Project Title]
description: [一行タグライン]
source:                       # この DESIGN.md を起こした出所（監査の鮮度照合の基準点）
  - src/styles/tokens.css
  - tailwind.config.ts
generatedAt: "YYYY-MM-DD"
colors:
  primary: "oklch(58% 0.13 28)"     # canonical はプロジェクトが決めた形式に統一
  neutral-bg: "#faf7f2"
typography:
  display:
    fontFamily: "Cormorant Garamond, Georgia, serif"
    fontSize: "clamp(2.5rem, 7vw, 4.5rem)"
    fontWeight: 300
    lineHeight: 1
  body: { fontFamily: "Inter, system-ui, sans-serif", fontSize: "1rem", lineHeight: 1.6 }
radius: { sm: "4px", md: "8px" }
spacing: { sm: "8px", md: "16px", lg: "32px" }
shadows:
  - { name: "ambient-low", value: "0 4px 24px rgba(0,0,0,0.12)", purpose: "アクセント要素のホバー時の拡散グロー" }
motion:
  - { name: "ease-standard", value: "cubic-bezier(0.4,0,0.2,1)", purpose: "状態遷移の既定イージング" }
breakpoints:
  - { name: "sm", value: "640px" }
  - { name: "lg", value: "1024px" }
icons:
  set: "lucide-react@0.4xx"       # 主セット。混在があれば Known Deviations へ
  source: "src/components/Icon.tsx"
  sizes: { sm: "16px", md: "20px", lg: "24px" }
  style: { variant: "outline", strokeWidth: 1.5 }
  color: "currentColor"           # テキスト色を継承。色は直書きしない
components:
  button-primary:
    source: "src/components/Button.tsx"   # 実装が真実の源。HTML/CSS はここに複製しない
    backgroundColor: "{colors.primary}"
    textColor: "{colors.neutral-bg}"
    radius: "{radius.sm}"
    padding: "16px 48px"
    states: [hover, focus-visible, disabled]
---

# Design System: [Project Title]

## Overview

**Creative North Star: "[名付きメタファー]"**

[2-3段落：人格・密度・美学。North Star から外へ広げる。このシステムが明示的に拒否するもの（アンチリファレンス）を述べる。末尾に **Key Characteristics:** の箇条書き。]

## Colors

[パレットの性格を一文で。]

### [プロジェクトの語彙でのロール、例: Accent]
- **[記述的な名前]** (`oklch(...)` / `#HEX`): [どこで・なぜ使うか。役割だけでなく文脈を具体的に。]

### Neutral
- **[名前]** (`#HEX`): [テキスト / 背景 / ボーダー / 区切りの役割。]

**The [Rule Name] Rule.** [短く強い禁則 or 教義。一文の監査テストとして書く。例「The One Voice Rule. 主アクセントは1画面の ≤10%。希少さが要点。」]

## Typography

**Display:** [Family]（fallback: [...]） / **Body:** [Family]（fallback: [...]）

**Character:** [1-2文でペアリングの人格。]

### Hierarchy
- **Display**（[weight], [size/clamp], [line-height]）: [用途・出現箇所。]
- **Body**（[weight], [size], [line-height]）: [用途。必要なら最大行長 65–75ch。]
- **Label**（[weight], [size], [letter-spacing], 大文字なら明記）: [用途。]

## Elevation

[1段落：影 / トーナルレイヤリング / ハイブリッドのどれか。「影なし」ならそう明記し、深さをどう表すか述べる。]

**The Flat-By-Default Rule.** [例: 静止時はフラット。影は状態（hover/elevation/focus）への応答としてのみ現れる。]

## Motion

[`motion` トークンの意味と適用箇所。イージング・デュレーション・状態遷移の振る舞い。]

## Responsive / Layout

[`breakpoints` に対応するレイアウトの原則・グリッド・各 BP での振る舞い。]

## Components

各コンポーネントは「性格の一句 → shape・色割り当て・状態・特徴的挙動」の順。**実装の写しは置かず、フロントマターの `source` が指す実装ファイルを真実とする。**

### Buttons
- **Shape:** [radius を記述、括弧に厳密値] / **Primary:** [色割り当て + padding] / **Hover / Focus:** [遷移・処理]

### Cards / Containers
- **Corner / Background / Shadow戦略（Elevation参照）/ Border / Internal Padding**

### Inputs
- **Style / Focus / Error・Disabled**

## Icons

**Set:** [主セット名]（[outline/filled], stroke [幅]）。実体は `icons.source` が指す実装 ── SVG パスや viewBox は本文に貼らない。
**Sizing:** [スケールの意味。どのサイズをどこで。] / **Color:** `currentColor` でテキスト色を継承（[例外があれば明記]）。

意味が固定されたアイコンだけ挙げる（全列挙はしない ── それは実装の import が持つ）。

- **[意味]** → [アイコン名]（例: 削除 → `trash`, 外部リンク → `external-link`）

**The One Set Rule.** アイコンは1セット。別ライブラリを混ぜない。
**currentColor 主義.** アイコンに色を直書きしない。状態色はテキスト色で継承させる。

## Do's and Don'ts

具体的で強い指針。各行を「Do / Don't」で始め、厳密な色・px・名付きアンチパターンを含める。`PRODUCT.md` のアンチリファレンスは同じ語で「Don't」として再掲し、戦略線を視覚仕様まで通す。**一文の監査テスト（監査モードがそのまま当てられる形）で書く。**

### Do:
- **Do** [厳密値 or 名付きルール付きの規定]

### Don't:
- **Don't** [厳密な禁則。例「色の縦ストライプとして border-left を 1px 超で使わない」]

## Known Deviations（規範外・要監査）

> このセクションは **規範ではない**。現状の実装が規範から外れている既知の負債で、是正対象。監査モードの初期バックログになる。frontmatter には入れない（機械可読な規範は正しい値だけに保つ）。逸脱が無ければ「現時点で既知の逸脱なし」と書く。

- **[逸脱の一言]**（規範: `[反する規範]` / 実際: `[値]` / 箇所: `[file:line か概数]` / 出現: `[N箇所]` / 区分: 是正 or 許容例外[理由]）
  - 例: 主アクセントの近似色直書き（規範: `{colors.primary}` #3b5bdb / 実際: #3b5bda / 箇所: `Card.css:8` ほか / 出現: 12箇所 / 区分: 是正）
  - 例: カード余白の不統一（規範: `{spacing.md}` 16px / 実際: 16/17/18px 混在 / 箇所: 各カード / 出現: 8箇所 / 区分: 是正）
````

### Step 5: 確認と精緻化

1. 書いた `DESIGN.md` 全体を見せ、非自明な創造的選択（記述的な色名・空気感の言語・Named Rules）を簡潔に説明する。
2. `source` に実在する定義ファイルだけを列挙したことを確認する。
3. `Known Deviations` を見せ、**これは規範ではなく是正対象**だと明示。各逸脱の「是正／許容例外」の仕分けをユーザーに確認する。
4. 任意の節の修正を申し出る。

---

## 監査モード（`--audit`）

既存の `DESIGN.md` を規範として、実装がそれに従っているかを **レポートする**。読み取り専用 ── コードも DESIGN.md も書き換えず、所見と提案だけを返す。Claude Code 標準のファイル検索・読み取りで完結する（外部連携を持つ第三者ツールは呼ばない）。スクリプトは吐かない（毎回この手順で読み取って判断する）。

### 前提

`DESIGN.md` が無ければ監査できない。無ければ停止し、スキャンモードでの生成を提案する。

### Step 1: 規範を読む

`DESIGN.md` から2種類のアサーションを取り出す。

- **フロントマターのトークン**（機械可読）：`colors` / `typography` / `radius` / `spacing` / `shadows` / `motion` / `breakpoints` / `icons` / `components` と、各 `component` の `source` パス・割り当て・`states`。
- **散文の Named Rules と Do/Don't**（一文の監査テスト）：「主アクセントは1画面の ≤10%」「静止時はフラット」「border-left を 1px 超で色ストライプに使わない」等。決定的に判定できるものを優先し、質的なもの（"tactile" 等）は弱い所見に留める。
- **テキスト規約（あれば）**：`docs/voice-tone.md` / `CONTENT.md` 等に一文規約で書かれた語彙・禁止語・ラベルのパターン。DESIGN.md の外だが、あれば同じ監査対象に含める。

### Step 2: 実装と突き合わせる（2系統）

**A. ドキュメント鮮度（DESIGN.md が古くないか）**
フロントマターの各トークンを、`source` が指す定義ファイルの **現在値** と突き合わせる。ズレ＝ DESIGN.md が実態から陳腐化している。例：`colors.primary` の値が `tokens.css` の現在の `--color-primary` と違う。

**B. 実装準拠（コードが規範から外れていないか）**
コードベースを走査し、規範からの逸脱を拾う。

1. **トークンを迂回した生値。** `colors` に無い hex/rgb、`spacing`/`radius` のスケールに無い px が、コンポーネントやスタイルに直書きされていないか grep。トークンがあるのに素の値を使っている箇所を挙げる（design-lint 系ツールの中核と同じ検査を、ローカルの読み取りで行う）。
2. **コンポーネント仕様の乖離。** 各 `component.source` の実装を読み、`radius`/`padding`/色割り当て/`states` が frontmatter の規範と一致するか。`button-primary` が `radius.sm` を規範とするのに実装が 12px なら逸脱。
3. **Named Rules / Don't 違反。** 一文の監査テストを実コードへ当てる。「主アクセントは ≤10%」ならアクセント色の出現箇所を数えて相対量を見積もる。「border-left を色ストライプに使わない」なら該当パターンを grep。
4. **アイコンの逸脱。** `icons.set` 外のライブラリからの import、`icons.sizes` に無い直書きの `width`/`height`、アイコンへの色直書き（`currentColor` でない）、stroke幅の混在を grep で拾う。
5. **テキスト規約違反（テキスト規約ファイルがあれば）。** 禁止語、ラベルのパターン（動詞始まり等）、一人称/二人称、価格・エラー文の定型からの逸脱を、UI 文字列（JSX/テンプレート/CMS 抽出）に grep で当てる。ビジュアルの生値検査と同じ「定義 vs 実使用」を文字列に適用する。
6. **既知逸脱との突き合わせ。** DESIGN.md に `Known Deviations` があれば、そこに載る逸脱は「既知」として扱い、新規の所見と区別する。**許容例外**に分類済みのものは違反として再掲しない。**是正**待ちのものは「既知・未是正」として集計し、そこから増えていれば「未記録の逸脱」として別立てで挙げる。

### Step 3: 所見をレポートする

表形式で、深刻度の高い順に並べる。**各所見は必ず箇所（`file:line`）と、規範のどの行に反するかを示す。**

| 深刻度 | 規範（トークン/ルール） | 期待 | 実際 | 箇所 |
|---|---|---|---|---|
| error | `radius.sm` = 4px | 4px | 12px | `Button.tsx:22` |
| error | `The One Voice Rule`（≤10%） | ≤10% | ~35% | `Hero.tsx`, `Nav.tsx`, … |
| error | 生値（`colors` に無い hex） | `{colors.border}` | `#3b5bda` 直書き（primary の近似色） | `Card.tsx:8` |
| warn | トークン迂回（値は一致） | `{radius.md}` 参照 | `borderRadius: 8` 生リテラル | `Card.tsx:9` |
| warn | 禁止語（`voice-tone.md`） | 「サインイン」 | 「ログイン」混在 | `Header.tsx:14` |
| info | ドキュメント鮮度 | `#2b4acb` | source は `#3b5bdb` | `tokens.css:5` |

- **深刻度は確定的に付ける（ブレ防止）:**
  - **error** = 規範に照らして **機械的に確定できる違反**。`colors` に無い hex、`spacing`/`radius` スケール外の確定値（px）、コンポーネント spec との数値不一致、明示された Don't の直接違反。判断の余地がない。例：`#3b5bda`（`colors` に無い）・`padding: 17px`・`marginBottom: 12px`（いずれもスケール外の確定値）は **error**。
  - **warn** = 逸脱だが **設計判断が要る/軽微**。値は規範と一致するがトークンを迂回（`borderRadius: 8` の生リテラル）、規範自体が曖昧で解釈が割れる、相対量ルールの閾値ぎりぎり。
  - **info** = 違反ではなく **DESIGN.md 側の鮮度・網羅不足**（source にあるトークンが未収録、frontmatter値と source 現在値のズレ）。
  - 迷ったら「規範のどの一行に照らして機械的に×と言えるか？」を問う。言えれば **error**、人の判断が要れば **warn**。
- 末尾に **要約**（error/warn/info 各件数）と、各群について **「実装を直すべきか、DESIGN.md を直すべきか」** の判断メモを添える（鮮度ズレは通常 DESIGN.md 側、準拠違反は通常実装側）。
- 判断が割れる質的ルールは、断定せず根拠を添えた弱い所見（warn 以下）に留める。決定的に取れる違反を主役にする。

書き換えはしない。修正が要るなら、ユーザーの合図でスキャンモード（DESIGN.md 更新）か個別の実装修正へ進む。

---

## スタイル指針

- **フロントマター優先・散文は補足。** トークンはフロントマター（normative）、散文は文脈付け。同じ値を二か所で再定義しない。
- **記述的 > 技術的。**「やわらかく丸めた角（8px）」>「rounded-lg」。技術値は括弧に、記述を先に。
- **機能的 > 装飾的。** 各トークンは「どこで・なぜ」を述べる。
- **Named Rules を使う。** `**The [Name] Rule.** [短い教義]`。箇条書きより AI・検査の消費者に刺さる。各節 1-3 個。一文の監査テストは段落の原則に勝つ（監査モードがそれを当てる）。
- **強い声で。** デザインディレクターの語勢。「禁止」「常に」「決して」を使う。

## 落とし穴

- 生の CSS クラス名を貼らない。記述言語へ翻訳する。
- 全トークンを抽出しない。実際に再利用されている所で止める。一回限りの値はシステムを汚す。
- 定義トークンと実使用がズレていても、逸脱値を canonical にしない（現状追認で規範が腐る）。canonical は定義値か支配値、逸脱は Known Deviations へ。
- バラついた値を勝手に1つへ丸めて「これが規範」と捏造しない。分布を見せてユーザーに確定させる。
- Known Deviations を frontmatter や規範の散文に紛れ込ませない。明示分離セクションに隔離する（監査が規範と負債を取り違える）。
- 存在しないコンポーネントを捏造しない。
- **コンポーネントの実 HTML/CSS を本文へ複製しない。** 最も速く陳腐化し、監査を古い写しとの照合にしてしまう。`source` 参照に留める。
- アイコンを全列挙・カタログ化しない。SVG パスや viewBox を本文に貼らない（実装の import が源。規範はセット・サイズ・スタイル・色の扱いまで）。
- 既存 DESIGN.md を確認なく上書きしない（監査目的の可能性を先に潰さない）。
- `source` / `generatedAt` を省略しない。監査の鮮度照合が効かなくなる。
- ロールを外部スキーマ（Material 等）へ無理マッピングしない。プロジェクトの語彙を使う。
- ブランド哲学・声・戦略を DESIGN.md に書き込まない。上流ドキュメントへ出し、DESIGN.md は参照のみ。値を上流へ二重化しない（North Star・アンチ参照・Named Rules だけは最小引用可）。
- テキスト規約は判定可能な一文（禁止語・パターン）で別ファイルに書く。声の"全論"や気分語を混ぜない（監査に乗らず write-only 化する）。
- 監査モードでファイルを書き換えない。所見と提案に留める。
- 外部へデータを送りうる第三者プラグイン/スキル/MCP/SaaS への依存を持ち込まない。Claude Code 標準のファイル検索・読み取りで完結させる（コードを Claude Code に読ませて処理すること自体は、ここで避けたい懸念ではない）。
