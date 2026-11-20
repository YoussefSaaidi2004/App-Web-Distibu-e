# meeting microservice

Node.js / Express microservice, **no database**, documented with Swagger (OpenAPI 3).
It exposes one endpoint for now; the meeting logic is a TODO for students (see [TODO.md](TODO.md)).

## Run
```bash
npm install
npm start          # or: npm run dev  (auto-restart on changes)
```
- API: http://localhost:8083/api/meetings/hello
- Swagger UI: http://localhost:8083/swagger-ui
- Health: http://localhost:8083/health
- Info: http://localhost:8083/info
- OpenAPI JSON: http://localhost:8083/v3/api-docs

Port: `8083` by default (candidat = 8081, job = 8082). Change with `PORT=9000 npm start`.

## Endpoint
| Method | Path | Response |
|---|---|---|
| GET | /api/meetings/hello | `200 {"message": "hello I'm microservice meeting"}` |
| GET | /health | `200 {"status": "UP"}` |
| GET | /info | `200 {"name": "meeting", "version": "1.0.0"}` |

## Tests
```bash
npm test
```
Uses Node's built-in test runner (`node:test`), Node 18+.

## Structure
```
meeting/
├── src/
│   ├── server.js                      starts the HTTP server
│   ├── app.js                         Express app: JSON, Swagger, routes, 404, errors
│   ├── config/swagger.js              OpenAPI spec (document new routes here)
│   ├── routes/meeting.routes.js       URL -> controller mapping
│   └── controllers/meeting.controller.js   request handling (hello + TODO)
├── test/hello.test.js
├── TODO.md                            work for students
└── package.json
```

## Eureka (service discovery)
The service registers itself as **MEETING** in the Eureka server at startup
(`src/config/eureka.js`, library `eureka-js-client`) and unregisters on `Ctrl+C`.

```bash
npm install
npm start                      # instance 1 on 8083
PORT=8093 npm start            # instance 2 on 8093 (Windows PowerShell: $env:PORT=8093; npm start)
```
Environment variables: `PORT` (default 8083), `EUREKA_HOST` (default `localhost`), `EUREKA_PORT` (default `8761`).
Check at http://localhost:8761 : application `MEETING` with one line per instance.
