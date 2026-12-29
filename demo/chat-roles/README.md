# demo/chat-roles：第 05 講「角色與回應：每家 API 都一樣的骨架」

- `same_messages.py`：同一份 messages（system／user／assistant／user）送給兩家雲端，印出 `choices[0].message.content`、`role`、`finish_reason`、`usage`。第一家用 `.env` 的 `LLM_*`，第二家用 `LLM2_*`；沒設定的那家會跳過。
- `drop_history.py`：🔮 先猜。A 帶著前面的對話、B 只送最後一句、C system 改成「Answer in English」，看兩家怎麼回答。

【實測】2026-12-29，4-learn，openai 3.52.0：
- `nvidia/nemotron-3.5-lightning-30b-a3b`：「你剛剛說你喜歡烏龍茶。」，finish_reason=stop，提問 79／回答 301 token（大部分是思考）。
- `gemini-3.5-flash-lite`：「您剛剛說您喜歡烏龍茶。」，finish_reason=stop，提問 36／回答 9 token。
- 先猜（跑三次結論相同）：B 只送最後一句，兩家都答不出來；C system 改英文，兩家都改用英文。
