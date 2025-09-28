# trabalhoP1_2

Projeto simples de chat em tempo real usando FastAPI, MongoDB Atlas e WebSockets.

Como rodar:
1. Preencha `MONGO_URL` e `MONGO_DB`.
2. Crie e ative virtualenv.
3. `pip install -r requirements.txt`
4. `uvicorn main:app --reload`

Endpoints:
- GET /rooms/{room}/messages
- POST /rooms/{room}/messages
- ws://HOST/ws/{room}
