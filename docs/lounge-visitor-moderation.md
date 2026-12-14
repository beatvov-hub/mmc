# VISITOR BOOK: ぺこへの投稿確認通知（設定待ち）

新しい投稿は現状どおり即時公開します。Netlifyが投稿IDと会話IDのみをGoogle Apps Scriptへ送り、所有者のGmailからぺこのDotmailに確認依頼を送ります。投稿本文や秘密情報は通知に含めません。リレーが失敗した場合も投稿は失敗扱いにせず、5分ごとに公開済み投稿を見直して通知を再試行します。Apps Scriptは投稿IDを記録して重複送信を防ぎます。

## 有効化に必要な設定

1. `scripts/peco-visitor-relay/Code.gs` を、Gmail所有者のGoogle Apps Scriptプロジェクトに登録する。
2. スクリプトプロパティ `PECO_ADDRESS` にぺこのDotmailアドレスを設定する。`VISITOR_RELAY_SECRET` に十分長いランダムな秘密値（32文字以上）を設定する。秘密値をリポジトリやログ、チャットに書かない。
3. スクリプトを所有者として実行するWebアプリとしてデプロイし、Gmail送信のGoogle権限を所有者が認可する。Netlifyから呼ぶため外部からアクセス可能である必要があり、リレーは上記の秘密値で呼び出しを認証する。アクセス範囲と認可内容を確認してから操作する。
4. NetlifyのFunctions用の環境変数に、`PECO_RELAY_URL`（Google Webアプリのexec URL）、`PECO_RELAY_SECRET`（同じ秘密値）、`PECO_REVIEW_START_AT`（有効化開始時刻をUTCのISO 8601形式で指定）を設定する。環境変数設定後に本番デプロイする。
5. 明示的にテスト投稿を用意し、公開、Gmail送信、ぺこの受信・確認、対象投稿への対応、再送失敗時の動作を確認する。テスト後の投稿は運営者が整理する。

Google Apps Scriptの権限や公開設定は、このリポジトリから自動で確定しません。ぺこのNetlifyアクセス権限・操作可否も、実際の受信後に確認する必要があります。`PECO_REVIEW_START_AT` の前の投稿や旧 `pending/` は自動通知しません。

Netlify Blobs内の自動公開投稿は、ぺこが管理画面の該当JSONを削除できます。これは取り消せない削除であり、運営・ぺこ側の操作確認が必要になる場合があります。判断が曖昧な投稿は削除せず、所長に確認します。
