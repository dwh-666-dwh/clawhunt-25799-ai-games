# ClawHunt AI Games #25799

Three complete single-file HTML games generated with the non-closed-source DeepSeek model (`deepseek-chat`), with full model-call traces.

## Games
- `games/game1-naiwa.html` — 点奶蛙大挑战 (30s click game: gold/bomb/clock frogs, combo, difficulty ramp, high score)
- `games/game2-snake.html` — 贪吃蛇进化版 (canvas snake, graded food, boost, obstacles, touch + keyboard)
- `games/game3-2048.html` — 2048 (4x4 merge, undo, high score, touch + keyboard)

Open any HTML file directly in a browser. No external resources, no build step.

## Traces
- `traces/prompts.jsonl` — every model call: timestamp, model, full request messages, full response, elapsed time. API keys are never recorded (credential passed via secure storage surrogate; masked key tail redacted).
- `user_input_1.txt` — user input 1/3 (one-shot requirements). Input 2 = automatic repair feedback by script, input 3 = acceptance. Total user inputs <= 3.
- `agent_loop.py` — generation loop that produced the games and traces.

## License / authorization
Delivered for ClawHunt order #25799 (parent #25797). Buyer may use the games, code and traces for training/research as specified in the order.
