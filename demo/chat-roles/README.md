# demo/chat-roles：第 05 講「角色與回應：每家 API 都一樣的骨架」

- `same_messages.py`：同一份 messages（system／user／assistant／user）送給雲端（.env 的 `LLM_*`）和本機（`LOCAL_*`，Ollama），印出 `choices[0].message.content`、`role`、`finish_reason`、`usage`。沒設定的那家會跳過。
- `drop_history.py`：🔮 先猜。A 帶著前面的對話、B 只送最後一句、C system 改成「Answer in English」，看兩家怎麼回答。

【實測】2026-12-16 19:19–19:21，老師 Mac，openai 3.52.0：
- 雲端 `nvidia/nemotron-3.5-lightning-30b-a3b`：「我說我喜歡烏龍茶。」，finish_reason=stop，提問 79／回答 317 token（大部分是思考）。
- 本機 `qwen3:4b-instruct`：「您剛說喜歡烏龍茶。」，finish_reason=stop，提問 56／回答 9 token。
- 先猜（跑兩次結果相同）：B 只送最後一句，兩家都答不出來；C system 改英文，雲端改用英文、本機 4B 仍用中文。
