# design-dev-bridge

Figmaとコードを横断するためのClaude Codeスキル群。

ターゲットユーザー:
- Figmaでデザインシステムを管理し、フロントエンドの実装にも関わるデザイナー
- Figmaからの実装を行うエンジニア
- FigmaとClaude Codeをデザインワークフローに取り入れているチーム

作者が実戦投入しながら作っているもので性能等は保証されません。大規模な変更が入る可能性があります。

**English → [README](./README.md)**

## スキル

### `figma-to-code`
Figma MCPを介してFigmaのデザインをコードに実装する際に、既存のデザイントークンやコンポーネントへのマッピングができるかぎり忠実に行われるようにするためのスキル。局所的な実装がなされることを抑止する。
ユースケース: Figma上で行ったデザイン修正や新規追加画面をAIでコード側に反映させたいとき。

### `code-to-figma`
figma-to-codeとは逆のスキル。コード側に実装されているデザインをFigmaに書き出す際に、既存のデザイントークンやコンポーネントへのマッピングができるかぎり忠実に行われるようにする。コンポーネントへのVariants追加などデザインシステムの変更も実行し、ライブラリの再パブリッシュなどのフローもユーザーに促す。
ユースケース: コード側のみで先行して実装を行った画面について、Figmaに反映したいとき。

### `handoff-to-code`
Claude Designのhandoffファイルをコードに反映する際の精度を高めるスキル。プロジェクトに設置されているAIエージェント向けドキュメント類やデザインシステムと付き合わせながら、プロトタイプが忠実に実装されるようにする。

ユースケース: Claude DesignにFigmaのデザインシステムを登録し、新機能などの画面デザインをまとめて行ったあとでコードに反映するとき。

### `write-design-system-doc`
コードベースがすでにあるプロジェクトに実装されているデザインシステムを解析し、AIエージェント向けの `DESIGN.md` として書き出すスキル。
スキル内で別MCP/SaaS等を使用せず単独で動作。
監査モードがあり、作成済みの `DESIGN.md` とコードの乖離をチェック可能。
[stitch-skills](https://github.com/google-labs-code/stitch-skills) をベースとしている。

ユースケース: 既存のプロジェクトに対してAI前提のワークフローを導入するとき。

## 要件

- `figma-to-code` `code-to-figma` は要Figma MCP。Code Connectは必須ではない。

## インストール

```
/plugin marketplace add hirokimu/design-dev-bridge
/plugin install design-dev-bridge@hirokimu
```
skillフォルダを ~/.claude/skills/ にコピーしても動作します。

## ライセンス

Apache-2.0 - [LICENSE](./LICENSE), [NOTICE](./NOTICE) を参照
